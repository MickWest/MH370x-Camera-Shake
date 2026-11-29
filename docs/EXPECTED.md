# Expected results

Our numbers for each step, from runs of the tools in this repository on 29 November 2026 (Python 3.11, NumPy 2,
FFmpeg 7, macOS arm64). If you want to work blind, read this only after your own run. Small differences in the last
digit can come from other library versions; a different best candidate or a different rank is a real difference.
r is a correlation: 1 means the same shape, 0 means no relation.

## Step 1: the rebuilt wiggle()

`python3 tools/ae_wiggle.py --selftest` prints `selftest passed`. It compares with values stored in the tool.
`wiggle(12, 1)` on X Rotation with seed 1 (layer 2), at frames 36 to 43 of a 23.976 fps timeline:

| Version | Values |
|---|---|
| 2014 | +0.629239 +0.437110 -0.103944 +0.115804 -0.283781 +0.241251 -0.437059 -0.566815 |
| 2026 | -0.878539 -0.403692 -0.018406 -0.124754 -0.014044 -0.403201 +0.182142 +0.357871 |

530 of the 4,096 gradients are the same in both versions. The smallest gradient number is 0.000 (2014) and -1.000
(2026).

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
| Start frame 34, 35, 36, 37, 38 | +0.12, +0.29, **+0.98**, +0.41, +0.14 | -0.09, -0.30, **-0.91**, -0.41, -0.12 |
| Seed 0, 1, 2, 3, 4 | +0.20, **+0.98**, +0.34, +0.24, +0.11 | +0.03, -0.21, **-0.91**, -0.43, -0.14 |
| Property number 7 to 14 | +0.72, +0.87, +0.95, **+0.98**, +0.93, +0.77, +0.47, +0.24 | -0.43, -0.68, -0.82, -0.89, **-0.91**, -0.87, -0.72, -0.48 |
| A second octave, amp_mult 0.25, 0.5 | +0.95, +0.87 | -0.89, -0.82 |

## Step 4: the quick search, the hold-out and the planted control

| Run | Best candidate, up-down | Best candidate, left-right | All candidates that are not relatives of the best |
|---|---|---|---|
| `search_wiggle.py` (7,500 candidates) | X Rotation, seed 1, 12 Hz, 23.976 fps, start frame 36: r +0.976 | Y Rotation, seed 2, 13 Hz, 23.976 fps, start frame 36: r -0.912 | at most 0.44 and 0.45 |
| `--frames 0-119` (the hold-out) | the same: +0.981 | the same: -0.846 | at most 0.60 and 0.65 |
| `--plant --seeds 1-40` (half of the power unrelated) | the planted Position wiggle with seed 7: +0.70 | the same: +0.67 | at most 0.44 |
| `--seeds 0-0 --props all` (the top layer; 1,000 candidates) | X Rotation, seed 0, 12 Hz, 23.976 fps, start frame 37: +0.719, a relative of the setting above | Orientation, 2 Hz: +0.435 | at most 0.40 and 0.43 |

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
0.870 (up-down) and 0.752 (left-right) with the general measure (frame-to-frame steps, phase correlation over 90 %
of the frame), the best of all start frames, and the quick search finds the same two settings. Our results on
other videos are in `data/other_videos_shake.tsv`; the videos are not in this
repository, so those rows can be repeated only with copies of the videos from their sources.

## The comparison

`python3 tools/compare_expected.py out --all` after `bash tools/run.sh all`: 19 pass, 0 fail, 0 not run, exit
status 0. Without the full searches, 15 pass and 4 not run (exit status 0, and 1 with `--all`).
