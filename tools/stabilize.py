"""Stabilize the 2014 drone video with the shake that After Effects' wiggle() predicts, times the camera's zoom.

docs/STABILIZE.md explains the method and shows the results. The shake is the two expressions of this repository:
wiggle(12, ...) on X Rotation (up-down) and wiggle(13, ...) on Y Rotation (left-right), 2014 noise, first video frame
= timeline frame 36, sampled 0.25 frame after each frame time. In the wide shot (frames 0-239) one unit of each wiggle
(the value of wiggle() with amplitude 1) moves the picture by the sizes that the fit of tools/fit_wiggle.py gives on
the wing and nose edges with that clock: 2.426 px up-down, -1.630 px left-right. The camera zooms, and the shake in
pixels grows with the zoom, so the offset of frame f is

    offset_x(f) = zoom(f) x size_left-right x wiggle13(f)      offset_y(f) = zoom(f) x size_up-down x wiggle12(f)

and the stabilized frame is the original moved by (-offset_x, -offset_y). The wiggles' shape is fixed; only the two
sizes (on the wide shot) and the zoom (on the airliner) are fitted.

Steps (each writes into --out, default out/stabilize):
  track    the airliner in every frame 0-1488: the largest bright blob in the picture area, its area, whether it
           touches an edge, and its brightness-weighted center. -> airliner_track.csv
  zoom     the zoom of each frame: 1 in the wide shot; elsewhere the size of the airliner's up-down frame steps
           against the up-down wiggle's steps, in windows of 33 frames, where they correlate at 0.8 or more, then a
           median over 9 frames. In a gap with a few airliner frames, one zoom step placed where it fits their
           up-down steps (and, with a quarter of the weight, their left-right steps) best; in a gap with nothing to
           measure, a smooth (log-linear) change. -> zoom_curve.csv, offsets.csv, zoom.json
  check    the airliner tracked again in the stabilized video: how much of its shake is left, in windows of 48
           frames. -> check.json (needs render first)
  render   the stabilized video and a comparison video (original and stabilized side by side, the offsets and the
           zoom below). -> stabilized.mp4, comparison.mp4. --video renders another copy of the same video (for
           example the grain-free one of MH370-Noise-Generator, docs/CLEAN.md there) with --tag in the names.
  figures  the figures of docs/STABILIZE.md (after check). -> stabilize_offsets_zoom.png, stabilize_check.png
  ae       an After Effects script that does the same: stabilize_drone.jsx and stabilize_offsets.csv, from
           --zoom (default data/zoom_curve.csv). Run it in After Effects: File > Scripts > Run Script File...
  control  what the zoom does and what the wiggle does: the share of the offsets' motion that comes from changes of
           the zoom, and the airliner's shake that is left with the same zoom and no wiggle, the right wiggle, or wrong
           wiggles (shifted in time, the 2026 noise, other seeds). -> control.json
  compare  another render of the same stabilization (for example After Effects', with --video) against
           stabilized.mp4: the shift between them, frame by frame, and whether each frame matches. -> compare.json
  all      track, zoom, render, check, figures, ae, control

  python3 tools/stabilize.py all                    # about 4 minutes on a recent laptop
  python3 tools/stabilize.py ae                     # seconds: the After Effects script from data/zoom_curve.csv
  python3 tools/stabilize.py ae --video V --out D   # a second script for another copy (ae always writes
                                                    # stabilize_drone.jsx, so give it another folder)
  python3 tools/stabilize.py render --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --tag _cleaned
  python3 tools/stabilize.py render --read-time 0 --out out/stabilize_frame_time
                                                    # the wiggles read at the frame time, not 0.25 frame later: this
                                                    # holds the airliner's contrails still, and the airliner shakes
                                                    # (docs/CONTRAILS.md, Result 6). Sizes and zoom as published
"""
import os
import sys
import csv
import json
import argparse
import subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from ae_wiggle import wiggle  # noqa: E402

END = 1488                       # the last frame used: 1:02 at 24 frames a second
FPS_CLOCK, PHASE = 24.0, 0.25    # the clock of the expressions, and the sampling 0.25 frame after each frame time
ZOOM_DATA = os.path.join(common.ROOT, "data", "zoom_curve.csv")


def wiggle_units(frames):
    """The two wiggles at the given video frames, in units of the amplitude."""
    t = (np.asarray(frames, float) + common.START + PHASE) / FPS_CLOCK
    out = {}
    for axis in ("up-down", "left-right"):
        s = common.SETTINGS[axis]
        out[axis] = wiggle(t, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")
    return out


def base_sizes():
    """px of the 1280 x 720 video for one unit of each wiggle in the wide shot: the fit of tools/fit_wiggle.py on the
    wing and nose edges of frames 0-239 (data/measured_shake.csv), with the clock that this tool uses (24 frames a
    second, read 0.25 frame after each frame time). That fit also has a small term of the other wiggle in each
    direction; it comes from the slant of the measured edges (docs/METHOD.md), not from the motion of the picture,
    so it is left out here."""
    import fit_wiggle
    m = common.read_measured()
    raw = {"up-down": m["wing_y"], "left-right": m["nose_x"]}
    sizes = {}
    for axis, other in (("up-down", "left-right"), ("left-right", "up-down")):
        own = fit_wiggle.series(axis, "2014", fps=FPS_CLOCK, start=common.START + PHASE)
        oth = fit_wiggle.series(other, "2014", fps=FPS_CLOCK, start=common.START + PHASE)
        sizes[axis] = fit_wiggle.fit(raw[axis], own, oth)[2]
    return sizes["up-down"], sizes["left-right"]


def robust_out(v, k=6.0):
    med = np.median(v)
    mad = 1.4826 * np.median(np.abs(v - med))
    return np.abs(v - med) > k * max(mad, 0.05)


# ------------------------------------------------------------------------------------------- video
def frames_of(path, n, fmt="gray"):
    """Yield frames 0..n-1 in decode order: gray (720 x 1280, float32) or rgb24 (720 x 1280 x 3, uint8)."""
    size = 1280 * 720 * (3 if fmt == "rgb24" else 1)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-pix_fmt", fmt, "-fps_mode", "passthrough",
                          "-frames:v", str(n), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    try:
        for _ in range(n):
            b = p.stdout.read(size)
            if len(b) < size:
                return
            a = np.frombuffer(b, np.uint8)
            yield a.reshape(720, 1280, 3) if fmt == "rgb24" else a.reshape(720, 1280).astype(np.float32)
    finally:
        p.stdout.close()
        p.wait()


def writer(path, w, h, crf=18):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, h),
                             "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-pix_fmt",
                             "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)


