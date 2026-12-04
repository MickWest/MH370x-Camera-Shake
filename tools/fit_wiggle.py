"""Test the two wiggle() expressions against the measured shake, with every setting fixed.

The settings (tools/common.py) are not fitted here. They came from the search (tools/search_wiggle.py):
  up-down    = wiggle(12, ...) on X Rotation, seed 1 (layer 2)        timeline of 23.976 frames a second;
  left-right = wiggle(13, ...) on Y Rotation, seed 2 (layer 3)        the video starts at frame 36 of the timeline
Fitted here, for each direction: two sizes (how many pixels the picture moves for one unit of each wiggle), and a
slow drift (a parabola) that is taken out of the measured series.

It prints: (1) the fit with the noise of After Effects CC 12.2.1 (2014) and with the noise of After Effects 2026;
(2) the place of start frame 36 among the start frames of one cycle of the noise; (3) what a change of one setting does;
(4) the left-right fit with a measure that ignores a few bad rows; (5) the clock: 23.976 against 24.000 frames a
second, each with a free sampling time, fitted on frames 0-119 and tested on frames 120-239. It ends with PASS or
FAIL.

  python3 tools/fit_wiggle.py                     # uses data/measured_shake.csv, writes out/fit.json
  python3 tools/fit_wiggle.py --measured out/measured_shake.csv
"""
import os
import sys
import json
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from ae_wiggle import wiggle, B  # noqa: E402

N = np.arange(240)
NAMES = {"up-down": "up-down (wing edge)", "left-right": "left-right (nose edge)"}


def series(axis, version, frames=N, fps=common.FPS, start=common.START, **over):
    s = dict(common.SETTINGS[axis], **over)
    octaves, mult = s.pop("octaves", 1.0), s.pop("amp_mult", 0.5)
    return wiggle((np.asarray(frames, float) + start) / fps, s["freq"], 1.0, s["prop"], s["seed"], 0, octaves, mult, version)


def fit(raw, own, other):
    """Least squares: raw = a * own + b * other + parabola. Returns the measured series without the parabola, the model, a, b."""
    k = N / 240.0
    A = np.stack([own, other, np.ones(240), k, k * k], 1)
    co = np.linalg.lstsq(A, raw, rcond=None)[0]
    meas = raw - A[:, 2:] @ co[2:]
    model = A[:, :2] @ co[:2]
    return meas - meas.mean(), model - model.mean(), float(co[0]), float(co[1])


