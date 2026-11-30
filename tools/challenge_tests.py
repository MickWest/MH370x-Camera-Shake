"""Tests that answer the challenge of 30 November 2026 (docs/RESPONSES.md, entry 3).

A post on X ran the search of this repository on 8 seconds of a video of an airliner and got r 0.82 and 0.80, and
on seconds 44 to 54 of the drone video and got 0.43 and 0.44. Its title: "Method Detects Periodic Motion, Not
Synthetic Origin". Each command here is one test of that. They use the other tools of this folder unchanged: the
whole-frame measure of tools/test_other_video.py (frame-to-frame motion by phase correlation), the searches of
tools/search_wiggle.py, and the rank of start frame 36 of tools/whole_clip.py.

  python3 tools/challenge_tests.py vibration            # made vibrations at 12 and 13 Hz against the two fixed settings
  python3 tools/challenge_tests.py vibration --search   # also the full search on one vibration of each kind
  python3 tools/challenge_tests.py vibration --holdout  # also the hold-out on one vibration of each kind
  python3 tools/challenge_tests.py oddeven              # the drone's shake with its frame-to-frame alternation taken out
  python3 tools/challenge_tests.py window               # the fixed settings in drone frames 1056-1295 (seconds 44 to 54)
  python3 tools/challenge_tests.py window --search      # also the full search on the frame steps of that segment
  python3 tools/challenge_tests.py window --setting zoom,2,13,24    # any one setting at every start frame, in that segment
  python3 tools/challenge_tests.py fixed VIDEO          # the drone's two fixed settings on another video, and the power check
  python3 tools/challenge_tests.py holdout --drone      # search frames 0-119, then test the best setting on the later frames
  python3 tools/challenge_tests.py holdout VIDEO        # the same on any other video (--positions: on positions, not steps)
  python3 tools/challenge_tests.py reversed VIDEO       # the full search on a video's motion, and on that motion run backward

vibration  Four kinds of made vibration, 20 random draws of each: a pure tone at 12 Hz (up-down) and 13 Hz
           (left-right); an "engine" (the frequency wanders by 1 %, the size changes by 20 %, with a 2nd and a 3rd
           harmonic); an engine line at 6 and 6.5 Hz whose 2nd harmonic is at 12 and 13 Hz; and a mount resonance at 12
           and 13 Hz (noise through a resonance of Q 5). Each is sampled at the frame times of a 23.976 fps camera, with
           a slow drift and measurement noise of 20 % of its size. Each is scored as the drone's measured shake is
           scored: against the two fixed settings at every start frame of one noise cycle, with the 2014 and the 2026
           noise table. These four kinds, their numbers and the limits of the PASS line are our choices, made after we
           knew the drone's result. To test a motion of your own design, change made_vibration().
oddeven    A 12 Hz motion filmed at 24 frames a second moves the picture up and down on alternate frames. That
           alternating part, and then a steady tone of the setting's own frequency (12 Hz up-down, 13 Hz left-right),
           is fitted and taken out of the measured shake (data/measured_shake.csv), and the fixed settings are scored
           again at every start frame: is start frame 36 still first? Also: how much of the wiggle itself is a steady
           tone of its own frequency, with the 2014 and the 2026 table.
window     The two fixed settings, nothing fitted, against the frame steps of any 240 frames of the drone video, at
           every start frame of one noise cycle: r at start frame 36, its rank, and the best other start frame. With
           the clock of tools/whole_clip.py (24 frames a second, sampled 0.25 frame late), with other sampling times,
           with the clock of the search (23.976 at the frame time), and with every step kept. Also the size of the
           part of the frame steps that follows the wiggle, in this segment and in frames 0-239.
fixed      The test of tools/test_other_video.py on a video of 200 to 240 frames (that tool needs exactly 240): the
           drone's two fixed settings against the frame steps at every start frame, and the power check, in which the
           drone's two wiggles are added to the scene and the test must then find them at start frame 36.
holdout    The full search (150,000 settings) sees frames 0-119 only. The best setting of each direction is then
           continued to the later frames, with its sign and with no setting fitted (a slow trend is taken out of the
           measured series, as the search does). The command prints r on the later frames, and the rank of the
           continued start frame among all start frames of that setting on the later frames. A setting that the
           motion follows keeps its r and ranks first. A steady rhythm keeps some r at every start frame, with no start
           frame first. A setting that fitted by chance keeps nothing.
reversed   The full search on the positions of a video's motion, and on the same motion run backward. A wiggle run
           backward is not a sequence of the noise table, so the best r of the backward motion is a chance value for
           this kind of motion. Also: how many independent samples the motion has against random wiggles of the best
           frequency, and the best r that the rule of docs/INFORMATION.md predicts for a search of that size.

A video is read as tools/test_other_video.py reads it (gray, 640 px wide, the middle 90 % of the frame); every px
that this tool prints for a video is a px of that 640-px frame. The tests print what they find and write a JSON file
in out/. vibration and oddeven end with PASS when your run gives our result (docs/EXPECTED.md); the other commands
print the numbers only.

Needs FFmpeg and OpenCV for the commands that read a video. vibration, oddeven, window and fixed take seconds. One
full search takes about 20 minutes on one core (the tool uses up to 4; --workers N for more): holdout runs one on
120 frames, window --search one, reversed two, and vibration --search and vibration --holdout four each.
"""
import os
import sys
import json
import math
import time
import argparse
import subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import search_wiggle as sw  # noqa: E402
import test_other_video as tov  # noqa: E402
import whole_clip as wc  # noqa: E402
from ae_wiggle import wiggle, B  # noqa: E402
from information import bits, r_for_bits  # noqa: E402

