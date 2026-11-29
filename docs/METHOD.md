# Method: what is measured, what is fitted, the controls and the weak points

## 1. The measurement ([`tools/measure_shake.py`](../tools/measure_shake.py))

In the first 10 seconds of the drone video (frames 0 to 239) the drone's own wing and nose are in the picture:
bright shapes with sharp edges against a dark sky. If the whole picture shakes, those edges move with it.

- **Up-down:** the lower edge of the wing. In every 8th column from 200 to 1092, the row where the brightness
  falls through the middle level between wing (about 160) and sky (about 31). A straight line through the 113
  rows gives the height of the edge at the middle of the picture. The left and the right half of the line agree
  to 0.04 px, so the height is good to about 0.03 px.
- **Left-right:** the edge of the nose. In every 8th row from 300 to 592, the column where the brightness falls
  through the middle level between nose and sky; the mean of the 38 columns. Its precision was not measured. In
  frames 36 and 37 the edge finder is off by about 7 px in a few rows (something else crosses the edge there),
  which moves the mean by about 2 px. A second column of the table, `nose_x_robust`, is the median over the rows
  of each row's shift from its own usual place; it ignores those rows.

The result is [`data/measured_shake.csv`](../data/measured_shake.csv). No model is used in this step. What it shows by itself: the edges
move by a standard deviation of 0.94 px up-down and 0.66 px left-right; the wing and the nose move together
up-down (their frame-to-frame steps correlate at 0.98); and in up-down the odd frames sit 0.58 px lower than the
even frames. Whether the grain of the video moves with the picture was not tested here (the grain is the
subject of the other repository).

## 2. The search ([`tools/search_wiggle.py`](../tools/search_wiggle.py))

A candidate is a property, a seed, a frequency and a frame rate ([`ALGORITHM.md`](ALGORITHM.md), section 4). The wiggle of a
candidate repeats after 4096 x frame rate / frequency frames. The search computes one such period and lays the
measured 240 frames on every start frame of it. So **every start time of every candidate is tested**: the search
over time is complete, not a sample.

| Searched | Values |
|---|---|
| Property | X Rotation, Y Rotation, Z Rotation, Orientation, Scale, Zoom; in a second run Position and Anchor Point |
| Seed (the layer number minus 1) | 1 to 200 (Position and Anchor Point: 1 to 300); seed 0, the top layer, in a run of its own |
| Frequency | 25 values from 2 to 30 Hz |
| Frame rate | 23.976, 24, 25, 29.97, 30 |
| Part of the property | x and y |
| Start frame | all (3,273 to 61,440, by candidate) |

Each measured direction is compared with each candidate by a correlation r, after a slow drift (a parabola) is
taken out of the measured series. The first search (in the order in which the work was done) used the noise of
After Effects 2026, because the 2014 program was not yet at hand. It found the two settings at r 0.56 and 0.67,
with all unrelated candidates at 0.48 or less. The 2014 noise then raised the same two settings to 0.98 and 0.91.

**Relatives.** A candidate with the same frequency for each frame (12 Hz at 24 fps, 15 Hz at 30 fps, 12.5 Hz at
25 fps) and the same seed runs through the same stretch of the noise, on any of the neighbor properties (X
Rotation, Y Rotation and Zoom have the numbers 10, 11 and 12, which are close in the noise). A seed that differs
by 1 runs through the neighbor stretch. These relatives score high too (up to 0.95). The search output lists them
apart from all other candidates, whose largest value is the chance level: 0.47 (up-down) and 0.50 (left-right) of
about 300,000.

## 3. The test with fixed settings ([`tools/fit_wiggle.py`](../tools/fit_wiggle.py))

| Value | Status | Where it comes from |
|---|---|---|
| The algorithm and its constants | read from the program | [`ALGORITHM.md`](ALGORITHM.md) |
| 12 Hz on X Rotation with seed 1; 13 Hz on Y Rotation with seed 2 | found by the search | step 2 |
| 23.976 frames a second; start frame 36 | found by the search | step 2 |
| Two sizes for each direction (px for one unit of each wiggle) | **fitted** on frames 0-239 | least squares |
| A parabola for each direction (the slow drift of the picture) | **fitted** on frames 0-239 | least squares |

So five numbers are fitted for each direction of 240 frames; the shape of the wiggle itself is not fitted.

**Why two sizes for each direction?** Each measured edge is slanted, so it also moves a little when the picture
moves in the other direction. The wing edge has a slope of 0.073; with the fitted left-right size of 1.61 px that
predicts 0.12 px of the 13 Hz wiggle in the wing's height, and the fit gives 0.15. The nose edge has a slope of
0.22, which predicts 0.53 px of the 12 Hz wiggle; the fit gives 0.34 (the right sign, two thirds of the size).

