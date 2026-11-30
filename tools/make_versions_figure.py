"""The figure of docs/REVERSE_ENGINEERING.md: the measured shake of the drone video beside wiggle() of the 2014 and of
the 2026 version, at the settings found in the video.

Uses only the public repository: tools/ae_wiggle.py, tools/fit_wiggle.py (series, fit) and data/measured_shake.csv.
The fit is the repository's own: measured = a x (own wiggle) + b x (other wiggle) + a parabola, by least squares,
for each version on its own. Nothing is tuned for the figure.

  python3 tools/make_versions_figure.py                            # writes out/figures/re_versions.png
  python3 tools/make_versions_figure.py --out docs/figures/re_versions.png

Needs matplotlib (python3 -m pip install matplotlib).

Colors: measured blue, 2014 red (as the repository's figures), 2026 amber (checked with the dataviz palette validator:
all three pass the CVD and normal-vision checks; blue and amber are below 3:1 contrast on white, so every line is
named in its panel title and the legend).
"""
import os
import sys
import argparse
import numpy as np

ap = argparse.ArgumentParser()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap.add_argument("--repo", default=ROOT, help="the repository root (default: the one that holds this tool)")
ap.add_argument("--out", default=os.path.join(ROOT, "out", "figures", "re_versions.png"))
args = ap.parse_args()
sys.path.insert(0, os.path.join(args.repo, "tools"))
import common  # noqa: E402
from fit_wiggle import series, fit, N  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

MEAS, V14, V26, INK, SUB, GRID = "#5b9bd5", "#c8372d", "#d98a00", "#111111", "#333333", "#d9d9d9"
m = common.read_measured()
raw = {"up-down": m["wing_y"], "left-right": m["nose_x"]}
other = {"up-down": "left-right", "left-right": "up-down"}
rows = (("up-down", "Up and down (wing edge): wiggle(12, ...) on X Rotation, seed 1"),
        ("left-right", "Left and right (nose edge): wiggle(13, ...) on Y Rotation, seed 2"))
cols = (("2014", V14, "noise of After Effects CC 12.2.1 (2014)"), ("2026", V26, "noise of After Effects 2025 and 2026"))

fig, ax = plt.subplots(2, 2, figsize=(15, 10.2), sharex=True, sharey=True)
res = {}
for i, (axis, rtitle) in enumerate(rows):
    for j, (ver, col, label) in enumerate(cols):
        meas, model, s_own, s_oth = fit(raw[axis], series(axis, ver), series(other[axis], ver))
        r = common.corr(meas, model)
        res[(axis, ver)] = (r, s_own, s_oth)
        a = ax[i, j]
        a.axhline(0, color=GRID, lw=1, zorder=0)
        a.plot(N, meas, color=MEAS, lw=2.8, label="measured in the video (thick, blue)")
        a.plot(N, model, color=col, lw=1.4, label="wiggle(), %s (thin)" % label)
        a.set_xlim(0, 239)
        a.set_ylim(-4.2, 4.6)
        a.grid(False)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.tick_params(colors=SUB, labelsize=11)
        a.set_title("%s version: r = %.2f" % (ver, r), loc="left", fontsize=15, color=INK)
        if j == 0:
            a.set_ylabel("%s\nshift (video px)" % axis, fontsize=13, color=INK)
        if i == 1:
            a.set_xlabel("frame of the drone video", fontsize=13, color=INK)
    ax[i, 0].text(0.0, 1.17, rtitle, transform=ax[i, 0].transAxes, fontsize=14.5, color=INK, fontweight="bold")
h1, l1 = ax[0, 0].get_legend_handles_labels()
h2, l2 = ax[0, 1].get_legend_handles_labels()
fig.legend([h1[0], h1[1], h2[1]], [l1[0], "wiggle(), 2014 version (thin, red)", "wiggle(), 2026 version (thin, amber)"],
           loc="upper left", bbox_to_anchor=(0.01, 0.948), ncol=3, frameon=False, fontsize=13)
fig.suptitle("The same settings, two versions of the noise: only the 2014 noise follows the shake",
             x=0.01, ha="left", fontsize=18, color=INK)
fig.text(0.01, 0.01,
         "Settings: 23.976 frames a second, video frame 0 = timeline frame 36; the same in all four panels. Each panel is the repository's fit "
         "(tools/fit_wiggle.py):\nmeasured = a x (this wiggle) + b x (the other axis's wiggle) + a slow drift (a parabola, removed from the blue line). "
         "a and b, with their signs, are fitted for each version\non its own, so a negative r of one wiggle alone does not matter; the size and the "
         "sign of a wiggle's effect on the picture depend on the camera rig.\nr = correlation of the blue and the colored line (1 = the same shape). "
         "The spike at frames 36-37 (left-right) is a fault of the measurement, not of the shake (README).\n"
         "Made with tools/ae_wiggle.py, tools/fit_wiggle.py and data/measured_shake.csv of this repository.",
         fontsize=11.5, color=SUB, va="bottom", linespacing=1.45)
fig.subplots_adjust(left=0.075, right=0.985, top=0.81, bottom=0.215, hspace=0.62, wspace=0.07)
os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
fig.savefig(args.out, dpi=110)
for k, v in res.items():
    print("%-10s %s: r %.4f, size of own wiggle %+.3f px, of the other %+.3f px" % (k[0], k[1], v[0], v[1], v[2]))
print("wrote", args.out)
