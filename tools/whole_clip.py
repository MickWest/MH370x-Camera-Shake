"""Does the camera shake go on after frame 239? The two wiggle() expressions, with every setting fixed, against the
motion of the first 70 seconds of the drone video, in windows of 120 frames.

Why. tools/measure_shake.py needs the drone's wing and nose, which leave the picture after frame 239. So this tool
uses the general measure of tools/test_other_video.py: each frame gray, 640 px wide, blurred 1.5 px, and the step
from one frame to the next by phase correlation over the middle 90 % of the frame. For each window and each
direction, the frame steps are correlated with the steps of that direction's wiggle at EVERY start frame of one
cycle of the noise (8,192 start frames up-down, 7,562 left-right). It prints |r| at start frame 36, the rank of
start frame 36 (1 = no start frame fits better), and the best |r| of the start frames more than 2 frames from 36
(the chance value of that window). Steps that the phase correlation got wrong are left out first, in the same way
for every start frame: steps more than 6 robust SDs (1.4826 times the median absolute deviation) from the window's
median. In fast pans the correlation sometimes jumps to a false peak tens or hundreds of px away, and which frames
do so changes a little with the computer (the FFmpeg scaling); without this, one such step decided some windows, and
GitHub's run of 30 November failed on window 1200-1319 where this computer had passed.

The clock. The default is 24 frames a second, with the wiggle sampled 0.25 frame after each frame time. Section 5
of tools/fit_wiggle.py fits this clock on the frame steps of frames 0-119 only; nothing is fitted here. The other
tools compute the settings at 23.976 frames a second at the frame time, as the search found them
(--fps 23.976 --phase 0). The two clocks drift apart by 0.001 frame for each frame of the video. Near frame 700
they differ by about half a frame, and with the 23.976 clock start frame 36 is lost. That is why our first texts
said that the wiggle was not found after frame 640 (CHANGES.md, 2026-11-30).

The airliner vanishes in frames 1278-1280, inside the window 1200-1319. A window marked * has frame steps above
3 px (a cut, a zoom or fast motion), which can hide a shake of 1 px.

It ends with PASS when start frame 36 ranks first up-down in the windows 0-119, 120-239, 600-719, 720-839,
1080-1199 and 1200-1319, at the default clock: the windows where our run found it (docs/EXPECTED.md). These
windows were chosen from our run; the line checks that your run gives our result.

  python3 tools/whole_clip.py                          # frames 0-1679 of videos/drone.mp4; writes out/whole_clip.csv
  python3 tools/whole_clip.py --fps 23.976 --phase 0   # the clock of the other tools

Needs FFmpeg and OpenCV, as tools/test_other_video.py does. About 1 minute.
"""
import os
import sys
import csv
import argparse
import subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import test_other_video as tov  # noqa: E402
from ae_wiggle import wiggle, B  # noqa: E402

FOUND_UPDOWN = (0, 120, 600, 720, 1080, 1200)      # windows where start frame 36 ranked first up-down in our run


