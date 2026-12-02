"""Validate each search winner with its own clock, without forcing shared fps.

This is a single-template control, not a global search of two-template models.
It addresses the different discovery clocks of the modern search's winners.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from legacy_wiggle import wiggle

HERE = Path(__file__).resolve().parent


def main():
    motion_path = HERE / "results/motion.tsv"
    table = np.genfromtxt(motion_path, delimiter="\t", names=True)
    output = dict(source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  motion_sha256=hashlib.sha256(motion_path.read_bytes()).hexdigest(),
                  scope="Each broad-search winning template retains its own discovery fps and offset; phase/gain/drift are refitted on training only. Not a global two-template alternative search.",
                  results={})
    for version in ("2014", "2026"):
        discovery = json.loads((HERE / f"results/recovery_{version}.json").read_text())
        for axis, settings in zip(("x", "y"), discovery["settings"]):
            raw = np.diff(table[axis])
            best = None
            for phase in np.linspace(-.5, .5, 101):
                template = wiggle((np.arange(240) + settings["offset"] + phase) / settings["fps"],
                                  settings["frequency"], prop=settings["prop"], seed=settings["seed"],
                                  dim=settings["dim"], version=version)
                design = np.column_stack([np.diff(template), np.ones(239), (np.arange(239)+.5)/240])
                coefficients = np.linalg.lstsq(design[:119], raw[:119], rcond=None)[0]
                prediction = design @ coefficients
                loss = float(np.mean((prediction[:119] - raw[:119])**2))
                if best is not None and loss >= best["training_step_mse"]:
                    continue
                best = dict(settings=settings, phase=float(phase), training_step_mse=loss,
                            coefficients=coefficients.tolist())
                for label, segment in (("train", slice(0, 119)), ("validation", slice(120, 239))):
                    measured = raw[segment] - design[segment, 1:] @ coefficients[1:]
                    model = design[segment, 0] * coefficients[0]
                    best[label + "_r"] = float(np.corrcoef(measured, model)[0, 1])
                    best[label + "_rmse_pixels"] = float(np.sqrt(np.mean((prediction[segment] - raw[segment])**2)))
            output["results"][version + "_" + axis] = best
    (HERE / "results/own_clock_controls.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
