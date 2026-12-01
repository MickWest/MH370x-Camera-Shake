"""Render the independently measured validation and finite null experiment."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
HERE = Path(__file__).resolve().parents[1] / "audit/replication_20261201"
sys.path.insert(0, str(HERE))
from legacy_wiggle import wiggle
RESULTS = HERE / "results"


def main():
    fit = json.loads((RESULTS / "recovery_2014.json").read_text())
    chance = json.loads((RESULTS / "chance_reprojected.json").read_text())
    measured = np.genfromtxt(RESULTS / "motion.tsv", delimiter="\t", names=True)
    steps = np.diff(np.column_stack([measured["x"], measured["y"]]), axis=0)
    models = np.column_stack([wiggle((np.arange(240) + item["offset"] + fit["phase_frames"]) / fit["fps"],
                                     item["frequency"], prop=item["prop"], seed=item["seed"], dim=item["dim"])
                              for item in fit["settings"]])
    design = np.column_stack([np.diff(models, axis=0), np.ones(239), (np.arange(239)+.5)/240])
    coefficients = np.array(fit["coefficients"])
    observed = steps - design[:, 2:] @ coefficients[2:]
    predicted = design[:, :2] @ coefficients[:2]
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(3, 1, figsize=(11, 9), gridspec_kw={"height_ratios": [1, 1, .9]})
    for axis, name in enumerate(("x", "y")):
        ax = axes[axis]
        for segment in (slice(0, 119), slice(120, 239)):
            frames = np.arange(1, 240)[segment]
            ax.plot(frames, observed[segment, axis], color="#1573a6", lw=1.2,
                    label="New edge measurements" if segment.start == 0 else None)
            ax.plot(frames, predicted[segment, axis], color="#db5c28", lw=1,
                    label="Reconstructed legacy wiggles" if segment.start == 0 else None)
        ax.axvspan(120, 239, color="#4c9c81", alpha=.09)
        ax.axvline(119.5, color="#657078", ls="--", lw=.8)
        score = fit["axes"][name]
        ax.set_title(f"{name.upper()} edge observable: validation r = {score['validation_r']:.3f}; step RMS = {score['validation_step_rmse_pixels']:.3f} px", loc="left")
        ax.set(xlim=(0, 240), ylabel="Frame step (pixels)")
        ax.grid(alpha=.15)
    axes[0].legend(loc="upper right", fontsize=9, ncols=2)
    axes[1].set_xlabel("Video frame (training 0–119; shaded validation 120–239, no refit)")
    null = np.genfromtxt(RESULTS / "chance_reprojected.tsv", delimiter="\t", names=True)
    joint = chance["calibration"]["joint"]
    axes[2].hist(null["joint_min"], bins=28, color="#6f92a4", edgecolor="white", label="999 joint-phase controls")
    axes[2].axvline(joint["observed"], color="#db5c28", lw=2, label=f"Observed {joint['observed']:.3f}")
    axes[2].set(xlabel="Smaller of the two maximized absolute correlations", ylabel="Control count", xlim=(0, 1))
    axes[2].set_title("Restricted 61,440-template search: 0 of 999 controls as high as observed", loc="left")
    axes[2].legend(fontsize=9)
    fig.suptitle("Independent camera-shake replication — first 240 frames", fontsize=16, fontweight="bold", x=.08, ha="left")
    fig.text(.08, .015, "Mixed edge observables; gains/drift fitted on training only. Conditional phase-null reference test, not authenticity odds.", fontsize=9, color="#4a5157")
    fig.tight_layout(rect=(.02, .035, 1, .95), h_pad=1.8)
    fig.savefig(RESULTS / "replication.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
