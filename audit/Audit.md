# Independent falsification audit of the MH370 drone camera shake

**29 November 2026 · Public revision `a175630e66da98eecf50f2d55630fb99180b3a76`**

**The wing and nose move in step with two sequences produced by the legacy After Effects noise algorithm.** I could reproduce the match from the pixels, with independently written mathematics, and with the original numerical routines from both Mac and Windows. I found errors in the written algorithm, the claimed coverage of the start-frame search, and the inference of a 23.976 fps composition. I also found direct evidence that the grain stays in screen coordinates while the underlying scene shakes.

The most defensible description is that the video contains an added motion with the numerical signature of legacy After Effects `wiggle()`. Two low-integer settings, 12 and 13 Hz, reproduce it closely at 24 fps with sampling about a quarter-frame after the nominal time. Frame 36 gives a common early origin for the shake and the independently matched grain counter. The measurements alone leave the authoring application, layer arrangement, original camera geometry, exact evaluation time and history of the underlying imagery open.

This was an AI-assisted audit. The checkers saw the hypothesis and the published results. The original settings were discovered using these images. The later-frame and second-encode comparisons test transfer under stated conditions. None constitutes an independent human review.

## The six claims

| Public claim | Audit finding |
|---|---|
| S1. Measurable shake | Confirmed on decoded pixels and on a separate encode. A new edge estimator also confirms the published horizontal outlier is principally a measurement fault. |
| S2. Reconstructed algorithm | The default one-octave implementation used on the movie passes direct binary checks. Section 1 of the public algorithm document gives the wrong gradient lookup. Nondefault octave limits in the Python also differ from the old dispatcher. |
| S3. Fit and settings | The reported joint correlations reproduce. A 24 fps model predicts later motion better when both frame rates receive the same freedom to choose sampling phase. Translating a still in two dimensions reproduces the two measured edge traces. |
| S4. Uniqueness and chance | The published searches reproduce. They scan a bounded set of starts and parameters. Later integer frames produce competing matches on both axes. Structured negative controls still give strong evidence for the legacy sequence. |
| S5. Version and parity | The older numerical behavior is strongly preferred and explains the odd-even displacement. A later Adobe release contains both math modes. Adobe publicly announced the change in 2014. |
| S6. Shared frame 36 | Confirmed as an early phase under both models. Grain at the published settings rejects the specific long-start alternatives that compete on shake alone. A shared effective index cannot establish a single original composition. |

## Source and published reproduction

