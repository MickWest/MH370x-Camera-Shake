"""The figures of docs/AFTER_EFFECTS_3D_2014.md: what 3D graphics After Effects could make in 2014.

  python3 tools/make_3d_figures.py                          # all three figures, into out/figures/
  python3 tools/make_3d_figures.py --outdir docs/figures    # where the page reads them
  python3 tools/make_3d_figures.py camera                   # one figure: camera, timeline or frames

camera    ae3d_camera_zoom_shake.png: why a wiggle on a 3D camera's rotation moves the picture by more pixels when
          the camera zooms in, beside the measured pixel size of the drone video's wiggle (data/zoom_curve.csv,
          made by tools/stabilize.py, step zoom).
timeline  ae3d_timeline.png: versions of After Effects and its 3D tools, 2011-2014, against the dates of the two
          videos. The dates are typed in below, each from a source that docs/AFTER_EFFECTS_3D_2014.md cites.
frames    ae3d_drone_frames.png: three frames of videos/drone.mp4 (needs FFmpeg 5.1 or later).
"""
import argparse
import csv
import datetime as dt
import os
import subprocess

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZOOM = os.path.join(ROOT, "data", "zoom_curve.csv")
VIDEO = os.path.join(ROOT, "videos", "drone.mp4")
TEXT, MUTED = "#222222", "#555555"


def camera(outdir):
    fig = plt.figure(figsize=(14, 6.6))
    fig.text(0.02, 0.955, "A shake on a 3D camera's rotation moves the picture by more pixels when the camera zooms in",
             fontsize=14, fontweight="bold", color=TEXT, va="top")
    fig.text(0.02, 0.905, "In After Effects a camera's Zoom is the distance, in pixels, from the camera to the plane of the picture. "
             "A small turn of the camera by an\nangle a moves the picture by about Zoom x tan(a) pixels, so the same wiggle on X "
             "or Y Rotation gives a pixel shake in proportion to the camera's Zoom.", fontsize=10.5, color=MUTED, va="top")
    ax = fig.add_axes([0.02, 0.08, 0.46, 0.72])
    ax.set_xlim(-0.5, 11.5); ax.set_ylim(-3.6, 3.6); ax.axis("off"); ax.set_aspect("equal")
    a = np.radians(9)
    ax.plot([0, 9.0], [0, 9.0 * np.tan(a)], color="#1f5fb0", lw=1.6)
    ax.plot([0, 9.0], [0, 0], color="#888888", lw=1, ls=(0, (4, 3)))
    for Z, col, lab, xl in ((4.0, "#7fa9dc", "Zoom = Z", "Z x tan(a)"), (9.0, "#1f5fb0", "Zoom = 2.25 Z", "2.25 Z x tan(a)")):
        ax.plot([Z, Z], [-3.0, 3.0], color=col, lw=3)
        ax.text(Z, -3.4, lab, ha="center", fontsize=10.5, color=col)
        ax.annotate("", xy=(Z - 0.3, Z * np.tan(a)), xytext=(Z - 0.3, 0), arrowprops=dict(arrowstyle="<->", color=col, lw=1.4))
        ax.text(Z - 0.45, Z * np.tan(a) / 2 - 0.15, xl, fontsize=10, color=col, va="center", ha="right")
    ax.add_patch(Arc((0, 0), 3.0, 3.0, theta1=0, theta2=9, color=TEXT, lw=1.2))
    ax.text(1.65, 0.1, "a", fontsize=12, color=TEXT)
    ax.plot(0, 0, "o", color=TEXT, ms=8)
    ax.text(0, -0.5, "camera", ha="center", fontsize=10.5, color=TEXT)
    ax.text(6.5, 3.25, "plane of the picture, at the camera's Zoom distance", ha="center", fontsize=10, color=MUTED)
    bx = fig.add_axes([0.56, 0.22, 0.42, 0.56])
    with open(ZOOM) as fh:
        rows = list(csv.DictReader(fh))
    z = np.array([float(r["zoom"]) for r in rows])
    meas = np.array([r["source"] != "interpolated" for r in rows])
    f = np.arange(len(z))
    bx.plot(f, z, color="#bbbbbb", lw=1.2, label="interpolated")
    bx.plot(np.where(meas, f, np.nan), np.where(meas, z, np.nan), color="#1f5fb0", lw=1.8,
            label="measured (wide shot, airliner, wing tip)")
    bx.set_yscale("log"); bx.set_yticks([1, 3, 10, 30]); bx.set_yticklabels(["1", "3", "10", "30"])
    bx.set_xlabel("video frame (24 frames a second)", fontsize=10)
    bx.set_ylabel("pixel size of the shake,\nrelative to the wide shot", fontsize=10)
    bx.grid(color="#e6e6e6", lw=0.6)
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    bx.legend(frameon=False, fontsize=9.5, loc="upper left")
    bx.set_title("The drone video: the wiggle's pixel size grows up to about 40 times", fontsize=11, loc="left", color=TEXT)
    fig.text(0.56, 0.03, "From the stabilization (docs/STABILIZE.md, data/zoom_curve.csv).\nA camera shake under a zooming 3D "
             "camera gives this; so does a shaken\npicture that is enlarged afterwards. A shake added at one pixel size does not.",
             fontsize=9.5, color=MUTED)
    path = os.path.join(outdir, "ae3d_camera_zoom_shake.png")
    fig.savefig(path, dpi=110, facecolor="white")
    print("wrote", path)