# ------------------------------------------------------------------------------------------- track
def track_airliner(path, n, thr=110.0):
    """Largest bright blob in the picture area (columns 170-1109) of each frame: (frame, area, edge flags, x, y).
    Edge flags: 1 = at a side, 2 = at the top or the bottom. Frames with no blob of 40 px or more, or with the blob
    at an edge, are not used for the zoom."""
    import cv2
    rows = []
    for i, f in enumerate(frames_of(path, n)):
        pic = f[:, 170:1110]
        nlab, lab, stats, _ = cv2.connectedComponentsWithStats((pic > thr).astype(np.uint8), 8)
        if nlab <= 1:
            rows.append((i, 0, 1, np.nan, np.nan))
            continue
        k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        x, y, w, h, a = stats[k]
        edge = (1 if (x <= 1 or x + w >= pic.shape[1] - 1) else 0) | (2 if (y <= 1 or y + h >= 719) else 0)
        yy, xx = np.nonzero(lab == k)
        ww = pic[yy, xx] - thr
        rows.append((i, a, edge, (xx * ww).sum() / ww.sum() + 170, (yy * ww).sum() / ww.sum()))
    return np.array(rows, float)


def save_track(path, r):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["frame", "area_px", "edge", "x", "y"])
        for row in r:
            w.writerow(["%d" % row[0], "%d" % row[1], "%d" % row[2], "%.4f" % row[3], "%.4f" % row[4]])


def load_track(path):
    with open(path, newline="") as f:
        return np.array([[float(v) for v in r] for r in list(csv.reader(f))[1:]])


def step_track(out):
    r = track_airliner(common.VIDEO, END + 1)
    save_track(os.path.join(out, "airliner_track.csv"), r)
    print("track: airliner found (40 px or more, not at an edge) in %d of %d frames" % (((r[:, 1] >= 40) & (r[:, 2] == 0)).sum(), len(r)))


# ------------------------------------------------------------------------------------------- zoom
def step_zoom(out, half=16):
    n = END + 1
    gy, gx = base_sizes()
    w = wiggle_units(np.arange(n))
    py, px = np.diff(w["up-down"]), np.diff(w["left-right"])
    r = load_track(os.path.join(out, "airliner_track.csv"))
    # up-down needs only the top and bottom of the airliner in view: a side edge cuts it but leaves its height
    vy = (r[:, 1] >= 40) & ((r[:, 2].astype(int) & 2) == 0)
    oky = vy[:-1] & vy[1:]
    valid = (r[:, 1] >= 40) & (r[:, 2] == 0)
    ok = valid[:-1] & valid[1:]
    my, mx = np.diff(r[:, 4]), np.diff(r[:, 3])
    z = np.full(n, np.nan)
    src = np.array(["interpolated"] * n, dtype=object)
    zy_a, ry_a, zx_a = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    z[:240] = 1.0
    src[:240] = "wide shot (wing and nose edges)"
    for f in range(240, n):
        lo, hi = max(0, f - half), min(n - 1, f + half)
        ix = np.arange(lo, hi)[ok[lo:hi]]
        if len(ix) >= 12:
            # the zoom from the left-right shake, for comparison only (not used: the airliner's own motion mixes in)
            k = ~robust_out(mx[ix])
            zx_a[f] = np.linalg.lstsq(np.stack([gx * px[ix][k], np.ones(k.sum())], 1), mx[ix][k], rcond=None)[0][0]
        iy = np.arange(lo, hi)[oky[lo:hi]]
        if len(iy) >= 12:
            # the zoom from the up-down shake alone: the airliner's own motion is mostly sideways
            k = ~robust_out(my[iy])
            zy = np.linalg.lstsq(np.stack([gy * py[iy][k], np.ones(k.sum())], 1), my[iy][k], rcond=None)[0][0]
            ry = np.corrcoef(my[iy][k], py[iy][k])[0, 1]
            zy_a[f], ry_a[f] = zy, ry
            if ry >= 0.8 and zy > 0:
                z[f], src[f] = zy, "airliner (up-down)"
    known = ~np.isnan(z)
    lz = np.log(np.where(known, z, 1.0))
    sm = lz.copy()                       # median of 9 frames over the measured values, then log-linear across gaps
    for f in np.where(known)[0]:
        nb = [k for k in range(f - 4, f + 5) if 0 <= k < n and known[k]]
        sm[f] = np.median(lz[nb])
    kf = np.where(known)[0]
    zoom = np.exp(np.interp(np.arange(n), kf, sm[kf]))
    # A camera zoom changes in steps. In each gap, try one step at every frame against the airliner's steps (also a
    # small airliner, 15 px or more); keep the smooth change where the gap has fewer than 6 usable steps.
    small = (r[:, 1] >= 15) & (r[:, 2] == 0)
    sok = small[:-1] & small[1:]
    gaps, f = [], 0
    while f < n:
        if src[f] == "interpolated":
            g0 = f
            while f < n and src[f] == "interpolated":
                f += 1
            gaps.append((g0, f - 1))
        else:
            f += 1
    for g0, g1 in gaps:
        if g0 == 0 or g1 == n - 1 or sok[g0:g1 + 1].sum() < 6:
            continue
        zl, zr = zoom[g0 - 1], zoom[g1 + 1]
        idx = np.arange(max(0, g0 - 8), min(n - 1, g1 + 9))
        idx = idx[sok[idx]]

        def cost(zz):
            res = []
            for m, p_, g in ((my, py, gy), (mx, px, gx)):
                e = m[idx] - zz[idx] * g * p_[idx]
                e = e - np.median(e)
                res.append(np.sum(np.minimum(e * e, (3 * 1.4826 * np.median(np.abs(e)) + 1e-6) ** 2)))
            return res[0] + 0.25 * res[1]
        best = (cost(zoom), None)
        for k in range(g0, g1 + 2):
            zz = zoom.copy()
            zz[g0:k] = zl
            zz[k:g1 + 1] = zr
            c = cost(zz)
            if c < best[0]:
                best = (c, k)
        if best[1] is not None:
            k = best[1]
            zoom[g0:k] = zl
            zoom[k:g1 + 1] = zr
            src[g0:g1 + 1] = "step (fitted on the airliner)"
            print("zoom: gap %d-%d: one step at frame %d (zoom %.1f -> %.1f) fits the airliner better than a smooth change" % (g0, g1, k, zl, zr))
    ox = zoom * gx * w["left-right"]
    oy = zoom * gy * w["up-down"]
    with open(os.path.join(out, "zoom_curve.csv"), "w", newline="") as fo:
        cw = csv.writer(fo)
        cw.writerow(["frame", "zoom", "source"])
        for f in range(n):
            cw.writerow([f, "%.4f" % zoom[f], src[f]])
    with open(os.path.join(out, "offsets.csv"), "w", newline="") as fo:
        cw = csv.writer(fo)
        cw.writerow(["frame", "time_s", "zoom", "zoom_source", "wiggle_leftright_units", "wiggle_updown_units",
                     "offset_x_px", "offset_y_px", "zoom_updown_window", "r_updown_window", "zoom_leftright_window"])
        for f in range(n):
            cw.writerow([f, "%.4f" % (f / 24.0), "%.4f" % zoom[f], src[f], "%.5f" % w["left-right"][f], "%.5f" % w["up-down"][f],
                         "%.3f" % ox[f], "%.3f" % oy[f], "%.3f" % zy_a[f], "%.3f" % ry_a[f], "%.3f" % zx_a[f]])
    counts = {s_: int((src == s_).sum()) for s_ in sorted(set(src))}
    json.dump(dict(size_updown_px=gy, size_leftright_px=gx, frames=n, frames_by_source=counts), open(os.path.join(out, "zoom.json"), "w"), indent=1)
    print("zoom: sizes in the wide shot %.3f px (up-down) and %.3f px (left-right) for one unit of each wiggle" % (gy, gx))
    for s_, c in counts.items():
        print("zoom: %-32s %4d frames" % (s_, c))
    print("zoom: offsets x %.1f to %.1f px, y %.1f to %.1f px (of the 1280 x 720 video)" % (ox.min(), ox.max(), oy.min(), oy.max()))
    ref = os.path.join(common.ROOT, "data", "zoom_curve.csv")
    if os.path.exists(ref):
        dz = np.array([float(r_["zoom"]) for r_ in csv.DictReader(open(ref))])
        same = len(dz) == n and np.allclose(dz, np.round(zoom, 4), atol=2e-4)
        print("zoom: against data/zoom_curve.csv: %s (largest difference %.4f)" % (
            "the same" if same else "DIFFERENT", np.abs(dz - np.round(zoom, 4)).max() if len(dz) == n else np.inf))


