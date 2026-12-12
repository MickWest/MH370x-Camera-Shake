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

## The contrails against the airliner ([`CONTRAILS.md`](CONTRAILS.md))

`python3 tools/contrail_blur.py all` (also `bash tools/run.sh contrails`; not part of `tools/run.sh all` or of the
comparison below). The `tests`, `blur` and `held` steps each end with PASS. Brackets give the values of the same step on the
grain-free copy (`--video`, [`CONTRAILS.md`](CONTRAILS.md), "Run it"). "±" is the SD over new draws of the steps or
pairs in blocks of 12 (300 draws in `tests`; 500, 1,000 or 2,000 in `blur`).

| Step | Result |
|---|---|
| `track` | frames 470-930: airliner found in 369, contrails (4 strips or more) in 287 [283]; in the blue color plane 206 on a contrail against 180 beside it, in brightness 38.0 against 33.3 |
| `tests`, steps | frames 590-920: 192 frame steps [195] with the airliner whole, both contrails measured and no orb crossing the airliner; the contrails slope by -0.0791 px a px [-0.0795]; these steps end in frames 592-608, 616-621, 625-675, 711-741, 745, 748-749, 754-757, 760-764, 769, 774-775, 778-784, 787-790, 844-890, 895-897, 901-911; the 14 steps of frames 481-553 end in frames 523-525, 530-539, 542 [19 steps: 523, 526-543]; the zoom is 12.2 to 17.8 times the wide shot (median 14.3) [14.2], so one unit of the up-down wiggle moves the picture by 31 to 45 px (median 36 px) [30 to 44] |
| `tests` A, airliner | read +0.243 ± 0.004 frame after the frame time [+0.243 ± 0.005]; size 2.424 ± 0.022 px [2.417 ± 0.021]; explains 94.2 % of its steps [94.3 %]; at the frame time 82.5 % [82.9 %] |
| `tests` A, contrails | read +0.007 ± 0.004 frame after the frame time [+0.006 ± 0.003]; size 2.512 ± 0.019 px [2.502 ± 0.018]; explains 96.0 % [96.3 %]; a quarter frame late 83.6 % [84.1 %]; share of the left-right wiggle -0.126 ± 0.016 px, expected from the slope -0.133 [-0.127 ± 0.014, -0.134] |
| `tests` A, the two | the airliner's reading time minus the contrails' +0.236 ± 0.005 frame [+0.237 ± 0.003]; the airliner's size against the contrails' 0.965 ± 0.007 [0.966 ± 0.005]; the contrail measure's noise: upper minus lower step SD 1.11 px, so their mean about 0.56 px [0.51, 0.26]; an average over an exposure centered a quarter frame late gives 0.989 (0.25 frame), 0.975 (0.375), 0.955 (0.5), 0.930 (0.625), 0.900 (0.75), 0.823 (1.0) |
| `tests` A, controls: the other plane | the airliner measured in the blue color plane: +0.243 ± 0.004 frame, size 2.418 ± 0.022 px [+0.245 ± 0.005, 2.417 ± 0.019]; the contrails measured in brightness (191 steps [194]): +0.016 ± 0.004, 2.480 ± 0.022 px [+0.017 ± 0.004, 2.470 ± 0.022]; on those steps, the contrails in the blue plane: +0.008 ± 0.004, 2.519 ± 0.024 px [+0.008 ± 0.003, 2.508 ± 0.020]; the airliner: +0.244 ± 0.005, 2.434 ± 0.027 px [+0.245 ± 0.005, 2.429 ± 0.021]; the contrails' size in brightness against the blue plane 0.985 ± 0.004 [0.985 ± 0.004]; with it the airliner's size is 0.981 ± 0.008 of the contrails' [0.983 ± 0.007]; the two measures of one step differ by 0.92 px (SD) [0.87] |
| `tests` A, controls: stretch, place, zoom | frames 590-680: airliner +0.243 ± 0.007 (74 steps), contrails +0.006 ± 0.005 [+0.241 ± 0.006, +0.002 ± 0.003]; frames 710-800: +0.245 ± 0.009 (57 steps), +0.010 ± 0.006 [+0.251 ± 0.011 (60 steps), +0.014 ± 0.010]; frames 840-920: +0.242 ± 0.002 (61 steps), +0.004 ± 0.016 [+0.243 ± 0.001, +0.008 ± 0.006]; the third of the strips nearest the airliner (x about 749 px): +0.005 ± 0.004, size 2.539 ± 0.019 px [751 px; +0.005 ± 0.003, 2.537 ± 0.015]; the farthest third (x about 1044 px): +0.008 ± 0.008, 2.529 ± 0.022 px [+0.004 ± 0.005, 2.522 ± 0.018]; the airliner is at x 387 to 891 px; with one zoom (14) for all frames: airliner +0.244, contrails +0.006 [+0.245, +0.007] |
| `tests` B, frames 590-680 | 74 steps; measured SD 6.05 px, computed 6.31 px; r 0.989; 97.6 % explained; 0.95 px left; slope 0.948 ± 0.031; upper contrail alone r 0.985, lower 0.984 [SD 5.96, 6.28 px; r 0.996; 98.9 %; 0.62 px; slope 0.944 ± 0.013; 0.996, 0.996] |
| `tests` B, frames 710-920 | 118 steps; measured SD 5.17 px, computed 5.42 px; r 0.976; 94.7 % explained; 1.19 px left; slope 0.931 ± 0.032; upper 0.973, lower 0.970 [121 steps; SD 5.05, 5.30 px; r 0.992; 98.0 %; 0.72 px; slope 0.946 ± 0.017; 0.990, 0.990] |
| `tests` B, frames 481-553 | 14 steps; measured SD 4.43 px, computed 3.52 px; r 0.915; 82.3 % explained; 1.87 px left; slope 1.150; upper 0.831, lower 0.883 [19 steps; SD 3.18, 3.37 px; r 0.995; 97.2 %; 0.53 px; slope 0.932; 0.991, 0.995] |
| `tests` B, all | 192 steps: 5.53 px RMS; the largest is 15.1 px; 39 % are larger than 5 px; slope 0.939 ± 0.020 [195 steps; 5.41 px; 14.4 px; 37 %; 0.945 ± 0.012] |
| `tests` B, size from one stretch | from frames 590-680 only (2.518 px), used on 710-920: r 0.976, 94.7 % explained, 1.19 px left [2.511 px; 0.992, 97.9 %, 0.72]; from 710-920 only (2.532 px), used on 590-680: r 0.989, 97.5 %, 0.96 px [2.518 px; 0.996, 98.8 %, 0.64] |
| `tests` C, one shake | contrails at the frame time, airliner averaged over the first half frame: r +0.982, 1.10 px left [+0.994, 0.68]; airliner read once a quarter frame late: +0.975, 1.39 px [+0.987, 1.05]; airliner averaged over half a frame centered on the frame time: +0.097, 5.51 px [+0.103, 5.40]; contrails half a frame late: -0.802, 11.13 px [-0.807, 11.00]; contrails one frame early: +0.471, 24.31 px [+0.474, 24.23] |
| `tests` C, other explanations | the contrails do not shake: r +0.194, 15.31 px left [+0.188, 15.30]; the same reading, another size (fitted): -0.192, 5.42 px [-0.187, 5.32]; a second `wiggle(12)`, seeds 0, 2, 3, 4, 5 (size fitted): r +0.429, -0.580, -0.056, +0.018, +0.064, with 4.99, 4.50, 5.52, 5.52, 5.51 px left; a second wiggle at 10, 11, 13, 14, 24 Hz, seed 1: r +0.035, -0.016, +0.012, -0.115, -0.167, with 5.52, 5.52, 5.53, 5.49, 5.45 px left; a second `wiggle(12)`, seed 1, on Position, Scale, Rotation, Opacity, Orientation: r -0.124, -0.046, +0.053, +0.135, -0.106, with 5.48, 5.52, 5.52, 5.48, 5.49 px left; the two readings with the noise table of 2026: -0.725, 11.61 px [-0.726, 11.40] |
| `tests` C, no wiggle | the airliner's measured step minus its step of the frame before, times a fitted size: r +0.568, 4.55 px left [+0.569, 4.45]; the best mix of the airliner's measured steps of this frame, the one before and the one after (3 fitted): +0.903, 2.38 px [+0.912, 2.22] |
| `tests` C, chance level | the two readings at 396 other start frames: r from -0.278 to +0.278, SD 0.100 [-0.277 to +0.260, SD 0.102]; relatives: seed 0 moved by +1.05 frames has r +0.73 with the shake's own wiggle, seed 2 moved by -1.00 frames r +0.82, seed 3 at best +0.41, the 2026 table r -0.61 at the same time |
| `tests` D, late reading or average | an average over the first half of the frame, the contrails' size: 1.102 px left [0.681]; with the airliner's size free: size x 1.002, 1.102 px [x 1.004, 0.679]; an average over half a frame, its start and size free: start -0.02, size x 1.001, 1.042 px [-0.01, x 1.003, 0.601]; one late reading, the contrails' size: best at +0.24 frame, 1.358 px [1.026]; one late reading, its time and size free: at +0.24 frame, size x 0.956, 1.158 px [x 0.957, 0.765]; the late reading (time and size free) leaves more than the average over the first half frame (size free) by +0.056 ± 0.055 px [+0.086 ± 0.046]; with the same freedom for both: +0.116 ± 0.048 px [+0.164 ± 0.038] |
| `tests` D, exposure from the relative steps | grid: start every 0.01 frame, length every 0.02 frame. With the contrails' size: start -0.02 ± 0.02, length 0.50 ± 0.03 frame (5th to 95th percentile 0.44 to 0.54; middle +0.230 ± 0.005), 1.043 px left; the first half of the frame 1.102 px; start +0.05, length 0.38: 1.106 px; start +0.12, length 0.38: 2.038 px; half a frame centered on the frame time 5.51 px; read at the frame time 5.53 px [start +0.00 ± 0.01, length 0.48 ± 0.02 (0.46 to 0.50; middle +0.240 ± 0.005), 0.601 px; 0.681, 0.682, 1.801, 5.40, 5.41 px]. With the airliner's size free: start -0.02 ± 0.02, length 0.50 ± 0.05 (0.40 to 0.56; middle +0.230 ± 0.006), size x 1.001 ± 0.009, 1.042 px; 1.102, 1.069, 2.027, 5.50, 5.44 px [start +0.00 ± 0.01, length 0.48 ± 0.02 (0.46 to 0.52; middle +0.240 ± 0.005), size x 0.999 ± 0.004, 0.601 px; 0.679, 0.631, 1.794, 5.39, 5.33 px] |
| `tests` D, exposure, other fits | from the airliner's own steps, the contrails' size: start +0.01 ± 0.02, length 0.46 ± 0.03 (0.42 to 0.50; middle +0.240 ± 0.005), 3.800 px left; 3.808, 3.809, 4.123, 6.75, 6.75 px [length 0.46 ± 0.03 (0.40 to 0.50; middle +0.240 ± 0.006), 3.793 px; 3.802, 3.801, 4.108, 6.67, 6.68 px]. With the contrails measured in brightness (size 2.480 px, 191 steps): start -0.01 ± 0.02, length 0.46 ± 0.03 (middle +0.220 ± 0.006), 1.148 px [2.470 px, 194 steps; start +0.00 ± 0.02, length 0.46 ± 0.03 (middle +0.230 ± 0.005), 0.987 px]. The best length if the airliner's measured steps are multiplied by 0.97, 0.98, 0.99, 1.00, 1.01, 1.02, 1.03: 0.60, 0.56, 0.54, 0.50, 0.46, 0.42, 0.38 [0.60, 0.56, 0.52, 0.48, 0.44, 0.40, 0.36]. The airliner's own steps with its size free: one reading at +0.24: 2.424 px, 3.84 px left; an average over the first half of the frame: 2.540 px, 3.80 px; an average from +0.12 to +0.50: 2.503 px, 4.12 px [2.417, 3.83; 2.534, 3.80; 2.501, 4.11] |
| `tests` E | 323 times an orb is followed over three frames [329]; second difference SD 2.27 px up-down and 2.29 px left-right, against 9.24 and 8.99 px if the orbs were read like the contrails; share -0.079 ± 0.014 and -0.037 ± 0.019 [2.26, 2.28; 9.22, 9.00; -0.083 ± 0.014, -0.037 ± 0.018] |
| `tests` F | 240 frames [239], width 13.6 px (median); 237 pairs of neighboring frames [236]; gain of the width squared on the path's spread: half a frame centered on the frame time +0.010 ± 0.105 (travel 6.0 px median, 13.2 px 90th percentile); a quarter frame centered +0.040 ± 0.391 (3.0, 6.7 px); the first half of the frame +0.070 ± 0.126 (5.4, 13.8 px) [-0.063 ± 0.050; -0.241 ± 0.206 (2.9, 6.7); -0.070 ± 0.038 (5.4, 13.7)]; the contrails' own steps with an exposure centered on the frame time of 0, 0.25, 0.50, 0.75, 1.00 frame: size 2.522, 2.551, 2.639, 2.786, 2.976 px, with 3.17, 3.17, 3.22, 3.45, 4.01 px left [2.512, 2.541, 2.629, 2.777, 2.968; 3.06, 3.06, 3.11, 3.35, 3.92]; the airliner's size against those sizes, and the exposure with that share: 0.961, 0.47 frame; 0.950, 0.53; 0.918, 0.67 [0.962, 0.46; 0.951, 0.52; 0.919, 0.67] |
| `blur`, contrails, planted smear | a known smear planted in 75 calm frames [74]: the contrails' width squared records 1.10 of the planted spread (r 0.951) [1.05, 0.988]; test F with that share: +0.01 ± 0.10, +0.04 ± 0.36, +0.06 ± 0.11 of a full smear [-0.06 ± 0.05, -0.23 ± 0.20, -0.07 ± 0.04] |
| `blur`, edge | the airliner's upper edge in 147 frames [146]; in the 54 calm frames [52] its width is 2.5 to 3.8 px (10th to 90th percentile); 120 pairs of neighboring frames [121]: the change of the width squared against the change of the path's spread r +0.767 [+0.748]; with the paths of 7 frames later +0.029, of 24 frames later +0.150 [+0.010, +0.142]; the change of the width against the change of the travel, in px, r +0.688 [+0.659]; the frame with more travel has the wider edge in 87 of the 120 pairs: 46 of 75 (travel differs by 0 to 5 px), 17 of 21 (5 to 8 px), 24 of 24 (8 px or more) [80 of 121: 42 of 77, 14 of 20, 24 of 24]; in those 24 pairs (median 11.7 px) the edge is wider by 0.35 px [11.6, 0.28]; with the airliner's measured step in place of the path: the step into the frame r +0.261, out of it +0.044 [+0.272, +0.065] |
| `blur`, edge, direction and length | gain +0.207 ± 0.042 on the spread across the edge, -0.050 ± 0.030 on the spread along it (r of the two spreads -0.10) [+0.201 ± 0.045, -0.036 ± 0.029]; r for exposures with their middle a quarter frame late, of 0.02, 0.25, 0.50, 1.00, 2.00 frame: +0.764, +0.765, +0.767, +0.768, +0.703 [+0.744, +0.745, +0.748, +0.753, +0.703]; the first half of the frame against half a frame centered on the frame time: r higher by +0.211 ± 0.086; against half a frame that starts an eighth before the frame time: +0.062 ± 0.036 [+0.194 ± 0.094; +0.056 ± 0.039]; a planted smear is recorded at 0.78 (r 0.995) [0.78, 0.995]; the video's edge gains 0.21 ± 0.04 of the path's spread, the gain of a steady smear over about 0.26 frame [0.20 ± 0.04, 0.25] |
| `blur`, edge, by start | the same r for an exposure of 0.50 frame that starts at -0.500, -0.375, -0.250, -0.125, 0, +0.125, +0.250, +0.375, +0.500: +0.23, +0.39, +0.56, +0.70, +0.77, +0.63, +0.37, +0.16, +0.02 [+0.24, +0.40, +0.55, +0.69, +0.75, +0.62, +0.37, +0.17, +0.04]; for 0.25 frame: +0.08, +0.21, +0.39, +0.56, +0.70, +0.76, +0.63, +0.37, +0.15 [+0.10, +0.22, +0.40, +0.56, +0.69, +0.74, +0.62, +0.37, +0.15] |
| `blur`, two frames | 118 pairs of neighboring frames [119]; grid in steps of 0.125 frame; best grid point: starts +0.125 frame after the frame time, lasts 0.375 frame; 0.747 of the difference with no blur is left [0.745]; better than no blur in 111 of 118 pairs [111 of 119]; the first half of the frame: 0.775, better in 95 of 118 [0.781, 96 of 119]; half a frame centered on the frame time: 0.967 [0.980]; the grid points start 0, length 0.375; start +0.125, length 0.250; start 0, length 0.500: 0.758, 0.798, 0.775 [0.757, 0.793, 0.781] |
| `blur`, two frames, between the grid points | a surface of the second degree through the best grid point and its 8 neighbors: start +0.06, length 0.38, middle +0.25 frame [+0.06, 0.37, +0.25]; with the pairs drawn again 500 times: start +0.06 ± 0.02, length 0.38 ± 0.03 (5th to 95th percentile 0.33 to 0.42), middle +0.25 ± 0.02 (0.23 to 0.27); the best grid point stays the best in 93 % of the draws [+0.06 ± 0.02, 0.37 ± 0.03 (0.32 to 0.42), +0.25 ± 0.02 (0.23 to 0.27); 96 %] |
| `blur`, controls | difference left, how far above the best exposure, and in how many of the 118 pairs it is worse: the up-down wiggle only 0.807, +0.060 ± 0.007, 99; the left-right wiggle only 0.929, +0.182 ± 0.032, 103; the same paths turned by a quarter turn 0.915, +0.167 ± 0.028, 90; a blur of the same spread in all directions 0.767, +0.019 ± 0.013, 58; the paths of the next frame 1.009, +0.261 ± 0.052, 87; 2 frames later 0.915, +0.168 ± 0.026, 86; 7 frames later 0.965, +0.218 ± 0.044, 87; 24 frames later 1.007, +0.260 ± 0.040, 93 [of 119 pairs: 0.806, +0.061 ± 0.007, 102; 0.926, +0.180 ± 0.035, 98; 0.916, +0.171 ± 0.029, 91; 0.763, +0.018 ± 0.014, 57; 1.012, +0.267 ± 0.054, 85; 0.916, +0.171 ± 0.028, 86; 0.966, +0.221 ± 0.046, 85; 1.013, +0.268 ± 0.044, 94]; the picture's travel in the first half of a frame: up-down median 5.0 px, largest 21.6 px; left-right median 4.4 px, largest 14.5 px [4.9, 21.5; 4.3, 14.4] |
| `held`, steps | RMS of the up-down frame steps, px, each step minus the mean of the measured steps from 12 before to 12 after it; steps of the tests that are measured in all four versions: frames 590-920 186 of 192 [191 of 195]; frames 590-680 73 of 74 [73 of 74]; frames 710-920 113 of 118 [118 of 121]; not measured in a moved version: the steps that end in frames 625, 711, 745, 769, 778, 901 [625, 711, 756, 757] |
| `held`, frames 590-920 | airliner / contrails / contrails against the airliner: as it is 15.51 / 15.60 / 5.54; 0.25 frame late 1.45 / 5.83 / 5.53; 0.125 frame late 3.01 / 3.18 / 5.53; at the frame time 5.67 / 1.46 / 5.49 [as it is 15.28 / 15.38 / 5.35; 0.25 frame late 1.42 / 5.68 / 5.36; 0.125 frame late 2.94 / 3.06 / 5.34; at the frame time 5.56 / 1.26 / 5.35]; by subtraction, airliner / contrails: 0.25 frame late 1.46 / 5.86; 0.125 frame late 3.00 / 3.21; at the frame time 5.68 / 1.50 [0.25 frame late 1.44 / 5.70; 0.125 frame late 2.94 / 3.07; at the frame time 5.53 / 1.26] |
| `held`, frames 590-680 | airliner / contrails / contrails against the airliner: as it is 17.24 / 17.37 / 6.07; 0.25 frame late 1.52 / 6.42 / 6.02; 0.125 frame late 3.19 / 3.48 / 6.05; at the frame time 6.11 / 1.48 / 5.99 [as it is 17.17 / 17.30 / 5.98; 0.25 frame late 1.50 / 6.45 / 5.99; 0.125 frame late 3.13 / 3.48 / 5.96; at the frame time 6.11 / 1.33 / 6.00]; by subtraction, airliner / contrails: 0.25 frame late 1.53 / 6.47; 0.125 frame late 3.20 / 3.50; at the frame time 6.15 / 1.51 [0.25 frame late 1.55 / 6.48; 0.125 frame late 3.14 / 3.50; at the frame time 6.07 / 1.33] |
| `held`, frames 710-920 | airliner / contrails / contrails against the airliner: as it is 14.28 / 14.34 / 5.17; 0.25 frame late 1.39 / 5.41 / 5.19; 0.125 frame late 2.88 / 2.97 / 5.17; at the frame time 5.37 / 1.45 / 5.13 [as it is 13.98 / 14.06 / 4.91; 0.25 frame late 1.36 / 5.15 / 4.93; 0.125 frame late 2.82 / 2.77 / 4.92; at the frame time 5.18 / 1.22 / 4.90]; by subtraction, airliner / contrails: 0.25 frame late 1.41 / 5.43; 0.125 frame late 2.87 / 3.01; at the frame time 5.35 / 1.49 [0.25 frame late 1.37 / 5.16; 0.125 frame late 2.81 / 2.77; at the frame time 5.17 / 1.22] |
| `held`, largest step, frames 590-920 | airliner / contrails: as it is 52.3 / 47.0; 0.25 frame late 6.9 / 17.9; 0.125 frame late 8.1 / 10.0; at the frame time 15.1 / 4.2 [as it is 51.0 / 47.4; 0.25 frame late 7.0 / 17.6; 0.125 frame late 8.2 / 9.7; at the frame time 15.0 / 4.8] |
| `held`, tracked against subtraction | one step differs by, RMS, airliner / contrails: 0.25 frame late 0.16 / 0.36, at the frame time 0.14 / 0.34 [0.14 / 0.31, 0.17 / 0.28]; 0.25 frame late, what the contrails keep against their steps against the airliner as it is: r +0.977 [+0.976]; at the frame time, what the airliner keeps against the same: r -0.951 [-0.960] |
| `held`, scan of the reading time | by subtraction, every 0.01 frame from -0.30 to +0.60: airliner lowest at +0.24 frame (1.45 px), contrails at +0.01 frame (1.47 px); the same at +0.12 frame (3.10 and 3.10 px); both under a quarter of the video as it is from +0.09 to +0.15 frame [airliner lowest at +0.24 frame (1.43 px), contrails at +0.01 frame (1.24 px); the same at +0.12 frame (3.04 and 2.96 px); both under a quarter of the video as it is from +0.09 to +0.16 frame]; other times, airliner / contrails: -0.25 frame 12.39 / 8.31; +0.50 frame 6.54 / 11.26 [-0.25 frame 12.05 / 8.05; +0.50 frame 6.51 / 11.08] |
| `held`, the slow drift | airliner / contrails; as it is, 0.25 frame late, at the frame time. Left in (each series minus its mean): 16.14 / 16.02; 3.74 / 6.40; 6.70 / 3.22 [15.86 / 15.73; 3.69 / 6.25; 6.60 / 3.08]; the mean from 6 before to 6 after: 15.51 / 15.67; 0.86 / 5.80; 5.53 / 1.17 [15.23 / 15.33; 0.83 / 5.66; 5.41 / 0.91]; from 12 before to 12 after: 15.51 / 15.60; 1.45 / 5.83; 5.67 / 1.46 [15.28 / 15.38; 1.42 / 5.68; 5.56 / 1.26]; from 24 before to 24 after: 15.63 / 15.61; 2.45 / 5.92; 6.00 / 1.99 [15.46 / 15.41; 2.39 / 5.78; 5.89 / 1.83] |
| `held`, shares | by subtraction, the drift left in; the share of its steps that the offsets take out of each one at its own time, airliner / contrails: 94.6 % / 95.9 % in the 186 steps [94.5 % / 96.2 % in 191]; 94.2 % / 95.8 % in the 192 steps of tests A [94.3 % / 96.1 % in 195]; the fit of tests A: 94.2 % / 96.0 % [94.3 % / 96.3 %] |
| `held`, one zoom | by subtraction, one zoom for all frames (14.4 [14.2], the median of the fitted zooms, which run from 12.2 to 17.8 [12.2 to 17.8] in these steps); airliner / contrails, 0.25 frame late; at the frame time: 2.36 / 6.10; 5.95 / 2.34 [2.30 / 5.91; 5.79 / 2.26] |
| `held`, the contrails' own size | by subtraction, at the frame time, with the contrails' own size (2.512 px [2.502]) in place of the size of the wide shot (2.426 px): airliner / contrails 5.74 / 1.36 [5.59 / 1.13] |
| `held`, wrong offsets | by subtraction; airliner / contrails, read at the frame time; 0.25 frame late. The wiggles of one frame later: 21.57 / 24.00; 25.02 / 26.88 [21.55 / 23.90; 24.97 / 26.74]; The wiggles of 24 frames later: 17.68 / 17.85; 17.60 / 18.15 [17.73 / 17.92; 17.67 / 18.20]; Another seed for the up-down wiggle (2): 22.15 / 24.30; 25.02 / 26.70 [22.22 / 24.34; 25.05 / 26.70]; The 2026 noise: 28.17 / 28.65; 28.33 / 27.80 [27.80 / 28.25; 27.96 / 27.43]; The right offsets, added in place of taken out: 29.86 / 30.46; 30.87 / 30.49 [29.52 / 30.12; 30.46 / 30.09] |
| `held`, left-right | the airliner's left-right steps, px: as it is, 0.25 frame late, at the frame time: frames 590-920: 13.13, 7.34, 8.67; frames 590-680: 13.03, 3.73, 6.41; frames 710-920: 13.19, 8.93, 9.85 [frames 590-920: 13.21, 7.53, 8.86; frames 590-680: 13.00, 3.74, 6.37; frames 710-920: 13.35, 9.11, 10.10] |
| `held`, last line | PASS: each of the two reading times holds one and not the other. Taken out 0.25 frame late, the wiggle leaves 1.4 px of the airliner's 15.5 px and 5.8 px of the contrails' 15.6 px; taken out at the frame time, 1.5 px of the contrails' and 5.7 px of the airliner's; halfway, 3.0 px and 3.2 px [1.4 of 15.3 and 5.7 of 15.4; 1.3 and 5.6; 2.9 and 3.1] |

## The comparison

`python3 tools/compare_expected.py out --all` after `bash tools/run.sh all`: 21 pass, 0 fail, 0 not run, exit
status 0. Without the full searches (`bash tools/run.sh quick`), 18 pass and 3 not run (exit status 0, and 1 with
`--all`). Before 30 November 2026 there were 19 checks; the check of Adobe's notice and the whole clip were added.
(This line then said "15 pass and 4 not run" without the full searches; the tools gave 16 and 3.)
