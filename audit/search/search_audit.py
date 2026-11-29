"""Audit timing, held-out predictions, and structured nulls for MH370x-Camera-Shake.

Usage: python3 -B search_audit.py REPOSITORY [--full-period] [--trials 499]
Requires NumPy and SciPy. This is a statistical audit conditional on the published
table reconstruction. It reads the archived measurement, not video pixels.
"""
import argparse
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.fft import next_fast_len, rfft, irfft
from scipy.signal import oaconvolve


RATE = Fraction(24000, 1001)
FREQUENCIES = (12, 13)
LATTICE = 4096
N = 240
BLOCK = 262144
T = np.arange(N)
NAMES = ('wing', 'nose')


def residualize(x, columns):
    return x - columns @ np.linalg.lstsq(columns, x, rcond=None)[0]


def corr(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def unit_columns(y):
    return (y - y.mean(axis=0)) / y.std(axis=0)


def frame_bases(wiggle, start=36, fps=float(RATE), freqs=FREQUENCIES, version='2014'):
    return np.stack([wiggle((T + start) / fps, f, 1, 10 + i, i + 1, 0, version=version)
                     for i, f in enumerate(freqs)], axis=1)


def scores_at(wiggle, measured, starts):
    centered_t = (T - T.mean()) / N
    drift = np.stack((np.ones(N), centered_t, centered_t**2), axis=1)
    result = []
    for start in starts:
        basis = frame_bases(wiggle, start)
        m, b = residualize(measured, drift), residualize(basis, drift)
        model = b @ np.linalg.lstsq(b, m, rcond=None)[0]
        result.append(dict(start=int(start),
                           own_r=[corr(m[:, i], basis[:, i]) for i in range(2)],
                           both_partial_r=[corr(m[:, i], model[:, i]) for i in range(2)],
                           rms_px=(np.square(m - model).mean(0)**0.5).tolist()))
    return result


def make_line(g, p, axis, scale=3.0):
    """For fixed y,z, each x face of a noise cell is linear in local x.
    Use the published gradient and permutation arrays, then independently
    interpolate each pair of faces. Also works with shuffled gradient rows.
    """
    def faces(coord):
        v = 65536 + coord
        lo, frac = int(v) % LATTICE, v % 1
        w = frac * frac * (3 - 2 * frac)
        return ((lo, 1-w, frac), ((lo+1) % LATTICE, w, frac-1))
    b = (axis + 1) * 0.3373 + 0.47512
    a = (10 + axis) / 7.3923 + 0.17312
    slope, intercept = np.zeros(LATTICE), np.zeros(LATTICE)
    for y, wy, dy in faces(b):
        for z, wz, dz in faces(a):
            vectors = g[(p[p[:LATTICE] + y] + z) % LATTICE]
            slope += wy * wz * vectors[:, 0]
            intercept += wy * wz * (dy * vectors[:, 1] + dz * vectors[:, 2])
    return np.tile(slope * scale, 2), np.tile(intercept * scale, 2)


def line_series(line, axis, start, count):
    slope, intercept = line
    f = FREQUENCIES[axis]
    # Integer arithmetic makes equivalent sampled phases identical even at large starts.
    step = Fraction(f) / RATE
    period_units = LATTICE * step.denominator
    cells = ((np.arange(start, start + count, dtype=np.int64) * step.numerator)
             % period_units) / step.denominator + f * 0.761234 + (axis + 1) * 0.5123
    indices = cells.astype(np.int32)
    frac = cells - indices
    i = indices % LATTICE
    left = slope[i] * frac + intercept[i]
    right = slope[i + 1] * (frac - 1) + intercept[i + 1]
    return left + frac * frac * (3 - 2 * frac) * (right - left)


def window_sd(series):
    sums = np.r_[0.0, np.cumsum(series)]
    squares = np.r_[0.0, np.cumsum(series**2)]
    mean = (sums[N:] - sums[:-N]) / N
    return np.sqrt(np.maximum((squares[N:] - squares[:-N]) / N - mean**2, 1e-12))


def window_scores(series, normalized):
    return oaconvolve(series, normalized[::-1], mode='valid') / (N * window_sd(series))


def top(scores, start, records, n=5):
    count = min(n, len(scores))
    if count:
        chosen = np.argpartition(scores, -count)[-count:]
        records.extend([(float(scores[i]), int(start + i)) for i in chosen])
        records.sort(reverse=True)
        del records[n:]


def scan(lines, unit, count):
    """Enumerate the fixed expressions at every integer start in the interval."""
    lengths = [int(4096 * RATE / f) for f in FREQUENCIES]
    threshold = []
    for i, line in enumerate(lines):
        threshold.append(abs(window_scores(line_series(line, i, 0, N + 36), unit[:, i])[-1]))
    best = [[], [], []]
    near_shown = [[], []]
    ranks = np.ones(3, dtype=int)
    congruent = []
    both_90 = 0
    for start in range(0, count, BLOCK):
        size = min(BLOCK, count - start)
        rs = [np.abs(window_scores(line_series(line, i, start, size + N-1), unit[:, i]))
              for i, line in enumerate(lines)]
        shared = np.minimum(*rs)
        both_90 += int((shared > 0.90).sum())
        for i, (v, limit) in enumerate(zip([*rs, shared], [*threshold, min(threshold)])):
            top(v, start, best[i])
            ranks[i] += np.count_nonzero(v > limit + 1e-10)
        for i, rs_axis in enumerate(rs):
            if start == 0:
                top(np.where(np.arange(lengths[i]) != 36, rs_axis[:lengths[i]], 0), 0, near_shown[i])
        first = (36 - start) % 2048
        v = shared[first::2048]
        if len(v):
            order = np.argsort(-v)[:5]
            congruent.extend([(float(v[i]), int(start + first + 2048 * i)) for i in order])
            congruent.sort(reverse=True)
            del congruent[5:]
    return dict(number_of_starts=count, best_abs_r_and_start=dict(zip((*NAMES,'both_min'), best)),
                first_traversal_other_including_neighbors=near_shown,
                rank_of_36_with_tolerance_1e_minus_10=ranks.tolist(),
                both_above_0p90=both_90, hypothetical_36_mod_2048_screen_best_min_abs_r_and_start=congruent)


def heldout(wiggle, raw, basis):
    train = np.arange(120)
    test = np.arange(120, N)
    k = (T - train.mean()) / N
    out = {}
    for degree in range(3):
        drift = np.stack([k**j for j in range(degree + 1)], axis=1)
        for which, model_basis in [('2014',basis), ('2026',frame_bases(wiggle, version='2026'))]:
            design = np.column_stack((drift, model_basis))
            coeff = np.linalg.lstsq(design[train], raw[train], rcond=None)[0]
            prediction = design[test] @ coeff
            error = raw[test] - prediction
            out[f'{which}_frozen_degree_{degree}'] = dict(
                r=[corr(raw[test,i],prediction[:,i]) for i in range(2)],
                rmse_px=np.sqrt(np.mean(error**2,axis=0)).tolist(),
                predictive_r2=(1 - np.mean(error**2,axis=0) / raw[test].var(axis=0)).tolist())
    # First differences remove constant offsets. All coefficients and intercepts frozen at frame 119.
    diff_m, diff_b = np.diff(raw,axis=0), np.diff(basis,axis=0)
    design = np.column_stack((np.ones(N-1),diff_b))
    coeff = np.linalg.lstsq(design[:119],diff_m[:119],rcond=None)[0]
    y, pred = diff_m[120:], design[120:] @ coeff
    out['frozen_differences_121_239'] = dict(
        r=[corr(y[:,i],pred[:,i]) for i in range(2)],
        predictive_r2=(1-((y-pred)**2).mean(axis=0)/y.var(axis=0)).tolist())
    return out


def structured_null(lines, g, p, unit, trials):
    """One table revolution, fixed known property/seed/frequency on each axis.
    Tests are conditional and do not correct for the historical full search.
    """
    rng = np.random.default_rng(95372014)
    stops = [int(LATTICE*RATE/f) for f in FREQUENCIES]
    observed = []
    lengths = []
    window_ref = []
    for i, line in enumerate(lines):
        series = line_series(line, i, 0, stops[i] + N - 1)
        r = np.abs(window_scores(series, unit[:, i]))
        observed.append(r)
        length = next_fast_len(len(series) + N - 1)
        lengths.append(length)
        window_ref.append((rfft(series, length), window_sd(series)))
    def summary(row):
        return [float(v.max()) for v in row] + [float(np.minimum(row[0][:min(stops)], row[1][:min(stops)]).max())]
    obs = summary(observed)
    surrogates = {'common_fourier_phase':[],'permuted_gradient_assignment':[]}
    for _ in range(trials):
        phase = np.exp(1j*rng.uniform(0,2*np.pi, N//2+1))
        # Both DC and alternating parity, each spectrum AND cross-spectrum are preserved.
        phase[[0,-1]] = 1
        shuffled = irfft(rfft(unit,axis=0)*phase[:,None],axis=0)
        randomized_g = g[:LATTICE][rng.permutation(LATTICE)]
        r_phase, r_gradient = [], []
        for i in range(2):
            spec, sd = window_ref[i]
            conv = irfft(spec * rfft(shuffled[::-1,i], lengths[i]), lengths[i])
            r_phase.append(np.abs(conv[N-1:N-1+stops[i]] / (N * sd)))
            line = make_line(randomized_g,p,i)
            vals = line_series(line,i,0,stops[i]+N-1)
            r_gradient.append(np.abs(window_scores(vals,unit[:,i])))
        for label, res in [('common_fourier_phase', r_phase),('permuted_gradient_assignment', r_gradient)]:
            surrogates[label].append(summary(res))
    out = {}
    for label, res in surrogates.items():
        arr = np.asarray(res)
        out[label] = dict(trials=trials, observed=obs, columns=['peak_abs_r_wing','peak_abs_r_nose','peak_min_abs_r_shared_start'],
                          median=np.median(arr,axis=0).tolist(),
                          maximum=arr.max(axis=0).tolist(), at_least_observed=(arr >= obs).sum(axis=0).tolist(),
                          quantile_95=np.quantile(arr,0.95,axis=0).tolist())
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo', type=Path)
    ap.add_argument('--full-period', action='store_true')
    ap.add_argument('--trials', type=int, default=499)
    args = ap.parse_args()
    sys.path.insert(0, str(args.repo.resolve() / 'tools'))
    from ae_wiggle import wiggle, tables
    data = np.genfromtxt(args.repo/'data/measured_shake.csv', delimiter=',', names=True)
    raw = np.stack((data['wing_y'],data['nose_x']),axis=1)
    drift = np.stack((np.ones(N), T/N, (T/N)**2),axis=1)
    unit = unit_columns(residualize(raw, drift))
    g,p = tables('2014')
    lines = [make_line(g,p,i) for i in range(2)]
    implementation_max_error = []
    for i, line in enumerate(lines):
        vals = line_series(line,i,0,20000)
        ref = wiggle(np.arange(len(vals))/float(RATE), FREQUENCIES[i], 1, 10+i, i+1, 0)
        implementation_max_error.append(float(np.abs(vals-ref).max()))
    assert max(implementation_max_error) < 1e-8
    basis = frame_bases(wiggle)
    # Changing the rate and both frequencies together can be offset by one shared change
    # of frame origin. This algebra follows from c = f*((n+start)/fps+0.761234)+seed*0.5123.
    alternatives = []
    for fps in [24.,25.,30.,float(RATE)-1/0.761234,float(RATE)+1/0.761234]:
        freqs = [f*fps/float(RATE) for f in FREQUENCIES]
        start = 36 + 0.761234*(float(RATE)-fps)
        integer = round(start)
        equivalent = frame_bases(wiggle,start,fps,freqs)
        plausible = frame_bases(wiggle,integer,fps,freqs)
        alternatives.append(dict(fps=fps, frequencies=freqs, equivalent_start=start, integer_start=integer,
                                 max_abs_basis_difference=float(np.abs(equivalent-basis).max()),
                                 integer_own_r=[corr(unit[:,i],plausible[:,i]) for i in range(2)]))
    actual_periods = [(LATTICE*RATE/f).numerator for f in FREQUENCIES]
    long_starts = [36 + round(k*4096*float(RATE)) for k in (0, 1, 2, 5)]
    parity_drift = np.column_stack((drift, (-1.)**T))
    residual = residualize(raw,parity_drift)
    remaining_basis = residualize(basis,parity_drift)
    pred = remaining_basis @ np.linalg.lstsq(remaining_basis,residual,rcond=None)[0]
    # With every corner assigned the same gradient the only varying term
    # on fixed-y,z slices is proportional to frac-smoothstep(frac).
    # Remove this generic waveform and both modern waveforms before testing
    # whether the legacy table contributes specific frame-by-frame structure.
    mean_field = []
    for i, f in enumerate(FREQUENCIES):
        phase = f*((T+36)/float(RATE)+0.761234)+(i+1)*0.5123
        frac = phase % 1.
        mean_field.append(frac-frac**2*(3-2*frac))
    modern = frame_bases(wiggle, version='2026')
    controls = np.column_stack((drift, (-1.)**T, np.stack(mean_field, axis=1), modern))
    unexplained = residualize(raw, controls)
    legacy_unique = residualize(basis, controls)
    recovered = legacy_unique @ np.linalg.lstsq(legacy_unique,unexplained,rcond=None)[0]
    table_specific = dict(partial_r=[corr(unexplained[:,i],recovered[:,i]) for i in range(2)],
                          additional_fraction_of_remaining_variance=(1-(unexplained-recovered).var(0)/unexplained.var(0)).tolist())
    clock_sensitivity = []
    for rate in [float(RATE), 23.976, 23.975998, 24.0]:
        for turn in (0, 1, 2):
            start = 36 + round(4096*rate*turn)
            shifted = frame_bases(wiggle, start, fps=rate)
            clock_sensitivity.append(dict(fps=rate, start=start,
                own_r=[corr(unit[:,i],shifted[:,i]) for i in range(2)]))
    out = dict(after_removing_modern_table_bias_waveforms_drift_and_parity=table_specific, clock_sensitivity=clock_sensitivity, coefficient_check_max_error=implementation_max_error,
               noise_cycle_frames_exact=[str(LATTICE*RATE/f) for f in FREQUENCIES],
               exact_discrete_periods=actual_periods, exact_joint_period=math.lcm(*actual_periods),
               sample_starts=scores_at(wiggle,raw,long_starts), timing_alternatives=alternatives,
               after_removing_drift_and_parity_both_r=[corr(residual[:,i],pred[:,i]) for i in range(2)],
               seed_alias_shift=40_960_000,
               seed_alias_max_abs_basis_difference=[float(np.abs(
                   wiggle((T+36)/float(RATE), f, 1, 10+i, i+1+40_960_000, 0)-basis[:,i]).max())
                   for i,f in enumerate(FREQUENCIES)],
               frozen_holdout=heldout(wiggle,raw,basis), first_three_hours=scan(lines,unit,int(3*3600*RATE)+1))
    if args.full_period:
        out['entire_discrete_period'] = scan(lines,unit,math.lcm(*actual_periods))
    if args.trials:
        out['conditional_nulls'] = structured_null(lines,g,p,unit,args.trials)
    print(json.dumps(out, indent=2))


if __name__=='__main__':
    main()
