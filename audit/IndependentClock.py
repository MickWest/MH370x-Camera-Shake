"""Compare two clocks on an independently tracked CSV with columns frame,wing,nose.

Train the two gains, intercept and one timing offset on differences wholly
inside frames 0–119. Evaluate wholly later inter-frame movements unchanged.
Usage: python -B IndependentClock.py REPO TRACKS.csv
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize_scalar


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("tracks", type=Path)
    ap.add_argument("--version", choices=("2014", "2026"), default="2014")
    args = ap.parse_args()
    sys.path.insert(0, str(args.repo.resolve() / "tools"))
    from ae_wiggle import wiggle

    rows = np.genfromtxt(args.tracks, delimiter=",", names=True)[:240]
    steps = np.diff(np.column_stack([rows["wing"], rows["nose"]]), axis=0)
    valid = np.isfinite(steps).all(axis=1)
    train = valid & (np.arange(len(steps)) < 119)
    test = valid & (np.arange(len(steps)) >= 120)
    variance = steps[train].var(axis=0)
    results = []
    for rate in [24000 / 1001, 24]:
        def errors(phase):
            times = (np.arange(len(rows)) + 36 + phase) / rate
            waves = np.column_stack([wiggle(times, 12, prop=10, seed=1, version=args.version),
                                     wiggle(times, 13, prop=11, seed=2, version=args.version)])
            a = np.column_stack([np.ones(len(steps)), np.diff(waves, axis=0)])
            gains = np.linalg.lstsq(a[train], steps[train], rcond=None)[0]
            return (a @ gains - steps)**2
        solution = minimize_scalar(lambda phase: (errors(phase)[train].mean(axis=0) / variance).mean(),
                                   bounds=(-0.5, 0.6), method="bounded")
        rms = np.sqrt(errors(solution.x)[test].mean(axis=0))
        results.append(dict(version=args.version, fps=rate, phase=solution.x, n_train=int(train.sum()), n_test=int(test.sum()),
                            heldout_rms_px=rms.tolist()))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