AXES = (("up-down", 5), ("left-right", 7))          # the direction, and its column of r in a row of the search
PROPS6 = sw.DEFAULT_PROPS.split(",")
N = 240
VIBRATION_HZ = {"up-down": 12.0, "left-right": 13.0}
KINDS = (("tone", "a pure tone at 12 and 13 Hz"),
         ("engine", "an engine: frequency wander 1 %, size change 20 %, 2nd and 3rd harmonics"),
         ("harmonics", "an engine line at 6 and 6.5 Hz, with 12 and 13 Hz as its 2nd harmonic"),
         ("resonance", "a mount resonance at 12 and 13 Hz (Q 5)"))
CLOCK24 = (24.0, 0.25)                               # the clock of tools/whole_clip.py: frames a second, sampling time in frames


def exact_fps(shown):
    """The frame rate of a row of the search, which is stored with three decimals."""
    return min(sw.FPS, key=lambda f: abs(f - shown))


def search(y, x, steps, workers, seeds=(1, 200)):
    """The rotation search of tools/search_wiggle.py (2014 noise) on this motion: on its positions, or on its frame
    steps as tools/test_other_video.py does. Rows: property, seed, frequency, frame rate, part, r and start frame
    up-down, r and start frame left-right."""
    sw.VERSION = "2014"
    if steps:
        sw.MY, sw.MX, fn = sw.unit(np.diff(y)), sw.unit(np.diff(x)), tov.one_steps
    else:
        sw.MY, sw.MX, fn = sw.unit(y), sw.unit(x), sw.one
    cands = [(p, s, f, fps) for p in PROPS6 for s in range(seeds[0], seeds[1] + 1) for f in sw.FREQ for fps in sw.FPS]
    pool = None
    if workers > 1:
        try:
            import multiprocessing
            pool = multiprocessing.get_context("fork").Pool(workers)
        except Exception as e:                          # some systems do not allow it; one process is as good, only slower
            print("(one process: %s)" % e)
    t0 = time.time()
    rows = []
    for i, r in enumerate(pool.imap(fn, cands, chunksize=50) if pool else map(fn, cands)):
        rows += r
        if (i + 1) % 25000 == 0:
            print("   %d of %d settings, %.0f s" % (i + 1, len(cands), time.time() - t0), flush=True)
    if pool:
        pool.close()
    return rows


def best(rows, col, keep=None):
    """The row with the largest |r|. `sign` is the sign of its r: which way the picture moves for a positive value."""
    b = max((r for r in rows if keep is None or keep(r)), key=lambda r: abs(r[col]))
    return dict(r=round(abs(b[col]), 4), sign=1 if b[col] >= 0 else -1, prop=b[0], seed=b[1], freq=b[2], fps=b[3],
                part="xy"[b[4]], start=b[col + 1])


def name(b):
    return "%s, seed %d, %g Hz, %.3f fps, part %s, start frame %d (%.1f s on the wiggle's timeline)" % (
        b["prop"], b["seed"], b["freq"], b["fps"], b["part"], b["start"], b["start"] / exact_fps(b["fps"]))


def is_result(b, axis):
    s = common.SETTINGS[axis]
    return sw.PROPS[b["prop"]] == s["prop"] and b["seed"] == s["seed"] and b["freq"] == s["freq"] and b["part"] == "x"


