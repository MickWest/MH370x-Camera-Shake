"""The camera shake over the whole drone video, with a plain measure: no blur, no steps left out, no OpenCV.

Why. An audit of 11 December 2026 (docs/RESPONSES.md, entry 5) measured the frame steps of the whole video with its
own code and found that the wiggle match "collapses" after the first 240 frames. Its code is not public. This tool
repeats its measure as the audit describes it: each frame gray and 640 px wide, the middle 90 % of the frame under a
2D Hann window, the step from one frame to the next by phase correlation with NumPy's FFT, the peak refined by a
3-point parabola in each direction, and nothing else (no blur, no step left out, no drift taken out). The steps are
correlated with the steps of the two wiggle() expressions (tools/ae_wiggle.py, the 2014 table) at EVERY start frame
of one noise cycle, and the tool prints r at start frame 36 and its rank (1 = no start frame fits better).

It does this with two clocks: 23.976 frames a second at the frame time (the audit's clock, and the clock with which
the other tools compute the settings), and 24 frames a second, the file's own rate, with the wiggle sampled 0.25 frame
late (the delay that tools/fit_wiggle.py fits on frames 0-119; README, "Which frame rate?"). It prints the file's
frame times, and frames 0-1488 at 24 frames a second with other sampling delays. It reports the frames 0-239, the frames
0-1488 (the video at normal speed), the frames 1489 to the end (two slow replays and enlargements of earlier frames),
the two halves of the audit's split, the whole video, and windows of 120 frames. It also counts the steps of zero
(repeated frames) after frame 1488, and gives r at start frame 35, the audit's best start, with the 23.976 clock.
Two checks: the whole video with its largest 1 % of steps set to the median (do a few large steps decide r?), and in
each window, for comparison, the rank with the rule of tools/whole_clip.py for wrong steps (more than 6 robust SDs
from the window's median).

  python3 tools/plain_phase.py                 # videos/drone.mp4; writes out/plain_phase.json
  python3 tools/plain_phase.py --video other.mp4

Needs FFmpeg and NumPy. About 11 seconds for the 3,282 frames on our computer. The frame steps are kept in
out/plain_phase_steps.npz; delete that file to measure again.
"""
import os
import sys
import json
import argparse
import subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import whole_clip  # noqa: E402  (only its rule for wrong steps, as a comparison)
from ae_wiggle import wiggle, B  # noqa: E402

CLOCKS = (("23.976 at the frame time", common.FPS, 0.0), ("24, +0.25 frame", 24.0, 0.25))
NORMAL_SPEED_END = 1488      # the last frame at normal speed; the slow replays follow (README, "Frames after 1319")