## 4. The controls

- **Wrong start frames.** All other start frames of one period, with the same settings: the largest r is 0.33
  (up-down, of 8,178) and 0.29 (left-right, of 7,549), against 0.98 and 0.91. Start frames 34, 35, 37 and 38 are
  left out of that count: they are neighbors of the right one and score 0.09 to 0.41.
- **Each half of the clip.** Start frame 36 is first in frames 0-119 and in frames 120-239, in both directions.
- **A hold-out.** The search on frames 0-119 only finds the same settings; `fit_wiggle.py` then shows r 0.96 and
  0.95 on frames 120-239 with those settings. (With 120 frames the chance level of the search is higher: 0.65.)
- **Wrong settings.** One setting changed at a time: 12.1 Hz for 12.0 gives 0.36; seed 2 for seed 1 gives 0.34; 25
  frames a second gives 0.02. Two settings are not sharp. The property number: 9, 10 and 11 give 0.95, 0.98 and
  0.93, for the reason given under "Relatives". The frame rate: 24.000 frames a second gives 0.95 (0.87
  left-right), because the two rates differ by only a quarter of a frame over 240 frames.
- **Seed 0.** The searches began at seed 1, because we first read the seed as the layer number (it is the layer
  number minus 1, so the top layer has seed 0). A run with seed 0 on all 8 properties finds only a relative of
  the up-down setting: X Rotation, 12 Hz, start frame 37, r 0.72. (One step of the seed moves a 12 Hz wiggle
  along the noise by 0.51 cells, and one frame moves it by 0.50, so seed 0 one frame later runs beside seed 1.)
  Left-right, seed 0 gives at most 0.44.
- **The other version of the program.** The 2026 noise with the same settings: 0.57 and 0.70.
- **Another property.** Position and Anchor Point, seeds 1 to 300: nothing above 0.55.
- **A planted wiggle.** The measurement is replaced by a known wiggle of another kind (Position, seed 7, 12 Hz at
  24 fps, another start frame), mixed with unrelated motion, a drift and noise. With half of the power unrelated
  the search finds it in both directions (r 0.70 and 0.67). With three quarters unrelated it finds it in one
  direction and loses it in the other. This says what the search can and cannot find.
- **The same hidden number from another effect.** The first video frame is frame 36 of the timeline here. The
  grain of the same video gives the same 36 (the other repository), by a method that shares nothing with this
  one but the video.

## 5. Weak points and open questions

- **One video copy.** The measurement is from YouTube's 2016 re-encode of the 2014 upload. A re-encode can blur a
  picture; it cannot move the picture by the numbers of a noise table.
- **240 frames.** The airframe is in the picture only in the first 10 seconds. A rougher measure on the clouds
  (not in this repository) follows the 12 Hz wiggle to about frame 640. Later in the video the shake is not seen.
- **The left-right measure is weaker** than the up-down measure (one edge, one fault in frames 36 and 37, and no
  second object to check it against).
- **Which property.** The fit is best for X Rotation and Y Rotation, and those are the natural properties for a
  camera shake (a tilt and a pan). The neighbor numbers 9 and 12 (Time Remap, Zoom) fit nearly as well, so the
  numbers alone do not exclude them.
- **Two seeds.** Seed 1 and seed 2 can be the second and the third layer of the timeline (for example a camera
  and the layer that carries it, under one other layer) or two calls of `seedRandom()`. The video does not say
  which.
- **The frame rate.** The file plays at 24.000 frames a second; the fit prefers a timeline of 23.976 (0.98 against
  0.95, and 0.91 against 0.87). It cannot tell 23.976 from 24000/1001.
- **The grain.** Whether the grain moves with the shake was not tested here. It would say whether the grain was
  put on before or after the shake.
- **The sizes** (2.41 and 1.61 px) are in the ratio 1.50. They are the product of the amplitude typed in the
  expression and the zoom of the camera, which the video does not give apart.
- **A small rest.** 0.14 px (up-down) and 0.23 px (left-right) are not explained. The fit is a little better
  0.1 frame after the frame time; motion blur or the render's shutter can do that.
- **One version of 2014.** Only CC 12.2.1 was read for 2014. Other versions of that time, and the Windows build,
  were not read.
- **The check against the running program covers the 2026 version only.** The rebuilt 2026 version was written
  twice from the machine code, by two AI agents separately, with the same numbers, and it gives the values of
  After Effects 26.5 itself in 78 of 78 tested cases ([`ALGORITHM.md`](ALGORITHM.md), section 6). The 2014 version cannot be
  run on the computers used here; its check is the video.
