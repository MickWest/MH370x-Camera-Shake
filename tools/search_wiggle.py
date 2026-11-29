"""Search for a wiggle() in the measured shake: every candidate setting, at the start frames of one cycle of the noise.

A candidate is a property (a number that says what the expression is on), a seed (the layer number minus 1), a
frequency and a frame rate. For each candidate the wiggle is computed for one whole period of the noise (it repeats after 4096
units, that is 4096 x frame rate / frequency frames), and the measured series of 240 frames is laid on every start
frame of it. That is not every start time: at a frame rate where 4096 x frame rate / frequency is not a whole
number, the sampled frames do not repeat exactly after one cycle, and later starts can fit nearly as well
(audit/Audit.md). Each measured direction is scored against the x part and the y part of
the candidate (correlation r; 1 = the same shape).

  python3 tools/search_wiggle.py                       # quick: seeds 1-10, 7,500 candidates (about 1 minute)
  python3 tools/search_wiggle.py --seeds 1-200         # the full search: 150,000 candidates (about 20 minutes on one core)
  python3 tools/search_wiggle.py --seeds 1-200 --version 2026      # the same with the noise of After Effects 2026
  python3 tools/search_wiggle.py --props position --seeds 1-300    # a property that does not fit
  python3 tools/search_wiggle.py --frames 0-119        # a hold-out: search on the first half only (fit_wiggle.py tests the second)
  python3 tools/search_wiggle.py --plant               # a control: a known wiggle, hidden in unrelated motion, must be found

Properties: x-rotation, y-rotation, z-rotation, orientation, scale, zoom (the default set), position, anchor.
Frequencies: 2 to 30 Hz (25 values). Frame rates: 23.976, 24, 25, 29.97, 30.
"""
import os
import sys
import csv
import time
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from ae_wiggle import wiggle, B  # noqa: E402

FPS = [24000 / 1001.0, 24.0, 25.0, 30000 / 1001.0, 30.0]
FREQ = [2, 2.5, 3, 4, 5, 6, 7, 7.5, 8, 9, 10, 11, 12, 12.5, 13, 14, 15, 16, 17, 18, 20, 22, 24, 25, 30]
PROPS = {"x-rotation": 10, "y-rotation": 11, "z-rotation": 5, "orientation": 28, "scale": 4, "zoom": 12, "position": 3, "anchor": 2}
DEFAULT_PROPS = "x-rotation,y-rotation,z-rotation,orientation,scale,zoom"


def unit(v):
    v = common.flat(np.asarray(v, float))
    return (v - v.mean()) / v.std()


def slide(long, m):
    """Correlation of m (mean 0, SD 1) with every window of `long`."""
    n = len(m)
    c = np.concatenate([[0.0], np.cumsum(long)])
    c2 = np.concatenate([[0.0], np.cumsum(long * long)])
    mean = (c[n:] - c[:-n]) / n
    sd = np.sqrt(np.maximum((c2[n:] - c2[:-n]) / n - mean * mean, 1e-12))
    return np.correlate(long, m, "valid") / n / sd


def planted(share):
    """A made measurement: wiggle(12, .) on Position with seed 7 at 24 fps from frame 4153, seen through the measure."""
    rng = np.random.default_rng(5)
    t = (4153 + np.arange(240)) / 24.0
    px, py = wiggle(t, 12.0, 1.0, 3, 7, 0, version=VERSION), wiggle(t, 12.0, 1.0, 3, 7, 1, version=VERSION)
    px, py = px / px.std(), py / py.std()
    n = np.arange(240)

    def other():                                        # unrelated motion with the same frame-to-frame relation
        e = rng.normal(0, 1, 241)
        v = 0.5 * (e[1:] + e[:-1])
        return v / v.std()
    drift = lambda: 0.4 * np.sin(2 * np.pi * (n / 240.0) * rng.uniform(0.5, 2) + rng.uniform(0, 6))
    a, b = np.sqrt(1 - share), np.sqrt(share)
    y = 0.9 * (a * py + b * other()) - 0.1 * px + drift() + rng.normal(0, 0.03, 240)
    x = 0.66 * (a * px + b * other()) + 0.05 * py + 0.5 * drift() + rng.normal(0, 0.05, 240)
    return y, x


def one(cand):
    prop, seed, freq, fps = cand
    period = int(np.floor(B * fps / freq))
    t = np.arange(period + len(MY)) / fps
    rows = []
    for dim in (0, 1):
        long = wiggle(t, freq, 1.0, PROPS[prop], seed, dim, version=VERSION)
        out = [prop, seed, freq, round(fps, 3), dim]
        for m in (MY, MX):
            r = slide(long, m)[:period]
            k = int(np.argmax(np.abs(r)))
            out += [round(float(r[k]), 4), k]
        rows.append(out)
    return rows


