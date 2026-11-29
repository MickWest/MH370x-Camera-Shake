"""Plot timing drift and frozen prediction errors from the numerical audit records."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().parent / "results")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    def read(name):
        return json.loads((args.results / name).read_text())

    quarters = [row for row in read("ClockProfile.json") if row["nose_column"] == "nose_x"
                and row["frames"][1] - row["frames"][0] == 59]
    heldout = [row for row in read("ShutterAudit.json")["nose_x"]
               if row.get("trained_parameters") == "center"]
    data = [[row["test"]["rms_px"] for row in heldout]]
    for track in ("DroneClock.json", "VimeoClock.json"):
        data.append([row["heldout_rms_px"] for row in read(track)])
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.2, 4.6), layout="constrained")
    colors = ("#ab572e", "#225675")
    styles = ("--", "-")
    markers = ("s", "o")
    labels = ("24000/1001 fps", "24 fps")
    for j in range(2):
        series = [row["each_fps_with_phase_fitted"][j]["phase_frames"] for row in quarters]
        a.plot(range(4), series, marker=markers[j], ls=styles[j], color=colors[j], label=labels[j])
    a.set(xticks=range(4), xticklabels=["0–59", "60–119", "120–179", "180–239"],
          ylim=(-.035, .32), ylabel="Best sampling offset (frames)", xlabel="Video frames",
          title="Timing offset in four successive blocks")
    a.legend(loc="lower left", frameon=False)
    y = np.array([5.2, 4.4, 3.2, 2.4, 1.2, .4])
    flat = np.asarray(data).transpose(0, 2, 1).reshape(6, 2)
    for yi, pair in zip(y, flat):
        b.plot(pair, [yi, yi], color="#aab2b6", lw=1.5)
    for j in range(2):
        b.scatter(flat[:,j], y, s=44, marker=markers[j], color=colors[j], zorder=3)
    b.set(yticks=y, yticklabels=["Published wing", "Published nose", "New wing", "New nose",
                                  "Vimeo wing", "Vimeo nose"],
          xlim=(.04,.29), ylim=(-.1,5.8), xlabel="RMS error in later frame-to-frame motion (pixels)",
          title="Prediction on frames 120–239")
    a.grid(axis="y", alpha=.22)
    b.grid(axis="x", alpha=.22)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(args.out, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
