"""Run the same wiggle() test on any other video: a control that anyone can repeat.

The test of this repository asks whether the camera shake of a video follows the numbers of After Effects'
wiggle(). If the method found such a match in any shaky video, the match in the MH370 drone video would mean
nothing. This tool measures the camera motion of any video in a general way and then runs the same test on it,
with nothing changed:

  1. The fixed settings of the drone video: wiggle(12, ...) on X Rotation, seed 1, for up-down, and wiggle(13, ...)
     on Y Rotation, seed 2, for left-right, in a 23.976 fps timeline, at every start frame of one cycle of the
     noise (8,183 and 7,554 start frames). It prints the best |r| over all those start frames.
  2. The quick search of tools/search_wiggle.py: 7,500 candidate settings (6 properties, seeds 1-10, 25
     frequencies, 5 frame rates), each at every start frame of one noise cycle. It prints the best |r|.

The measure: each frame is made gray, scaled to 640 px wide, blurred a little (so that grain does not count),
and a central part of it (--crop, default 90 % of each side) is compared with the same part of the frame before
by phase correlation. That gives the frame-to-frame step of the picture. The test compares these steps with the
steps of the wiggle (both with a slow trend taken out), not positions: a scene that drifts (clouds, a pan) then
adds only a near-constant to the steps and does not hide the shake. This is a rougher measure than the edge
measure of tools/measure_shake.py, so it is first run on the drone video itself (--drone): it must find the
drone's wiggles there, at start frame 36. With the central 60 % only, it finds them only weakly (0.24 and 0.14;
that part is mostly drifting cloud), which is why the default is 90 %.

  python3 tools/test_other_video.py --drone                       # the check: the measure finds the wiggles
  python3 tools/test_other_video.py VIDEO                         # 240 frames from frame 0
  python3 tools/test_other_video.py VIDEO --start 600 --windows 3 # three windows of 240 frames from frame 600
  python3 tools/test_other_video.py VIDEO --plant                 # also the power check (below)

The power check (--plant): a control is worth something only if the test could have found the wiggles in that
video. --plant adds the drone video's two wiggles, at the size of the drone's shake, to the scene of the same
frames, keeps the pixels that do not change (an overlay, black borders) still, and runs the test again. If the
test then finds the wiggles at start frame 36, the video had the power; if not (a dark sky, a picture with no
detail), its control value says little.

What the numbers mean: on the drone video the fixed settings give 0.93 and 0.83 with this measure, at start frame
36, the best of all start frames (the edge measure of tools/measure_shake.py gives 0.98 and 0.93 on steps, and 0.98
and 0.91 on positions). On a video whose shake did not come from
these two wiggles, the best of all start frames is a chance value. A video whose shake was made by another
wiggle() can give a high value in the search. So can a slow motion, by chance: a slow motion has few independent
samples (docs/RESPONSES.md, entry 3). So a high value of the search is not a finding by itself. The test of a
setting that a search finds is the hold-out of tools/challenge_tests.py.

Needs FFmpeg and OpenCV (opencv-python-headless in requirements.txt), and about 2 minutes for each window.
"""
import os
import sys
import argparse
import subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import search_wiggle as sw  # noqa: E402
from ae_wiggle import wiggle, B  # noqa: E402

N = 240