def gray_frames(path, count, width=640):
    """Frames 0..count-1, gray, `width` px wide, one at a time (the same FFmpeg filters as tools/test_other_video.py)."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip().split(",")
    w0, h0 = int(out[0]), int(out[1])
    h = int(round(h0 * width / w0 / 2)) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf",
                          "select=gte(n\\,0),scale=%d:%d,format=gray" % (width, h), "-fps_mode", "passthrough",
                          "-frames:v", str(count), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    try:
        for _ in range(count):
            buf = p.stdout.read(width * h)
            if len(buf) < width * h:
                return
            yield np.frombuffer(buf, np.uint8).reshape(h, width).astype(np.float32)
    finally:
        p.stdout.close()
        p.wait()


def outliers(steps, k=6.0):
    """Frame steps that phase correlation got wrong: more than k robust SDs (1.4826 MAD) from the window's median.
    In fast pans the correlation sometimes jumps to a false peak tens or hundreds of px away, and which frames do so
    changes with the platform (the FFmpeg scaling differs a little); one such step decides a plain correlation."""
    med = np.median(steps)
    mad = 1.4826 * np.median(np.abs(steps - med))
    return np.abs(steps - med) > k * max(mad, 0.05)


def slide_kept(long, steps, limit=6.0):
    """r of the measured steps with every window of `long` (steps of a wiggle), with the outlier steps left out in the
    same way for every window (limit = infinity keeps every step). Returns r, with its sign, and the number left out."""
    keep = ~outliers(steps, limit)
    w = keep.astype(float)
    nk = w.sum()
    mm = np.where(keep, (steps - steps[keep].mean()) / max(steps[keep].std(), 1e-9), 0.0)
    mean = np.correlate(long, w, "valid") / nk
    sd = np.sqrt(np.maximum(np.correlate(long * long, w, "valid") / nk - mean * mean, 1e-12))
    return np.correlate(long, mm, "valid") / nk / sd, int(len(steps) - nk)


def rank_of_36(steps, axis, w0, fps, phase, limit=6.0):
    """|r| of the measured steps with the wiggle's steps at every start frame of one noise cycle: r at 36, rank, best
    other. The outlier steps are left out, in the same way for every start frame."""
    s = common.SETTINGS[axis]
    period = int(round(B * fps / s["freq"]))
    t = (np.arange(period + len(steps) + 1) + w0 + phase) / fps
    long = np.diff(wiggle(t, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014"))
    r, nout = slide_kept(long, steps, limit)
    r = np.abs(r)[:period]
    k = common.START
    rank = int((r > r[k]).sum()) + 1
    other = float(np.max(np.delete(r, range(k - 2, k + 3))))
    return float(r[k]), rank, other, period, nout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", default=common.VIDEO)
    ap.add_argument("--end", type=int, default=1680, help="frames 0 to end-1 are used (default 1680, 70 seconds)")
    ap.add_argument("--win", type=int, default=120, help="frames in each window (default 120)")
    ap.add_argument("--fps", type=float, default=24.0, help="frame rate of the timeline (default 24; 23.976 means 24000/1001)")
    ap.add_argument("--phase", type=float, default=0.25, help="sampling time after each frame time, in frames (default 0.25)")
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "whole_clip.csv"))
    a = ap.parse_args()
    fps = common.FPS if abs(a.fps - 23.976) < 1e-3 else a.fps
    common.check_video(a.video)
    import cv2
    print("OpenCV %s | clock %.3f frames a second, wiggle sampled %+.2f frame after each frame time | windows of %d frames" % (
        cv2.__version__, fps, a.phase, a.win), flush=True)
    print("For each direction: frame-step SD (px of a 640-px frame), steps left out as wrong (more than 6 robust SDs from the")
    print("window's median), |r| at start frame 36, rank of start frame 36 among")
    print("%d (up-down) and %d (left-right) start frames, best |r| of the start frames more than 2 frames from 36." % (
        int(round(B * fps / 12.0)), int(round(B * fps / 13.0))))
    print("* = frame steps above 3 px (a cut, a zoom or fast motion), which can hide a shake of 1 px.\n")
    print("  window   |  up-down: SD, out, r at 36, rank, best other | left-right: SD, out, r at 36, rank, best other")
    rows, buf = [], []
    for f in gray_frames(a.video, a.end):
        buf.append(f)
        if len(buf) < a.win:
            continue
        w0 = len(rows) // 2 * a.win
        x, y, _ = tov.motion_of(buf)
        buf = []
        cells = []
        for axis, steps in (("up-down", np.diff(y)), ("left-right", np.diff(x))):
            r36, rank, other, period, nout = rank_of_36(steps, axis, w0, fps, a.phase)
            sd = float(steps[~outliers(steps)].std())
            rows.append(dict(window_start=w0, window_end=w0 + a.win - 1, axis=axis, step_sd_px640=round(sd, 3), steps_left_out=nout,
                             r_at_36=round(r36, 4), rank_of_36=rank, starts=period, best_other=round(other, 4)))
            cells.append("%6.2f%s %2d %5.2f %5d %5.2f" % (sd, "*" if sd > 3 else " ", nout, r36, rank, other))
        print(" %4d-%4d  | %s | %s" % (w0, w0 + a.win - 1, cells[0], cells[1]), flush=True)
    if not rows:
        raise SystemExit("no frames read from %s" % a.video)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    first = {axis: ["%d-%d" % (r["window_start"], r["window_end"]) for r in rows if r["axis"] == axis and r["rank_of_36"] == 1]
             for axis in ("up-down", "left-right")}
    print("\nStart frame 36 ranks first up-down in windows %s;" % ", ".join(first["up-down"]))
    print("left-right in windows %s." % ", ".join(first["left-right"]))
    up = {r["window_start"]: r for r in rows if r["axis"] == "up-down"}
    default_clock = abs(fps - 24.0) < 1e-9 and abs(a.phase - 0.25) < 1e-9 and a.win == 120
    ok = default_clock and all(k in up and up[k]["rank_of_36"] == 1 for k in FOUND_UPDOWN)
    if not default_clock:
        print("Not the default clock and windows: no PASS or FAIL (the check applies to 24 frames a second, +0.25 frame, 120 frames).")
        return 0
    print("%s: start frame 36 ranks first up-down in windows %s, with the clock that tools/fit_wiggle.py fits on frames 0-119 (written: %s)" % (
        "PASS" if ok else "FAIL", ", ".join("%d-%d" % (k, k + 119) for k in FOUND_UPDOWN), os.path.relpath(a.out, common.ROOT)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
