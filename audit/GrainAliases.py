"""Score the grain at the timing aliases found by the independent shake search.

Use --grain-repo PATH to the public MH370-Noise-Generator repository.
Output is JSON on stdout. Geometry and seed are fixed at the published values.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--grain-repo", type=Path, required=True)
    ap.add_argument("--video", type=Path, default=Path(__file__).resolve().parents[1] / "videos/drone.mp4")
    args = ap.parse_args()
    sys.path.insert(0, str(args.grain_repo.resolve() / "tools"))
    from drone_test import CROP, predicted, residuals

    frames = [74, 204, 994]
    obs = residuals(str(args.video), frames)
    result = {}
    for f in frames:
        target = obs[f][100:200].ravel().astype(float)
        target -= target.mean()
        scores = {}
        for offset in (35, 36, 37, 49139, 75579, 98242, 98340):
            channels, m = predicted(f + offset, 0, (100, 200), sigma=1.2)
            candidates = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    design = channels[:, m+dy:m+dy+100, m+dx:m+dx+CROP[2]].reshape(3, -1).T.astype(float)
                    design -= design.mean(axis=0)
                    fit = design @ np.linalg.lstsq(design, target, rcond=None)[0]
                    candidates.append(np.corrcoef(target, fit)[0, 1])
            scores[offset] = max(candidates)
        result[f] = scores
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
