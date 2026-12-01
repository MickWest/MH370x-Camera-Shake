# Finite empirical chance calibration, 1 December 2026

This independent code tests a stated, limited statistical null. It does not
compute the probability that the video is authentic or identify its creator.
The repository's existing results and claimed settings were known before this
work. This is a replication and calibration, **not a blind discovery**.

The input is the separate gradient-edge tracker's `results/motion.tsv`: 240
ordered frames, with measured `x` and `y` coordinates. No upstream motion CSV,
search function, correlation helper, or probability function is imported.
`legacy_wiggle.py` is the separately implemented 2014 generator, validated
against emulation of the source binary by the other replication component.

## Frozen procedure and scope

`results/chance_config.json` records the exact script SHA-256 and configuration
written before its outcome calculation. An initial attempt stopped at input
validation because the independently written frame column used `0.0` rather
than `0`; accepting the equivalent numeric representation required a one-line
parser correction. `chance_config_v1.json` retains that initial freeze. The
corrected configuration was frozen again before any score was obtained. No
bank, statistic, seed, or surrogate count changed. An eight-draw pilot checked
runtime, followed by the predeclared 999-draw calculation. The pilot was not
used to select a smaller simulation count or different settings.

An independent review subsequently identified a scoring asymmetry: the
observed target had been detrended while generated surrogates were not
reprojected, and template trends were retained. The revised calculation now
projects **every target and every template** against the same constant,
linear, and quadratic nuisance terms before normalization and scoring. This
is a **post-review sensitivity correction after the original outcomes were
known**, not fresh blinded or preregistered evidence. Its exact source and
configuration were recorded in `chance_reprojected_config.json` before the
rerun. The candidate grid, seed, statistic and 999-draw count are unchanged.
The original exact source is retained in `chance_original_source.txt`; its
SHA-256 matches the original `chance_config.json`, and its results remain in
`chance.json` and `chance.tsv`.

The restricted bank contains **61,440** templates: frequencies 10 through 15 Hz
in integer steps, property numbers 9 through 12, seeds 0 through 4, dimension 0,
24 fps, sampling phases 0 and +0.25 frame, and every integer offset 0 through
255. These are finite bounds, not an exhaustive search over all Adobe
properties, seeds, frequencies, sampling times, or noise cycles. The observed
measurement and every surrogate receive exactly the same bank and scoring.
No relatives of a winning setting are excluded.

The measured coordinates have a quadratic trend removed once. The surrogate
generator randomizes the Fourier phases of these residuals, using the same
random multiplier on both axes at each frequency. This preserves both power
spectra and their complex cross-spectrum, including dependence between axes.
The DC term is unchanged and the real Nyquist term receives a common random
sign. These invariants hold **at generation**. The common scoring projection
then changes those spectra and cross-spectra; no claim of exact preservation
is made after scoring projection. Both observed and surrogate targets, and
each template, receive that identical quadratic nuisance projection. Pearson
correlation then centers and normalizes them. Signs and sizes of the template
are free.

For each axis the score is the largest absolute correlation over the complete
bank. The single primary joint score is the **smaller of those two maxima**.
Each axis may choose a separate setting and offset; the test does not require
the two offsets to agree. It therefore gives the null this extra freedom. We
calibrate that joint statistic directly, preserving axis dependence, and do
not multiply either correlations or axis probabilities.

## Observed outcome

| Quantity | Original calculation | Review-corrected sensitivity |
|---|---:|---:|
| x maximum absolute correlation | 0.8327247095 | 0.8376285800 |
| y maximum absolute correlation | 0.9850356121 | 0.9932084164 |
| Primary joint score | 0.8327247095 | 0.8376285800 |
| Largest joint surrogate score | 0.3962137864 | 0.4085415613 |
| Joint surrogate exceedances, including ties | 0 of 999 | 0 of 999 |
| Finite Monte Carlo p-value, `(1 + exceedances)/(1 + draws)` | 0.001 | 0.001 |
| 95% one-sided binomial upper bound on conditional exceedance probability | 0.0029942393 | 0.0029942393 |