def frames(path, start, count, width=640):
    """Gray frames start..start+count-1, scaled to `width` px, in order."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip().split(",")
    w0, h0 = int(out[0]), int(out[1])
    h = int(round(h0 * width / w0 / 2)) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf",
                          "select=gte(n\\,%d),scale=%d:%d,format=gray" % (start, width, h), "-fps_mode", "passthrough",
                          "-frames:v", str(count), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    got = []
    try:
        while len(got) < count:
            buf = p.stdout.read(width * h)
            if len(buf) < width * h:
                break
            got.append(np.frombuffer(buf, np.uint8).reshape(h, width).astype(np.float32))
    finally:
        p.stdout.close()
        p.wait()
    return got


def motion(path, start=0, count=N, crop=0.9, blur=1.5):
    """Position of the picture (x right, y down, px of a 640-px frame) in `count` frames, and the mean confidence."""
    fr = frames(path, start, count)
    if len(fr) < count:
        raise SystemExit("%s: only %d frames from frame %d" % (path, len(fr), start))
    return motion_of(fr, crop, blur)


def plant(fr, sd_y=0.47, sd_x=0.33, still=1.0):
    """The power check: the same frames with the drone video's two wiggles added to the scene.

    Each frame is shifted by the two wiggles of the drone video (2014 noise, timeline frames 36 to 36 + count - 1),
    scaled to the size of the drone video's shake (0.94 and 0.66 px in a 1280-px frame, so 0.47 and 0.33 px here).
    Pixels that do not change over the window (standard deviation below `still` gray levels: text, symbols and
    frames of an overlay, black borders) are then put back unshifted, as an overlay that does not shake would be.
    Returns the frames and the share of still pixels."""
    import cv2
    stack = np.stack(fr)
    mask = stack.std(0) < still
    n = np.arange(len(fr))
    oy = fixed_series("up-down", n)
    ox = fixed_series("left-right", n)
    oy = (oy - oy.mean()) / oy.std() * sd_y
    ox = (ox - ox.mean()) / ox.std() * sd_x
    out = []
    for f, dx, dy in zip(fr, ox, oy):
        g = cv2.warpAffine(f, np.float32([[1, 0, dx], [0, 1, dy]]), (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_REFLECT)
        g[mask] = f[mask]
        out.append(g)
    return out, float(mask.mean())


def fixed_series(axis, n):
    s = common.SETTINGS[axis]
    return wiggle((np.asarray(n, float) + common.START) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")


def motion_of(fr, crop=0.9, blur=1.5):
    import cv2
    h, w = fr[0].shape
    ch, cw = int(h * crop) // 2 * 2, int(w * crop) // 2 * 2
    y0, x0 = (h - ch) // 2, (w - cw) // 2
    win = cv2.createHanningWindow((cw, ch), cv2.CV_32F)
    cut = [np.ascontiguousarray(cv2.GaussianBlur(f, (0, 0), blur)[y0:y0 + ch, x0:x0 + cw]) for f in fr]
    dx, dy, conf = [0.0], [0.0], []
    for a, b in zip(cut[:-1], cut[1:]):
        # Pass copies. OpenCV 5.0.0 multiplies both inputs by the window and writes the products back into the
        # caller's arrays when the size needs no Fourier padding (576 x 324 does not). Each frame is used in two
        # calls (as src2, then as src1), so without copies the second call saw it with the window applied twice.
        # That changed the result (drone video: 0.870 / 0.752 without copies, 0.931 / 0.829 with them and with
        # OpenCV 5.1.0, which does not change its inputs). See CHANGES.md, 2026-11-29.
        (sx, sy), c = cv2.phaseCorrelate(a.copy(), b.copy(), win)
        dx.append(sx)
        dy.append(sy)
        conf.append(c)
    return np.cumsum(dx), np.cumsum(dy), float(np.mean(conf))


def fixed_test(y, x):
    """Steps against steps: best |r| over all start frames of one noise cycle for the two fixed settings, and r at 36."""
    res = {}
    for axis, m in (("up-down", y), ("left-right", x)):
        s = common.SETTINGS[axis]
        period = int(np.floor(B * common.FPS / s["freq"]))
        long = wiggle(np.arange(period + N) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")
        r = sw.slide(np.diff(long), sw.unit(np.diff(m)))[:period]
        k = int(np.argmax(np.abs(r)))
        res[axis] = dict(best=float(abs(r[k])), at=k, r36=float(abs(r[common.START])), starts=period)
    return res


def one_steps(cand):
    """As search_wiggle.one, but with frame-to-frame steps of the wiggle against steps of the measurement."""
    prop, seed, freq, fps = cand
    period = int(np.floor(B * fps / freq))
    t = np.arange(period + N) / fps
    rows = []
    for dim in (0, 1):
        long = np.diff(wiggle(t, freq, 1.0, sw.PROPS[prop], seed, dim, version="2014"))
        out = [prop, seed, freq, round(fps, 3), dim]
        for m in (sw.MY, sw.MX):
            r = sw.slide(long, m)[:period]
            k = int(np.argmax(np.abs(r)))
            out += [round(float(r[k]), 4), k]
        rows.append(out)
    return rows


def quick_search(y, x, workers=4):
    """The quick search of tools/search_wiggle.py on this motion: best |r| per direction and its candidate."""
    sw.VERSION, sw.MY, sw.MX = "2014", sw.unit(np.diff(y)), sw.unit(np.diff(x))
    cands = [(p, s, f, fps) for p in sw.DEFAULT_PROPS.split(",") for s in range(1, 11) for f in sw.FREQ for fps in sw.FPS]
    pool = None
    if workers > 1:
        try:
            import multiprocessing
            pool = multiprocessing.get_context("fork").Pool(workers)
        except Exception:
            pool = None
    rows = []
    for r in (pool.imap(one_steps, cands, chunksize=50) if pool else map(one_steps, cands)):
        rows += r
    if pool:
        pool.close()
    out = {}
    for axis, col in (("up-down", 5), ("left-right", 7)):
        b = max(rows, key=lambda r: abs(r[col]))
        out[axis] = dict(best=abs(b[col]), cand="%s seed %d %g Hz %.3f fps start %d" % (b[0], b[1], b[2], b[3], b[col + 1]))
    return out


def report(name, y, x, conf, search=True, workers=4):
    f = fixed_test(y, x)
    line = "%-44s step SD %.2f / %.2f px, confidence %.2f | fixed settings, best of all starts: %.3f / %.3f (at 36: %.3f / %.3f)" % (
        name[:44], np.diff(y).std(), np.diff(x).std(), conf, f["up-down"]["best"], f["left-right"]["best"], f["up-down"]["r36"], f["left-right"]["r36"])
    q = None
    if search:
        q = quick_search(y, x, workers)
        line += " | quick search, best: %.3f / %.3f" % (q["up-down"]["best"], q["left-right"]["best"])
    print(line, flush=True)
    return f, q


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--drone", action="store_true", help="run the check on the drone video of this repository, frames 0-239")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--windows", type=int, default=1, help="how many windows of 240 frames, one after the other")
    ap.add_argument("--crop", type=float, default=0.9, help="share of each side of the frame that is used (central part)")
    ap.add_argument("--no-search", action="store_true", help="only the fixed settings (fast)")
    ap.add_argument("--plant", action="store_true", help="also the power check: add the drone's wiggles to this video's scene "
                    "(its overlay kept still) and test again; the test must then find them at start frame 36")
    ap.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 1))
    a = ap.parse_args()
    if not a.drone and not a.video:
        ap.error("give a video, or --drone")
    path = common.VIDEO if a.drone else a.video
    print("values: up-down / left-right; r = correlation of frame-to-frame steps, 1 = the same shape; the drone video gives 0.93 / 0.83")
    for k in range(a.windows):
        s0 = a.start + k * N
        fr = frames(path, s0, N)
        if len(fr) < N:
            raise SystemExit("%s: only %d frames from frame %d" % (path, len(fr), s0))
        x, y, conf = motion_of(fr, a.crop)
        report("%s, frames %d-%d" % (os.path.basename(path), s0, s0 + N - 1), y, x, conf, not a.no_search, a.workers)
        if a.plant:
            pf, still = plant(fr)
            px, py, pc = motion_of(pf, a.crop)
            f = fixed_test(py, px)
            print("   power check, the drone's wiggles added (%.0f %% of the pixels kept still): at start frame 36 %.3f / %.3f; "
                  "best start frames %d / %d" % (100 * still, f["up-down"]["r36"], f["left-right"]["r36"], f["up-down"]["at"], f["left-right"]["at"]), flush=True)


if __name__ == "__main__":
    main()