def read_offsets(out):
    rows = list(csv.DictReader(open(os.path.join(out, "offsets.csv"))))
    g = lambda k: np.array([float(r[k]) for r in rows])
    return g("frame").astype(int), g("zoom"), np.array([r["zoom_source"] for r in rows]), g("offset_x_px"), g("offset_y_px")


def step_offsets_at(out, read_time, zoom_csv=ZOOM_DATA):
    """offsets.csv for the wiggles read `read_time` frames after each frame time. The sizes are the published ones
    (fitted on the wide shot with the reading 0.25 frame late) and the zoom is that of `zoom_csv`: only the time at
    which the two wiggles are read changes."""
    global PHASE
    gy, gx = base_sizes()
    rows = list(csv.DictReader(open(zoom_csv)))[:END + 1]
    zoom = np.array([float(r["zoom"]) for r in rows])
    keep, PHASE = PHASE, read_time
    w = wiggle_units(np.arange(len(rows)))
    PHASE = keep
    ox, oy = zoom * gx * w["left-right"], zoom * gy * w["up-down"]
    with open(os.path.join(out, "offsets.csv"), "w", newline="") as fo:
        cw = csv.writer(fo)
        cw.writerow(["frame", "zoom", "zoom_source", "offset_x_px", "offset_y_px"])
        for f in range(len(rows)):
            cw.writerow([f, "%.4f" % zoom[f], rows[f]["source"], "%.3f" % ox[f], "%.3f" % oy[f]])
    print("render: offsets with the wiggles read %+.3f frame after each frame time (published: %+.2f); sizes %.3f px "
          "(up-down) and %.3f px (left-right), zoom of %s" % (read_time, keep, gy, gx, os.path.relpath(zoom_csv, common.ROOT)))


