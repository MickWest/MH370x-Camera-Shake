# Replication plan, recorded before new measurements

Target: Mick West's four-step challenge, posted 1 December 2026:
https://x.com/MickWest/status/2127864552171909585

Source revision: `7e7a84c13b35f161fbfe6f0741e11f275c4afd71` of
https://github.com/MickWest/MH370x-Camera-Shake.

This is an AI-assisted, non-blind replication for GitHub user
`jeremydmcgowan-dev`. The agents have read the README and algorithm description,
including the proposed settings. They have not read `docs/EXPECTED.md` before
the new measurements. Agreement with the proposed settings is not an acceptance
criterion; discrepancies and unsupported claims will be reported.

## Four steps

1. Decode the archived source video and independently measure horizontal and
   vertical movement in frames 0 through 239. Do not use the published motion
   table as an input. Use stable edges of the drone itself, with fixed regions
   selected from the first frame. Record video and script hashes, all 240
   measurements, and synthetic translations as a measurement control.
2. Independently implement the documented legacy noise and expression mapping.
   Obtain the 2014 library from Adobe's official update, verify its hashes, and
   compare noise samples against its original machine code in an emulator.
   State explicitly whether the complete expression wrapper was executed.
3. Search a declared parameter grid using only the first 120 frames. Fit gains
   and drift on those frames and score predictions on frames 120 through 239.
   Report both axes, residual errors, and equally flexible wrong-version,
   wrong-seed, and wrong-frequency controls. Do not remove inconvenient frames.
4. Run a finite, equally searched joint-phase-surrogate experiment. Report the
   number of simulations, exceedances, Monte Carlo rank and confidence bound.
   Preserve cross-axis spectral dependence and the odd/even component. State
   the tested null and search scope; do not extrapolate to astronomical odds
   or a posterior probability of fabrication.

## Reporting and contribution

Record exact commands, environment versions, fitted quantities, errors and
limitations. The upstream quick reproduction and comparison are a separate
check, clearly distinguished from independently written measurement and
reconstruction code. Publish code and compact results; exclude installers,
Adobe libraries, full disassemblies, virtual environments and private data.

Expected control behavior before execution: imposed image translations should
be recovered within a stated subpixel tolerance; the independent legacy noise
should agree with the original library to floating-point precision; a planted
template should be found; competing templates receive identical fitting and
search freedom. A genuine discrepancy is an outcome, not a reason to tune the
measurement until the published numbers return.
