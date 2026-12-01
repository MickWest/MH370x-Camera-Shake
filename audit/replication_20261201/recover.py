"""Recover legacy wiggle settings from newly tracked frames, then predict held-out motion.

Discovery uses frames 0..119 only. The search includes all integer start
frames in one continuous noise cycle; it does not cover arbitrary seeds,
fractional frequencies, every property, or every subframe start time.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import correlate

from legacy_wiggle import wiggle

HERE = Path(__file__).resolve().parent
FREQUENCIES = (2, 2.5, 3, 4, 5, 6, 7, 7.5, 8, 9, 10, 11, 12, 12.5, 13, 14, 15, 16, 17, 18, 20, 22, 24, 25, 30)
RATES = (24000 / 1001, 24., 25., 30000 / 1001, 30.)
PROPERTIES = (3, 4, 5, 10, 11, 12, 28)  # Includes Position as a competing property.
MEASURED = None


def remove_drift(values):
    grid = np.linspace(-1, 1, len(values))
    q, _ = np.linalg.qr(np.column_stack([np.ones(len(values)), grid, grid**2]))
    return values - q @ (q.T @ values), q


def sliding_scores(long, target):
    """Pearson correlation after projecting the same quadratic drift from both."""
    flat, q = remove_drift(target)
    length = len(target)
    sums = np.r_[0., np.cumsum(long**2)]
    energy = sums[length:] - sums[:-length]
    for column in q.T:
        energy -= correlate(long, column, mode="valid", method="fft")**2
    numerator = correlate(long, flat, mode="valid", method="fft")
    return numerator / np.sqrt(np.maximum(energy, 1e-20) * (flat @ flat))


def initialize(data):
    global MEASURED
    MEASURED = data


def search_one(candidate):
    frequency, prop, seed, fps, version = candidate
    starts = int(np.floor(4096 * fps / frequency))
    times = np.arange(starts + len(MEASURED) - 1) / fps
    winners = []
    for dim in (0, 1):
        long = wiggle(times, frequency, prop=prop, seed=seed, version=version, dim=dim)
        for axis, target in enumerate(MEASURED.T):
            scores = sliding_scores(long, target)[:starts]
            best = int(np.argmax(np.abs(scores)))
            winners.append(dict(axis=("x", "y")[axis], frequency=frequency, prop=prop,
                                seed=seed, fps=fps, dim=dim, offset=best,
                                correlation=float(scores[best]), starts=starts, version=version))
    return winners


def evaluate_pair(data, settings, version, fps, phase):
    frames = np.arange(len(data))
    model = np.column_stack([wiggle((frames + item["offset"] + phase) / fps,
                                   item["frequency"], prop=item["prop"], seed=item["seed"],
                                   dim=item["dim"], version=version) for item in settings])
    # Fit first differences inside the training half. The two nuisance terms
    # represent a quadratic slow trend in levels, and are frozen for validation.
    steps = np.diff(data, axis=0)
    times = (np.arange(len(data) - 1) + .5) / len(data)
    design = np.column_stack([np.diff(model, axis=0), np.ones(len(steps)), times])
    coefficients = np.linalg.lstsq(design[:119], steps[:119], rcond=None)[0]
    predicted = design @ coefficients
    train_mse = float(np.mean((predicted[:119] - steps[:119])**2))
    output = dict(version=version, fps=fps, phase_frames=phase, train_step_mse=train_mse,
                  coefficients=coefficients.tolist(), settings=settings, axes={})
    for axis, name in enumerate(("x", "y")):
        record = {}
        for label, part in (("train", slice(0, 119)), ("validation", slice(120, 239))):
            measured = steps[part, axis] - design[part, 2:] @ coefficients[2:, axis]
            generated = design[part, :2] @ coefficients[:2, axis]
            record[label + "_r"] = float(np.corrcoef(measured, generated)[0, 1])
            record[label + "_step_rmse_pixels"] = float(np.sqrt(np.mean((predicted[part, axis] - steps[part, axis])**2)))
        output["axes"][name] = record
    return output


def refine_pair(data, settings, version):
    best = None
    for fps in RATES:
        for phase in np.linspace(-.5, .5, 101):
            result = evaluate_pair(data, settings, version, fps, float(phase))
            if best is None or result["train_step_mse"] < best["train_step_mse"]:
                best = result
    return best


def run(measured, out, version="2014", workers=4):
    table = np.genfromtxt(measured, delimiter="\t", names=True)
    data = np.column_stack([table["x"], table["y"]])
    candidates = list(itertools.product(FREQUENCIES, PROPERTIES, range(11), RATES, (version,)))
    frozen = dict(input_sha256=hashlib.sha256(measured.read_bytes()).hexdigest(),
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  train_frames=[0, 119], validation_frames=[120, 239], seeds=list(range(11)),
                  frequencies=list(FREQUENCIES), properties=list(PROPERTIES), frame_rates=list(RATES),
                  dimensions=[0, 1], version=version, settings=len(candidates), workers=workers,
                  offset_search="every integer start within one continuous 4096-cell cycle")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_name(out.stem + "_config.json").write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    rows = []
    with ProcessPoolExecutor(max_workers=workers, initializer=initialize, initargs=(data[:120],)) as pool:
        for number, result in enumerate(pool.map(search_one, candidates, chunksize=8), 1):
            rows.extend(result)
            if number % 500 == 0:
                print(f"{version}: {number}/{len(candidates)} settings searched", flush=True)
    selected = [max((r for r in rows if r["axis"] == axis), key=lambda r: abs(r["correlation"])) for axis in ("x", "y")]
    best = refine_pair(data, selected, version)
    best["search"] = frozen
    best["top_training_candidates"] = {axis: sorted((r for r in rows if r["axis"] == axis),
                                                   key=lambda r: -abs(r["correlation"]))[:15] for axis in ("x", "y")}
    best["local_controls"] = {}
    # These controls re-fit the same clock/phase/gains/drift, but do not run
    # a new broad parameter search. The alternate-version run does that separately.
    for label, field, delta in (("seed_plus_one", "seed", 1), ("frequency_plus_point_one", "frequency", .1)):
        changed = [dict(item, **{field: item[field] + delta}) for item in selected]
        best["local_controls"][label] = refine_pair(data, changed, version)
    best["limitations"] = ["Non-blind replication; proposed settings were already visible in README.",
                            "Validation frames were already studied upstream; this is a train/validation split, not new blinded evidence.",
                            "Pixel gains mix two wiggles; they do not identify camera rotation amplitudes or a physical camera model.",
                            "Search is finite; no inference covers unsearched seeds, properties, octaves, or arbitrary continuous frequencies."]
    out.write_text(json.dumps(best, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: best[k] for k in ("settings", "fps", "phase_frames", "axes")}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measured", type=Path, default=HERE / "results/motion.tsv")
    parser.add_argument("--out", type=Path, default=HERE / "results/recovery_2014.json")
    parser.add_argument("--version", choices=("2014", "2026"), default="2014")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if len(np.genfromtxt(args.measured, delimiter="\t", names=True)) != 240:
        parser.error("exactly 240 independently tracked frames are required")
    run(args.measured, args.out, args.version, args.workers)


if __name__ == "__main__":
    main()