def video_fps(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    a, _, b = out.partition("/")
    return float(a) / float(b or 1)


def step_spectrum(steps, fps):
    """The share of the power of the frame steps below 3 Hz, and the strongest line above 3 Hz: its frequency and its
    height as a multiple of the median of the spectrum. A video shows a motion faster than half its frame rate at the
    frame rate minus the motion's frequency (13 Hz in a 24-fps video: at 11 Hz)."""
    s = np.asarray(steps, float) - np.mean(steps)
    p = np.abs(np.fft.rfft(s)) ** 2
    f = np.fft.rfftfreq(len(s), 1.0 / fps)
    p[0] = 0.0
    fast = np.where(f >= 3.0, p, 0.0)
    k = int(np.argmax(fast))
    return float(p[f < 3.0].sum() / p.sum()), float(f[k]), float(p[k] / np.median(p[1:]))


def video_frames(a):
    """Up to 240 gray frames of the video (at least 200), a label and the video's frame rate."""
    path = common.VIDEO if a.drone else a.video
    if not path:
        raise SystemExit("give a video, or --drone")
    fr = tov.frames(path, a.start, N)
    if len(fr) < 200:
        raise SystemExit("%s: only %d frames from frame %d (at least 200 are needed)" % (path, len(fr), a.start))
    return fr, "%s, frames %d-%d" % (os.path.basename(path), a.start, a.start + len(fr) - 1), video_fps(path)


def video_motion(a):
    """Positions of the picture (up-down, left-right; px of a 640-px frame) in up to 240 frames of the video."""
    fr, label, fps = video_frames(a)
    x, y, conf = tov.motion_of(fr)
    (ly, py, hy), (lx, px, hx) = step_spectrum(np.diff(y), fps), step_spectrum(np.diff(x), fps)
    print("%s (%.3f frames a second): %d frames; the picture moves over %.1f px up-down and %.1f px left-right (640-px "
          "frame); frame-step SD %.2f / %.2f px; confidence %.2f" % (label, fps, len(fr), np.ptp(y), np.ptp(x), np.diff(y).std(),
                                                                    np.diff(x).std(), conf))
    print("   frame steps: %.0f %% / %.0f %% of their power is below 3 Hz; the strongest line above 3 Hz is at %.1f Hz (%.0f times "
          "the median of the spectrum) / %.1f Hz (%.0f times)" % (100 * ly, 100 * lx, py, hy, px, hx), flush=True)
    return y, x, label


# ---------------------------------------------------------------------------------------------- holdout

def holdout_of(y, x, steps, workers):
    """Search frames 0-119; continue the best setting of each direction to the later frames, with its sign."""
    rows = search(y[:120], x[:120], steps, workers)
    out = {}
    for (axis, col), m in zip(AXES, (y, x)):
        b = best(rows, col)
        fps = exact_fps(b["fps"])
        period = int(math.floor(B * fps / b["freq"]))
        m = np.asarray(m, float)
        rest, first = (np.diff(m[119:]), 119) if steps else (m[120:], 120)       # steps: those inside frames 119 to the end
        long = wiggle(np.arange(period + first + len(rest) + 1) / fps, b["freq"], 1.0, sw.PROPS[b["prop"]], b["seed"],
                      "xy".index(b["part"]), version="2014")
        if steps:
            long = np.diff(long)
        # every start frame of this setting, continued to the later frames; the index is the start frame
        r = b["sign"] * sw.slide(long, sw.unit(rest))[first:first + period]
        k = b["start"]
        others = np.delete(r, range(max(0, k - 2), min(period, k + 3)))
        out[axis] = dict(found_on_0_119=b, r_later=round(float(r[k]), 4), rank_later=int((r > r[k]).sum()) + 1, starts=period,
                         median_other=round(float(np.median(others)), 4), best_other=round(float(others.max()), 4),
                         later_values=len(rest), the_result=bool(is_result(b, axis) and b["start"] == common.START))
    return out


def print_holdout(res, steps, indent=""):
    for axis, _ in AXES:
        h = res[axis]
        b = h["found_on_0_119"]
        print("%s%-10s frames 0-119: r %+.3f, %s%s" % (indent, axis, b["sign"] * b["r"], name(b),
                                                     " (the drone result's setting)" if h["the_result"] else ""))
        print("%s%-10s the same setting and sign on the %d later %s: r %+.3f; its start frame ranks %d of %d there "
              "(other start frames: median %+.2f, best %+.2f)" % (indent, "", h["later_values"], "frame steps" if steps else "positions",
                                                                 h["r_later"], h["rank_later"], h["starts"], h["median_other"], h["best_other"]))


def cmd_holdout(a):
    y, x, label = video_motion(a)
    steps = not a.positions
    print("\nThe full search (150,000 settings, 2014 noise, %s) on frames 0-119 only:" % ("frame steps" if steps else "positions"), flush=True)
    res = holdout_of(y, x, steps, a.workers)
    print()
    print_holdout(res, steps)
    res["video"], res["measure"] = label, "frame steps" if steps else "positions"
    return res, True


# ---------------------------------------------------------------------------------------------- vibration

def made_vibration(kind, f, rng):
    """One made vibration at the frame times of a 23.976 fps camera, with a slow drift and measurement noise."""
    fps = common.FPS
    if kind == "resonance":
        fs = 2400.0                                     # x'' + (w0 / Q) x' + w0^2 x = noise, stepped at 2,400 Hz
        n_fine = int(math.ceil((N + 50) / fps * fs))
        w0, q, dt = 2 * math.pi * f, 5.0, 1 / fs
        pos = vel = 0.0
        out = np.empty(n_fine)
        e = rng.normal(0, 1, n_fine)
        for i in range(n_fine):
            vel += dt * (-(w0 / q) * vel - w0 * w0 * pos + 3000 * e[i])
            pos += dt * vel
            out[i] = pos
        s = out[((np.arange(N) + 50) / fps * fs).astype(int)]
    else:
        t = np.arange(N) / fps
        if kind == "tone":
            s = np.sin(2 * math.pi * f * t + rng.uniform(0, 2 * math.pi))
        elif kind == "engine":
            wander = 1 + 0.01 * np.cumsum(rng.normal(0, 1, N)) / math.sqrt(N)
            ph = 2 * math.pi * f * np.cumsum(wander) / fps + rng.uniform(0, 2 * math.pi)
            am = 1 + 0.2 * np.sin(2 * math.pi * rng.uniform(0.2, 1.0) * t + rng.uniform(0, 6))
            s = am * (np.sin(ph) + 0.4 * np.sin(2 * ph + rng.uniform(0, 6)) + 0.2 * np.sin(3 * ph + rng.uniform(0, 6)))
        else:                                           # harmonics: f is the 2nd harmonic of an engine line at f / 2
            s = sum(amp * np.sin(2 * math.pi * k * (f / 2) * t + rng.uniform(0, 2 * math.pi))
                    for k, amp in ((1, 0.6), (2, 1.0), (3, 0.5), (4, 0.3)))
    s = (s - s.mean()) / s.std()
    drift = 0.5 * np.sin(2 * math.pi * np.arange(N) / N * rng.uniform(0.3, 1.5) + rng.uniform(0, 6))
    return s + drift + rng.normal(0, 0.2, N)


def all_starts(meas, axis, version="2014", steps=False):
    """|r| of a series with the fixed setting of its direction at every start frame of one noise cycle (the measure
    of tools/search_wiggle.py: positions with a parabola taken out; or frame step against frame step)."""
    s = common.SETTINGS[axis]
    period = int(math.floor(B * common.FPS / s["freq"]))
    long = wiggle(np.arange(period + len(meas)) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version=version)
    if steps:
        return np.abs(sw.slide(np.diff(long), sw.unit(np.diff(meas))))[:period]
    return np.abs(sw.slide(long, sw.unit(meas)))[:period]


def best_and_next(r, k=None):
    """The best start frame (or start frame k), its |r|, and the best |r| of the start frames more than 2 away."""
    k = int(np.argmax(r)) if k is None else k
    far = np.ones(len(r), bool)
    far[max(0, k - 2):k + 3] = False
    return k, float(r[k]), float(r[far].max())


def cmd_vibration(a):
    rng = np.random.default_rng(20261130)
    d = common.read_measured()
    res = {"drone measurement": {}}
    print("Each motion against the two fixed settings (wiggle(12, .) on X Rotation, seed 1; wiggle(13, .) on Y Rotation,")
    print("seed 2; 23.976 fps) at every start frame of one noise cycle. Values: up-down / left-right.\n")
    for axis, col in (("up-down", "wing_y"), ("left-right", "nose_x")):
        k, r14, nxt = best_and_next(all_starts(d[col], axis))
        r26 = all_starts(d[col], axis, "2026")
        k26, b26, n26 = best_and_next(r26)
        res["drone measurement"][axis] = dict(best_2014=round(r14, 3), start=k, best_other_start=round(nxt, 3),
                                              best_2026=round(b26, 3), start_2026=k26, best_other_start_2026=round(n26, 3))
    m = res["drone measurement"]
    print("%-76s best r %.2f / %.2f at start frames %d / %d | lead over the next start %.2f / %.2f | 2026 table %.2f / %.2f, at "
          "start frames %d / %d (the next start: %.2f / %.2f)" % (
              "The drone's measured shake (data/measured_shake.csv):", m["up-down"]["best_2014"], m["left-right"]["best_2014"],
              m["up-down"]["start"], m["left-right"]["start"], m["up-down"]["best_2014"] - m["up-down"]["best_other_start"],
              m["left-right"]["best_2014"] - m["left-right"]["best_other_start"], m["up-down"]["best_2026"], m["left-right"]["best_2026"],
              m["up-down"]["start_2026"], m["left-right"]["start_2026"], m["up-down"]["best_other_start_2026"],
              m["left-right"]["best_other_start_2026"]))
    print("\nMade vibrations, %d random draws of each kind (median of the draws; the largest in brackets):" % a.draws)
    ok = True
    for kind, text in KINDS:
        got = {ax: [] for ax in VIBRATION_HZ}
        first = None
        for _ in range(a.draws):
            ser = {ax: made_vibration(kind, VIBRATION_HZ[ax], rng) for ax in VIBRATION_HZ}
            first = first or ser
            for ax in VIBRATION_HZ:
                k, r14, nxt = best_and_next(all_starts(ser[ax], ax))
                got[ax].append((r14, k, r14 - nxt, float(all_starts(ser[ax], ax, "2026").max())))
        summ = {}
        for ax in VIBRATION_HZ:
            v = np.array(got[ax])
            summ[ax] = dict(best_2014_median=round(float(np.median(v[:, 0])), 3), best_2014_max=round(float(v[:, 0].max()), 3),
                            lead_median=round(float(np.median(v[:, 2])), 3), lead_max=round(float(v[:, 2].max()), 3),
                            best_2026_median=round(float(np.median(v[:, 3])), 3), best_2026_max=round(float(v[:, 3].max()), 3),
                            draws_with_best_within_2_of_36=int(sum(abs(k - common.START) <= 2 for k in v[:, 1])))
            ok &= summ[ax]["best_2014_max"] < 0.5 and summ[ax]["lead_max"] < 0.1
        u, l = summ["up-down"], summ["left-right"]
        print("%-76s best r %.2f / %.2f (%.2f / %.2f) | lead %.3f / %.3f (%.3f / %.3f) | 2026 table %.2f / %.2f (%.2f / %.2f) | best "
              "within 2 of start frame 36 in %d / %d draws" % (
                  text + ":", u["best_2014_median"], l["best_2014_median"], u["best_2014_max"], l["best_2014_max"], u["lead_median"],
                  l["lead_median"], u["lead_max"], l["lead_max"], u["best_2026_median"], l["best_2026_median"], u["best_2026_max"],
                  l["best_2026_max"], u["draws_with_best_within_2_of_36"], l["draws_with_best_within_2_of_36"]), flush=True)
        if a.search:
            rows = search(first["up-down"], first["left-right"], False, a.workers)
            summ["full search, first draw"] = {ax: best(rows, col) for ax, col in AXES}
            print("   the full search on the positions of the first draw: %.2f (%s) / %.2f (%s)" % (
                summ["full search, first draw"]["up-down"]["r"], name(summ["full search, first draw"]["up-down"]),
                summ["full search, first draw"]["left-right"]["r"], name(summ["full search, first draw"]["left-right"])), flush=True)
        if a.holdout:
            print("   the hold-out on the frame steps of the first draw (search frames 0-119, then the later frame steps):", flush=True)
            summ["hold-out, first draw"] = holdout_of(first["up-down"], first["left-right"], True, a.workers)
            print_holdout(summ["hold-out, first draw"], True, "   ")
        res[kind] = summ
    ok &= all(m[ax]["start"] == common.START and m[ax]["best_2014"] - m[ax]["best_other_start"] > 0.5 for ax in m)
    print("\n%s: the drone's shake is best at start frame 36 with a lead above 0.5 in both directions; no made vibration reaches "
          "0.5 against the fixed settings, and none has a lead of 0.1" % ("PASS" if ok else "FAIL"))
    return res, ok


# ---------------------------------------------------------------------------------------------- oddeven

def tone_fit(v, f, fps=common.FPS):
    """The part of a series that is a steady tone of frequency f (a sine and a cosine, least squares), and its share
    of the power of the series."""
    v = np.asarray(v, float) - np.mean(v)
    t = np.arange(len(v)) / fps
    basis = np.column_stack([np.cos(2 * math.pi * f * t), np.sin(2 * math.pi * f * t)])
    tone = basis @ np.linalg.lstsq(basis, v, rcond=None)[0]
    return tone, float((tone * tone).sum() / (v * v).sum())


def cmd_oddeven(a):
    d = common.read_measured()
    res = {}
    ok = True
    print("The measured shake of frames 0-239 (data/measured_shake.csv; px of the 1280-px video), with a periodic part")
    print("fitted and taken out: the part that alternates from frame to frame, and a steady tone of the setting's own")
    print("frequency (12 Hz up-down, 13 Hz left-right). The fixed settings at every start frame of one noise cycle: r at")
    print("start frame 36, its rank, and the best start frame more than 2 away.\n")
    for axis, col in (("up-down", "wing_y"), ("left-right", "nose_x")):
        s = common.SETTINGS[axis]
        m = common.flat(np.asarray(d[col], float))
        alt = (-1.0) ** np.arange(len(m))
        c = float((m * alt).sum() / len(m))
        tone, share = tone_fit(m, s["freq"])
        res[axis] = dict(odd_even_step_px=round(2 * abs(c), 3), tone_share_of_power=round(share, 3))
        print("%s: odd frames against even frames %.2f px; a tone of %g Hz holds %.0f %% of the power of the measured shake" % (
            axis, 2 * abs(c), s["freq"], 100 * share))
        for label, ser in (("as measured", m), ("alternation taken out", m - c * alt), ("%g Hz tone taken out" % s["freq"], m - tone)):
            for steps in (False, True):
                r = all_starts(ser, axis, steps=steps)
                _, r36, nxt = best_and_next(r, common.START)
                rank = int((r > r[common.START]).sum()) + 1
                key = "%s, %s" % (label, "frame steps" if steps else "positions")
                res[axis][key] = dict(r_at_36=round(r36, 4), rank_of_36=rank, best_other=round(nxt, 4), starts=len(r))
                print("   %-34s r %.3f at start frame 36, rank %d of %d, best other %.3f" % (key + ":", r36, rank, len(r), nxt))
                ok &= rank == 1
        # the wiggle itself: how much of it is a steady tone of its own frequency, over one cycle of the noise
        period = int(math.floor(B * common.FPS / s["freq"]))
        shares = {}
        for version in ("2014", "2026"):
            w = wiggle(np.arange(period) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version=version)
            shares[version] = tone_fit(w, s["freq"])[1]
        res[axis]["tone_share_of_the_wiggle"] = {k: round(v, 4) for k, v in shares.items()}
        print("   the wiggle of this setting, over one cycle of the noise: a tone of %g Hz holds %.1f %% of its power with the 2014 "
              "table and %.1f %% with the 2026 table" % (s["freq"], 100 * shares["2014"], 100 * shares["2026"]))
    print("\n%s: start frame 36 ranks first in both directions, with and without each periodic part" % ("PASS" if ok else "FAIL"))
    return res, ok


# ---------------------------------------------------------------------------------------------- window

def wiggle_part(steps, axis, w0):
    """The part of the frame steps that follows the fixed setting at start frame 36 (clock of tools/whole_clip.py):
    its size in px for one unit of the wiggle, its SD, and the SD of the rest. Least squares on the steps kept."""
    s = common.SETTINGS[axis]
    t = (np.arange(len(steps) + 1) + w0 + common.START + CLOCK24[1]) / CLOCK24[0]
    w = np.diff(wiggle(t, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014"))
    keep = ~wc.outliers(steps)
    m, w = steps[keep] - steps[keep].mean(), w[keep] - w[keep].mean()
    g = float((m * w).sum() / (w * w).sum())
    return abs(g), float(np.std(g * w)), float(np.std(m - g * w))


def one_setting(steps, prop, seed, freq, fps, limit):
    """|r| of the frame steps with one setting (its x part) at every start frame of its noise cycle."""
    period = int(math.floor(B * fps / freq))
    long = np.diff(wiggle(np.arange(period + len(steps) + 1) / fps, freq, 1.0, sw.PROPS[prop], seed, 0, version="2014"))
    r, nout = wc.slide_kept(long, steps, limit)
    return np.abs(r)[:period], nout


def cmd_window(a):
    a.drone, a.video = True, None
    w0 = a.start
    y, x, label = video_motion(a)
    sy, sx = np.diff(y), np.diff(x)
    res = {"window": label, "fixed settings": {}}
    for axis, st in (("up-down", sy), ("left-right", sx)):
        big = np.flatnonzero(wc.outliers(st))
        if len(big):
            print("   %s: the rule of tools/whole_clip.py (more than 6 robust SDs from the median) leaves out %d steps: %s" % (
                axis, len(big), ", ".join("frame %d to %d, %+.0f px" % (w0 + i, w0 + i + 1, st[i]) for i in big)))
    print("\nThe two fixed settings, nothing fitted, against the frame steps of this segment at every start frame of one noise")
    print("cycle: r at start frame 36, its rank, the best start frame more than 2 away.\n")
    for clock, fps, phase in (("24 frames a second, sampled 0.25 frame late (the clock of tools/whole_clip.py)", CLOCK24[0], CLOCK24[1]),
                              ("23.976 frames a second at the frame time (the clock of the search)", common.FPS, 0.0),
                              ("23.976 frames a second, one frame earlier (start frame 35 with the clock of the search)", common.FPS, -1.0)):
        print(clock + ":")
        res["fixed settings"][clock] = {}
        for limit, rule in ((6.0, "large steps left out"), (float("inf"), "every step kept")):
            for axis, st in (("up-down", sy), ("left-right", sx)):
                r36, rank, other, period, nout = wc.rank_of_36(st, axis, w0, fps, phase, limit)
                res["fixed settings"][clock]["%s, %s" % (axis, rule)] = dict(r=round(r36, 4), rank=rank, starts=period,
                                                                             best_other=round(other, 4), steps_left_out=nout)
                print("   %-10s %-21s r %.3f, rank %d of %d, best other %.3f (%d steps left out)" % (axis, rule + ":", r36, rank, period, other, nout))
    print("\nOther sampling times at 24 frames a second (r at start frame 36 / its rank), large steps left out:")
    res["sampling time scan"] = {}
    for axis, st in (("up-down", sy), ("left-right", sx)):
        cells = []
        for phase in (-0.5, -0.25, 0.0, 0.25, 0.5, 0.75):
            r36, rank, _, _, _ = wc.rank_of_36(st, axis, w0, CLOCK24[0], phase)
            res["sampling time scan"]["%s, %+.2f" % (axis, phase)] = dict(r=round(r36, 4), rank=rank)
            cells.append("%+.2f frame: %.2f / %d" % (phase, r36, rank))
        print("   %-10s %s" % (axis, "; ".join(cells)))

    fr0 = tov.frames(common.VIDEO, 0, N)
    x0, y0, _ = tov.motion_of(fr0)
    print("\nThe size of the part of the frame steps that follows the wiggle (start frame 36, clock of tools/whole_clip.py):")
    res["wiggle part"] = {}
    for axis, st, st0 in (("up-down", sy, np.diff(y0)), ("left-right", sx, np.diff(x0))):
        g, sd, rest = wiggle_part(st, axis, w0)
        g0, sd0, rest0 = wiggle_part(st0, axis, 0)
        res["wiggle part"][axis] = dict(px_per_unit=round(g, 3), sd=round(sd, 3), rest_sd=round(rest, 3), px_per_unit_0_239=round(g0, 3),
                                        sd_0_239=round(sd0, 3), rest_sd_0_239=round(rest0, 3), ratio=round(g / g0, 1))
        print("   %-10s this segment: %.2f px for one unit of the wiggle, SD %.2f px, the rest of the steps SD %.2f px; frames 0-239: "
              "%.2f px, SD %.2f px, rest %.2f px; ratio of the sizes %.1f" % (axis, g, sd, rest, g0, sd0, rest0, g / g0))

    if a.setting:
        prop, seed, freq, fps = a.setting.split(",")
        seed, freq, fps = int(seed), float(freq), exact_fps(float(fps))
        home = w0 + common.START
        print("\nOne setting at every start frame of its noise cycle: %s, seed %d, %g Hz, %.3f fps, x part. Here a start frame is the" % (prop, seed, freq, fps))
        print("frame of the wiggle's timeline that lines up with the first frame of the segment, so the result's settings are at")
        print("start frame %d + 36 = %d." % (w0, home))
        res["one setting"] = {"setting": a.setting}
        for axis, st in (("up-down", sy), ("left-right", sx)):
            s = common.SETTINGS[axis]
            ours = np.diff(wiggle((np.arange(len(st) + 1) + home + CLOCK24[1]) / CLOCK24[0], s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014"))
            theirs = np.diff(wiggle((np.arange(len(st) + 1) + home) / fps, freq, 1.0, sw.PROPS[prop], seed, 0, version="2014"))
            beside = abs(common.corr(ours, theirs))
            for limit, rule in ((6.0, "large steps left out"), (float("inf"), "every step kept")):
                r, nout = one_setting(st, prop, seed, freq, fps, limit)
                k, rk, nxt = best_and_next(r)
                rank_home = int((r > r[home]).sum()) + 1 if home < len(r) else None
                res["one setting"]["%s, %s" % (axis, rule)] = dict(best_start=k, r=round(rk, 4), best_other=round(nxt, 4), starts=len(r),
                                                                   r_at_result_start=round(float(r[home]), 4) if home < len(r) else None,
                                                                   rank_of_result_start=rank_home)
                print("   %-10s %-21s best start frame %d (r %.3f; the next %.3f) of %d; at start frame %d: r %.3f, rank %s" % (
                    axis, rule + ":", k, rk, nxt, len(r), home, r[home] if home < len(r) else float("nan"), rank_home))
            res["one setting"]["%s, beside the result's wiggle at start frame %d" % (axis, home)] = round(beside, 4)
            print("   %-10s this setting's wiggle beside the result's %s wiggle at start frame %d: r %.2f (1 = the same series)" % ("", axis, home, beside))

    if a.search:
        print("\nThe full search on the frame steps of this segment (every step kept; the search has no rule for large steps).")
        print("Here a start frame is the frame of the wiggle's timeline that lines up with the first frame of the segment, so the")
        print("result's settings would be at start frame %d + 36 = %d. The search uses the clock of 23.976 at the frame time," % (w0, w0 + common.START))
        print("which is behind the better clock by 0.001 frame for each frame:", flush=True)
        rows = search(y, x, True, a.workers)
        res["full search on frame steps"] = {}
        for axis, col in AXES:
            right = common.SETTINGS[axis]["freq"] / common.FPS
            unrelated = lambda r, right=right: abs((r[2] / r[3]) / right - 1) >= 0.02
            b, u = best(rows, col), best(rows, col, unrelated)
            res["full search on frame steps"][axis] = dict(best=b, best_unrelated=u, best_is_the_result=bool(is_result(b, axis)))
            print("   %-10s best: r %.3f, %s%s" % (axis, b["r"], name(b), " (the result's own setting)" if is_result(b, axis) else ""))
            print("   %-10s best with another frequency for each frame than the result's: r %.3f, %s" % ("", u["r"], name(u)))
    return res, True


# ---------------------------------------------------------------------------------------------- fixed

def cmd_fixed(a):
    fr, label, _ = video_frames(a)
    res = {"video": label}
    print("%s: the drone's two fixed settings against the frame steps, at every start frame of one noise cycle" % label)
    print("(the test of tools/test_other_video.py, which needs exactly 240 frames; this command takes 200 to 240).\n")
    for title, frames, note in (("as filmed", fr, ""), ("power check", None, "")):
        if frames is None:
            frames, still = tov.plant(fr)
            note = " (the drone's two wiggles added to the scene at the size of the drone's shake; %.0f %% of the pixels kept still)" % (100 * still)
        x, y, _ = tov.motion_of(frames)
        f = tov.fixed_test(y, x)
        res[title] = {}
        print("%s%s: frame-step SD %.2f / %.2f px" % (title, note, np.diff(y).std(), np.diff(x).std()))
        for (ax, v), m in zip(f.items(), (y, x)):
            _, _, nxt = best_and_next(all_starts(m, ax, steps=True))        # the same test; also the next start frame
            res[title][ax] = dict(best_of_all_starts=round(v["best"], 4), at=v["at"], best_other=round(nxt, 4), r_at_36=round(v["r36"], 4),
                                  starts=v["starts"])
            print("   %-10s best r %.3f at start frame %d of %d (the best start frame more than 2 away: %.3f); r at start frame 36: %.3f" % (
                ax, v["best"], v["at"], v["starts"], nxt, v["r36"]))
    p = res["power check"]
    found = all(v["at"] == common.START for v in p.values())
    strict = found and all(v["r_at_36"] >= 0.8 for v in p.values())
    res["power"], res["strict_power"] = bool(found), bool(strict)
    print("\nWith the wiggles added, the best start frame is %s. By the strict rule of docs/RESPONSES.md, entry 1 (found at 0.8 or more"
          % ("36 in both directions: the test could see them in this video" if found else "not 36 in both directions: the test has no power in this video"))
    print("in both directions), this video %s." % ("has power" if strict else "has no power: its own motion hides most of a shake of this size"))
    return res, True


# ---------------------------------------------------------------------------------------------- reversed

def samples_at(meas, freq, rng, draws=4000):
    """Independent samples of a motion against random wiggles of one frequency: n = 1 / var(r) (docs/INFORMATION.md)."""
    m = common.flat(np.asarray(meas, float))
    rs = []
    for _ in range(draws):
        fps = sw.FPS[rng.integers(len(sw.FPS))]
        start = int(rng.integers(0, math.floor(B * fps / freq)))
        w = wiggle((start + np.arange(len(m))) / fps, freq, 1.0, sw.PROPS[PROPS6[rng.integers(len(PROPS6))]],
                   int(rng.integers(1, 201)), int(rng.integers(2)), version="2014")
        rs.append(np.corrcoef(m, w)[0, 1])
    return float(1.0 / np.var(rs))


def cmd_reversed(a):
    y, x, label = video_motion(a)
    res = {"video": label}
    for title, yy, xx in (("as filmed", y, x), ("run backward", y[::-1].copy(), x[::-1].copy())):
        print("\nThe full search (150,000 settings, 2014 noise) on the positions, %s:" % title, flush=True)
        rows = search(yy, xx, False, a.workers)
        res[title] = {axis: best(rows, col) for axis, col in AXES}
        for axis, _ in AXES:
            print("   %-10s r %.3f, %s" % (axis, res[title][axis]["r"], name(res[title][axis])))
    rng = np.random.default_rng(20261130)
    print("\nWhat chance gives to this search on this motion (the rule of docs/INFORMATION.md, at the best frequency; the count")
    print("of independent samples changes by about 1 with the random draw):")
    res["chance"] = {}
    for (axis, _), m in zip(AXES, (y, x)):
        f = res["as filmed"][axis]["freq"]
        n = samples_at(m, f, rng)
        tries = 6 * 200 * 2 * sum(math.floor(B * fps / f) for fps in sw.FPS)       # series at this frequency, every start frame
        pred = r_for_bits(math.log2(tries), n)
        res["chance"][axis] = dict(freq=f, independent_samples=round(n, 1), series_tried=tries, predicted_best=round(pred, 3),
                                   bits_of_found=round(bits(res["as filmed"][axis]["r"], n), 1), bits_of_search=round(math.log2(tries), 1))
        print("   %-10s %g Hz: %.0f independent samples in %d frames; %.0f million series tried (6 properties x 200 seeds x 2 parts x "
              "every start frame at 5 frame rates); chance predicts a best r of %.2f (found %.2f)" % (
                  axis, f, n, len(m), tries / 1e6, pred, res["as filmed"][axis]["r"]))
    return res, True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("vibration", "oddeven", "window", "fixed", "holdout", "reversed"))
    ap.add_argument("video", nargs="?", help="fixed, holdout and reversed: the video to test")
    ap.add_argument("--drone", action="store_true", help="fixed, holdout and reversed: use the drone video of this repository")
    ap.add_argument("--start", type=int, default=None, help="first frame (default 0; for window 1056, second 44 of the drone video)")
    ap.add_argument("--search", action="store_true", help="vibration and window: also run the full search (slow)")
    ap.add_argument("--holdout", action="store_true", help="vibration: also run the hold-out on the first draw of each kind (slow)")
    ap.add_argument("--positions", action="store_true", help="holdout: search and test positions, not frame steps")
    ap.add_argument("--setting", default="", help="window: one setting to test at every start frame, as PROPERTY,SEED,HZ,FPS "
                    "(for example zoom,2,13,24; properties: %s)" % ", ".join(sw.PROPS))
    ap.add_argument("--draws", type=int, default=20, help="vibration: random draws of each kind")
    ap.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 1))
    ap.add_argument("--out", default="", help="the JSON file of results; default out/challenge_<command>[_<video>].json")
    a = ap.parse_args()
    if a.start is None:
        a.start = 1056 if a.what == "window" else 0
    res, ok = dict(vibration=cmd_vibration, oddeven=cmd_oddeven, window=cmd_window, fixed=cmd_fixed, holdout=cmd_holdout,
                   reversed=cmd_reversed)[a.what](a)
    tag = "_drone" if a.drone and a.what != "window" else ("_" + os.path.splitext(os.path.basename(a.video))[0] if a.video else "")
    out = a.out or os.path.join(common.ROOT, "out", "challenge_%s%s.json" % (a.what, tag))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print("written: %s" % os.path.relpath(out, os.getcwd()))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
