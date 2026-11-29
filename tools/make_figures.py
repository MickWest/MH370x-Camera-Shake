"""Make the figures of README.md from data/measured_shake.csv and the rebuilt wiggle().

  python3 tools/make_figures.py                         # writes out/figures/wiggle_fit.png and start_frames.png
  python3 tools/make_figures.py --outdir docs/figures

Needs matplotlib (python3 -m pip install matplotlib).
"""
import os
import sys
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from ae_wiggle import wiggle, B  # noqa: E402
from fit_wiggle import series, fit, N  # noqa: E402

MEAS, WIG, INK, GRAY = "#5b9bd5", "#c8372d", "#111111", "#444444"      # measured: blue; wiggle: red


def figure_fit(plt, m, path):
    z0, z1 = 96, 144                                   # the middle fifth of the clip
    raw = {"up-down": m["wing_y"], "left-right": m["nose_x"]}
    fig, ax = plt.subplots(2, 2, figsize=(15, 11.2), gridspec_kw=dict(width_ratios=[2.5, 1]))
    r_all = {}
    sizes = {}
    for row, (axis, other, title, pos) in enumerate((
            ("up-down", "left-right", "Up and down: the lower edge of the drone's wing\nagainst wiggle(12, ...) on X Rotation.", "down"),
            ("left-right", "up-down", "Left and right: the edge of the drone's nose\nagainst wiggle(13, ...) on Y Rotation.", "right"))):
        meas, model, s_own, s_oth = fit(raw[axis], series(axis, "2014"), series(other, "2014"))
        r_all[axis] = common.corr(meas, model)
        sizes[axis] = (abs(s_own), abs(s_oth))
        extra = " (240 frames)"
        if axis == "left-right":
            keep = np.ones(240, bool)
            keep[34:39] = False
            extra = " (%.2f without frames 34-38)" % common.corr(meas[keep], model[keep])
        a = ax[row, 0]
        a.axhline(0, color="#cccccc", lw=1)
        a.plot(N, meas, color=MEAS, lw=3.4, label="measured in the video (thick, blue)")
        a.plot(N, model, color=WIG, lw=1.2, label="wiggle() of After Effects, 2014 version (thin, red)")
        a.axvspan(z0, z1, color="#f2e9c8", zorder=0)
        a.text((z0 + z1) / 2, -3.9, "enlarged at right", ha="center", va="bottom", fontsize=12, color="#6b5d1e")
        a.set_xlim(0, 239)
        a.set_ylim(-4.2, 5.6)
        a.set_ylabel("shift (video px; + = %s)" % pos)
        a.set_title("%s  r = %.2f%s" % (title, r_all[axis], extra), loc="left", fontsize=15, color=INK)
        b = ax[row, 1]
        b.axhline(0, color="#cccccc", lw=1)
        b.plot(N, meas, color=MEAS, lw=3.0, marker="o", ms=9, mfc="white", mew=2.2)
        b.plot(N, model, color=WIG, lw=1.3, marker="o", ms=3.8)
        b.set_xlim(z0, z1)
        b.set_ylim(-4.2, 5.6)
        b.set_title("frames %d to %d\n(open circles = measured)" % (z0, z1), loc="left", fontsize=13, color=INK)
    ax[1, 0].annotate("frames 36 and 37: a fault of the measure (the edge finder is off\nby 7 px in a few rows); the second r leaves out frames 34 to 38", xy=(37, 2.45), xytext=(52, 4.1),
                      fontsize=12, color="#333333", arrowprops=dict(arrowstyle="->", color="#333333"))
    ax[1, 0].set_xlabel("frame of the drone video")
    ax[1, 1].set_xlabel("frame of the drone video")
    fig.suptitle("Drone video, first 10 seconds: two After Effects wiggle() expressions fit the camera shake (r = %.2f and %.2f)" % (r_all["up-down"], r_all["left-right"]),
                 x=0.01, ha="left", fontsize=18, color=INK)
    h, lab = ax[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper left", bbox_to_anchor=(0.005, 0.955), ncol=2, frameon=False, fontsize=14)
    fig.text(0.01, 0.008,
             "Red: computed from the code of After Effects CC 12.2.1 (January 2014). Upper panel: wiggle(12, ...) on X Rotation (tilts the view up and down), seed 1.\n"
             "Lower panel: wiggle(13, ...) on Y Rotation (turns it left and right), seed 2. A seed is the layer number minus 1 (so layers 2 and 3), or a seedRandom() value.\n"
             "Timeline: 23.976 frames a second, as the search found it (24 sampled 0.25 frame late fits better: r 0.997 and 0.951); video frame 0 = timeline frame 36.\n"
             "Search: 150,000 candidates (6 properties x 200 seeds x 25 frequencies x 5 frame rates), each at the start frames of one noise cycle.\n"
             "Best other start: of about 8,000 start frames more than 2 frames from frame 36, the best gives r = 0.33.  r = correlation (1 = the same shape).\n"
             "Fitted to the measurement: two sizes for each red line. Upper: %.2f px of the 12 Hz wiggle and %.2f px of the 13 Hz one. Lower: %.2f px of the 13 Hz wiggle\n"
             "and %.2f px of the 12 Hz one. Removed from the measurement first: a slow drift (a parabola for each panel)."
             % (sizes["up-down"] + sizes["left-right"]), fontsize=12.5, color="#333333", va="bottom", linespacing=1.4)
    fig.tight_layout(rect=(0, 0.165, 1, 0.915))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def figure_starts(plt, m, path):
    raw = {"up-down": m["wing_y"], "left-right": m["nose_x"]}
    fig, ax = plt.subplots(1, 3, figsize=(15, 6.8), gridspec_kw=dict(width_ratios=[1.25, 1.25, 0.9]))
    fig.subplots_adjust(left=0.065, right=0.985, top=0.80, bottom=0.31, wspace=0.24)
    for a, axis, name in ((ax[0], "up-down", "Up and down, wiggle(12, ...)"), (ax[1], "left-right", "Left and right, wiggle(13, ...)")):
        s = common.SETTINGS[axis]
        period = int(np.floor(B * common.FPS / s["freq"]))
        long = wiggle(np.arange(period + 240) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")
        mm = common.flat(raw[axis])
        r = np.abs(np.array([common.corr(mm, long[k:k + 240]) for k in range(period)]))
        far = r[np.abs(np.arange(period) - common.START) > 2]
        a.plot(np.arange(period), r, color=GRAY, lw=0.6)
        a.plot([common.START], [r[common.START]], "o", color=WIG, ms=9)
        ins = a.inset_axes([0.30, 0.60, 0.66, 0.33])    # a close-up: at full width the one high value lies on the axis line
        ins.plot(np.arange(81), r[:81], color=GRAY, lw=1.2, marker="o", ms=3)
        ins.plot([common.START], [r[common.START]], "o", color=WIG, ms=9)
        ins.set_xlim(0, 80)
        ins.set_ylim(0, 1.08)
        ins.set_xticks([0, 20, 36, 60, 80])
        ins.tick_params(labelsize=11)
        ins.set_title("close-up: start frames 0 to 80", loc="left", fontsize=12.5, color=INK)
        ins.annotate("start frame 36:\nr = %.2f" % r[common.START], xy=(common.START, r[common.START]), xytext=(47, 0.72),
                     fontsize=13, color=INK, va="center", arrowprops=dict(arrowstyle="-", color="#888888"))
        a.annotate("", xy=(period * 0.30, 0.86), xytext=(common.START, r[common.START]), arrowprops=dict(arrowstyle="-", color="#888888", lw=0.8))
        a.text(period * 0.98, far.max() + 0.015, "largest of the %d start frames\nmore than 2 from frame 36: %.2f" % (len(far), far.max()), fontsize=12, color=INK, ha="right", va="bottom")
        a.set_ylim(0, 1.05)
        a.set_xlim(-period * 0.035, period)
        a.set_xlabel("start frame of the timeline that is tried")
        a.set_title(name, loc="left", fontsize=15, color=INK)
    ax[0].set_ylabel("fit of the wiggle (r, sign left out)")
    b = ax[2]
    vals = []
    for version in ("2014", "2026"):
        for axis, other in (("up-down", "left-right"), ("left-right", "up-down")):
            meas, model, _, _ = fit(raw[axis], series(axis, version), series(other, version))
            vals.append(common.corr(meas, model))
    x = [0, 1, 2.6, 3.6]
    b.bar(x, vals, width=0.8, color=[WIG, WIG, "#d6a23c", "#d6a23c"])
    for xi, v in zip(x, vals):
        b.text(xi, v + 0.02, "%.2f" % v, ha="center", va="bottom", fontsize=13, color=INK)
    b.set_xticks(x)
    b.set_xticklabels(["up-\ndown", "left-\nright", "up-\ndown", "left-\nright"], fontsize=12)
    b.text(0.22, -0.30, "noise of 2014\n(CC 12.2.1)", ha="center", va="top", fontsize=13, color=INK, transform=b.transAxes)
    b.text(0.80, -0.30, "noise of 2026", ha="center", va="top", fontsize=13, color=INK, transform=b.transAxes)
    b.set_ylim(0, 1.05)
    b.set_title("The same settings,\ntwo versions of the program", loc="left", fontsize=15, color=INK)
    fig.suptitle("In one cycle of the noise only start frame 36 fits, and the 2014 noise fits far better than the 2026 noise", x=0.01, y=0.97, ha="left", fontsize=18, color=INK)
    fig.text(0.01, 0.01, "Left and middle: the measured shake of frames 0-239 at each start frame of one noise cycle (2014 noise; the sampled frames do not repeat exactly after it).\n"
                         "Each direction is compared with its own wiggle alone there (0.98 and 0.91 at start frame 36). Start frames 35 and 37 are neighbors of 36 and score 0.3 to 0.4.\n"
                         "Right: r of the fit with both wiggles together (0.99 and 0.94), for the noise table of each of the two versions that were read. r = correlation (1 = the same shape).",
             fontsize=12.5, color="#333333", va="bottom", linespacing=1.4)
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--outdir", default=os.path.join(common.ROOT, "out", "figures"))
    ap.add_argument("--measured", default=common.MEASURED)
    a = ap.parse_args()
    try:
        import matplotlib
    except ImportError:
        sys.exit("matplotlib is missing: python3 -m pip install matplotlib")
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 15, "axes.spines.top": False, "axes.spines.right": False})
    os.makedirs(a.outdir, exist_ok=True)
    m = common.read_measured(a.measured)
    for name, fn in (("wiggle_fit.png", figure_fit), ("start_frames.png", figure_starts)):
        fn(plt, m, os.path.join(a.outdir, name))
        print("wrote %s" % os.path.join(a.outdir, name))


if __name__ == "__main__":
    main()