Both procedures select x settings of 13 Hz, property 11, seed 2, offset 36,
and +0.25 frame; y settings are 12 Hz, property 10, seed 1, offset 36, and
+0.25 frame. This agreement is a sensitivity observation, not an independent
second discovery.

Each marginal axis also has zero exceedances, but these are descriptive
secondary results rather than independent probabilities to multiply. The
largest corrected x and y surrogate scores are 0.4462859561 and 0.4912102741.

The exact input SHA-256 is
`527926b1cf1dcf279372a2d55c1f425f552dae56fc58c2fb156e1b2983826574`.
The generator SHA-256 used is
`7fee1c591aa63a86de39b5636c6c1f8cd1547b9dd4cf092512a64c38c76e2436`.
The current per-surrogate maxima and winning template indices are in
`results/chance_reprojected.tsv`; `results/chance_reprojected.json` records the configuration,
probability calculation, generator/input hashes, winners, and runtime.

## Interpretation and statistical limits

The observed two-axis agreement exceeds all 999 phase-randomized controls
within this restricted search under both scoring procedures. The corrected
finite experiment reports a Monte Carlo
p-value of 0.001 under the stated conditional phase null. It supports neither
zero probability nor odds such as 2^-157. The 95% bound describes simulation
uncertainty about that null's exceedance rate; it does not include uncertainty
from the choice of null or tracker.

Identical scoring projection repairs the computational asymmetry, but does
not prove exchangeability of the observed residual and generated controls.
In particular, Fourier phase rotation and polynomial projection do not
generally commute. Consequently this is a model-based surrogate sensitivity
calculation, not a guaranteed exact randomization test for all detrended
time series. The stated Monte Carlo value and binomial bound describe the
specified generator's exceedance behavior at this observed score.

This null assumes that, conditional on the measured residual spectra, the
common Fourier phases are random. It preserves linear temporal and cross-axis
dependence and the strong alternating component. It does not preserve every
possible nonlinear dependence, nonstationarity, marginal amplitude
distribution, tracking artifact, compression effect, or physically possible
camera process. Quadratic detrending and this spectrum-conditioned null are
modeling decisions. A restriction to plausible settings informed by known
results limits the inferential scope: this is not calibration of the author's
whole historical discovery search or its many analysis decisions.

The repository's `tools/information.py` instead estimates an effective sample
count from the variance of random candidate correlations and extrapolates a
Gaussian mutual-information expression to extremely small tails. A matched
variance does not determine that tail. A union bound can correctly count many
dependent candidates when their tail probabilities are valid, but cannot
calibrate an assumed tail. The repository already acknowledges its extreme
tail extrapolation in `docs/INFORMATION.md`, section 7. Its strong observed
match and its precise numerical probability claim are distinct questions.

The additional later-window bit calculation also needs a justified joint
rank distribution before probabilities from different windows or axes can be
multiplied. Subtracting a subset-selection penalty alone does not establish
independence. This new calculation avoids that step and makes no claim about
unmeasured later video frames.

## Reproduction and checks

From the repository root, using the audit environment with NumPy and SciPy:

```powershell
.venv\Scripts\python.exe -m unittest discover -s audit\replication_20261201\tests -p test_chance.py
.venv\Scripts\python.exe audit\replication_20261201\chance.py --freeze-only
.venv\Scripts\python.exe audit\replication_20261201\chance.py --pilot 8
.venv\Scripts\python.exe audit\replication_20261201\chance.py
```

These commands now write `chance_reprojected*`. To reproduce the archived
original procedure, restore `chance_original_source.txt` as `chance.py` at
its original relative location in a separate disposable checkout and use the
original configuration there. The archive is exact source, not a rewritten
description of the previous algorithm.

All six tests pass. They independently check generation-time preservation of
power and cross spectra, real Nyquist behavior, recovery of known templates
with changed sign and size, identical polynomial nuisance freedom for the
templates and observed/surrogate targets, polynomial removal, the joint
statistic, finite probability resolution, and tie counting. The corrected
999-draw calculation completed in about 2.1 seconds of measured bank/search
time on this machine. Runtime and
floating-point last digits can vary by host.
