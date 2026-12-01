"""Finite empirical calibration for a predeclared, restricted legacy-wiggle search.

This is a conditional Fourier-phase null for the measured 240-frame residual,
not a probability that the video is genuine, nor a test of all physical cameras.
This version is a post-review sensitivity rerun after the original outcomes
were known. --freeze-only records its exact revised code/config before rerun;
it does not make the revision blind or preregistered. No templates are removed.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import time

# Keep the bank multiplication from consuming all CPUs during parallel auditing.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = dict(frames=240, frequencies=list(range(10, 16)), properties=[9, 10, 11, 12],
            seeds=list(range(5)), fps=24.0, phases=[0.0, 0.25], dimensions=[0],
            offsets=list(range(256)), version="2014", detrend_degree=2,
            statistic="min(max_template_abs_r_x,max_template_abs_r_y)",
            axis_settings="independent; signs and amplitudes free; no shared offset required",
            null="common random Fourier phases preserve both auto-spectra and cross-spectrum",
            nyquist="shared random real sign; DC unchanged",
            scoring="quadratic projection applied identically to templates and all targets",
            analysis_status="post-review sensitivity; original outcomes already known",
            surrogate_seed=20261201,
            surrogates=999, batch_size=32)


def normalize(values):
    centered = np.asarray(values, dtype=float) - np.mean(values, axis=-1, keepdims=True)
    norms = np.linalg.norm(centered, axis=-1, keepdims=True)
    if np.any(norms < 1e-12):
        raise ValueError("Constant or degenerate motion/template cannot be correlated")
    return centered / norms


def detrend(motion):
    motion = np.asarray(motion, dtype=float)
    time_grid = np.linspace(-1.0, 1.0, motion.shape[-1])
    design = np.column_stack([np.ones(len(time_grid)), time_grid, time_grid**2])
    basis, _ = np.linalg.qr(design)
    flat = motion.reshape(-1, motion.shape[-1])
    return (flat - (flat @ basis) @ basis.T).reshape(motion.shape)


def phase_surrogates(motion, count, rng):
    """One shared phase per frequency preserves complex cross-spectrum exactly.

    Generate from the already detrended target. The subsequent scoring
    projection changes these spectra, identically for all targets/templates.
    The spectral invariants apply at generation, before this projection.
    """
    n = motion.shape[-1]
    spectrum = np.fft.rfft(motion, axis=-1)
    factors = np.exp(1j * rng.uniform(0, 2*np.pi, (count, spectrum.shape[-1])))
    factors[:, 0] = 1
    if n % 2 == 0:
        factors[:, -1] = rng.choice([-1, 1], size=count)
    return np.fft.irfft(spectrum[None] * factors[:, None], n=n, axis=-1)


def search_bank(bank, motion):
    """Same quadratic projection and exhaustive bank for every target.

    The bank supplied here is already projected and normalized by build_bank.
    """
    count = len(motion)
    targets = normalize(detrend(motion)).reshape(count*2, -1)
    correlations = np.abs(bank @ targets.T)
    indices = np.argmax(correlations, axis=0)
    scores = correlations[indices, np.arange(count*2)]
    return scores.reshape(count, 2), indices.reshape(count, 2)


def joint_scores(scores):
    # Preserve axis dependence through the joint null; never multiply p-values.
    return np.min(scores, axis=1)


def calibration(observed, null):
    from scipy.stats import beta
    draws = len(null)
    exceed = int(np.count_nonzero(null >= observed))
    upper = 1.0 if exceed == draws else float(beta.ppf(0.95, exceed+1, draws-exceed))
    return dict(observed=float(observed), draws=draws, exceedances=exceed,
                p_monte_carlo=(exceed+1)/(draws+1), upper_95_one_sided=upper,
                null_max=float(np.max(null)))


def build_bank(wiggle, plan):
    n, offsets = plan["frames"], np.array(plan["offsets"])
    template_count = np.prod([len(plan[k]) for k in ("frequencies", "properties", "seeds", "phases", "dimensions", "offsets")])
    bank = np.empty((template_count, n), dtype=float)
    labels, row = [], 0
    for frequency in plan["frequencies"]:
        for prop in plan["properties"]:
            for seed in plan["seeds"]:
                for phase in plan["phases"]:
                    for dim in plan["dimensions"]:
                        times = (np.arange(max(offsets)+n)+phase)/plan["fps"]
                        sequence = wiggle(times, frequency, prop=prop, seed=seed, version=plan["version"], dim=dim)
                        windows = np.lib.stride_tricks.sliding_window_view(sequence, n)[offsets]
                        bank[row:row+len(offsets)] = normalize(detrend(windows))
                        labels.extend(dict(frequency=frequency, prop=prop, seed=seed, fps=plan["fps"],
                                           phase=phase, dim=dim, offset=int(offset)) for offset in offsets)
                        row += len(offsets)
    return bank, labels


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--motion", type=Path, default=HERE/"results"/"motion.tsv")
    ap.add_argument("--prefix", type=Path, default=HERE/"results"/"chance_reprojected")
    ap.add_argument("--freeze-only", action="store_true")
    ap.add_argument("--pilot", type=int, default=0, help="runtime pilot only; does not modify the 999-draw plan")
    args = ap.parse_args()
    config_path = args.prefix.with_name(args.prefix.name+"_config.json")
    frozen = dict(plan=PLAN, code_sha256=digest(Path(__file__)), input_name=args.motion.name)
    if args.freeze_only:
        if config_path.exists():
            if json.loads(config_path.read_text()) != frozen:
                raise SystemExit("Existing frozen plan differs; retain it and use a new explicit prefix")
        else:
            config_path.parent.mkdir(parents=True, exist_ok=True)
            config_path.write_text(json.dumps(frozen, indent=2)+"\n")
        print(f"Recorded post-review sensitivity configuration before this rerun: {config_path}")
        return
    if not config_path.exists() or json.loads(config_path.read_text()) != frozen:
        raise SystemExit("Freeze this exact code/config with --freeze-only before any outcomes")
    if args.pilot < 0 or args.pilot > PLAN["surrogates"]:
        raise SystemExit("Pilot size must lie between 0 and the frozen surrogate count")
    legacy_path = HERE/"legacy_wiggle.py"
    spec = importlib.util.spec_from_file_location("independent_legacy", legacy_path)
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    with args.motion.open(newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    if len(rows) != PLAN["frames"] or [float(r["frame"]) for r in rows] != list(range(PLAN["frames"])):
        raise ValueError("Motion input must contain ordered frames 0–239, exactly once")
    motion = np.array([[float(r[axis]) for r in rows] for axis in ("x", "y")])
    if not np.all(np.isfinite(motion)):
        raise ValueError("Nonfinite motion measurements")
    residual = detrend(motion)
    started = time.perf_counter()
    bank, labels = build_bank(legacy.wiggle, PLAN)
    print(f"Built {len(bank):,} templates in {time.perf_counter()-started:.2f}s", flush=True)
    observed, observed_indices = search_bank(bank, residual[None])
    observed, observed_indices = observed[0], observed_indices[0]
    draws = args.pilot or PLAN["surrogates"]
    rng, null_rows = np.random.default_rng(PLAN["surrogate_seed"]), []
    for first in range(0, draws, PLAN["batch_size"]):
        count = min(PLAN["batch_size"], draws-first)
        surrogates = phase_surrogates(residual, count, rng)
        scores, indices = search_bank(bank, surrogates)
        for j, (score, index) in enumerate(zip(scores, indices)):
            null_rows.append(dict(draw=first+j+1, max_abs_r_x=float(score[0]), max_abs_r_y=float(score[1]),
                                  joint_min=float(min(score)), template_x=int(index[0]), template_y=int(index[1])))
        print(f"Scored {first+count}/{draws} joint surrogates; elapsed {time.perf_counter()-started:.2f}s", flush=True)
    null = np.array([[r["max_abs_r_x"], r["max_abs_r_y"]] for r in null_rows])
    result = dict(config=frozen, motion_sha256=digest(args.motion), legacy_sha256=digest(legacy_path),
                  template_count=len(bank), pilot=bool(args.pilot), elapsed_seconds=time.perf_counter()-started,
                  observed_best={axis: dict(abs_r=float(observed[i]), **labels[observed_indices[i]]) for i, axis in enumerate(("x", "y"))},
                  calibration={axis: calibration(observed[i], null[:, i]) for i, axis in enumerate(("x", "y"))},
                  limitation="Conditional joint Fourier-phase null and restricted bank only; not posterior authenticity odds")
    result["calibration"]["joint"] = calibration(min(observed), joint_scores(null))
    prefix = args.prefix.with_name(args.prefix.name+"_pilot") if args.pilot else args.prefix
    prefix.with_suffix(".json").write_text(json.dumps(result, indent=2)+"\n")
    with prefix.with_suffix(".tsv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(null_rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(null_rows)
    print(json.dumps(result["calibration"], indent=2))


if __name__ == "__main__":
    main()
