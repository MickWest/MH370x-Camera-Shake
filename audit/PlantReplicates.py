"""Repeat the published Position injection with independent realizations of the contaminating motion.

Usage: python -B audit/PlantReplicates.py --out /tmp/new-directory
Uses the published 2014 Position search (40 seeds, 25 frequencies, five rates).
"""
import argparse
import csv
from contextlib import redirect_stdout
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--share", type=float, default=0.75)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.repo / "tools"))
    import search_wiggle as search

    rng = np.random.default_rng
    winners = []
    for trial in range(args.trials):
        # Preserve the repository's original realization at seed 5 for direct comparison.
        data_path = args.out / f"trial_{trial}.csv"
        log = args.out / f"trial_{trial}.txt"
        argv = ["search_wiggle", "--plant", "--seeds", "1-40", "--plant-share", str(args.share),
                "--out", str(data_path)]
        with patch.object(sys, "argv", argv), patch.object(np.random, "default_rng", lambda seed: rng(trial)):
            with log.open("x") as stream, redirect_stdout(stream):
                search.main()  # Losing a plant is an expected result, and its table is still valid.
        with data_path.open() as stream:
            rows = list(csv.DictReader(stream))
        result = []
        for axis, component in [("updown", 1), ("leftright", 0)]:
            best = max(rows, key=lambda row: abs(float(row["r_" + axis])))
            correct = (best["property"] == "position" and int(best["seed"]) == 7 and
                       float(best["freq"]) == 12 and float(best["fps"]) == 24 and
                       int(best["part"]) == component and int(best["start_" + axis]) == 4153)
            result.append(correct)
        winners.append(result)
        print(f"noise seed {trial}: recovered up/down, left/right {result}", flush=True)
    print("Number recovered in", args.trials, "trials:", np.sum(winners, axis=0).tolist(),
          "both", sum(all(row) for row in winners))


if __name__ == "__main__":
    main()