def timeline(outdir):
    D = dt.date.fromisoformat
    rows = [  # (row, date, label, approximate date?, side +1 above / -1 below, horizontal alignment)
        ("After Effects", "2011-04-11", "CS5.5: camera depth of field,\nlens blur, stereo 3D rig", True, 1, "center"),
        ("After Effects", "2012-05-07", "CS6: ray-traced 3D, extruded text\nand shapes, 3D Camera Tracker", False, 1, "center"),
        ("After Effects", "2013-06-17", "CC 12.0: CINEMA 4D Lite R14\nand CINEWARE", True, 1, "center"),
        ("After Effects", "2013-12-13", "CC 12.2", False, -1, "center"),
        ("After Effects", "2014-02-13", "CC 12.2.1\n(signed 28 Jan)", False, 1, "right"),
        ("After Effects", "2014-06-18", "CC 2014 (13.0):\nwiggle() noise changed", False, -1, "left"),
        ("After Effects", "2014-10-10", "CC 2014.1:\nCINEWARE 2,\nC4D Lite R16", True, 1, "center"),
        ("Video Copilot", "2012-07-10", "Element 3D 1.0 and\nsix model packs", False, 1, "center"),
        ("Video Copilot", "2013-03-26", "Element 3D 1.6", False, -1, "center"),
        ("Video Copilot", "2013-10-08", "JetStrike: jets, incl. \"Airliner\"\nand \"Jumbo Jet\"; Flight Kit", False, 1, "center"),
        ("Video Copilot", "2014-12-03", "Element 3D 2.0", False, -1, "center"),
        ("Others", "2012-07-31", "Trapcode Suite 12:\nParticular 2, Form 2, Mir", False, 1, "right"),
        ("Others", "2012-09-15", "Plexus 2", True, -1, "left"),
        ("Others", "2013-12-10", "3D Invigorator Pro 7", True, 1, "center"),
        ("Others", "2014-04-07", "Boris BCC 9", False, -1, "right"),
        ("Models", "2013-02-14", "TurboSquid: Boeing 777\nmodels (OBJ, C4D)", False, 1, "center"),
    ]
    order = ["After Effects", "Video Copilot", "Others", "Models"]
    cols = {"After Effects": "#1f5fb0", "Video Copilot": "#c45a00", "Others": "#5a6b7d", "Models": "#2e7d32"}
    fig, ax = plt.subplots(figsize=(15, 8.4))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.84, bottom=0.07)
    gap = 2.2
    for k, name in enumerate(order):
        y = (len(order) - 1 - k) * gap
        ax.axhline(y, color="#e4e4e4", lw=1, zorder=0)
        for (_, d, lab, approx, side, ha) in [r for r in rows if r[0] == name]:
            off = 0.5 * side
            ax.plot(D(d), y, "o", color=cols[name], ms=8, mfc="white" if approx else cols[name], mew=2, zorder=3)
            ax.plot([D(d), D(d)], [y, y + off * 0.7], color=cols[name], lw=0.8)
            ax.text(D(d), y + off, lab, ha=ha, va="bottom" if side > 0 else "top", fontsize=8.8, color=TEXT)
    top = (len(order) - 1) * gap
    for d, lab, ha in (("2014-05-19", "satellite video\n19 May 2014", "right"), ("2014-06-12", "drone video\n12 Jun 2014", "left")):
        ax.axvline(D(d), color="#b00020", lw=1.4, ls=(0, (4, 3)), zorder=1)
        ax.text(D(d), top + 1.45, lab, ha=ha, va="bottom", fontsize=9.5, color="#b00020", fontweight="bold")
    ax.set_yticks([(len(order) - 1 - k) * gap for k in range(len(order))]); ax.set_yticklabels(order, fontsize=10.5)
    ax.set_ylim(-1.3, top + 2.1)
    ax.set_xlim(D("2011-01-01"), D("2015-03-01"))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.text(0.01, 0.955, "3D tools for After Effects, 2011-2014, and the dates of the two videos", fontsize=14,
             fontweight="bold", color=TEXT, va="top")
    fig.text(0.01, 0.91, "Filled dot: date from a dated source. Open dot: month known, day approximate. Everything left of the red "
             "lines existed when the videos were posted.", fontsize=10, color=MUTED, va="top")
    path = os.path.join(outdir, "ae3d_timeline.png")
    fig.savefig(path, dpi=110, facecolor="white")
    print("wrote", path)


def frames(outdir):
    """Three frames of the drone video: the wide shot, a zoomed view, the close view."""
    want = (100, 620, 1110)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", VIDEO, "-pix_fmt", "rgb24", "-fps_mode", "passthrough",
                          "-frames:v", str(max(want) + 1), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    got = {}
    for i in range(max(want) + 1):
        b = p.stdout.read(1280 * 720 * 3)
        if len(b) < 1280 * 720 * 3:
            raise SystemExit("frames: the video ended at frame %d" % i)
        if i in want:
            got[i] = np.frombuffer(b, np.uint8).reshape(720, 1280, 3)[:, 160:1120]
    p.stdout.close(); p.wait()
    with open(ZOOM) as fh:
        zoom = [float(r["zoom"]) for r in csv.DictReader(fh)]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.02, wspace=0.03)
    for ax, i in zip(axs, want):
        ax.imshow(got[i]); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title("frame %d (%.1f s): shake size x %.0f" % (i, i / 24, zoom[i]), fontsize=11)
    fig.suptitle("The drone video at three magnifications (picture area; the pixel size of the wiggle grows with it)",
                 x=0.01, ha="left", fontsize=13, fontweight="bold")
    path = os.path.join(outdir, "ae3d_drone_frames.png")
    fig.savefig(path, dpi=100, facecolor="white")
    print("wrote", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("which", nargs="?", default="all", choices=["all", "camera", "timeline", "frames"])
    ap.add_argument("--outdir", default=os.path.join(ROOT, "out", "figures"))
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    for name, fn in (("camera", camera), ("timeline", timeline), ("frames", frames)):
        if args.which in ("all", name):
            fn(args.outdir)