def show(rows, col, name, want):
    v = np.array([abs(r[col]) for r in rows])
    order = np.argsort(-v)
    best = rows[order[0]]
    # relatives of the best candidate run through the same stretch of the noise, or the one next to it:
    # the same frequency for each frame (within 0.3 %) and a seed that differs by at most 1
    rel = np.array([abs(r[2] / r[3] - best[2] / best[3]) < 0.003 * best[2] / best[3] and abs(r[1] - best[1]) <= 1 for r in rows])
    print("\n%s: the best candidates of %d (each candidate setting counts twice: its x part and its y part)" % (name, len(rows)))
    print("   (the sign of r only says which way the picture moves for a positive value; part = which number of a property with several numbers)")
    for i in order[:5]:
        r = rows[i]
        print("   r %+.3f | %-11s seed %3d, %5.1f Hz, %6.3f frames a second, part %s, start frame %d" % (r[col], r[0], r[1], r[2], r[3], "xyz"[r[4]], r[col + 1]))
    print("   relatives of the best (the same frequency for each frame, a seed within 1; they run through the same stretch of the noise")
    print("   or its neighbor): %d candidates. All %d others: median %.3f, largest %.3f" % (rel.sum(), (~rel).sum(), np.median(v[~rel]), v[~rel].max()))
    if want is None:
        return True
    got = (best[0], best[1], best[2], best[3], best[4], best[col + 1])
    ok = got == want
    print("   %s: the best candidate is %s" % ("PASS" if ok else "FAIL", "the expected one" if ok else "%s, expected %s" % (got, want)))
    return ok


def main():
    global VERSION, MY, MX
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", default="1-10", help="first-last. Seed 0 is the top layer of a timeline; --seeds 0-0 tests it")
    ap.add_argument("--props", default=DEFAULT_PROPS, help="a list of %s, or: all" % ", ".join(PROPS))
    ap.add_argument("--version", default="2014", choices=("2014", "2026"))
    ap.add_argument("--measured", default=common.MEASURED)
    ap.add_argument("--frames", default="0-239", help="frames of the measured shake to use, for example 0-119 (a hold-out: search on one half)")
    ap.add_argument("--plant", action="store_true")
    ap.add_argument("--plant-share", type=float, default=0.5, help="share of the planted motion that is unrelated (0 to 0.9)")
    ap.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 1))
    ap.add_argument("--out", default="", help="the table of results; default out/search.csv (out/search_plant.csv with --plant, out/search_half.csv with --frames, out/search_seed0.csv with --seeds 0-0)")
    ap.add_argument("--summary", default="", help="print the lists again from a table that an earlier run wrote")
    a = ap.parse_args()
    VERSION = a.version
    if not a.out:
        name = "search_plant.csv" if a.plant else ("search_half.csv" if a.frames != "0-239" else ("search_seed0.csv" if a.seeds == "0-0" else "search.csv"))
        a.out = os.path.join(common.ROOT, "out", name)
    if a.summary:
        with open(a.summary, newline="") as f:
            rows = [[r[0], int(r[1]), float(r[2]), float(r[3]), int(r[4]), float(r[5]), int(r[6]), float(r[7]), int(r[8])] for r in list(csv.reader(f))[1:]]
        show(rows, 5, "up-down", None)
        show(rows, 7, "left-right", None)
        return 0
    lo, hi = [int(x) for x in a.seeds.split("-")]
    props = list(PROPS) if a.props.strip() == "all" else [p.strip() for p in a.props.split(",")]
    if a.plant:
        y, x = planted(a.plant_share)
        props = ["position"]
        print("CONTROL: the measurement is replaced by wiggle(12, .) on Position with seed 7, at 24 frames a second from frame 4153,")
        print("with %.0f %% of its power from unrelated motion, a slow drift and noise" % (100 * a.plant_share))
    else:
        m = common.read_measured(a.measured)
        y, x = m["wing_y"], m["nose_x"]
    f0, f1 = [int(q) for q in a.frames.split("-")]
    if (f0, f1) != (0, 239):
        print("only frames %d-%d of the measured shake are used; the start frames below are those of frame %d" % (f0, f1, f0))
    MY, MX = unit(y[f0:f1 + 1]), unit(x[f0:f1 + 1])
    cands = [(p, s, f, fps) for p in props for s in range(lo, hi + 1) for f in FREQ for fps in FPS]
    print("%d candidates (%d properties x %d seeds x %d frequencies x %d frame rates), each with its x and y part, noise of %s" % (
        len(cands), len(props), hi - lo + 1, len(FREQ), len(FPS), "After Effects CC 12.2.1 (2014)" if VERSION == "2014" else "After Effects 2026"), flush=True)
    t0 = time.time()
    rows = []
    pool = None
    if a.workers > 1:
        try:
            import multiprocessing
            pool = multiprocessing.get_context("fork").Pool(a.workers)
        except Exception as e:                          # some systems do not allow it; one process is as good, only slower
            print("(one process: %s)" % e)
    it = pool.imap(one, cands, chunksize=50) if pool else map(one, cands)
    for i, r in enumerate(it):
        rows += r
        if (i + 1) % 2500 == 0:
            print("   %d of %d candidates, %.0f s" % (i + 1, len(cands), time.time() - t0), flush=True)
    if pool:
        pool.close()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["property", "seed", "freq", "fps", "part", "r_updown", "start_updown", "r_leftright", "start_leftright"])
        w.writerows(rows)
    print("done in %.0f s -> %s" % (time.time() - t0, a.out))
    if a.plant:
        ok = show(rows, 5, "up-down", ("position", 7, 12, 24.0, 1, 4153)) & show(rows, 7, "left-right", ("position", 7, 12, 24.0, 0, 4153))
    elif "x-rotation" in props and "y-rotation" in props and lo <= 1 and hi >= 2 and a.version == "2014":
        ok = show(rows, 5, "up-down", ("x-rotation", 1, 12, 23.976, 0, 36 + f0)) & show(rows, 7, "left-right", ("y-rotation", 2, 13, 23.976, 0, 36 + f0))
    else:
        show(rows, 5, "up-down", None)
        show(rows, 7, "left-right", None)
        ok = True
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