def odd_even(v):
    return float(v[1::2].mean() - v[0::2].mean())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--measured", default=common.MEASURED)
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "fit.json"))
    a = ap.parse_args()
    m = common.read_measured(a.measured)
    raw = {"up-down": m["wing_y"], "left-right": m["nose_x"]}
    res = {}

    print("1. The fit, frames 0-239 (sizes in px of the 1280-px video for a wiggle of amplitude 1)")
    print("   r is a correlation: 1 = the same shape. Its sign says which way the picture moves for a positive rotation; the size")
    print("   of r is what counts. The sign differs between the two versions because the two noises are partly opposite: a")
    print("   gradient number that is negative in the 2026 table is positive in the 2014 table (the 2014 and the 2026 wiggle with")
    print("   these settings correlate at -0.57 and -0.72).")
    for version, label in (("2014", "noise of After Effects CC 12.2.1 (January 2014)"), ("2026", "noise of After Effects 2026 (and 2025)")):
        print("   %s:" % label)
        for axis, other in (("up-down", "left-right"), ("left-right", "up-down")):
            own, oth = series(axis, version), series(other, version)
            meas, model, s_own, s_oth = fit(raw[axis], own, oth)
            r_own = common.corr(common.flat(raw[axis]), own)
            r_fit = common.corr(meas, model)
            rest = meas - model
            res["%s %s" % (axis, version)] = dict(r_own=r_own, r_fit=r_fit, size_own=s_own, size_other=s_oth, rest_sd=float(rest.std()),
                                                  share=float(1 - rest.var() / meas.var()), odd_even_measured=odd_even(meas), odd_even_model=odd_even(model))
            print("      %-23s r with its own wiggle %+.3f | with both wiggles r %.3f (%.0f %% of the variance), sizes %+.2f and %+.2f px, rest %.2f px" % (
                NAMES[axis], r_own, r_fit, 100 * (1 - rest.var() / meas.var()), s_own, s_oth, rest.std()))
            print("      %-23s odd frames minus even frames: measured %+.2f px, the wiggles %+.2f px" % ("", odd_even(meas), odd_even(model)))

    print("\n2. Start frame 36 among the start frames of one cycle of the noise (2014 noise; the noise repeats after 4096 units).")
    for axis in ("up-down", "left-right"):
        s = common.SETTINGS[axis]
        period = int(np.floor(B * common.FPS / s["freq"]))
        long = wiggle(np.arange(period + 240) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")
        for lab, sl in (("frames 0-239", slice(0, 240)), ("frames 0-119", slice(0, 120)), ("frames 120-239", slice(120, 240))):
            mm = common.flat(raw[axis][sl])
            r = np.array([common.corr(mm, long[k + sl.start:k + sl.stop]) for k in range(period)])
            order = np.argsort(-np.abs(r))
            rank = int(np.where(order == common.START)[0][0]) + 1
            far = np.abs(r[np.abs(np.arange(period) - common.START) > 2])
            key = "%s %s" % (axis, lab)
            res[key] = dict(r=float(r[common.START]), rank=rank, starts=period, largest_other=float(far.max()))
            print("   %-10s %-15s r %+.3f at start frame 36: rank %d of %d. Frames 35 and 37: %+.2f, %+.2f. Largest of those more than 2 frames away: %.3f" % (
                axis, lab, r[common.START], rank, period, r[common.START - 1], r[common.START + 1], far.max()))

    far = 98242
    res["far start"] = dict(start=far, r_updown=common.corr(common.flat(raw["up-down"]), series("up-down", "2014", start=far)),
                            r_leftright=common.corr(common.flat(raw["left-right"]), series("left-right", "2014", start=far)))
    print("   This is not every possible start: at 23.976 the sampled frames do not repeat exactly after one cycle of the noise.")
    print("   Start frame %d (68 minutes later) gives r %+.3f and %+.3f. The grain of the video rejects it (audit/Audit.md)." % (
        far, res["far start"]["r_updown"], res["far start"]["r_leftright"]))

    print("\n3. One setting changed (2014 noise; r of frames 0-239 with the direction's own wiggle; * = the setting that the search found)")
    for axis in ("up-down", "left-right"):
        s = common.SETTINGS[axis]
        mm = common.flat(raw[axis])
        f0 = s["freq"]
        r = lambda **kw: common.corr(mm, series(axis, "2014", **kw))
        print("   %s:" % axis)
        print("      frequency (Hz):   " + "  ".join("%s%.2f: %+.2f" % ("*" if f == f0 else "", f, r(freq=f)) for f in (f0 - 1, f0 - 0.1, f0 - 0.02, f0, f0 + 0.02, f0 + 0.1, f0 + 1)))
        print("      frames a second:  " + "  ".join("%s%.3f: %+.2f" % ("*" if abs(fp - common.FPS) < 1e-6 else "", fp, r(fps=fp)) for fp in (common.FPS, 24.0, 25.0, 30000 / 1001.0, 30.0)))
        # The row above changes the frame rate alone. Here the frequency changes in step, so that the wiggle makes the
        # same number of cycles in each frame. It then reads the same stretch of the noise, and what is left of the
        # difference is where the start falls: on a whole frame (as a timeline has it) or between two frames.
        cells = []
        for fp in (24.0, 25.0, 30000 / 1001.0, 30.0):
            f2 = f0 * fp / common.FPS
            rw, sw = max((abs(r(fps=fp, freq=f2, start=k)), k) for k in range(20, 60))
            rf, sf = max((abs(r(fps=fp, freq=f2, start=k)), k) for k in np.arange(sw - 1.0, sw + 1.0, 0.01))
            cells.append("%.3f fps with %.4f Hz: %+.2f at start %d, %+.2f at %.2f" % (fp, f2, r(fps=fp, freq=f2, start=sw), sw, r(fps=fp, freq=f2, start=sf), sf))
            res["%s %.3f fps, frequency in step" % (axis, fp)] = [float(r(fps=fp, freq=f2, start=sw)), int(sw), float(r(fps=fp, freq=f2, start=sf)), float(sf)]
        print("      frames a second, with the frequency changed in step (the same cycles in each frame);")
        print("         best whole start frame, then the best start between frames:")
        for c in cells:
            print("         " + c)
        print("      start frame:      " + "  ".join("%s%d: %+.2f" % ("*" if k == common.START else "", k, r(start=k)) for k in (34, 35, 36, 37, 38)))
        print("      seed:             " + "  ".join("%s%d: %+.2f" % ("*" if sd == s["seed"] else "", sd, r(seed=sd)) for sd in (0, 1, 2, 3, 4)))
        print("      property number:  " + "  ".join("%s%d: %+.2f" % ("*" if p == s["prop"] else "", p, r(prop=p)) for p in range(7, 15)))
        print("      a second octave:  *none: %+.2f  with amp_mult 0.25: %+.2f  with amp_mult 0.5: %+.2f" % (r(), r(octaves=2, amp_mult=0.25), r(octaves=2, amp_mult=0.5)))
        print("      time moved by a part of a frame: " + "  ".join("%s%+.1f: %+.3f" % ("*" if d == 0 else "", d, common.corr(mm, series(axis, "2014", frames=N + d))) for d in (-0.2, 0.0, 0.1, 0.2, 0.3)))
        res["%s frequency +0.1" % axis] = r(freq=f0 + 0.1)
        res["%s seed +1" % axis] = r(seed=s["seed"] + 1)
        res["%s 24.000 fps" % axis] = r(fps=24.0)

    print("\n4. Left-right again, with two changes of the measure (2014 noise)")
    own, oth = series("left-right", "2014"), series("up-down", "2014")
    meas, model, _, _ = fit(raw["left-right"], own, oth)
    keep = np.ones(240, bool)
    keep[34:39] = False
    r_clean = common.corr(meas[keep], model[keep])
    meas_r, model_r, _, _ = fit(m["nose_x_robust"], own, oth)
    r_robust = common.corr(meas_r, model_r)
    res["left-right without frames 34-38"] = r_clean
    res["left-right robust"] = r_robust
    print("   without frames 34-38 (the edge finder is off by 7 px in a few rows of frames 36 and 37): r %.3f" % r_clean)
    print("   with the robust measure (the median over the rows of each row's own shift):              r %.3f" % r_robust)

    print("\n5. The clock (2014 noise): each frame rate with a free sampling time (a part of a frame). The sampling time")
    print("   and the sizes are fitted on the frame steps inside frames 0-119; the steps inside frames 120-239 are then")
    print("   predicted with nothing more fitted. Lower is better. (A test of the second AI audit, by Codex: audit/Audit.md.)")
    D = np.diff
    for key, lab, fps in (("23.976", "23.976 (24000/1001)", common.FPS), ("24", "24.000", 24.0)):
        best = None
        for ph in np.round(np.arange(-0.5, 0.5001, 0.01), 2):
            ys = {ax: series(ax, "2014", fps=fps, start=common.START + ph) for ax in raw}
            train, test = 0.0, {}
            for axis, other in (("up-down", "left-right"), ("left-right", "up-down")):
                A = np.stack([D(ys[axis]), D(ys[other]), np.ones(239)], 1)
                y = D(raw[axis])
                co = np.linalg.lstsq(A[:119], y[:119], rcond=None)[0]
                train += float(np.mean((A[:119] @ co - y[:119]) ** 2))
                test[axis] = float(np.sqrt(np.mean((A[120:] @ co - y[120:]) ** 2)))
            if best is None or train < best[0]:
                best = (train, float(ph), test)
        rr = []
        for axis, other in (("up-down", "left-right"), ("left-right", "up-down")):
            meas, model, _, _ = fit(raw[axis], series(axis, "2014", fps=fps, start=common.START + best[1]),
                                    series(other, "2014", fps=fps, start=common.START + best[1]))
            rr.append(common.corr(meas, model))
        res["clock %s" % key] = dict(phase=best[1], rms_updown=best[2]["up-down"], rms_leftright=best[2]["left-right"],
                                     r_fit_updown=rr[0], r_fit_leftright=rr[1])
        print("   %-20s sampling time %+.2f frame; held-out steps: up-down %.3f px, left-right %.3f px | fit of frames 0-239 at that time: r %.3f and %.3f" % (
            lab, best[1], best[2]["up-down"], best[2]["left-right"], rr[0], rr[1]))
    c23, c24 = res["clock 23.976"], res["clock 24"]
    print("   So the timeline most likely ran at 24 frames a second (the rate of the file), sampled about a quarter of a frame late.")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)
    ok = (res["up-down 2014"]["r_fit"] >= 0.97 and res["left-right 2014"]["r_fit"] >= 0.92 and res["up-down frames 0-239"]["rank"] == 1
          and res["left-right frames 0-239"]["rank"] == 1 and abs(res["up-down 2026"]["r_fit"]) <= 0.75 and abs(res["left-right 2026"]["r_fit"]) <= 0.80
          and c24["rms_updown"] < c23["rms_updown"] and c24["rms_leftright"] < c23["rms_leftright"])
    print("\n%s: the 2014 wiggles fit (r %.2f and %.2f), start frame 36 is first of the first %d and %d, the 2026 noise fits less (r %.2f and %.2f),"
          " and 24 frames a second predicts held-out steps better than 23.976" % (
        "PASS" if ok else "FAIL", res["up-down 2014"]["r_fit"], res["left-right 2014"]["r_fit"], res["up-down frames 0-239"]["starts"],
        res["left-right frames 0-239"]["starts"], res["up-down 2026"]["r_fit"], res["left-right 2026"]["r_fit"]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
