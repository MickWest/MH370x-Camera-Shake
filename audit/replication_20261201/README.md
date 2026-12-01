# Independent replication of the four-step camera-shake challenge

**Result:** a new edge measurement and a separately written legacy-noise
implementation recover the proposed 12 Hz and 13 Hz sequences at offset 36.
With gains and slow drift fitted on frames 0–119, the two sequences predict
frame steps within frames 120–239 at **r = 0.986 horizontally and 0.997
vertically**, with RMS errors **0.134 and 0.082 pixels**. The match reproduces.
The experiment does **not** establish the headline astronomical odds.

Prepared on 1 December 2026 for GitHub user `jeremydmcgowan-dev`, in response to
[Mick West's four-step challenge](https://x.com/MickWest/status/2127864552171909585).
Source revision: `7e7a84c13b35f161fbfe6f0741e11f275c4afd71`.

**Independence:** this is AI-assisted, non-blind replication. Codex agents read
the README, proposed settings, algorithm description and reverse-engineering
notes before implementing these checks. They did not use the upstream motion
table as the input to the new tracker, or import the upstream noise, fitting,
search or probability functions into the independent implementation. The
machine-code mapping harness adapts the upstream emulator's mechanics, as
attributed in `verify_legacy.py`. `docs/EXPECTED.md` was consulted by the
upstream comparison only after the independent measurements and recovery.
No claim of a clean-room reconstruction or independent human review is made.

![New measurements, fixed predictions and finite surrogate controls](results/replication.png)

## 1. Measure the first 240 frames

`motion.py` decodes `videos/drone.mp4` with OpenCV and converts each BGR frame
to grayscale. Its SHA-256 is
`f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251`.
The fixed regions were selected from frame zero before fitting: wing columns
280–1025 and nose rows 300–515, both at five-pixel intervals. A smoothed
falling-gradient peak with parabolic interpolation locates each edge.

All 240 measurements, including inconvenient frames, are in
[`results/motion.tsv`](results/motion.tsv). These are **two edge-coordinate
observables**, not independently calibrated pure 2D camera translations:
the slanted wing and curved nose mix horizontal and vertical motion. This is
why the later model permits both wiggles to contribute to either observable.

The synthetic translation control's worst numerical error is 0.038 pixels
against its stated 0.15-pixel tolerance **after correcting geometric coupling
using additional synthetic translations**. That correction is not applied to
the raw saved observables. The number is a control of interpolation and edge
location, not a bound on actual-video motion error. Raw synthetic coordinates
show the expected coupling; all imposed, recovered and raw values are retained
in [`results/motion.json`](results/motion.json).

## 2. Reconstruct and check the 2014 generator

`legacy_wiggle.py` separately implements the documented 4096-cell Perlin
lattice, fixed-state table generation, legacy unsigned-gradient arithmetic,
interpolation, and static expression-to-noise coordinate mapping.

Adobe's [official CC 12.2.1 update](https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg)
was freshly downloaded, hash checked and extracted locally. No application
or installer was launched. The original x86-64 `BEEp_Noise3` machine routine
was executed in Unicorn and compared to the new implementation:

| Check | Fresh result |
|---|---:|
| Random 3D points, independently fixed RNG seed | 4,096 of 4,096 agree |
| Motion-path points, both frequencies and clocks | 960 of 960 agree |
| Maximum absolute numerical difference | 0.0 |
| Acceptance tolerance fixed before execution | 1e-12 |
| Wrong modern-table control, RMS difference | 0.749 |

The DMG SHA-256 is
`76c48c74860f853c3400c272f7beb7187ed6b6e92d53ea5ee45cb670d6b69ef9`;
the extracted library's is
`994fe3efc304511d348f041a97cb8a8c27fadf7a9563887dfb2a73c0ffe768e0`.
See [`legacy_notes.md`](legacy_notes.md) and
[`results/legacy_verification.json`](results/legacy_verification.json).

**Boundary:** the original noise routine and table initialization execute;
the entire 2014 expression wrapper does not. Property/seed mapping follows
static reading, and legacy layer time quantization remains unverified. This
check identifies a noise variant, not a unique rendering application or date.
Adobe binaries and full disassemblies are excluded from the contribution.

## 3. Recover settings and predict the second half

`recover.py` searches **9,625 parameter tuples per version**, each in
dimensions 0 and 1 and at every integer start in one continuous noise cycle.
The grid covers seven properties (including Position), seeds 0–10, five frame
rates, and 25 frequencies from 2 to 30 Hz. The exact grid and input/source
hashes are recorded in `results/recovery_2014_config.json` and its modern
counterpart. This is a finite search, not the upstream 150,000-setting search
or an exhaustive search over continuous inputs.

Only frames 0–119 determine the winners. The best single-template discovery
settings are:

| Observable | Frequency | Property | Seed | Dimension | Offset | Discovery fps | Training r |
|---|---:|---:|---:|---:|---:|---:|---:|
| Horizontal edge | 13 Hz | 11 | 2 | 0 | 36 | 24000/1001 | -0.797 |
| Vertical edge | 12 Hz | 10 | 1 | 0 | 36 | 24000/1001 | 0.983 |

Clock and phase refinement, still using training data only, chooses **24 fps,
+0.25 frame**. Define `w13` and `w12` as those amplitude-one sequences, with
`t = (frame + 36.25)/24`. The frame-step model is
`[dx, dy] = [delta(w13), delta(w12), 1, u] @ C`, where
`u = (step_index + 0.5)/240`. Its coefficients are:

| Fitted term | Horizontal observable | Vertical observable | Fitted on |
|---|---:|---:|---|
| Gain of delta(w13) | -1.534566 | 0.116794 | Steps inside frames 0–119 |
| Gain of delta(w12) | -0.843012 | 2.344091 | Same |
| Constant step drift | -0.006891 | 0.000748 | Same |
| Linear step drift coefficient | 0.038305 | -0.002294 | Same |

These are pixel gains of mixed edge observables; they do not determine
physical rotation amplitudes. No gain, clock, phase or drift is refitted on
validation frames. The crossing step between halves is omitted from scoring.

| Observable | Training step r | Validation step r | Validation step RMS, px |
|---|---:|---:|---:|
| Horizontal edge | 0.981 | 0.986 | 0.134 |
| Vertical edge | 0.998 | 0.997 | 0.082 |

[`results/recovery_2014.json`](results/recovery_2014.json) contains full precision
coefficients, candidates and local wrong-seed/frequency controls. A planted
two-wiggle mixture recovers independently specified gains. Corrupting every
validation frame leaves training coefficients, clock and phase unchanged,
while validation accuracy collapses (`tests/test_holdout.py`).

The identical broad grid using the modern table has best individual training
correlations of **0.600 and 0.605**. Its axis winners use different clocks.
The common-clock pair refinement in `recovery_2026.json` is therefore only a
local heuristic, **not the globally optimized modern alternative**.
`controls.py` separately retains each winner's own discovery clock and offset:
its single-template validation r is 0.059 horizontally and 0.069 vertically.
Those controls also are not a global two-template search. We do not use the
poor local pair result as a bound on all possible modern models.

This train/validation split avoids numerical fitting on validation frames,
but those frames were already studied upstream and the hypothesis was known.
It is a replication split, not newly blinded discovery evidence.

## 4. Assess accidental agreement under a stated model

`chance.py` uses a separate restricted bank of **61,440 templates** and gives
the observed data and all randomized controls the same search, sign, size and
quadratic-drift freedom. The null generator applies shared random Fourier
phases to the two residual series, preserving power and cross-spectra at
generation, including a real shared Nyquist sign. The primary statistic is
the smaller of each axis's best absolute correlation. Axis probabilities
are not multiplied, and equal offsets are not required.

| Corrected sensitivity experiment | Result |
|---|---:|
| Observed joint score | 0.838 |
| Largest joint randomized-control score | 0.409 |
| Exceedances, including ties | 0 of 999 |
| Finite Monte Carlo reference value, (k+1)/(B+1) | 0.001 |
| One-sided 95% binomial upper bound on this generator's exceedance rate | 0.002994 |

The initial calculation treated slow drift asymmetrically. Independent review
found this; scoring now projects the same nuisance terms from templates,
observations and controls. The corrected run is a **post-review sensitivity
calculation after known outcomes**, not newly preregistered evidence. Original
source, configuration and outputs are retained alongside the corrected ones.

**What the numbers mean:** this finite experiment describes the selected
surrogate generator's tail, conditioned on the residual spectra and restricted
bank. Polynomial projection and phase rotation do not generally commute, so
equal scoring does not itself prove exchangeability or an exact randomization
p-value. It is not a probability for every physical camera process, the
historical discovery search, or video authenticity. The confidence bound
reflects simulation uncertainty, not uncertainty in the chosen model.

The upstream extreme-tail calculation estimates an effective sample count
from correlation variance, then extrapolates an information formula. Variance
alone does not establish that far tail. Upstream already acknowledges its
extrapolation. Our finite experiment does not validate odds of 10^-47 or the
lottery analogy. Detailed assumptions, correction chronology and original
versus corrected numbers: [`statistics_notes.md`](statistics_notes.md).

## Reproduce and inspect

Use an isolated Python environment and this folder's `requirements.txt`.
FFmpeg and ffprobe must be on PATH for upstream tools. The original Adobe
library is needed only for `verify_legacy.py`:

```powershell
python -m pip install -r audit/replication_20261201/requirements.txt
python audit/replication_20261201/motion.py
python audit/replication_20261201/verify_legacy.py PATH_TO_BEE_DYLIB --dmg PATH_TO_DMG
python audit/replication_20261201/recover.py --workers 4
python audit/replication_20261201/recover.py --version 2026 --out audit/replication_20261201/results/recovery_2026.json --workers 4
python audit/replication_20261201/controls.py
python audit/replication_20261201/chance.py
python tools/replication_20261201_figure.py
python -m pytest audit/replication_20261201/tests -q
python audit/replication_20261201/upstream_quick.py
```

`chance.py` checks the recorded source/configuration hash before running. If
editing it for a new experiment, use a new explicit `--prefix` and record
`--freeze-only` before that experiment; do not overwrite previous evidence.
This records a configuration, not proof that its author was blind.

The independent suite passes **18 tests**. The upstream quick commands are
also run, separately from the independent implementation, by
`upstream_quick.py`: the same command arguments and log names as
`tools/run.sh quick`, executed with Python subprocesses because this Windows
environment lacks Bash. The resulting comparison table and command exit
codes are in `results/upstream_comparison.txt` and `upstream_commands.json`.
The comparison reports **19 PASS, 0 FAIL and 3 NOT RUN**. Some rounded
whole-clip values differ: frames 0–119 give 0.92 against expected 0.91;
600–719 give 0.78 against 0.77; 1080–1199 give 0.68 against 0.78. All retain
start 36 at rank 1 and meet the comparison's tolerance. The general-motion
check gives 0.933/0.830 against expected 0.931/0.829. These platform/backend
differences were not causally isolated; the exact output is retained rather
than represented as bit-for-bit agreement. They do not enter the independent
240-frame tracker or its recovery.
The three long upstream searches are not part of that quick reproduction;
their comparison rows explicitly remain NOT RUN.

Environment: Windows 11 x64; Python 3.12.14; NumPy 2.3.5; SciPy 1.18.1;
OpenCV headless 5.1.0.95; Unicorn 2.1.4; Capstone 5.0.9; FFmpeg 9.1.
Full versions: [`results/environment.json`](results/environment.json).
The results directory is exempt from Git newline normalization so the
published evidence retains the exact bytes named by its recorded hashes.

This contribution tests the first 240 frames of the drone video. It does not
test the satellite video, identify an author or rendering date, determine
what imagery was underneath the added motion, or establish what happened
to Malaysia Airlines Flight 370. New code and prose are offered under the
repository's MIT license; existing third-party exclusions remain applicable.