I started with the README, exported the tracked revision to a clean copy and ran the quick suite, both 150,000-setting searches, the 75,000-setting Position/Anchor search, the comparator and the figure generator. **16 checks passed, zero failed, zero missing.** The regenerated 240-row CSV and both figure PNGs matched the shipped files byte for byte. The public push run also succeeded. It ran the quick path. The long results here come from the local rerun. [Local comparison](results/Compare.md) · [GitHub run](https://github.com/MickWest/MH370x-Camera-Shake/actions/runs/46304148119)

I fetched the archived YouTube stream again. The archive index SHA-1 and the full download matched the 17,297,887-byte MP4, SHA-256 `f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251`. Its MP4 creation time is 21 August 2016. The stream was captured on 7 January 2019. A separately fetched, digest-checked watch page captured on 27 August 2014 records RegicideAnon and publication on **12 June 2014**. These are three different dates. A second encode from the case collection has an MP4 creation tag of 25 August 2014 and SHA-256 `b9a58663c3cc0f402145be68b012003014ef23a830ac25157b10ec65e80bcc98`. Its date tag alone is weaker provenance than the independently archived YouTube page. [Archived watch page](https://web.archive.org/web/20140827060121/https://www.youtube.com/watch?v=ShapuD290K0) · [Companion provenance record](https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/PROVENANCE.md)

The fresh archive lookup, digests, dates and download comparison are recorded in [ArchiveCheck.json](results/ArchiveCheck.json).

## Independent measurements from the images

The new tracker registered green-channel brightness profiles on 153 wing columns and 59 nose rows between the published sample lines. The median limited the influence of objects crossing the nose. Reference edges were selected by image contrast. For each axis, two amplitude coefficients and an intercept were learned on frames 0–119, then frozen. Frames 120–239 were scored with no new drift, scale or timing fit. The two versions below use the published frame rate and integer phase for an equal comparison. The Vimeo frames were synchronized using a separate cloud patch. All 120 test pictures met the synchronization criterion.

| Held-out pictures | Wing r | Nose r | Wing / nose RMS, pixels |
|---|---:|---:|---:|
| YouTube, legacy noise | .985 | .981 | .175 / .143 |
| YouTube, modern noise | .519 | .716 | .778 / .483 |
| Vimeo, legacy noise | .987 | .962 | .162 / .187 |
| Vimeo, modern noise | .527 | .746 | .787 / .437 |
| Real YouTube edges against a translated rendering of frame 0 | .983 | .979 | .180 / .175 |

The independent wing odd-minus-even displacement was **+.585 px**, against +.583 from the public measurement. On frames 36 and 37 the independent nose residuals were −.325 and +.162 px. The large excursion in the public arithmetic-mean nose trace largely disappears. Conversely, the lowest nose segment retained the oscillation but accumulated a −1.39 px mean error on the test half. Absolute local edge position can drift even when its shake remains recognizable. The flat-still control used real raster resampling and the same measurement procedure. It establishes that the two headline traces alone admit a translation-only construction. [Image measurements](results/ImageResults.json) · [Translation control](results/TranslateStill.json)

I also checked material outside the 240-frame discovery table. In twelve lower-right cloud patches, predictions of vertical frame increments from the fixed 12 Hz sequence ranked **first among the 8,183 tested starts** on frames 240–639, at two spatial blur scales. The correlations were .449 and .439, with runners-up .342 and .325. On frames 640–959 the published phase ranked 4,855th and 5,236th. The later window supports continuation beyond ten seconds. The evidence gives a weak horizontal continuation and no precise stopping frame. These windows were mentioned in the author's earlier work. [Cloud tests](results/CloudPhases.json)

**There is also a small change in wing shape.** Across 618 pixels of wing, I tested differential motion against three separate reference stills translated according to the observed airframe displacement, with and without H.264 encoding. A centered pinhole camera rotation with one gain fitted on the first half explained 12–18% of the remaining held-out differential variance on YouTube and 14–20% on Vimeo, depending on the slope estimator. Its predicted deformation was only .031–.053 px RMS over that span. This favors a small spatial deformation beyond the bulk translation. It gives limited evidence for rotation under the assumed projection. Shear, roll and image formation also affect this statistic. [Differential control](results/WingDifferential.json) · [Projection test](results/WingProjection.json)

## What the clock tests change

The README changed frame rate while holding the subframe evaluation time fixed. It separately showed that moving the evaluation time helps. Testing those parameters **together** reverses the preference. With frequencies held at exactly 12 and 13 Hz, full-clip optimization gives 23.9993 fps on the original nose measure and 24.0002 on the robust one. These results depend on the motion model and are not measurements of project metadata.

For the stronger test, I fit one common phase per clock and the gains only on first-half inter-frame movements, then predicted the 119 movements wholly inside the second half. Each rate had equal freedom. Lower values mean smaller prediction errors.

| Input measurement | Wing / nose RMS at 24000/1001 fps | Wing / nose RMS at 24.000 fps |
|---|---:|---:|
| Published wing and arithmetic-mean nose | .220 / .223 px | **.073 / .107 px** |
| Independent green-channel tracks | .202 / .228 px | **.084 / .150 px** |
| Independently registered Vimeo copy | .196 / .262 px | **.132 / .219 px** |

At 24 fps the fitted phase was +.254 frame on the published training differences, +.246 on the independent YouTube tracks and +.228 on Vimeo. A uniform exposure over the first half of each frame gave .065/.100 px on the published held-out differences. An instantaneous sample at +.25 was already close. The data favor the timing shift much more clearly than a particular shutter mechanism. With unconstrained frequencies or the optional expression time argument, several settings can generate identical samples. [Published clock profile](results/ClockProfile.json) · [Exposure and hold-out tests](results/ShutterAudit.json) · [Independent YouTube clock](results/DroneClock.json) · [Vimeo clock](results/VimeoClock.json) · [Adobe expression reference](https://helpx.adobe.com/after-effects/desktop/work-with-expressions/expression-language-reference/expression-language-reference.html)

![Sampling phase by video quarter and held-out errors for two clocks](results/ClockComparison.png)

With 24 fps the best sampling phase remains close to a quarter-frame in all four successive blocks. At 24000/1001 it moves from +.179 frame to effectively zero. The right panel uses gains and phase learned only from the first half.

## Why the start-frame search was incomplete

The noise repeats after 4,096 cells. A continuous-time repeat can fall between frames. At the exact rate used in the script, the number of frames needed to return to exactly the same sampled phase is **8,192,000 at 12 Hz** and **98,304,000 at 13 Hz**. The published scan stops after 8,183 and 7,554 starts. This matters on plausible composition lengths.

| Start and timing model | Wing, own waveform r | Nose, own waveform r |
|---|---:|---:|
| Frame 36, published timing | +.97636 | −.91192 |
| Frame 98,242, same timing and settings | +.97391 | −.90732 |

Across three hours of candidate starts, frame 36 ranks seventh on each axis individually and first by the smaller absolute correlation of the two at a **common** start. Across the full mathematical joint period, 289 starts exceed .90 in absolute value on both axes. That latter interval exceeds a normal composition. At exactly 24 fps, starts **36 and 98,340** are identical for both waveforms because the 4,096-second joint recurrence lands exactly on a frame. Even inside the published window, the README's “best of the others” values .33/.29 omit starts within two frames of 36. Frame 37 alone scores about .41 on each axis. [Exact scans and ranks](results/SearchAudit.json) · [Adobe composition duration limit](https://helpx.adobe.com/content/dam/help/en/pdf/after_effects_reference.pdf)

The original bounded grid's best unrelated scores reproduced at .474 and .496. Its 300,000 component sequences include 100,000 second components of scalar properties. A separate scan of 125,500 omitted third-component settings for genuine vector properties gave maxima of .480 and .470. In a search allowing a fresh choice of settings and start for each of 31 paired, phase-randomized videos, the entire quick grid reached at most .479/.488. These surrogates preserve both axes' spectra, their cross-spectrum and the odd-even term. Two further groups of 999 controls each, at the two selected settings, randomized the measured phases or shuffled the real gradients among their table slots. Neither group approached the observed joint fit. Removing quadratic drift, parity, the signed-table predictions and the mean-gradient waveforms still left legacy-specific partial correlations of .980 and .877. These tests challenge accidental and generic oscillation explanations. They do not supply a probability for any historical production scenario. [Vector components](results/MissingZ.json) · [Quick-grid null results](results/QuickNull.json) · [Conditional controls](results/SearchAudit.json)

The published contamination test uses one random realization and searches the known planted property. Repeating its full 40-seed Position grid for ten independent contaminating series recovered both true components in **9/10** trials at 50% nominal unrelated power and **2/10** at 75%. At 75%, the individual recovery counts were 3/10 and 6/10. These are results for this plant, search and exact-winner rule. Calling the original realization “the limit of the search” is unjustified. [50% trials](results/plant50.log) · [75% trials](results/plant75.log)

I repeated the **full 150,000-setting grid** on each of 15 paired phase surrogates, allowing independent reselection of the waveform and start for each axis each time. Three of the 15 crossed .50 on at least one axis. The largest scores were .507 and .505, against .976 and .912 in the movie. This directly falsifies .50 as a general chance ceiling while reinforcing the empirical separation. Fifteen trials are insufficient for a precise tail probability. [Full-grid surrogate results](results/FullNull.json)

The recovered seeds and property numbers describe the waveform more securely than they identify literal layers. In the published formula, adding 40,960,000 to both seeds wraps the relevant coordinates by whole table periods and reproduces the traces within 8×10⁻⁹. Distant mathematical property IDs 30,289 and 30,290 also give .975 and .911, although no historical UI property with those IDs was established. Simple seeds 1 and 2 and X/Y Rotation remain economical choices. Redirecting the values, baking keyframes, or using Adobe's optional time argument leaves further authoring histories compatible with the measured tracks. [Seed equivalence](results/GeneratorResults.json) · [Property-number controls](results/PropertyScan.json)

## What actually runs in the historical software

Section 1 of `docs/ALGORITHM.md` adds an extra permutation lookup. The gradient index at corner `(i,j,k)` is `(p[(p[i]+j) % 4096] + k) % 4096`, with grid indices reduced modulo 4096. Using the published prose literally gives **0/78** saved Adobe dump rows and joint video correlations of **.068/.140**. The corrected independent reconstruction reproduces **78/78** rows, all **13,752** stored numeric components to within 5.0×10⁻¹⁰, and the published **.98856/.93952**. The two expression engines contributed identical outputs for the same 39 cases. The public comparison used these data for development. The original 2026 dump also lacks the precise vertical property/layer combination of the reconstruction. [Independent numerical checks](results/GeneratorResults.json)

I checked the original machine instructions with a CPU emulator. On macOS the native emulator failed during initialization. The tests succeeded in a disposable Linux container. No Adobe GUI application was run. For the Mac 12.2.1 test, the original routine initialized its tables and returned the numeric noise for 4,096 random 3D points and the 480 coordinates used by the two shake traces. Its results agreed exactly with the public implementation at the tested precision. The modern-table control had RMS error .742 on the random points. This is an external check on the old table and interpolation; the conversion from a project property and time to a 3D noise coordinate remains a separate part of the test. [Mac 12.2.1 result](results/legacy_linux.json)

The Windows 12.2.1 numerical routine also agreed with the independent legacy reconstruction. The December 2014 Mac 13.2 binary contains **both modes**, selected by the debug-database key `UseBuggyWiggleMath`. Its default is the signed, modern behavior. Both branches were tested. Worst disagreement across these variant tests was 6.11×10⁻¹⁶. The emulator supplied the debug-database response to the Mac routine and the runtime square root to Windows. Exposure of that key through a normal user interface was not established. The January 2014 dispatcher also skips octaves at or below zero and caps them at ten, while the published Python always computes at least one and has no upper cap. The movie fit uses one octave. [Variant outputs](results/EmulatedVariants.json) · [Binary identifiers](results/VersionEvidence.json) · [Windows evidence](results/WindowsMath.json)

Adobe's 1 April 2014 announcement explicitly says its next major version fixes a long-standing Perlin-noise bug and changes the output of `wiggle()`. The Wayback Machine had already captured that notice on **6 April 2014**. Adobe dates the release of CC 2014 (13.0) to **18 June 2014**, six days after the archived publication date of the drone video. The legacy fingerprint is historically consistent with that date. A later build's legacy mode prevents using the fingerprint alone to date a file. The 2025 After Effects, Premiere Pro and Media Encoder copies inspected also share identical arm64 machine instructions in their BEE libraries. That shows shared Adobe code; it does not establish which 2014 host rendered the footage. [Contemporaneous Adobe notice](https://web.archive.org/web/20140406110749/http://blogs.adobe.com/aftereffects/2014/04/new-changed-after-effects-cc-2014.html) · [Adobe release history](https://adobedocs.github.io/after-effects-feature-history/) · [Mac CC 12.2.1 installer](https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg) · [Mac CC 13.2 installer](https://download.adobe.com/pub/adobe/aftereffects/mac/13.x/AfterEffects_CC_13_2_ftr.dmg)

## Grain timing and motion

I repeated the separate Add Grain search on frame 994. With seed and geometry fixed as published, offset **36** scored **.123**, against **.031** for the runner-up among 2,048 offsets. I also scored the newly discovered shake aliases directly. Across frames 74, 204 and 994, grain at offset 36 scored .101, .102 and .123. At offsets 98,242 and 98,340 it scored .009–.026. The two techniques measure different image features from the same footage, and the grain result was known before the shake search. This corroborates a shared effective early clock without assuming that every project used default evaluation times and a single composition. [Alias comparison](results/GrainAliases.json) · [Companion grain study](https://github.com/MickWest/MH370-Noise-Generator)

I tested the README's open question about whether the grain moves with the scene. I trained a fixed chroma-grain filter on frames 994 and 1026, excluded their common grain phase from the early frames, and registered the predicted patterns in four fixed image regions on the remaining 232 frames. A horizontal or vertical gain of 1 would mean the grain follows the corresponding airframe displacement at full strength. The measured own-axis gains across the regions ranged from **−.019 to +.034 horizontally** and **−.053 to −.025 vertically**. Artificially adding the observed scene shift to the same decoded residuals produced gains of **1.017–1.029 horizontally** and **.990–.996 vertically** in the paired injection test. Rotated wrong templates gave median correlations of .036–.040 versus .160–.317 for the matching templates. Two boundary maxima in one quadrant were excluded from its paired result.

The identifiable chroma grain stays effectively fixed in screen coordinates relative to the airframe's oscillation. This favors adding that grain after the scene shake, or compositing an independently stationary grain layer. The test does not identify every noise component in the image. [Registration and injection results](results/grain_motion.log) · [Measurement tool](GrainMotion.py)

## Verification weaknesses

In disposable copies, the final comparator returned success on an empty output directory. A three-row “full search” with an unrelated score of .545 also passed its full-search row. The comparator allows .55 and does not count all the rows. Changing a declared layer index from 1 to 17 still gave “78 lines match,” because the dump checker searched for a replacement seed. Zeroing the genuinely changing third coordinate of a 3D Position fixture also passed its public comparison. A fixed-metadata, dimension-aware independent check caught the corruption. The original input hashes, full row counts and independent comparisons passed in this audit. [Verifier experiments](results/VerifierChecks.txt) · [Strict dump comparison](generator/CheckGenerator.py)

For a verification workflow, make the expected row counts, file hashes, parameter bindings, coordinates and maximum unrelated score explicit for each run mode. Report searches for replacement parameters as diagnostics. For the scientific text, correct the permutation formula and frame-rate conclusion, describe the actual start interval and use “legacy After Effects noise behavior” for the software fingerprint.

## Reproduction

The original suite ran on macOS arm64 with Python 3.11.13, NumPy 2.4.6 and FFmpeg 7.1.1. The additional image and statistical checks used OpenCV 5.0.0 and SciPy 1.16.0. Legacy machine-code tests used Unicorn 2.1.4 under Linux. The scripts below take the public repository path. The binary comparisons require the named vendor libraries. The optional second-encode check requires a local copy. Run the pixel scripts from a **new temporary copy of this directory** because they write their derived tables beside themselves. A clean-copy run of all six pixel scripts using the public video alone reproduced every corresponding numeric value in the audit records.

```sh
python3 -B generator/CheckGenerator.py "$REPO"
python3 -B search/clock_profile.py "$REPO"
python3 -B search/shutter_audit.py "$REPO"
python3 -B search/search_audit.py "$REPO" --full-period --trials 999
python3 -B search/search_null.py "$REPO" --seeds 10 --trials 31
python3 -B search/search_null.py "$REPO" --seeds 200 --trials 15
python3 -B search/extended_grid.py "$REPO" --third-components
python3 -B pixels/MeasureImages.py --drone "$REPO/videos/drone.mp4"
python3 -B pixels/ScoreImages.py --project "$REPO"
python3 -B pixels/CloudPhases.py --project "$REPO"
python3 -B pixels/TranslateStill.py --project "$REPO"
python3 -B pixels/WingDifferential.py --project "$REPO"
python3 -B pixels/ScoreWingProjection.py --project "$REPO"
python3 -B IndependentClock.py "$REPO" pixels/Drone.csv
python3 -B PlantReplicates.py --repo "$REPO" --out "$NEW_TRIAL_DIR"
python3 -B GrainMotion.py --shake-repo "$REPO" --grain-repo "$GRAIN_REPO" --out "$NEW_CSV"
python3 -B GrainAliases.py --grain-repo "$GRAIN_REPO" --video "$REPO/videos/drone.mp4"
python3 -B VerifierChecks.py "$REPO"
python3 -B LegacyNoiseCheck.py --repo "$REPO" "$MAC_12_LIBRARY"
python3 -B generator/CompareExecutableNoise.py --mac13 "$MAC_13_LIBRARY" --win12 "$WIN_12_LIBRARY"
```