# ------------------------------------------------------------------------------------------- render
def graph_image(frames, zoom, src, ox, oy, W=1920, H=460):
    """The three graphs (x offset, y offset, zoom) as an RGB image, and a function frame -> pixel column."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(3, 1, figsize=(W / 100, H / 100), dpi=100, sharex=True,
                            gridspec_kw=dict(height_ratios=[1, 1, 0.8], hspace=0.12))
    fig.subplots_adjust(left=0.055, right=0.985, top=0.95, bottom=0.11)
    interp = src == "interpolated"
    for ax in axs:
        start = None
        for f in range(len(frames) + 1):
            on = f < len(frames) and interp[f]
            if on and start is None:
                start = f
            if not on and start is not None:
                ax.axvspan(start, f - 1, color="#e9e9e9", lw=0, zorder=0)
                start = None
        ax.grid(axis="y", color="#e2e2e2", lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=10, colors="#444444")
    axs[0].plot(frames, ox, color="#257de0", lw=1.0)
    axs[0].set_ylabel("x offset (px)", fontsize=11, color="#222222")
    axs[1].plot(frames, oy, color="#f47230", lw=1.0)
    axs[1].set_ylabel("y offset (px)", fontsize=11, color="#222222")
    axs[2].plot(frames, zoom, color="#444444", lw=1.3)
    axs[2].set_yscale("log")
    axs[2].set_ylabel("zoom", fontsize=11, color="#222222")
    axs[2].set_yticks([1, 3, 10, 30])
    axs[2].set_yticklabels(["1", "3", "10", "30"])
    axs[2].set_xlabel("video frame (24 frames a second); gray: zoom interpolated, no airliner or scene detail to measure",
                      fontsize=10.5, color="#444444")
    axs[2].set_xlim(frames[0], frames[-1])
    fig.canvas.draw()
    img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
    x0 = axs[2].transData.transform((frames[0], 1))[0]
    x1 = axs[2].transData.transform((frames[-1], 1))[0]
    top = H - axs[0].get_window_extent().y1
    bottom = H - axs[2].get_window_extent().y0
    plt.close(fig)
    return img, (lambda f: int(round(x0 + (x1 - x0) * (f - frames[0]) / (frames[-1] - frames[0])))), int(top), int(bottom)


def label(img, text, x, y, scale=0.8):
    import cv2
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), 1, cv2.LINE_AA)


def step_render(out, video=None, tag="", read_time=None):
    import cv2
    cv2.setNumThreads(2)
    frames, zoom, src, ox, oy = read_offsets(out)
    n = len(frames)
    gimg, col, gtop, gbot = graph_image(frames, zoom, src, ox, oy)
    out_stab = writer(os.path.join(out, "stabilized%s.mp4" % tag), 1280, 720)
    out_cmp = writer(os.path.join(out, "comparison%s.mp4" % tag), 1920, 1080)
    for f, fr in enumerate(frames_of(video or common.VIDEO, n, "rgb24")):
        M = np.float32([[1, 0, -ox[f]], [0, 1, -oy[f]]])
        st = cv2.warpAffine(fr, M, (1280, 720), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
        out_stab.stdin.write(st.tobytes())
        canvas = np.zeros((1080, 1920, 3), np.uint8)       # a 40-px text bar, the two videos, a text bar, the graphs
        canvas[40:580, :960] = cv2.resize(fr, (960, 540), interpolation=cv2.INTER_AREA)
        canvas[40:580, 960:] = cv2.resize(st, (960, 540), interpolation=cv2.INTER_AREA)
        canvas[40:580, 958:962] = 255
        g = gimg.copy()
        c = col(f)
        g[gtop:gbot, max(c - 1, 0):c + 1] = (220, 40, 40)
        canvas[620:620 + g.shape[0], :g.shape[1]] = g
        label(canvas, "Original" if not video else "Grain removed", 16, 29)
        label(canvas, ("Stabilized: the wiggle x the zoom removed" if not video else "Grain removed and stabilized") + (
            "" if read_time is None else "; wiggle read %+.2f frame" % read_time), 976, 29)
        label(canvas, "frame %4d   %6.2f s   zoom %5.1f   offset x %+6.1f px   y %+6.1f px   %s" % (
            f, f / 24.0, zoom[f], ox[f], oy[f], "zoom interpolated (nothing to measure)" if src[f] == "interpolated" else
            "zoom from: " + src[f]), 16, 608, 0.66)
        out_cmp.stdin.write(canvas.tobytes())
        if f % 200 == 0:
            print("render: frame %d" % f, flush=True)
    for p in (out_stab, out_cmp):
        p.stdin.close()
        p.wait()
    print("render: %d frames -> stabilized%s.mp4, comparison%s.mp4" % (n, tag, tag))


# ------------------------------------------------------------------------------------------- check
def step_check(out, tag=""):
    n = END + 1
    before = load_track(os.path.join(out, "airliner_track.csv"))
    after = track_airliner(os.path.join(out, "stabilized%s.mp4" % tag), n)
    save_track(os.path.join(out, "airliner_track_stabilized%s.csv" % tag), after)
    w = wiggle_units(np.arange(n))
    py, px = np.diff(w["up-down"]), np.diff(w["left-right"])
    res = dict(windows=[])
    print("check: the airliner's frame steps against the wiggle's steps, before and after, in windows of 48 frames")
    print("check:  window    | up-down: r before, r after, step SD before, after (px) | left-right: the same")
    for s0 in range(0, n - 1, 48):
        rows = []
        for tr in (before, after):
            v = (tr[:, 1] >= 40) & (tr[:, 2] == 0)
            okk = v[:-1] & v[1:]
            idx = np.arange(s0, min(s0 + 48, n - 1))
            idx = idx[okk[idx]]
            if len(idx) < 16:
                rows = None
                break
            my, mx = np.diff(tr[:, 4])[idx], np.diff(tr[:, 3])[idx]
            ky, kx = ~robust_out(my), ~robust_out(mx)
            rows.append((np.corrcoef(my[ky], py[idx][ky])[0, 1], my[ky].std(), np.corrcoef(mx[kx], px[idx][kx])[0, 1], mx[kx].std()))
        if rows is None:
            continue
        (rb, sb, rxb, sxb), (ra, sa, rxa, sxa) = rows
        res["windows"].append(dict(start=s0, r_updown_before=rb, r_updown_after=ra, sd_updown_before=sb, sd_updown_after=sa,
                                   r_leftright_before=rxb, r_leftright_after=rxa, sd_leftright_before=sxb, sd_leftright_after=sxa))
        print("check: %4d-%4d | %+.2f %+.2f %6.2f %6.2f | %+.2f %+.2f %6.2f %6.2f" % (s0, s0 + 47, rb, ra, sb, sa, rxb, rxa, sxb, sxa))
    rb = [x["r_updown_before"] for x in res["windows"]]
    ra = [x["r_updown_after"] for x in res["windows"]]
    print("check: %d windows; up-down correlation with the wiggle: median %.2f before, %.2f after" % (
        len(rb), np.median(rb), np.median(ra)))
    # the wide shot: the wing edge (up-down) and the nose edge (left-right), measured as in step 2 of the README,
    # with the slow drift (a parabola) taken out, as in the fit
    import measure_shake
    w240 = wiggle_units(np.arange(240))
    res["wide_shot"] = {}
    for name, path in (("before", common.VIDEO), ("after", os.path.join(out, "stabilized%s.mp4" % tag))):
        A = np.array(measure_shake.measure(path, 240))
        wy, nx, nr = common.flat(A[:, 1]), common.flat(A[:, 3]), common.flat(A[:, 4])
        res["wide_shot"][name] = dict(wing_sd_px=float(wy.std()), wing_r=common.corr(wy, w240["up-down"]),
                                      nose_sd_px=float(nx.std()), nose_r=common.corr(nx, w240["left-right"]),
                                      nose_robust_sd_px=float(nr.std()), nose_robust_r=common.corr(nr, w240["left-right"]))
    b, a_ = res["wide_shot"]["before"], res["wide_shot"]["after"]
    print("check: wide shot, frames 0-239, the fast part (a parabola taken out), SD before -> after (r with the wiggle):")
    for k, lab in (("wing", "wing edge, up-down"), ("nose", "nose edge, left-right (mean of the rows)"),
                   ("nose_robust", "nose edge, left-right (median of the rows)")):
        print("check:   %-42s %.2f px -> %.2f px (r %+.2f -> %+.2f)" % (lab, b[k + "_sd_px"], a_[k + "_sd_px"], b[k + "_r"], a_[k + "_r"]))
    json.dump(res, open(os.path.join(out, "check%s.json" % tag), "w"), indent=1)


# ------------------------------------------------------------------------------------------- figures
def step_figures(out, tag=""):
    """The figures of docs/STABILIZE.md: the offsets and the zoom, and the airliner's shake before and after."""
    import cv2
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    frames, zoom, src, ox, oy = read_offsets(out)
    gimg, _, _, _ = graph_image(frames, zoom, src, ox, oy, W=1600, H=620)
    cv2.imwrite(os.path.join(out, "stabilize_offsets_zoom.png"), cv2.cvtColor(gimg, cv2.COLOR_RGB2BGR))
    n = len(frames)
    before = load_track(os.path.join(out, "airliner_track.csv"))
    after = load_track(os.path.join(out, "airliner_track_stabilized%s.csv" % tag))
    fig, axs = plt.subplots(2, 1, figsize=(15, 6.5), sharex=True)
    for ax, col, lab in ((axs[0], 4, "up-down"), (axs[1], 3, "left-right")):
        for tr, c, name in ((before, "#9a9a9a", "original"), (after, "#257de0", "stabilized")):
            v = (tr[:, 1] >= 40) & (tr[:, 2] == 0)
            y = np.where(v, tr[:, col], np.nan)
            fast = np.full(n, np.nan)
            for f in np.where(v)[0]:
                nb = y[max(0, f - 6):f + 7]
                nb = nb[~np.isnan(nb)]
                if len(nb) >= 9:
                    fast[f] = y[f] - nb.mean()
            ax.plot(np.arange(n), fast, color=c, lw=0.9, label=name)
        ax.set_ylabel("airliner %s,\nfast part (px)" % lab, fontsize=10)
        ax.grid(color="#e6e6e6", lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs[0].legend(loc="upper left", frameon=False, fontsize=10, ncol=2)
    axs[1].set_xlabel("video frame (24 frames a second)")
    fig.suptitle("The airliner's shake before and after stabilization (its position minus the mean of the 13 frames around it)",
                 x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "stabilize_check%s.png" % tag), dpi=110)
    plt.close(fig)
    # the wiggle as a continuous curve, and the one point of it that each frame takes (frames 0-48, wide shot)
    t = lambda x: (np.asarray(x, float) + common.START + PHASE) / FPS_CLOCK
    gy, gx = base_sizes()
    fig, axs = plt.subplots(2, 1, figsize=(12, 6.9), sharex=True)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.82, bottom=0.1, hspace=0.18)
    x, ff = np.linspace(0, 48, 4801), np.arange(49)
    for ax, axis, size in ((axs[0], "up-down", gy), (axs[1], "left-right", gx)):
        s = common.SETTINGS[axis]
        wv = lambda xx: size * wiggle(t(xx), s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")
        line, = ax.plot(x, wv(x), color="#9fbfe6", lw=1.6)
        dots, = ax.plot(ff, wv(ff), "o-", color="#1f5fb0", ms=5, lw=0.8)
        ax.set_ylabel("%s offset, px\n(wide shot, zoom 1)" % axis, fontsize=10)
        ax.grid(color="#e6e6e6", lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    fig.legend([line, dots], ["wiggle(), evaluated between frames too", "the value used for each frame"], loc="upper left",
               bbox_to_anchor=(0.085, 0.875), ncol=2, frameon=False, fontsize=10)
    axs[1].set_xlabel("video frame (24 frames a second), frames 0-48 = the first 2 seconds")
    fig.suptitle("The 2014 wiggle is a smooth curve; each frame takes one point of it", x=0.01, ha="left", fontsize=13,
                 fontweight="bold")
    fig.text(0.01, 0.905, "At 12 and 13 Hz the curve goes up and down about once every two frames, so the frame values "
             "jump although the curve does not.", fontsize=10, color="#555555")
    fig.savefig(os.path.join(out, "stabilize_wiggle_samples.png"), dpi=110, facecolor="white")
    plt.close(fig)
    print("figures: wrote stabilize_offsets_zoom.png, stabilize_check%s.png and stabilize_wiggle_samples.png in %s" % (tag, out))


# ------------------------------------------------------------------------------------------- After Effects
JSX = r"""// Stabilize the 2014 MH370 drone video: remove the shake that After Effects' wiggle() made (2014 noise), times the zoom.
// Made by tools/stabilize.py (repository MH370x-Camera-Shake, docs/STABILIZE.md). Run it in After Effects:
// File > Scripts > Run Script File..., and choose this file. It imports the video, makes the comp "drone stabilized"
// (1280 x 720, 24 fps, %(n)d frames) and a side-by-side comp, and sets one Hold Position key on each frame of the
// video layer: the frame center minus that frame's offset. It reads keys back to check them, and can render the comp.
// It writes stabilize_drone_log.txt beside itself, a line after each step (this needs Settings > Scripting &
// Expressions > Allow Scripts to Write Files and Access Network; the stabilization works without it).
(function () {
    var N = %(n)d, FPS = %(fps).1f;
    var OX = [%(ox)s];
    var OY = [%(oy)s];
    var here = new File($.fileName).parent;
    var logFile = new File(here.fsName + "/stabilize_drone_log.txt");
    var canLog = true;
    function log(msg) {
        if (!canLog) { return; }
        try {
            logFile.encoding = "UTF-8";
            logFile.lineFeed = "Unix";
            if (!logFile.open("a")) { canLog = false; return; }
            logFile.writeln(new Date().toString() + "  " + msg);
            logFile.close();
        } catch (e) { canLog = false; }
    }
    function stop(msg) {
        log("STOP: " + msg);
        alert("Stabilize drone video: stopped.\n\n" + msg + (canLog ? "\n\nLog: " + logFile.fsName : ""));
    }
    var undo = false;
    try {
        log("start: After Effects " + app.version + "; " + N + " frames at " + FPS + " frames a second");
        if (!canLog) {
            alert("This script cannot write its log file (" + logFile.fsName + ").\nTo get the log, turn on Settings > " +
                  "Scripting & Expressions > Allow Scripts to Write Files and Access Network, and run it again.\n" +
                  "The stabilization does not need the log: click OK to go on.");
        }
        var f = new File("%(video)s");
        if (!f.exists) {
            log("video not found at " + f.fsName + "; asking for it");
            f = File.openDialog("Select drone.mp4 (the 2014 drone video, 1280 x 720, 24 fps)");
        }
        if (!f || !f.exists) { stop("No video was selected."); return; }
        log("video: " + f.fsName);
        app.beginUndoGroup("Stabilize drone video");
        undo = true;
        var item = app.project.importFile(new ImportOptions(f));
        log("imported: " + item.width + " x " + item.height + ", " + item.frameRate + " frames a second, " + item.duration + " s");
        if (item.width != 1280 || item.height != 720) {
            stop("The video is " + item.width + " x " + item.height + ", not 1280 x 720. Use videos/drone.mp4 of the repository.");
            app.endUndoGroup(); return;
        }
        if (item.duration * item.frameRate < N - 0.5) {
            stop("The video has fewer than " + N + " frames. Use videos/drone.mp4 of the repository.");
            app.endUndoGroup(); return;
        }
        item.mainSource.conformFrameRate = FPS;
        var dur = N / FPS;
        var stab = app.project.items.addComp("drone stabilized", 1280, 720, 1.0, dur, FPS);
        var layer = stab.layers.add(item);
        layer.quality = LayerQuality.BEST;
        try { layer.samplingQuality = LayerSamplingQuality.BICUBIC; log("sampling: bicubic"); }
        catch (e1) { log("bicubic sampling could not be set (" + e1.toString() + "); the default sampling is used"); }
        var pos = layer.property("ADBE Transform Group").property("ADBE Position");
        var times = [], values = [];
        for (var k = 0; k < N; k++) { times.push(k / FPS); values.push([640 - OX[k], 360 - OY[k]]); }
        pos.setValuesAtTimes(times, values);
        for (var j = 1; j <= pos.numKeys; j++) { pos.setInterpolationTypeAtKey(j, KeyframeInterpolationType.HOLD); }
        log("keys: " + pos.numKeys + "; the first " + pos.keyValue(1).toString() + " at " + pos.keyTime(1) +
            " s; the last " + pos.keyValue(pos.numKeys).toString() + " at " + pos.keyTime(pos.numKeys) + " s");
        // read the value back at some frames, between keys too (a Hold key keeps its value to the next key)
        var probe = [0, 1, 600, 1104, N - 1], worst = 0;
        for (var p = 0; p < probe.length; p++) {
            var fr = probe[p];
            var tt = [fr / FPS, (fr + 0.5) / FPS];
            for (var q = 0; q < tt.length; q++) {
                if (tt[q] >= dur) { continue; }
                var v = pos.valueAtTime(tt[q], false);
                var d = Math.max(Math.abs(v[0] - (640 - OX[fr])), Math.abs(v[1] - (360 - OY[fr])));
                if (d > worst) { worst = d; }
            }
        }
        log("read back at frames 0, 1, 600, 1104 and " + (N - 1) + " (and half a frame later): largest difference " + worst + " px");
        if (pos.numKeys != N || worst > 0.002) {
            stop("The keys are not as expected: " + pos.numKeys + " keys (" + N + " expected), largest difference " + worst + " px.");
            app.endUndoGroup(); return;
        }
        var side = app.project.items.addComp("drone original | stabilized", 2560, 720, 1.0, dur, FPS);
        var a = side.layers.add(item); a.property("ADBE Transform Group").property("ADBE Position").setValue([640, 360]);
        var b = side.layers.add(stab); b.property("ADBE Transform Group").property("ADBE Position").setValue([1920, 360]);
        app.endUndoGroup();
        undo = false;
        side.openInViewer();
        log("comps made: \"drone stabilized\" and \"drone original | stabilized\"");
        var rendered = "";
        if (confirm("The comps are made and the keys check out.\n\nRender \"drone stabilized\" now, to a file beside this " +
                    "script (about 1 to 3 minutes)?")) {
            var rq = app.project.renderQueue.items.add(stab);
            var om = rq.outputModule(1);
            var tpl = "H.264 - Match Render Settings - 15 Mbps", ext = ".mp4";
            try { om.applyTemplate(tpl); log("output module: " + tpl); }
            catch (e2) { ext = ".mov"; log("output template \"" + tpl + "\" not found; the default output module is used"); }
            om.file = new File(here.fsName + "/drone_stabilized_ae" + ext);
            var t0 = new Date().getTime();
            app.project.renderQueue.render();
            rendered = om.file.fsName;
            log("rendered in " + Math.round((new Date().getTime() - t0) / 1000) + " s: " + rendered);
        }
        log("done");
        alert("Done: " + N + " Position keys, checked.\n" + (rendered ? "Render: " + rendered + "\n" : "") +
              "\"drone original | stabilized\" shows both." + (canLog ? "\nLog: " + logFile.fsName : ""));
    } catch (e) {
        stop("Error at line " + e.line + ": " + e.toString());
        if (undo) { try { app.endUndoGroup(); } catch (e3) {} }
    }
})();
"""


def step_control(out, zoom_csv=ZOOM_DATA):
    """What the zoom does, and what the wiggle does. The offsets are zoom(f) x size x wiggle(f): the zoom is one
    positive number for each frame that changes slowly, and the wiggle gives the direction and the frame-to-frame
    pattern. This step measures (1) how much of the offsets' frame-to-frame motion comes from changes of the zoom, and
    (2) what is left of the airliner's up-down shake when the same zoom is used with the right wiggle, with no wiggle
    (the zoom alone), and with wrong wiggles (shifted in time, the 2026 noise, other seeds). It works on the airliner
    track of the original video (step track) and the zoom curve; it renders nothing."""
    n = END + 1
    gy, gx = base_sizes()
    zoom = np.array([float(r["zoom"]) for r in csv.DictReader(open(zoom_csv))])[:n]
    frames = np.arange(n)
    t = (frames + common.START + PHASE) / FPS_CLOCK
    s_ud, s_lr = common.SETTINGS["up-down"], common.SETTINGS["left-right"]
    w14 = wiggle(t, s_ud["freq"], 1.0, s_ud["prop"], s_ud["seed"], 0, version="2014")
    w14x = wiggle(t, s_lr["freq"], 1.0, s_lr["prop"], s_lr["seed"], 0, version="2014")
    res = {}
    # (0) continuity: wiggle() is a smooth curve (its steps shrink with the time step); the frame values sample it
    # coarsely (12 and 13 Hz at 24 frames a second); the zoom changes in a few steps
    for name, s in (("up-down", s_ud), ("left-right", s_lr)):
        w = wiggle(t, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")
        d = np.diff(w)
        shrink = []
        for h in (1.0, 0.1, 0.01, 0.001):
            xx = np.arange(0, END, h)
            shrink.append(float(np.abs(np.diff(wiggle((xx + common.START + PHASE) / FPS_CLOCK, s["freq"], 1.0, s["prop"],
                                                       s["seed"], 0, version="2014"))).max()))
        res["continuity " + name] = dict(lag1_correlation=float(np.corrcoef(w[:-1], w[1:])[0, 1]),
                                         rms_value=float(np.std(w)), rms_step=float(np.sqrt(np.mean(d * d))),
                                         largest_step_per_time_step=dict(zip(("1", "0.1", "0.01", "0.001"), shrink)))
        print("control: %-10s wiggle, frame values: correlation of neighbors %+.2f; RMS value %.2f, RMS frame-to-frame "
              "step %.2f (units); largest step over 1 / 0.1 / 0.01 / 0.001 frame: %.4f / %.4f / %.4f / %.4f" % (
                  name, res["continuity " + name]["lag1_correlation"], res["continuity " + name]["rms_value"],
                  res["continuity " + name]["rms_step"], *shrink))
    dz = np.abs(np.diff(zoom)) / zoom[:-1]
    res["zoom_changes_over_5_percent"] = [dict(frame=int(k + 1), percent=float(100 * dz[k])) for k in np.where(dz > 0.05)[0]]
    print("control: zoom, change from one frame to the next: median %.2f %%; over 5 %% at frames %s" % (
        100 * np.median(dz), ", ".join("%d (%+.1f %%)" % (k + 1, 100 * (zoom[k + 1] - zoom[k]) / zoom[k]) for k in np.where(dz > 0.05)[0])))
    # (1) the frame-to-frame step of the offset, split exactly: d(z w) = z[f+1] dw + w[f] dz
    for name, w, g in (("up-down", w14, gy), ("left-right", w14x, gx)):
        part_w = zoom[1:] * g * np.diff(w)
        part_z = w[:-1] * g * np.diff(zoom)
        rms = lambda v: float(np.sqrt(np.mean(v * v)))
        res[name] = dict(rms_step_px=rms(part_w + part_z), rms_from_wiggle_px=rms(part_w), rms_from_zoom_px=rms(part_z),
                         largest_from_zoom_px=float(np.abs(part_z).max()), frame_of_largest=int(np.argmax(np.abs(part_z))))
        print("control: %-10s offset steps: RMS %.2f px; the part from the wiggle %.2f px, the part from changes of the "
              "zoom %.3f px (%.2f %% of the variance; largest %.2f px, at frame %d)" % (
                  name, res[name]["rms_step_px"], res[name]["rms_from_wiggle_px"], res[name]["rms_from_zoom_px"],
                  100 * res[name]["rms_from_zoom_px"] ** 2 / res[name]["rms_step_px"] ** 2,
                  res[name]["largest_from_zoom_px"], res[name]["frame_of_largest"]))
    # (2) the airliner's up-down frame steps minus the offset steps of each candidate, same zoom and size
    tr = load_track(os.path.join(out, "airliner_track.csv"))
    v = (tr[:, 1] >= 40) & (tr[:, 2] == 0)
    ok = v[:-1] & v[1:]
    my = np.diff(tr[:, 4])
    cands = [("none (the original shake)", np.zeros(n)), ("the zoom alone, no wiggle", np.ones(n)),
             ("2014 wiggle (the method)", w14)]
    for sh in (1, 2, 24):
        tt = (frames + sh + common.START + PHASE) / FPS_CLOCK
        cands.append(("2014 wiggle %d frame%s later" % (sh, "" if sh == 1 else "s"),
                      wiggle(tt, s_ud["freq"], 1.0, s_ud["prop"], s_ud["seed"], 0, version="2014")))
    cands.append(("2026 wiggle, same settings", wiggle(t, s_ud["freq"], 1.0, s_ud["prop"], s_ud["seed"], 0, version="2026")))
    for seed in (2, 3):
        cands.append(("2014 wiggle, seed %d" % seed, wiggle(t, s_ud["freq"], 1.0, s_ud["prop"], seed, 0, version="2014")))
    windows = []
    for s0 in range(0, n - 1, 48):
        idx = np.arange(s0, min(s0 + 48, n - 1))
        idx = idx[ok[idx]]
        if len(idx) >= 16:
            windows.append(idx[~robust_out(my[idx])])
    res["airliner_updown"] = []
    print("control: the airliner's up-down frame steps in %d windows of 48 frames, after subtracting the offset steps "
          "of zoom x %.3f px x each candidate (median of the windows' SD):" % (len(windows), gy))
    base = None
    for name, w in cands:
        step = zoom[1:] * gy * np.diff(w) + w[:-1] * gy * np.diff(zoom)
        sds = [float(np.std(my[idx] - step[idx])) for idx in windows]
        med = float(np.median(sds))
        base = med if base is None else base
        res["airliner_updown"].append(dict(candidate=name, median_sd_px=med, sd_px=sds))
        print("control:   %-30s %6.2f px  (%3.0f %% of the original)" % (name, med, 100 * med / base))
    json.dump(res, open(os.path.join(out, "control.json"), "w"), indent=1)


def step_compare(out, render):
    """Compare another render of the stabilized video (for example After Effects', made by the ae script) with this
    tool's stabilized.mp4: the shift between them in every 4th frame (phase correlation on the middle of the picture),
    whether each frame matches the same frame or a neighbor, and the gray-level difference. A render that applies the
    same offsets differs only by interpolation and encoding."""
    import cv2
    cv2.setNumThreads(1)
    ref = os.path.join(out, "stabilized.mp4")
    if not os.path.exists(ref):
        sys.exit("compare: no %s; run the step render first" % ref)
    n = END + 1
    y0, y1, x0, x1 = 120, 600, 260, 1020          # the middle of the picture, inside the largest black edges
    win = cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F)
    small_a, small_p, rows = [], [], []
    count = 0
    for k, (fa, fp) in enumerate(zip(frames_of(render, n), frames_of(ref, n))):
        count += 1
        small_a.append(cv2.resize(fa, (320, 180), interpolation=cv2.INTER_AREA))
        small_p.append(cv2.resize(fp, (320, 180), interpolation=cv2.INTER_AREA))
        if k % 4 == 0:
            ca, cp = np.ascontiguousarray(fa[y0:y1, x0:x1]), np.ascontiguousarray(fp[y0:y1, x0:x1])
            (dx, dy), resp = cv2.phaseCorrelate(cp.copy(), ca.copy(), win.copy())
            rows.append(dict(frame=k, dx=float(dx), dy=float(dy), response=float(resp), detail=float(cp.std()),
                             mean_abs_diff=float(np.mean(np.abs(fa - fp)))))
    if count < n:
        print("compare: the render has %d frames, not %d" % (count, n))
    best = []
    for k in range(count):
        c = {j: float(np.mean(np.abs(small_a[k][20:160, 65:255] - small_p[j][20:160, 65:255])))
             for j in (k - 1, k, k + 1) if 0 <= j < count}
        best.append(min(c, key=c.get) - k)
    best = np.array(best)
    good = [r for r in rows if r["detail"] > 3 and r["response"] > 0.05]
    s = np.array([np.hypot(r["dx"], r["dy"]) for r in good])
    res = dict(render=os.path.abspath(render), frames=count, frames_same=int((best == 0).sum()),
               frames_neighbor=[int(k) for k in np.where(best != 0)[0]], shift_frames=len(good),
               shift_mean_dx=float(np.mean([r["dx"] for r in good])), shift_mean_dy=float(np.mean([r["dy"] for r in good])),
               shift_median=float(np.median(s)), shift_95=float(np.percentile(s, 95)), shift_max=float(s.max()),
               mean_abs_diff_median=float(np.median([r["mean_abs_diff"] for r in rows])), rows=rows)
    json.dump(res, open(os.path.join(out, "compare.json"), "w"), indent=1)
    print("compare: %d frames; %d match the same frame of stabilized.mp4 best, %d a neighbor (%s)" % (
        count, res["frames_same"], len(res["frames_neighbor"]), ", ".join(map(str, res["frames_neighbor"][:10])) or "none"))
    print("compare: shift against stabilized.mp4 in %d frames with detail: mean (%+.3f, %+.3f) px; median %.3f px, "
          "95th percentile %.3f px, largest %.3f px" % (len(good), res["shift_mean_dx"], res["shift_mean_dy"],
                                                        res["shift_median"], res["shift_95"], res["shift_max"]))


def step_ae(out, zoom_csv=ZOOM_DATA, video=None):
    gy, gx = base_sizes()
    rows = list(csv.DictReader(open(zoom_csv)))
    frames = np.array([int(r["frame"]) for r in rows])
    zoom = np.array([float(r["zoom"]) for r in rows])
    w = wiggle_units(frames)
    ox = zoom * gx * w["left-right"]
    oy = zoom * gy * w["up-down"]
    with open(os.path.join(out, "stabilize_offsets.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["frame", "time_s", "zoom", "wiggle12_updown", "wiggle13_leftright", "offset_x_px", "offset_y_px"])
        for k in range(len(frames)):
            cw.writerow([frames[k], "%.5f" % (frames[k] / FPS_CLOCK), "%.4f" % zoom[k], "%.6f" % w["up-down"][k],
                         "%.6f" % w["left-right"][k], "%.3f" % ox[k], "%.3f" % oy[k]])
    video = os.path.abspath(video or common.VIDEO).replace("\\", "/")
    jsx = JSX % dict(video=video, n=len(frames), fps=FPS_CLOCK, ox=",".join("%.3f" % v for v in ox),
                     oy=",".join("%.3f" % v for v in oy))
    open(os.path.join(out, "stabilize_drone.jsx"), "w").write(jsx)
    print("ae: frames %d-%d: offsets x %.1f to %.1f px, y %.1f to %.1f px" % (frames[0], frames[-1], ox.min(), ox.max(), oy.min(), oy.max()))
    print("ae: wrote %s and %s" % (os.path.join(out, "stabilize_offsets.csv"), os.path.join(out, "stabilize_drone.jsx")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", nargs="?", default="all", choices=["track", "zoom", "render", "check", "figures", "ae", "compare", "control", "all"])
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "stabilize"))
    ap.add_argument("--video", default=None, help="render, check, ae: another copy of the drone video (for example the grain-free one)")
    ap.add_argument("--tag", default="", help="render, check: a suffix for the output names, for example _cleaned")
    ap.add_argument("--zoom", default=ZOOM_DATA, help="ae: the zoom curve (default data/zoom_curve.csv)")
    ap.add_argument("--read-time", type=float, default=None,
                    help="render: read the wiggles this many frames after each frame time, in place of 0.25. With 0 "
                         "the contrails are held still and the airliner is not (docs/CONTRAILS.md). Needs another --out")
    a = ap.parse_args()
    if a.read_time is not None:
        if a.step != "render":
            sys.exit("--read-time works with the render step only")
        if os.path.abspath(a.out) == os.path.abspath(os.path.join(common.ROOT, "out", "stabilize")):
            sys.exit("--read-time: give another folder with --out, so that the published offsets stay as they are")
    os.makedirs(a.out, exist_ok=True)
    if a.read_time is not None:
        step_offsets_at(a.out, a.read_time, a.zoom)
    if a.step in ("track", "zoom", "all"):
        common.check_video(common.VIDEO)
    if a.step in ("track", "all"):
        step_track(a.out)
    if a.step in ("zoom", "all"):
        step_zoom(a.out)
    if a.step in ("render", "all"):
        step_render(a.out, a.video, a.tag, a.read_time)
    if a.step in ("check", "all"):
        step_check(a.out, a.tag)
    if a.step in ("figures", "all"):
        step_figures(a.out, a.tag)
    if a.step in ("ae", "all"):
        step_ae(a.out, a.zoom, a.video)
    if a.step in ("control", "all"):
        step_control(a.out, a.zoom)
    if a.step == "compare":
        if not a.video:
            sys.exit("compare: give the other render with --video")
        step_compare(a.out, a.video)


if __name__ == "__main__":
    main()