def frames(path, width=640):
    """Every frame of `path`, gray and `width` px wide, one at a time."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip().split(",")
    w0, h0 = int(out[0]), int(out[1])
    h = int(round(h0 * width / w0 / 2)) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path,
                          "-vf", "scale=%d:%d,format=gray" % (width, h),
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    try:
        while True:
            buf = p.stdout.read(width * h)
            if len(buf) < width * h:
                return
            yield np.frombuffer(buf, np.uint8).reshape(h, width).astype(np.float64)
    finally:
        p.stdout.close()
        p.wait()


def frame_time_steps(path):
    """The time steps between the frames of `path` as stored in the file: {step in s, rounded to 1 us: count}."""
    tb = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=time_base",
                         "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    num, den = (int(v) for v in tb.split("/"))
    pts = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.split()
    pts = np.sort(np.array([int(v) for v in pts if v.strip().lstrip("-").isdigit()]))
    steps, counts = np.unique(np.round(np.diff(pts) * num / den, 6), return_counts=True)
    return {float(k): int(c) for k, c in zip(steps, counts)}


def vertex(a, b, c):
    """Offset of the top of the parabola through three values at -1, 0 and +1."""
    d = a - 2.0 * b + c
    return 0.0 if d == 0 else 0.5 * (a - c) / d


def plain_steps(path):
    """Frame steps (x, y) in px of the 640-px frame by plain phase correlation (see the module text)."""
    xs, ys, prev, win = [], [], None, None
    for f in frames(path):
        h, w = f.shape
        my, mx = int(h * 0.05), int(w * 0.05)
        c = f[my:h - my, mx:w - mx]
        if win is None:
            win = np.outer(np.hanning(c.shape[0]), np.hanning(c.shape[1]))
        F = np.fft.fft2((c - c.mean()) * win)
        if prev is not None:
            R = prev * np.conj(F)
            R /= np.maximum(np.abs(R), 1e-12)
            r = np.real(np.fft.ifft2(R))
            iy, ix = np.unravel_index(np.argmax(r), r.shape)
            n0, n1 = r.shape
            dy = iy + vertex(r[(iy - 1) % n0, ix], r[iy, ix], r[(iy + 1) % n0, ix])
            dx = ix + vertex(r[iy, (ix - 1) % n1], r[iy, ix], r[iy, (ix + 1) % n1])
            ys.append(dy - n0 if dy > n0 / 2 else dy)
            xs.append(dx - n1 if dx > n1 / 2 else dx)
        prev = F
    return np.array(xs), np.array(ys)


def r_all_starts(steps, axis, first, fps, phase):
    """r of the steps (frames first..first+len) with the wiggle's steps at every start frame of one noise cycle."""
    s = common.SETTINGS[axis]
    period = int(round(B * fps / s["freq"]))
    t = (np.arange(period + len(steps) + 1) + first + phase) / fps
    long = np.diff(wiggle(t, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014"))
    n = len(steps)
    m = (steps - steps.mean()) / max(steps.std(), 1e-12)
    mean = np.correlate(long, np.ones(n), "valid") / n
    sd = np.sqrt(np.maximum(np.correlate(long * long, np.ones(n), "valid") / n - mean * mean, 1e-12))
    return (np.correlate(long, m, "valid") / n / sd)[:period]


def score(steps, axis, first, fps, phase):
    r = r_all_starts(steps, axis, first, fps, phase)
    k = common.START
    return dict(r36=round(float(r[k]), 4), rank36=int((np.abs(r) > abs(r[k])).sum()) + 1, starts=len(r),
                r35=round(float(r[k - 1]), 4))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", default=common.VIDEO)
    ap.add_argument("--win", type=int, default=120, help="frames in each window (default 120)")
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "plain_phase.json"))
    a = ap.parse_args()
    if os.path.abspath(a.video) == os.path.abspath(common.VIDEO):
        common.check_video(a.video)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    cache = os.path.join(os.path.dirname(os.path.abspath(a.out)), "plain_phase_steps.npz")
    if os.path.exists(cache) and os.path.abspath(a.video) == os.path.abspath(common.VIDEO):
        z = np.load(cache)
        X, Y = z["x"], z["y"]
        print("Frame steps read from %s (delete it to measure again)." % os.path.relpath(cache, common.ROOT))
    else:
        X, Y = plain_steps(a.video)
        if os.path.abspath(a.video) == os.path.abspath(common.VIDEO):
            np.savez(cache, x=X, y=Y)
    n = len(Y)
    print("NumPy %s | %d frame steps | plain phase correlation: no blur, no step left out\n" % (np.__version__, n))
    res = dict(numpy=np.__version__, steps=n, segments={}, windows=[])
    segs = [("frames 0-239", 0, 239), ("frames 0-%d (normal speed)" % NORMAL_SPEED_END, 0, NORMAL_SPEED_END),
            ("frames %d-%d (replays)" % (NORMAL_SPEED_END + 1, n), NORMAL_SPEED_END, n),
            ("the audit's half 1 (steps 0-1639)", 0, 1640), ("the audit's half 2 (steps 1640-%d)" % (n - 1), 1640, n),
            ("the whole video (frames 0-%d)" % n, 0, n)]
    print("%-36s | %-26s | up-down: r at 36, rank (r at 35) | left-right: r at 36, rank (r at 35)"
          % ("frames", "clock"))
    for label, s0, s1 in segs:
        if s1 > n or s0 >= s1:
            continue
        for ck, fps, ph in CLOCKS:
            cells, row = [], {}
            for axis, st in (("up-down", Y), ("left-right", X)):
                row[axis] = score(st[s0:s1], axis, s0, fps, ph)
                v = row[axis]
                cells.append("%+.3f, %5d of %d (%+.3f)" % (v["r36"], v["rank36"], v["starts"], v["r35"]))
            res["segments"]["%s | %s" % (label, ck)] = row
            print("%-36s | %-26s | %s | %s" % (label, ck, cells[0], cells[1]))
    ft = frame_time_steps(a.video)
    res["frame_time_steps_s"] = {str(k): c for k, c in ft.items()}
    print("\nThe file's own frame times: " + ", ".join("%d steps of %.6f s (%.3f frames a second)" % (c, k, 1 / k)
                                                       for k, c in ft.items() if k > 0))
    print("\nFrames 0-%d, 24 frames a second, start frame 36, with other sampling delays (the tools use +0.25):"
          % NORMAL_SPEED_END)
    res["delay_sweep_normal_speed"] = {}
    for d in (-0.25, 0.0, 0.125, 0.25, 0.375, 0.5):
        u, l = (score(st[:NORMAL_SPEED_END], axis, 0, 24.0, d) for axis, st in (("up-down", Y), ("left-right", X)))
        res["delay_sweep_normal_speed"]["%+.3f" % d] = {"up-down": u, "left-right": l}
        print("  %+6.3f frame | up-down %+.3f, %d of %d | left-right %+.3f, %d of %d"
              % (d, u["r36"], u["rank36"], u["starts"], l["r36"], l["rank36"], l["starts"]))
    print("\nThe whole video with its largest 1 % of steps set to the median:")
    res["largest_1pct_set_to_median"] = {}
    for ck, fps, ph in CLOCKS:
        cells = []
        for axis, st in (("up-down", Y), ("left-right", X)):
            dev = np.abs(st - np.median(st))
            st2 = np.where(dev > np.quantile(dev, 0.99), np.median(st), st)
            v, v0 = score(st2, axis, 0, fps, ph), score(st, axis, 0, fps, ph)
            res["largest_1pct_set_to_median"]["%s | %s" % (ck, axis)] = v
            cells.append("%s %+.3f, %d of %d (all steps: %+.3f)"
                         % (axis, v["r36"], v["rank36"], v["starts"], v0["r36"]))
        print("  %-26s | %s | %s" % (ck, cells[0], cells[1]))
    if n > NORMAL_SPEED_END:
        zero = (np.abs(X[NORMAL_SPEED_END:]) < 0.02) & (np.abs(Y[NORMAL_SPEED_END:]) < 0.02)
        res["replay_zero_steps"] = [int(zero.sum()), int(len(zero))]
        print("\nAfter frame %d, %d of %d steps are below 0.02 px in both directions (repeated frames)." % (
            NORMAL_SPEED_END, zero.sum(), len(zero)))
    fps, ph = 24.0, 0.25
    print("\nWindows of %d frames, clock 24, +0.25 frame: |r| at start frame 36 and its rank; in brackets, for"
          " comparison, the rank with the rule of whole_clip.py and the steps that it leaves out; in braces, the rank"
          " with the clock 23.976 at the frame time" % a.win)
    found = {"up-down": [], "left-right": []}
    found_23 = {"up-down": [], "left-right": []}
    for w0 in range(0, n - a.win + 2, a.win):
        cells, row = [], dict(window_start=w0, window_end=w0 + a.win - 1)
        for axis, st in (("up-down", Y), ("left-right", X)):
            v = score(st[w0:w0 + a.win - 1], axis, w0, fps, ph)
            w = st[w0:w0 + a.win - 1]
            _, v["rank36_6sd"], _, _, v["left_out_6sd"] = whole_clip.rank_of_36(w, axis, w0, fps, ph)
            v["rank36_23976"] = score(w, axis, w0, common.FPS, 0.0)["rank36"]
            row[axis] = v
            if v["rank36"] == 1:
                found[axis].append(w0)
            if v["rank36_23976"] == 1:
                found_23[axis].append(w0)
            cells.append("%5.2f %5d [%5d, %2d out] {%5d}" % (abs(v["r36"]), v["rank36"], v["rank36_6sd"],
                                                            v["left_out_6sd"], v["rank36_23976"]))
        res["windows"].append(row)
        print("  %4d-%4d | up-down %s | left-right %s" % (w0, w0 + a.win - 1, cells[0], cells[1]))
    for ck, fnd in (("clock 24, +0.25", found), ("clock 23.976", found_23)):
        for axis in fnd:
            print("%s: start frame 36 ranks first %s in %d windows: %s" % (ck, axis, len(fnd[axis]), ", ".join(
                "%d-%d" % (w, w + a.win - 1) for w in fnd[axis])))
    with open(a.out, "w") as fo:
        json.dump(res, fo, indent=1)
    print("Written: %s" % os.path.relpath(a.out, common.ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
