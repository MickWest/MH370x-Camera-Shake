# Expected results

Our numbers for each step, from runs of the tools in this repository on 29 November 2026, on 30 November 2026
for the check of Adobe's notice and the whole clip, and on 2 December 2026 for the hold-out block test (Python 3.11,
NumPy 2, FFmpeg 7, macOS arm64). If you want to work blind, read this only after your own run. Small differences in the last
digit can come from other library versions; a different best candidate or a different rank is a real difference.
r is a correlation: 1 means the same shape, 0 means no relation.

## Step 1: the rebuilt wiggle()

`python3 tools/ae_wiggle.py --selftest` prints `selftest passed`. It compares with values stored in the tool.
`wiggle(12, 1)` on X Rotation with seed 1 (layer 2), at frames 36 to 43 of a 23.976 fps timeline, where a frame
lasts 1 / 23.976 s, as in After Effects:

| Version | Values |
|---|---|
| 2014 | +0.629230 +0.437091 -0.103951 +0.115796 -0.283785 +0.241261 -0.437105 -0.566776 |
| 2026 | -0.878535 -0.403665 -0.018409 -0.124745 -0.014052 -0.403203 +0.182181 +0.357824 |

Your own code should give each value to within 0.000002 (the self-test's tolerance). A frame of 1001 / 24000 s
gives values up to 0.00005 away; until 5 December 2026 this table and the tool used it ([`CHANGES.md`](../CHANGES.md)).

530 of the 4,096 gradients are the same in both versions. The smallest gradient number is 0.000 (2014) and -1.000
(2026).

`python3 tools/check_adobe_notice.py` (Adobe's notice of 1 April 2014; 510 common settings, 2 minutes each at 24
frames a second; ends with PASS):

| Version | Mean | Settings with a negative mean | Time below 0 | Standard deviation | Flat frame steps | Mean at 200,000 random points |
|---|---|---|---|---|---|---|
| 2014 | -0.049 (median -0.055) | 65 % | 56 % | 0.372 | 1.7 % | -0.0014 |
| 2026 | -0.002 (median -0.002) | 57 % | 50 % | 0.442 | 1.5 % | +0.0011 |

## Step 2: the measured shake

`tools/measure_shake.py` on [`videos/drone.mp4`](../videos/drone.mp4), frames 0-239: up-down standard deviation 0.942 px, odd frames
minus even frames +0.583 px; left-right standard deviation 0.664 px, odd minus even -0.037 px. The table is the
same as [`data/measured_shake.csv`](../data/measured_shake.csv) to 0.02 px (on our computer: to 0.0001 px).

## Step 3: the fit with fixed settings (`tools/fit_wiggle.py`)

| | Up-down | Left-right |
|---|---|---|
| 2014 noise: r with its own wiggle | +0.976 | -0.912 |
| 2014 noise: r with both wiggles; share of the variance; rest | 0.989; 98 %; 0.14 px | 0.940; 88 %; 0.23 px |
| Sizes (px for one unit of its own and of the other wiggle) | +2.41, +0.15 | -1.61, -0.34 |
| Odd frames minus even frames: measured; the 2014 wiggles | +0.58; +0.61 px | -0.04; -0.10 px |
| Start frame 36: rank among the start frames of one noise cycle; largest of those more than 2 frames away | 1 of 8,183; 0.331 | 1 of 7,554; 0.289 |
| A start outside that cycle: frame 98,242 | +0.974 | -0.907 |
| Frames 0-119 alone: r at start frame 36, rank | +0.981, 1 | -0.845, 1 |
| Frames 120-239 alone: r at start frame 36, rank | +0.961, 1 | -0.947, 1 |
| 2026 noise: r with both wiggles; share of the variance | 0.569; 32 % | 0.702; 49 % |
| 2026 noise: odd minus even of the wiggles | +0.01 px | -0.00 px |

The sign of r with one wiggle depends on which way the picture moves for a positive rotation; it carries no
meaning here. Left-right without frames 34-38: 0.974 (95 % of the variance). Left-right with the robust measure:
0.973. With the wiggle taken 0.1 frame later the fit is a little better: +0.982 and -0.920.

The clock (section 5 of `fit_wiggle.py`; 2014 noise). Sampling time and sizes fitted on the frame steps inside
frames 0-119; the steps inside frames 120-239 predicted:

| Frame rate | Sampling time | Held-out steps, up-down | Held-out steps, left-right | Fit of frames 0-239 at that time |
|---|---|---|---|---|
| 23.976 (24000/1001) | +0.16 frame | 0.218 px | 0.221 px | 0.991 and 0.942 |
| 24.000 | +0.25 frame | **0.072 px** | **0.106 px** | **0.997 and 0.951** |

One setting changed (2014 noise, r with the direction's own wiggle; bold = the setting that the search found):

| Changed | Up-down (12 Hz, seed 1, property 10) | Left-right (13 Hz, seed 2, property 11) |
|---|---|---|
| Frequency -1, -0.1, -0.02, 0, +0.02, +0.1, +1 Hz | -0.06, +0.26, +0.89, **+0.98**, +0.93, +0.36, -0.08 | -0.03, -0.24, -0.81, **-0.91**, -0.87, -0.34, -0.01 |
| Frames a second 23.976, 24, 25, 29.97, 30 | **+0.98**, +0.95, +0.02, +0.04, +0.04 | **-0.91**, -0.87, +0.01, +0.12, +0.12 |
| Frames a second 24, 25, 29.97, 30, with the frequency changed in step (the same cycles in each frame): at the best whole start frame; at the best start between frames | +0.98 at 36; +0.98. +0.92 at 35; +0.98. +0.80 at 32; +0.98. +0.80 at 31; +0.98 | -0.91 at 36; -0.92. -0.83 at 35; -0.92. -0.73 at 32; -0.92. -0.71 at 31; -0.92 |
| Start frame 34, 35, 36, 37, 38 | +0.12, +0.29, **+0.98**, +0.41, +0.14 | -0.09, -0.30, **-0.91**, -0.41, -0.12 |
| Seed 0, 1, 2, 3, 4 | +0.20, **+0.98**, +0.34, +0.24, +0.11 | +0.03, -0.21, **-0.91**, -0.43, -0.14 |
| Property number 7 to 14 | +0.72, +0.87, +0.95, **+0.98**, +0.93, +0.77, +0.47, +0.24 | -0.43, -0.68, -0.82, -0.89, **-0.91**, -0.87, -0.72, -0.48 |
| A second octave, amp_mult 0.25, 0.5 | +0.95, +0.87 | -0.89, -0.82 |

The whole clip (`python3 tools/whole_clip.py`; the general measure of `tools/test_other_video.py`, OpenCV 5.1.0;
2014 noise, 24 frames a second, sampled 0.25 frame late, nothing fitted). For each window of 120 frames: |r| at
start frame 36, its rank among 8,192 (up-down) and 7,562 (left-right) start frames, and the best |r| of the start
frames more than 2 frames from 36. Steps that the phase correlation got wrong (more than 6 robust SDs from the
window's median) are left out, the same for every start frame; the step SD is of the steps kept. * = frame steps
above 3 px. Other computers give the same ranks of 1, and r within about 0.1: in window 1080-1199, where the picture
moves fastest, two of GitHub's machines gave 0.68 and 0.80 for our 0.78, because one large step falls on one side or
the other of the rule (the comparison allows 0.12 for r and asks for the first rank). Ends with PASS:

| Frames | Up-down: step SD px; steps left out; r; rank; best other | Left-right: step SD px; steps left out; r; rank; best other |
|---|---|---|
| 0-119 | 0.46; 0; **0.91; 1**; 0.55 | 0.34; 0; 0.78; 1; 0.39 |
| 120-239 | 0.39; 0; **0.98; 1**; 0.61 | 0.30; 0; 0.93; 1; 0.44 |
| 240-359 | 1.16; 2; 0.22; 26; 0.28 | 0.90; 4; 0.11; 1,918; 0.37 |
| 360-479 | 2.33; 1; 0.61; 1; 0.46 | 8.14*; 1; 0.19; 1; 0.17 |
| 480-599 | 4.22*; 4; 0.56; 1; 0.53 | 5.25*; 6; 0.17; 14; 0.22 |
| 600-719 | 7.66*; 0; **0.77; 1**; 0.48 | 9.03*; 0; 0.45; 1; 0.28 |
| 720-839 | 6.52*; 0; **0.83; 1**; 0.58 | 9.26*; 0; 0.31; 1; 0.25 |
| 840-959 | 6.07*; 1; 0.90; 1; 0.57 | 7.74*; 1; 0.47; 1; 0.27 |
| 960-1079 | 0.07; 17; 0.04; 5,656; 0.34 | 0.09; 18; 0.00; 7,546; 0.48 |
| 1080-1199 | 15.85*; 0; **0.78; 1**; 0.58 | 14.70*; 2; 0.77; 1; 0.38 |
| 1200-1319 | 6.32*; 2; **0.71; 1**; 0.51 | 2.79; 33; 0.22; 456; 0.42 |
| 1320-1439 | 0.25; 2; 0.32; 9; 0.36 | 0.25; 21; 0.20; 558; 0.42 |
| 1440-1559 | 0.09; 35; 0.15; 1,085; 0.37 | 0.08; 38; 0.04; 5,493; 0.40 |
| 1560-1679 | 0.07; 45; 0.06; 4,682; 0.38 | 0.08; 40; 0.07; 4,155; 0.44 |

The PASS line needs rank 1 up-down in the six windows in bold. With `--fps 23.976 --phase 0` (the clock of the
other tools), start frame 36 ranks first up-down in frames 0-239, 360-479 and 600-719 only (0.90, 0.98, 0.56 and
0.50), and left-right in frames 0-239 and 360-479; after frame 719 it ranks 12th or lower on both axes.

The count of information (`python3 tools/information.py`, after the whole clip, about 1 to 2 minutes;
`docs/INFORMATION.md`): 20,000 random wiggles give pooled chance spreads of 0.073 (up-down) and 0.075 (left-right),
so 188 and 179 independent samples with the searches' measure. By rate (4,000 random wiggles at each of 125 rates):
90 and 156 at the match's own rate, and 89 (15 Hz at 29.97) and 92 (3 Hz at 30) at the fewest; frame steps up-down
only 17 at the match's own rate. All the searches: log2(9.8e10) = 36.5 bits, plus 4 bits for the sign of r and the
choices of the analysis: a budget of 40.5 bits; with the fewest samples chance reaches at most r 0.68 and 0.68.
Checks of the rule: the largest of the 20,000 random wiggles, predicted 0.32 and 0.32, found 0.33 and 0.31; the
rotation search (N = 4.3e9, 32.0 bits), found 0.474 and 0.496 (with `out/search_full.csv`), predicted 0.46 and 0.47
with the pooled count and 0.58 and 0.59 rate by rate (10.6 bits generous to chance); the tail of the 500,000 random
wiggles by rate, 15.5 and 15.5 bits against 18.9. The match holds 199 and 201 bits at its own rate (2026 noise: 24
and 68), 198 and 118 with the fewest samples, so 157 and 78 above 40.5; the later windows: 12 first ranks of 24, 155
bits (91 up-down, 64 left-right), 131 after paying 24 bits for the choice of windows (79 up-down, 52 left-right; the
texts give the directions apart). Ends with PASS. (Before 30 November 2026 the tool used the
pooled count for the match, 414 and 230 bits, and a budget of 36.5 bits.)

## Step 4: the quick search, the hold-out and the planted control

| Run | Best candidate, up-down | Best candidate, left-right | All candidates that are not relatives of the best |
|---|---|---|---|
| `search_wiggle.py` (7,500 candidates) | X Rotation, seed 1, 12 Hz, 23.976 fps, start frame 36: r +0.976 | Y Rotation, seed 2, 13 Hz, 23.976 fps, start frame 36: r -0.912 | at most 0.44 and 0.45 |
| `--frames 0-119` (the hold-out) | the same: +0.981 | the same: -0.846 | at most 0.60 and 0.65 |
| `--plant --seeds 1-40` (half of the power unrelated) | the planted Position wiggle with seed 7: +0.70 | the same: +0.67 | at most 0.44 |
| `--seeds 0-0 --props all` (the top layer; 1,000 candidates) | X Rotation, seed 0, 12 Hz, 23.976 fps, start frame 37: +0.719, a relative of the setting above | Orientation, 2 Hz: +0.435 | at most 0.40 and 0.43 |

The hold-out block test (`python3 tools/holdout_blocks.py`, about 20 seconds; `docs/INFORMATION.md`, section 7): the
hold-out search chose the same two settings; with them and the sign of r fixed by frames 0-119, frames 120-239 match
at r +0.9609 up-down and +0.9469 left-right. Autocorrelation of frames 120-239 at lags 1 to 6, with the odd-even step
taken out: +0.42 -0.18 -0.20 -0.12 +0.03 +0.08 up-down (step +0.64 px) and +0.32 -0.02 -0.09 -0.01 -0.04 -0.08
left-right.

| Pieces of frames 120-239 | Orders that reach r, up-down / left-right | All orders | Next best order: up-down / left-right | p in each direction |
|---|---|---|---|---|
| 15 pieces of 8 frames | 1 / 1 | 15! = 1.308 x 10<sup>12</sup> | 0.9451 / 0.9167 | 1 in 1.31 x 10<sup>12</sup> |
| 10 pieces of 12 frames | 1 / 1 | 10! = 3.629 x 10<sup>6</sup> | 0.9157 / 0.8841 | 1 in 3.63 x 10<sup>6</sup> |
| `--lengths 6`: 20 pieces of 6 frames | 1 / 1 | 20! = 2.433 x 10<sup>18</sup> | 0.9551 / 0.9376 | 1 in 2.43 x 10<sup>18</sup> |

Calibration on 2,000 made shakes (20,000 random orders each): P(p <= 0.05, 0.01, 0.001) = 0.044, 0.0090, 0.0005 with
8 frames and 0.052, 0.0140, 0.0015 with 12 frames. Ends with PASS.

## Step 5: the full searches

| Run | Best candidate, up-down | Best candidate, left-right | All others: median, largest |
|---|---|---|---|
| `--seeds 1-200` (150,000 candidates, 2014 noise) | X Rotation, seed 1, 12 Hz, 23.976 fps, start frame 36: +0.976 | Y Rotation, seed 2, 13 Hz, 23.976 fps, start frame 36: -0.912 | 0.295, 0.474 and 0.300, 0.496 |
| `--seeds 1-200 --version 2026` | the same candidate: -0.558 | the same candidate: +0.672 | 0.298, 0.463 and 0.305, 0.484 |
| `--props position,anchor --seeds 1-300` (75,000 candidates) | Position, seed 2, 12 Hz, 24 fps, start frame 36: -0.547 (a weak relative of the X Rotation wiggle: the same frequency and start) | Anchor Point, seed 174, 4 Hz: -0.472 | 0.30, 0.47 |

With `--plant --plant-share 0.75` (three quarters of the power unrelated) the planted wiggle is the best candidate
up-down (r 0.50) and is not the best candidate left-right (0.45).

## The check against After Effects itself

`python3 tools/check_after_effects.py` on [`aftereffects/wiggle_dump.txt`](../aftereffects/wiggle_dump.txt) (After Effects 26.5x89, 29 November
2026): `78 lines match, 0 do not`; the largest difference is 5.0e-10, for amplitudes of 1, 30 and 100. Each line
matches at its stated reading; no line needs another one. `--selftest` also shows that a line with a wrong layer
number and a 3D line with its third number zeroed do not match.

After Effects' own values of the "rig" comp against the measured shake (frames 36 to 275 of the comp):
`wiggle(13, 1)` on Y Rotation of layer 3, the left-right setting of the video, gives +0.672, as the rebuilt 2026
version does. All other lines of that comp give between -0.30 and +0.19. That dump has no line with the up-down
setting; the script now has one.

## The test for other videos, on the drone video

`python3 tools/test_other_video.py --drone` (also in `tools/run.sh quick`): the two wiggles at start frame 36 give
0.931 (up-down) and 0.829 (left-right) with the general measure (frame-to-frame steps, phase correlation over 90 %
of the frame), the best of all start frames, and the quick search finds the same two settings. Our results on
other videos are in `data/other_videos_shake.tsv`; the videos are not in this
repository, so those rows can be repeated only with copies of the videos from their sources.

## The tests of the challenge of 30 November 2026

[`tools/challenge_tests.py`](../tools/challenge_tests.py), for entry 3 of [`RESPONSES.md`](RESPONSES.md). Our runs
of 30 November 2026 (Python 3.11, NumPy 2.4, OpenCV 5.1.0, FFmpeg 7, macOS arm64). They are not part of
`tools/run.sh all` or of the comparison below. Values are up-down / left-right. For a video, px are px of the 640-px
frame of the whole-frame measure; for the measured shake (`oddeven`), px of the 1280-px video.

`vibration` (also in `bash tools/run.sh challenge`; ends with PASS). The two fixed settings at every start frame of
one noise cycle; for the made vibrations, the median of 20 draws and, in brackets, the largest:

| Motion | Best r, 2014 table | Lead over the next start frame | Best r, 2026 table |
|---|---|---|---|
| The drone's measured shake | 0.976 / 0.912, at start frame 36 | 0.645 / 0.623 | 0.558 / 0.672, at start frame 36 (the next: 0.329 / 0.265) |
| A pure tone at 12 and 13 Hz | 0.37 / 0.29 (0.40 / 0.32) | 0.004 / 0.005 (0.011 / 0.019) | 0.09 / 0.11 (0.13 / 0.15) |
| An engine with a wandering frequency and harmonics | 0.25 / 0.24 (0.37 / 0.32) | 0.003 / 0.007 (0.015 / 0.020) | 0.12 / 0.17 (0.18 / 0.19) |
| An engine line at 6 and 6.5 Hz | 0.35 / 0.33 (0.41 / 0.37) | 0.005 / 0.007 (0.018 / 0.031) | 0.18 / 0.20 (0.27 / 0.23) |
| A mount resonance at 12 and 13 Hz | 0.17 / 0.19 (0.21 / 0.23) | 0.004 / 0.010 (0.018 / 0.030) | 0.15 / 0.17 (0.19 / 0.20) |

The best start frame is within 2 frames of 36 in 1 draw (the pure tone, up-down) of the 160 series.

`vibration --search` and `vibration --holdout`, on the first draw of each kind. The hold-out: the best setting of
frames 0-119 (frame steps), then the same setting and sign on the 120 later frame steps, and the rank of its start
frame there:

| Motion | Full search on positions: best r, at | Hold-out, frames 0-119 | Later frame steps | Rank of the start frame; best other start frame |
|---|---|---|---|---|
| A pure tone | 0.553 at 12 Hz / 0.480 at 13 Hz | 0.783 (12.5 Hz at 25 fps) / 0.702 (13 Hz) | +0.509 / +0.438 | 3,954 of 8,192; +0.78 / 415 of 7,554; +0.72 |
| An engine | 0.505 at 12 Hz / 0.478 at 22 Hz | 0.774 (12.5 Hz at 25 fps) / 0.713 (13 Hz) | +0.395 / +0.283 | 3,586 of 8,192; +0.65 / 1,848 of 7,561; +0.69 |
| An engine line | 0.600 at 12 Hz / 0.500 at 13 Hz | 0.767 (12 Hz) / 0.710 (11 Hz at 24 fps) | +0.445 / +0.342 | 1,276 of 8,183; +0.78 / 1,285 of 8,936; +0.68 |
| A mount resonance | 0.390 at 18 Hz / 0.428 at 24 Hz | 0.665 (25 Hz at 24 fps) / 0.640 (24 Hz at 24 fps) | -0.015 / +0.075 | 2,153 of 3,932; +0.39 / 1,197 of 4,096; +0.47 |

`oddeven` (also in `bash tools/run.sh challenge`; ends with PASS). Odd against even frames: 0.58 px up-down, 0.04 px
left-right. A steady tone of the setting's own frequency holds 10 % (12 Hz, up-down) and 4 % (13 Hz, left-right) of
the power of the measured shake. r at start frame 36 and the best other start frame; start frame 36 ranks first in
every row:

| | Up-down, positions | Up-down, frame steps | Left-right, positions | Left-right, frame steps |
|---|---|---|---|---|
| As measured | 0.976; 0.331 | 0.982; 0.499 | 0.912; 0.289 | 0.925; 0.348 |
| Alternation taken out | 0.921; 0.300 | 0.800; 0.266 | 0.912; 0.289 | 0.926; 0.347 |
| A tone of 12 Hz (up-down) or 13 Hz (left-right) taken out | 0.920; 0.300 | 0.797; 0.274 | 0.882; 0.290 | 0.830; 0.234 |

The wiggle itself, over one cycle of the noise: a tone of its own frequency holds 5.3 % (12 Hz) and 5.1 % (13 Hz) of
its power with the 2014 table, and 0.0 % with the 2026 table.

`window` (also in `bash tools/run.sh challenge`): drone frames 1056-1295. Frame-step SD 13.53 / 26.82 px. The rule
of `tools/whole_clip.py` leaves out three left-right steps: frames 1093 to 1094 (+270 px), 1190 to 1191 (+239 px)
and 1196 to 1197 (+70 px); without them the left-right SD is 12.47 px. In the frame steps, 11 % / 26 % of the power
is below 3 Hz; the strongest line above 3 Hz is at 12.0 Hz (59 times the median) / 10.9 Hz (5 times).

| Clock | Up-down: r at 36; rank; best other | Left-right: r at 36; rank; best other; steps left out |
|---|---|---|
| 24 frames a second, 0.25 frame late | 0.719; 1 of 8,192; 0.447 | 0.623; 1 of 7,562; 0.274; 3 |
| The same, every step kept | 0.719; 1; 0.447 | 0.312; 1; 0.215; 0 |
| 23.976 at the frame time | 0.247; 2,447 of 8,184; 0.417 | 0.160; 465 of 7,554; 0.267; 3 |
| The same, every step kept | 0.247; 2,447; 0.417 | 0.226; 6; 0.258; 0 |
| 23.976, one frame earlier (start frame 35) | 0.708; 1; 0.417 | 0.616; 1; 0.267; 3 |
| The same, every step kept | 0.708; 1; 0.417 | 0.332; 1; 0.258; 0 |

Other sampling times at 24 frames a second (r at start frame 36 / its rank): up-down, -0.5 frame: 0.08 / 7,998;
-0.25: 0.37 / 1; 0: 0.65 / 1; +0.25: 0.72 / 1; +0.5: 0.66 / 1; +0.75: 0.32 / 3. Left-right: 0.04 / 5,237; 0.33 / 1;
0.53 / 1; 0.62 / 1; 0.53 / 1; 0.26 / 5.

The part of the frame steps that follows the wiggle: 23.65 / 17.67 px for one unit of the wiggle, SD 9.73 / 7.76
px, and the rest of the steps SD 9.40 / 9.76 px. In frames 0-239: 0.89 / 0.63 px for one unit, SD 0.40 / 0.27 px,
the rest 0.18 / 0.19 px. The ratio of the sizes is 26.5 / 27.9.

`window --start 0` (frames 0-239, the same test): 0.915; 1 of 8,192; 0.477 up-down and 0.823; 1 of 7,562; 0.347
left-right. In the frame steps, 19 % / 27 % of the power is below 3 Hz; the strongest line above 3 Hz is at 12.0 Hz
(59 times the median) / 11.0 Hz (14 times).

`window --search` (the full search on the frame steps of frames 1056-1295, every step kept): up-down, X Rotation,
seed 1, 12 Hz, 23.976 fps, start frame 1,091, r 0.709 (the result's own setting); the best with another frequency
for each frame 0.422. Left-right: Orientation, seed 50, 17 Hz, 24 fps, r 0.350.

`window --setting`, the two settings of the post's report for this segment, each at every start frame of its cycle
(the result's settings are at start frame 1,092 there):

| Setting | Up-down steps: best start frame, r; the next | Left-right steps: best start frame, r; the next | Beside the result's wiggle at 1,092 |
|---|---|---|---|
| `zoom,2,13,24` (the post's left-right setting) | 6,239, 0.257; 0.244 | **1,092**, 0.507; 0.269 (every step kept: 1,092, 0.295; 0.222) | up-down 0.00, left-right 0.82 |
| `scale,6,12,23.976` (the post's up-down setting) | 4,939, 0.433; 0.423 | 7,477, 0.219; 0.218 | up-down 0.25, left-right 0.10 |

`holdout` (the search on frames 0-119; then the same setting and sign on the later frames, the rank of its start
frame there, and the best other start frame):

| Run | Frames 0-119 | Later frames | Rank; best other |
|---|---|---|---|
| `holdout --drone` (frame steps) | X Rotation, seed 1, 12 Hz, 23.976 fps, start frame 36 (+0.943) / Y Rotation, seed 2, 13 Hz, 23.976 fps, start frame 36 (-0.804) | +0.983 / +0.934 | 1 of 8,183; +0.54 / 1 of 7,554; +0.44 |
| `holdout --drone --positions` | X Rotation, seed 199, 2 Hz, 30 fps, start frame 10,006 (-0.958) / the same at 29.97 fps, start frame 9,994 (-0.951) | +0.066 / +0.418 | 18,376 of 61,440; +0.41 / 1,145 of 61,378; +0.64 |
| `holdout VIDEO` (the post's clip, frame steps) | Z Rotation, seed 35, 2 Hz, 29.97 fps, start frame 30,523 (+0.811) / Y Rotation, seed 166, 2 Hz, 30 fps, start frame 21,771 (-0.859) | -0.210 / -0.134 | 55,514 of 61,378; +0.52 / 46,487 of 61,440; +0.64 |
| `holdout VIDEO --positions` | Scale, seed 138, 2 Hz, 29.97 fps, start frame 60,945 (+0.957) / Orientation, seed 165, 2 Hz, 30 fps, start frame 4,177 (-0.935) | -0.123 / -0.108 | 39,699 of 61,378; +0.93 / 39,845 of 61,440; +0.88 |

The post's clip is the largest video that X serves for the post (1280 x 2712, 239 frames that decode, SHA-256
`38841776e94b61d54ffbeac5c44fe5dd0e185f3a8cee0dafe78b5ce8b41809d2`; not in this repository). The picture moves over
146.0 px up-down and 280.1 px left-right; frame-step SD 1.07 / 2.24 px; 80 % / 90 % of the power of the frame steps
is below 3 Hz, and the strongest line above 3 Hz is at 4.7 Hz (6 times the median) in both directions.

`reversed` (the full search on whole-frame positions; the count of independent samples changes by about 1 with the
random draw, and the predicted r by 0.01):

| Run | As filmed | Run backward | Chance at 2 Hz |
|---|---|---|---|
| `reversed VIDEO` (the post's clip) | X Rotation, seed 41, 2 Hz, 29.97 fps, start frame 27,592 (0.896) / Zoom, seed 134, 2 Hz, 30 fps, start frame 12,840 (0.870) | Y Rotation, seed 40, 2 Hz, 30 fps (0.880) / X Rotation, seed 50, 2 Hz, 25 fps (0.853) | 21.8 / 26.3 independent samples; 653,452,800 series tried in each direction; predicted best r 0.919 / 0.887 |
| `reversed --drone` (frames 0-239; the picture moves over 31.0 / 31.2 px) | X Rotation, seed 194, 2 Hz, 30 fps (0.876) / Y Rotation, seed 77, 2 Hz, 29.97 fps (0.868): not the result's settings | 0.879 / 0.879, at 2 Hz | 23.8 / 22.1 independent samples; predicted best r 0.905 / 0.917 |

`fixed` (the drone's two settings on frame steps, at every start frame):

| Run | Best start frame, r; the next | At start frame 36 |
|---|---|---|
| `fixed --drone`, as filmed | 36, 0.931; 0.485 / 36, 0.829; 0.351 (the same as `tools/test_other_video.py --drone`) | the same |
| `fixed VIDEO` (the post's clip), as filmed | 489, 0.144; 0.131 / 6,649, 0.124; 0.122 | 0.049 / 0.005 |
| `fixed VIDEO`, the power check (the drone's two wiggles added) | 36, 0.533; 0.291 / 36, 0.230; 0.152 | found, but below the strict rule of 0.8 |

`tools/test_other_video.py` stops on this clip, because it needs exactly 240 frames and the clip has 239 that decode;
`fixed` runs the same test on 200 to 240 frames. The power check of `fixed --drone` has no meaning: the drone video
holds the wiggles already.

## The stabilized video ([`STABILIZE.md`](STABILIZE.md))

`python3 tools/stabilize.py all` (not part of `tools/run.sh` or the comparison below):

| Step | Result |
|---|---|
| `track` | airliner found (40 px or more, not at an edge) in 582 of 1489 frames |
| `zoom` | sizes 2.426 px (up-down) and -1.630 px (left-right), fitted with the clock of 24 frames a second read 0.25 frame late; one step in gap 554-586 at frame 587 (13.6 to 17.9) and in gap 705-720 at frame 719 (15.6 to 14.5); 240 frames wide shot, 740 airliner, 49 fitted steps, 460 interpolated; offsets x -59.4 to 58.9 px, y -94.8 to 88.3 px; the same as `data/zoom_curve.csv` |
| `check`, airliner | 16 windows of 48 frames; up-down correlation of the frame steps with the wiggle: median 0.99 before (0.90 or more in 13), -0.04 after (after: -0.36 to +0.17) |
| `check`, wide shot | wing edge 0.93 px to 0.08 px (r +0.99 to +0.01); nose edge, mean of the rows, 0.66 px to 0.21 px (r -0.92 to -0.01); nose edge, median of the rows, 0.67 px to 0.10 px (r -0.88 to +0.01) |
| `ae` | offsets x -59.4 to 58.9 px, y -94.8 to 88.3 px; the same as the render's to 0.001 px |
| `control`, continuity | wiggle frame values, up-down / left-right: correlation of neighbors +0.39 / +0.32; RMS value 0.39 / 0.38, RMS frame-to-frame step 0.43 / 0.44 units; largest step over 1, 0.1, 0.01 and 0.001 frame: 1.2521, 0.1545, 0.0155, 0.0016 / 1.3102, 0.1642, 0.0165, 0.0016; zoom: median change 0.14 % a frame, over 5 % at frames 587 (+31.7 %), 598 (-5.1 %), 719 (-7.1 %), 1192 (-5.1 %), 1212 (-10.4 %), 1224 (-8.1 %), 1406 (-7.5 %) |
| `control` | offset steps up-down: RMS 16.92 px, from the wiggle 16.92 px, from changes of the zoom 0.251 px (0.02 % of the variance; largest 7.85 px, frame 586); left-right: 11.96, 11.95, 0.148 px; the airliner's up-down shake left (median SD of frame steps, 16 windows): nothing 15.59 px, the zoom alone 15.58, zoom x 2014 wiggle 2.85, 2014 wiggle 1 / 2 / 24 frames later 25.43 / 21.31 / 17.86, 2026 wiggle 27.19, seed 2 25.44, seed 3 19.10 |
| `compare --video` (the After Effects 26.5 render of the `ae` script, 30 November 2026; not included) | 1489 frames; 1485 match the same frame best, 4 a neighbor (811, 813, 935, 973: near-ties); shift in 239 frames with detail: mean (-0.007, -0.002) px, median 0.065 px, 95th percentile 0.148 px, largest 0.520 px |

## The comparison

`python3 tools/compare_expected.py out --all` after `bash tools/run.sh all`: 21 pass, 0 fail, 0 not run, exit
status 0. Without the full searches (`bash tools/run.sh quick`), 18 pass and 3 not run (exit status 0, and 1 with
`--all`). Before 30 November 2026 there were 19 checks; the check of Adobe's notice and the whole clip were added.
(This line then said "15 pass and 4 not run" without the full searches; the tools gave 16 and 3.)
