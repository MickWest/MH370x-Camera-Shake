# Method: what is measured, what is fitted, the controls and the weak points

## How the settings were found, step by step

This section lists every step in the order in which it was done. The order comes from the record of the work session
(29 November 2026, unless a step gives another date). Each step says what was done, what came out and, where there is
one, the command of this repository that repeats it. Sections 1 to 4 give the details.

**Before any search.** No step here compared the shake with a wiggle.

1. **The grain gave the number 36 (28 November).** The grain repository,
   [MH370-Noise-Generator](https://github.com/MickWest/MH370-Noise-Generator), had found that the video's grain is the
   output of the Add Grain noise generator (in After Effects and other programs), with its frame counter 36 frames
   ahead of the video. The search did not use this number (step 10 gives the rule that picked the settings).
2. **The shake was measured** on the wing edge (up-down) and the nose edge (left-right) of frames 0-239 (section 1).
   With no model: the position in one frame is related to the next by +0.53 (up-down) and +0.45 (left-right), and odd
   frames sit 0.58 px lower than even frames. Any wiggle at half the frame rate (about 12 Hz at 24 frames a second)
   gives the same +0.53, so this pointed to about 12 Hz; the searches still covered 2 to 30 Hz (step 4: 1 to 30).
   Repeat: `python3 tools/measure_shake.py`.
3. **`wiggle()` was read from After Effects 2026** and written again in Python
   ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md)). The 2014 program was not at hand yet, so steps 4 to 11 use
   the 2026 noise. Repeat: `python3 tools/ae_wiggle.py --selftest`.

**The searches, with the 2026 noise, in the order in which they ran.** Each search compares each measured direction
with each candidate at every start frame (the first 3,000 in step 4; one whole noise cycle in steps 5 to 9) and keeps
the largest |r| of each candidate. |r| is the size of r: the sign is free, because the direction in which a rotation
moves the picture depends on how the layers are set up. Before the comparison, these first searches took out a slow
drift (a parabola) and the mean of the even and of the odd frames. The 2026 wiggle makes no odd-even step, so the step
was then taken to be a separate fault. The 2014 wiggle makes it (step 12), so the search of this repository takes out
only the drift; for the up-down setting it gives 0.56 where the first search gave 0.58.

4. **A first quick look:** Position, seeds 1-100, 21 frequencies from 1 to 30 Hz, 5 frame rates: 10,500 candidates.
   Largest |r| 0.43: nothing.
5. **A planted control** (section 4): a known Position wiggle, seen through the measurement, among 200 candidates.
   Found at 0.97; with half of the power unrelated 0.71, with three quarters 0.51. So the search can find a wiggle.
6. **Position, seeds 1-1,000:** 125,000 candidates. Largest 0.51: nothing.
7. **Effect parameters and Anchor Point, seeds 1-40:** 205,000 candidates. Largest 0.50: nothing.
8. **Position at any frequency and any start, seeds 1-100:** 551 step sizes, 55,100 cases at 32,768 starts each.
   Largest 0.48: nothing. (It started before step 9, and its result was read after step 9.)
9. **The properties that turn or scale a camera:** Orientation, X, Y and Z Rotation, Scale and Zoom, seeds 1-200,
   the 25 frequencies of section 2 and 5 frame rates: 150,000 candidates. This search gave the two settings.

**How the two settings were picked.**

10. **The rule: in each direction, the candidate with the largest |r|.** Up-down: X Rotation, 12 Hz, seed 1, 23.976
    frames a second, start frame 36, |r| 0.58. Left-right: Y Rotation, 13 Hz, seed 2, 23.976 frames a second, start
    frame 36, |r| 0.67. Of all other candidates of steps 4 to 9, the largest was 0.51, apart from near copies of the
    two settings (the same stretch of the noise by another route; section 2, "Relatives"). The start frame is an
    output of the search, not an input: that both settings came out at 36, the number of step 1, was seen afterwards.
    Nothing else was chosen. The search does not give the amplitudes; the fit of section 3 gives the sizes.

**After the choice, still with the 2026 noise (about an hour).** Each wiggle alone explained less than half of its
direction (0.56 and 0.67 in the test of section 3), so the work looked for a second motion.

11. **Checks of the two settings, and a search for a second motion.** Result: the settings did not change, and no
    second motion was found.
    - A fine scan around each setting (10 to 15 Hz in steps of 0.02 Hz, start frames 30 to 42, the neighboring
      property numbers and seeds) kept exactly 12.00 and 13.00 Hz and start frame 36 at 23.976 frames a second. With
      the 2026 noise, property number 9 scored a little above 10 (0.61 against 0.58).
    - What was left after each wiggle, against 270,000 more wiggles at start frame 36 (property numbers 3 to 32,
      their three parts, seeds 1 to 10, 0.1 to 30 Hz in steps of 0.1 Hz): largest about 0.35.
    - What was left, against wiggles at any frequency and any start (57,696 cases of one-part properties, 72,120 of
      Position): largest 0.48. Points of the noise between the property numbers: largest 0.38.

**The 2014 program.**

12. **The author downloaded the After Effects CC 12.2.1 update installer** (January 2014) from Adobe's own server.
    Its noise differs in one place: it reads the numbers of its table of random directions as unsigned
    ([`ALGORITHM.md`](ALGORITHM.md), section 3). With the same two settings and nothing changed, each wiggle alone
    gives 0.98 and 0.91, and the fit with both gives 0.99 and 0.94. The 2014 wiggle also makes the odd-even step of
    step 2. Repeat: `python3 tools/fit_wiggle.py`.
13. **The searches again, with the 2014 noise.** The search of step 9 puts the same two settings at the top (with the
    search of this repository: 0.976 and 0.912; all others at most 0.474 and 0.496). Position and Anchor Point, seeds
    1-300: nothing above 0.55. The planted control is found again. Repeat: steps 4 and 5 of the README's "Run it on
    your computer".

**Checks after the result.** These changed what the numbers mean, not the numbers.

14. **After Effects 26.5 itself** (29 November): the program's own values for 39 expressions in its two expression
    engines, against the rebuilt 2026 function. The first comparison matched 2 of 78 lines. Four readings were
    corrected, the main one being that the seed is the layer number minus 1. Then 78 of 78 matched. The seeds 1 and 2
    of step 10 stay; they mean layers 2 and 3, or `seedRandom(1)` and `seedRandom(2)`. Because of the old reading,
    the searches had begun at seed 1; a new run with seed 0 finds only a relative (section 4). Repeat:
    `python3 tools/check_after_effects.py` and `python3 tools/search_wiggle.py --seeds 0-0 --props all`.
15. **The second AI audit (Codex; 29-30 November)** found that 24 frames a second, sampled a quarter of a frame
    late, predicts held-out frames better than 23.976 (section 4, "The clock"), and that starts beyond one noise
    cycle can fit nearly as well (section 2). Repeat: `python3 tools/fit_wiggle.py` (its section 5).
16. **Later frames (30 November).** With the clock of step 15 and nothing fitted, start frame 36 comes first in later
    windows up to frame 1319 (section 4). A review by AgentAshton (an AI critic; not a person) found this. Repeat:
    `python3 tools/whole_clip.py`.

**What the search did not give.** The amplitudes (the "..." of each expression) and the slow drift are fitted, not
searched: two sizes and a parabola for each direction (section 3).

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
even frames. The second AI audit (Codex; not a person) measured that the grain stays fixed on the screen while the
picture shakes ([`audit/Audit.md`](../audit/Audit.md), "Grain timing and motion").

## 2. The search ([`tools/search_wiggle.py`](../tools/search_wiggle.py))

What this section shows: how the two settings were found. The search tries every candidate at every start frame of
one cycle of the noise, and keeps the best correlation.

A candidate is a property, a seed, a frequency and a frame rate ([`ALGORITHM.md`](ALGORITHM.md), section 4). A
property is a value of a layer, such as a rotation; each property has a number inside the program, its property
number. The seed picks which stretch of the noise a wiggle uses. The wiggle of a candidate repeats after 4096 /
frequency seconds, that is 4096 x frame rate / frequency frames. The search computes that many frames and lays the
measured 240 frames on every start frame of them. (A start frame is a place in the wiggle's noise, not a frame of the
video: the frame of the wiggle's timeline that lines up with the video's first frame.) **This is not every start
time.**

Why not: one cycle is not a whole number of frames (at 12 Hz and 23.976 frames a second it is 8,183.8 frames). So
each later cycle is read at slightly different points, and the sampled frames repeat exactly only after a whole
number of frames: at 23.976 frames a second, after 8,192,000 frames at 12 Hz and 98,304,000 at 13 Hz (audit). Starts
far beyond the scanned cycle can fit nearly as well: frame 98,242 gives 0.974 and 0.907. At exactly 24 frames a
second the two wiggles repeat together after 98,304 frames, so start frame 98,340 gives the same shake as 36. The
scan is complete for the first cycle of the noise only. The grain of the video rejects those far starts (section 4).

What this means: the far starts are the same two wiggles about 68 minutes later on the timeline. Both wiggles come
back to the same place in their noise after 4,096 seconds (12 cycles at 12 Hz, 13 cycles at 13 Hz). That is the
98,304 frames above at 24 frames a second (98,340 = 36 + 98,304), and about 98,206 frames at 23.976, so start frame
98,242 (= 36 + 98,206) reads almost, but not exactly, the same values as 36. The far starts do not change which
wiggles fit; they leave open only where on the timeline the video starts.

| Searched | Values |
|---|---|
| Property | X Rotation, Y Rotation, Z Rotation, Orientation, Scale, Zoom; in a second run Position and Anchor Point |
| Seed (the layer number minus 1) | 1 to 200 (Position and Anchor Point: 1 to 300); seed 0, the top layer, in a run of its own |
| Frequency | 25 values: 2, 2.5, 3, 4, 5, 6, 7, 7.5, 8, 9, 10, 11, 12, 12.5, 13, 14, 15, 16, 17, 18, 20, 22, 24, 25, 30 Hz |
| Frame rate | 23.976, 24, 25, 29.97, 30 |
| Part of the property | x and y |
| Start frame | all (3,273 to 61,440, by candidate) |

Each measured direction is compared with each candidate by a correlation r, after a slow drift (a parabola) is
taken out of the measured series. The first search that found the settings (step 9 of "How the settings were found",
in the order in which the work was done) used the noise of After Effects 2026, because the 2014 program was not yet
at hand. It found the two settings at r 0.58 and 0.67
(0.56 and 0.67 with the search of this repository, which takes out less; "How the settings were found", above),
with all unrelated candidates at 0.48 or less. The 2014 noise then raised the same two settings to 0.98 and 0.91.

**Every search that ran before the settings were chosen.** All of them used the noise of After Effects 2026, on
the measured frames 0-239. Our case notes and the record of the work session record these runs (the counts are
candidates, each at every start frame of one noise cycle, except the first):

| Search, 2026 noise | Candidates | Result |
|---|---|---|
| A first quick look: Position, seeds 1-100, 21 frequencies, the first 3,000 start frames | 10,500 | nothing (largest 0.43) |
| A planted control: a known Position wiggle, seen through the measurement | 200 | found (r 0.97; 0.71 with half of the power unrelated, 0.51 with three quarters) |
| Position, seeds 1-1,000 | 125,000 | nothing (largest 0.51) |
| Position at any frequency (551 step sizes) and any start, seeds 1-100 | 55,100, each at 32,768 starts | nothing (largest 0.48) |
| Effect parameters and Anchor Point, seeds 1-40 | 205,000 | nothing (largest 0.50) |
| Orientation, X, Y and Z Rotation, Scale, Zoom, seeds 1-200 | 150,000 | the two settings, both at start frame 36 (0.58 and 0.67) |

The two settings came from the rotation search. Then the 2014 program was read, and the same two settings
gave 0.98 and 0.91 with nothing changed. The searches of this repository (steps 4 and 5) repeat the rotation search
and the Position search with the 2014 noise. A search of the rest after the two wiggles (every property number from
2 to 32, three parts, seeds 1 to 6, every 0.5 Hz to 30 Hz) found no third wiggle. The free searches on other videos
use a smaller grid (7,500 settings, 2014 noise only); the full grid was not run on them (section 5).

**Relatives.** Some candidates are near copies of the best one: they read the same stretch of the noise, or the
stretch next to it, by another route. So they are not used for the chance level. In detail: a candidate with the
same frequency for each frame (12 Hz at 24 fps, 15 Hz at 30 fps, 12.5 Hz at 25 fps: one cycle in two frames) and the
same seed runs through the same stretch of the noise, on any of the neighbor properties (X Rotation, Y Rotation and
Zoom have the property numbers 10, 11 and 12, which are close in the noise). A seed that differs by 1 runs through
the neighbor stretch. These relatives score high too (up to 0.95). The search output lists them apart from all other
candidates, whose largest value is the chance level: 0.47 (up-down) and 0.50 (left-right) of about 300,000. On 15
randomized copies of the measurement (the same spectra, scrambled phases) the audit's full search reached 0.507 at
most, so 0.50 is not a ceiling of chance.

## 3. The test with fixed settings ([`tools/fit_wiggle.py`](../tools/fit_wiggle.py))

What this section shows: what is chosen and what is fitted. The search chose the settings, and they are then fixed.
Only five numbers are fitted for each direction: two sizes and a slow drift (a parabola). The shape of the wiggle is
not fitted.

| Value | Status | Where it comes from |
|---|---|---|
| The algorithm and its constants | read from the program | [`ALGORITHM.md`](ALGORITHM.md) |
| 12 Hz on X Rotation with seed 1; 13 Hz on Y Rotation with seed 2 | found by the search | step 2 |
| 23.976 frames a second at the frame time; start frame 36 | found by the search; 24 frames a second sampled 0.25 frame late is better (section 4, "The clock") | step 2 |
| Two sizes for each direction (px for one unit of each wiggle) | **fitted** on frames 0-239 | least squares |
| A parabola for each direction (the slow drift of the picture) | **fitted** on frames 0-239 | least squares |

So five numbers are fitted for each direction of 240 frames; the shape of the wiggle itself is not fitted. The clock
(the frame rate, and the time inside each frame at which the wiggle is sampled) is chosen, not fitted frame by
frame. So the match is frame by frame, with the gains, the drift and the clock fitted; it is not an exact match of
the program's numbers.

**Two clocks, and the numbers that go with them.** The search held the sampling time at the frame time and found
23.976 frames a second. With that clock each wiggle alone gives 0.98 and 0.91 (section 2), and the fit of this
section, with both wiggles in each direction, gives 0.99 and 0.94. A later test found that 24 frames a second,
sampled a quarter of a frame late, is better (section 4, "The clock"): the fit then gives 0.997 and 0.951. The tools
keep 23.976 so that the published numbers stay checkable (section 5, "The frame rate").

**Why two sizes for each direction?** Short answer: each measured edge is slanted, so each direction also picks up a
small share of the other wiggle, and the fit gives that share its own size. In detail: each measured edge is
slanted, so it also moves a little when the picture moves in the other direction. The wing edge has a slope of
0.073; with the fitted left-right size of 1.61 px that predicts 0.12 px of the 13 Hz wiggle in the wing's height,
and the fit gives 0.15. The nose edge has a slope of 0.22, which predicts 0.53 px of the 12 Hz wiggle; the fit gives
0.34 (the right sign, two thirds of the size).

## 4. The controls

What this section shows: tests that could have broken the match. Each point names the test, then gives its result.

- **Wrong start frames.** Only start frame 36 fits in one cycle. All other start frames of one period, with the same
  settings: the largest r is 0.33 (up-down, of 8,178) and 0.29 (left-right, of 7,549), against 0.98 and 0.91. Start
  frames 34, 35, 37 and 38 are left out of that count: they are neighbors of the right one and score 0.09 to 0.41.
  Outside that cycle, frame 98,242 fits nearly as well (the same wiggles about 68 minutes later on the timeline;
  section 2); over three hours of starts frame 36 is seventh on each axis alone and first when both axes need the
  same start (audit). The grain of the video fits at offset 36 (0.12) and not at those far starts (0.01 to 0.03;
  audit).
- **Each half of the clip.** Start frame 36 is first in frames 0-119 and in frames 120-239, in both directions.
- **A hold-out.** The search on frames 0-119 only finds the same settings; `fit_wiggle.py` then shows r 0.96 and
  0.95 on frames 120-239 with those settings. (With 120 frames the chance level of the search is higher: 0.65.)
- **Wrong settings.** A small change of the frequency or the seed breaks the fit, and so does a change of the
  frame rate with the frequency left as it is. One setting changed at a time: 12.1 Hz for 12.0 gives 0.36; seed 2
  for seed 1 gives 0.34; 25 frames a second (still 12 Hz, start frame 36) gives 0.02. The frame rate alone is not
  sharp. With the frequency changed in step, so that the wiggle makes the same cycles in each frame, 25 frames a
  second gives 0.92 and 0.83 at its best whole start frame (35), and 0.98 and 0.92 with the start between two
  frames; 30 frames a second gives 0.80 and 0.71, and again 0.98 and 0.92 (`tools/fit_wiggle.py`, section 3; the
  audit's file `audit/results/SearchAudit.json` has the same values at whole start frames). So the shake fixes the
  cycles in each frame and the place in the noise, not the frequency and the frame rate apart ("Relatives" above;
  "The clock" below). The
  property number is not sharp: 9, 10 and 11 give 0.95, 0.98 and 0.93, for the
  reason given under "Relatives". Seeds larger by 40,960,000 give the same numbers exactly, and property number
  30,289 fits nearly as well (audit): the settings describe a stretch of the noise more securely than a layer.
- **The clock.** Result: 24 frames a second, sampled a quarter of a frame late, predicts held-out frames two to
  three times better than 23.976. `fit_wiggle.py`, section 5. For each frame rate the sampling time (a part of a
  frame) and the sizes are fitted on the frame steps of frames 0-119, and the steps of frames 120-239 are predicted
  with nothing more fitted. 24.000 frames a second, 0.25 frame late, predicts them with 0.07 and 0.11 px; 23.976
  with 0.22 and 0.22 px: two to three times better (three times up-down, two times left-right). So the timeline most
  likely ran at 24, the rate of the file. The search found 23.976 because it held the sampling time at the frame
  time. Found by the audit; the tool here repeats it. **Why a quarter of a frame?** On the airliner of frames
  590-920 a cause fits: motion blur. The airliner's picture is smeared along the wiggle's path, and the middle of
  the smear is about a quarter of a frame after the frame time. A blurred shape is drawn at its average place
  during the blur. The airliner's contrails follow the same wiggle at the frame time itself
  ([`CONTRAILS.md`](CONTRAILS.md)). The wing's and the nose's own smear was not measured; the second AI audit
  tested an average over an exposure on their positions, and it could not tell it from one late reading.
- **Later frames** ([`tools/whole_clip.py`](../tools/whole_clip.py)). Result: with nothing fitted, start frame 36
  comes first in 9 of the 14 windows of frames 0-1679 up-down and in 7 of 14 left-right; 7 and 5 of them are later
  windows, after frame 239.
  The same settings and the clock of 24 frames a second, sampled 0.25 frame late, are tested with nothing fitted,
  against the general measure of [`tools/test_other_video.py`](../tools/test_other_video.py) over frames 0-1679, in
  windows of 120 frames. Each window gets every start frame of one noise cycle (8,192 up-down, 7,562 left-right).
  - **Where 36 is first.** Up-down, start frame 36 is first in nine windows: 0-239, 360-959 and 1080-1319 (r 0.91,
    0.98, 0.61, 0.56, 0.77, 0.83, 0.90, 0.78, 0.71; the best other start in each window reaches 0.46 to 0.61).
    Left-right it is first in seven: 0-239, 360-479, 600-959 and 1080-1199 (r 0.78, 0.93, 0.19, 0.45, 0.31, 0.47,
    0.77). Windows 240-359, 960-1079 and 1320-1679 give nothing: the picture cuts or barely moves there, or the
    measure fails.
  - **Wrong steps are left out.** The measure finds each step with phase correlation (a standard way to find how far
    one picture is shifted against another), and it sometimes gets a step badly wrong. Steps that the phase
    correlation got wrong, more than 6 robust SDs (1.4826 times the median absolute deviation; one wild step cannot
    inflate it) from the window's median, are left out, in the same way for every start frame (0 to 5 steps in the
    windows with a match). Without leaving out the wrong steps, one step of tens or hundreds of px decided some
    windows, and which ones differed between computers: GitHub's run of 30 November failed on window 1200-1319.
  - **Other computers.** They give the same windows, and r within about 0.1. In window 1080-1199 two of GitHub's
    machines gave 0.68 and 0.80 up-down, where ours gives 0.78, because one large step falls on one side or the
    other of the rule (corrected on 30 November 2026; this point said "r within 0.07"). So on the computers tried,
    the windows where 36 comes first are the same; only the size of r in a window differs.
  - **The clock matters.** With the clock of the other tools (23.976 at the frame time) start frame 36 is lost after
    about frame 720, because the two clocks drift apart by 0.001 frame for each frame.
  - **Who found it, and what kind of evidence it is.** Found by the AgentAshton review (an AI critic that argues the
    view that the videos are authentic; not a person; README, "Status"); the windows of the PASS line were chosen
    from our run, so this is a map, not a test set in advance.
- **Seed 0.** The searches began at seed 1, because we first read the seed as the layer number (it is the layer
  number minus 1, so the top layer has seed 0). A run with seed 0 on all 8 properties finds only a relative of
  the up-down setting: X Rotation, 12 Hz, start frame 37, r 0.72. (One step of the seed moves a 12 Hz wiggle
  along the noise by 0.51 cells, and one frame moves it by 0.50, so seed 0 one frame later runs beside seed 1.)
  Left-right, seed 0 gives at most 0.44.
- **The other version of the program.** The 2026 noise with the same settings: 0.57 and 0.70.
- **Another property.** Position and Anchor Point, seeds 1 to 300: nothing above 0.55.
- **A planted wiggle.** This tests the search itself: can it find a wiggle that it was not told about? Result: in 9
  of 10 trials when the unrelated motion is as strong as the wiggle, and in both directions in only 2 of 10 when it
  is three times as strong. The measurement is replaced by a known wiggle of another kind (Position, seed 7, 12 Hz
  at 24 fps, another start frame), mixed with unrelated motion, a drift and noise. With half of the power unrelated
  the search finds it in both directions (r 0.70 and 0.67) in our trial, and in 9 of 10 random trials of the audit.
  With three quarters unrelated it finds it in one direction in our trial, and in both in 2 of 10 trials of the
  audit.
- **The same start from another effect.** The first video frame is frame 36 of the timeline here. The grain of
  the same video gives the same 36 (the grain repository, MH370-Noise-Generator). That 36 was known before the shake
  search, and the same AI agents did both searches. The two 36s are one offset only if the grain layer starts at frame
  0 of the timeline and runs at Animation Speed 1: the wiggle counts the time of the timeline, and Add Grain the time
  of its own layer (the README, "Why "36" again?"). That condition was not tested. Within the first cycle of the
  noise the shake alone picks 36 of about 8,000 starts;
  beyond it, the grain decides (it fits at 36 and not at the far starts that fit the shake nearly as well).

## 5. Weak points and open questions

- **One video copy.** The measurement is from YouTube's 2016 re-encode of the 2014 upload. A re-encode can blur a
  picture; it cannot move the picture by the numbers of a noise table.
- **240 frames for the firm result.** The airframe is in the picture only in the first 10 seconds. Later frames
  need a rougher measure: the audit's measure on the clouds finds the 12 Hz wiggle in frames 240-639, and
  [`tools/whole_clip.py`](../tools/whole_clip.py), with the clock of 24 frames a second, finds both wiggles in
  windows up to frame 1319 (section 4). **Corrected on 30 November 2026:** this point said "and not in frames
  640-959". That came from the audit's cloud test with the clock of 23.976 at the frame time, which is about half a
  frame off there ([`CHANGES.md`](../CHANGES.md)).
- **The left-right measure is weaker** than the up-down measure (one edge, one fault in frames 36 and 37, and no
  second object to check it against).
- **Which property.** The fit is best for X Rotation and Y Rotation, and those are the natural properties for a
  camera shake (a tilt and a pan). The neighbor numbers 9 and 12 (Time Remap, Zoom) fit nearly as well, so the
  numbers alone do not exclude them.
- **Two seeds.** Seed 1 and seed 2 can be the second and the third layer of the timeline (for example a camera
  and the layer that carries it, under one other layer) or two calls of `seedRandom()`. (A layer is one item of the
  After Effects timeline; layers are numbered from 1 at the top, and a wiggle's seed is its layer's number minus 1.
  `seedRandom()` is an expression call that gives the seed directly.) The video does not say which.
- **The frame rate.** 24 frames a second with a quarter-frame shift is the better model (section 4, "The clock").
  The tools of this repository still compute the settings as the search found them (23.976 at the frame time),
  so that the published numbers stay checkable; only `tools/whole_clip.py` uses 24. Their fits of frames 0-239
  differ little (0.99 and 0.94 against 0.997 and 0.951), but 24 predicts held-out frames two to three times better,
  and only 24 keeps start frame 36 after about frame 720. On the airliner of frames 590-920 the quarter-frame shift fits motion blur
  ([`CONTRAILS.md`](CONTRAILS.md)); for the wing and the nose that cause is inferred, not measured.
- **The grain.** The audit measured that the grain it could identify stays nearly fixed on the screen while the
  scene shakes (gains -0.05 to +0.03, against about 1 for a planted shift). That favors grain put on after the
  shake, or on a layer that does not shake. It does not cover every noise in the picture.
- **The sizes** (2.41 and 1.61 px) are in the ratio 1.50. They are the product of the amplitude typed in the
  expression and the zoom of the camera, which the video does not give apart.
- **A small rest.** 0.14 px (up-down) and 0.23 px (left-right) are not explained at 23.976 frames a second; at 24
  with the quarter-frame shift the fit is 0.997 and 0.951. The audit also found a small change of the wing's
  shape (a few hundredths of a pixel) beyond a plain shift of the picture.
- **The version.** CC 12.2.1 (Mac) was read for 2014; the audit also ran the noise routines of the Mac and the
  Windows build of CC 12.2.1 in a CPU emulator. CC 2014 (June 2014) changed the noise, and CC 2014.2 (13.2) still
  has the old noise behind a debug setting, so the noise does not date the file. In other words: the match needs the
  old noise, and a later version still contains the old noise code. Settings files of versions up to 17.6 (February
  2021) still list that setting ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 5.5). That a user could
  turn it on is probable and was not tested, so the noise alone cannot tell when the file was made.
- **The check against the running program covers the 2026 version, and two older versions with the old noise; not
  CC 12.2.1.** The rebuilt 2026 version was written twice
  from the machine code, by two AI agents separately, with the same numbers, and it gives the values of After
  Effects 26.5 itself in 78 of 78 tested cases ([`ALGORITHM.md`](ALGORITHM.md), section 6). For 2014, the noise
  routine of the program's own machine code was run in a CPU emulator by the second AI audit, and agrees with the
  rebuilt 2014 noise (evidence, not only a limit). The step from a property, a layer and a time to a noise point was
  not run in CC 12.2.1: it is read from the 2014 code. It was measured in the 2026 program, and on 5 December 2026 in
  After Effects CS6 11.0.4 and CS5.5 10.5, older versions with the old noise: all 33 lines of each gave the numbers of
  the rebuilt 2014 function ([`VERIFY_2014.md`](VERIFY_2014.md), "Status"). CC 12.2.1 itself was not run. Its update
  installer is on Adobe's own server ([`SOURCES.md`](SOURCES.md)), but it did not work on a Mac with
  no After Effects on it (the author's test of 4 December 2026). So the test that [`VERIFY.md`](VERIFY.md) names
  needs someone who still has the version installed; [`VERIFY_2014.md`](VERIFY_2014.md) asks for that run, with the
  steps. If the reading is wrong, the match with the video stays, and what can change is what we say made the
  numbers: the property, the layer, the start frame and the function ([`ALGORITHM.md`](ALGORITHM.md), section 7).
- **The control videos.** They come from the author's case files and an earlier collection, not from a random
  sample; two of the 19 videos show one claimed sighting (Jerusalem, 2011), posted as views from two places. The
  power check adds the drone's own two wiggles, so it measures the power of the test with fixed settings, not of
  the free search; in 6 of its 29 windows the planted wiggles are found at start frame 36 with r below 0.5 on one
  axis. With the strict rule (r 0.8 or more on
  both axes) 20 windows of 10 videos remain, and the best control there is 0.28. The free search of 7,500 settings
  reaches 0.64 and 0.67 on other videos, against 0.93 and 0.83 on the drone video. Not done: the full grid (150,000
  settings, both noise tables) on the windows with power, and a planted wiggle with other settings that the free
  search must find there ([`RESPONSES.md`](RESPONSES.md)).
- **The scene under the shake (a proposed test, not done).** The question: was the shake put on the timeline's
  camera, or on a finished picture? Status: the shake does not have one pixel size, but both answers still fit.
  - **The idea.** A wiggle on the timeline's own camera moves the picture by an angle; the picture then moves by more
    pixels when the scene is zoomed in. A shake laid on a finished, flat picture keeps one pixel size.
  - **The test.** Measure the zoom of the scene in each window, apart from the shake (for example from the length of
    the airliner or the scale of the cloud texture), and fit the size of the wiggle against it. One angle for the
    whole clip would put the shake on the comp's camera, under its zoom; one pixel size across zoom changes would
    mean that a finished picture was shaken. Amplitudes set by keyframes could imitate either, so the test must also
    look for steps that do not follow the zoom. A second test: whether the zoomed views hold more detail than a
    digital zoom of the wide view can.
  - **Since done in part.** The stabilization ([`STABILIZE.md`](STABILIZE.md)) measured the wiggle's pixel size in
    each stretch, and it grows about 40 times into the close views, so the shake does not have one pixel size. The
    zoom of the scene apart from the shake was not measured (the scene measures failed;
    [`STABILIZE.md`](STABILIZE.md), "What did not work"), so a zooming 3D camera and a shaken picture enlarged
    afterwards both still fit ([`AFTER_EFFECTS_3D_2014.md`](AFTER_EFFECTS_3D_2014.md), section 3).
- **The two videos.** The satellite video was not tested here, so whether one timeline made both videos is open.

## Independent replications of 1 December 2026

An outside replication (pull request 4, by `jeremydmcgowan-dev`; AI-assisted and not blind, in its own words)
measured the shake again with a new edge tracker and a separately written 2014 generator. It fitted the frame steps
of frames 0-119 only, and predicted the steps of frames 120-239 with nothing refitted: r 0.997 up-down and 0.986
left-right, RMS errors 0.082 and 0.134 px. These numbers belong to its own tracker and model, not to the fit above.
Its fitted gains, its
controls and its limits are in its [report](../audit/replication_20261201/README.md). The report does not infer
astronomical odds, a unique application or date, an author, or the scene under the shake.

A second outside replication ([issue 3](https://github.com/MickWest/MH370x-Camera-Shake/issues/3), by Alex Boge,
with Claude and ChatGPT working separately; not blind, because its agents had read our settings) measured the shake
by phase correlation of image patches, with its own 2014 noise code: r 0.838 and 0.886, start frame 36 first of 8,183
and of 7,554, and about 0.39 and 0.46 for the best of 2,000 random settings. A broad search on that measurement
(49,600 settings, each at every start frame) put the two settings first. ChatGPT, on 22 tracks of its own, fitted
frames 0-159 and predicted frames 160-239: held-out error 0.553 px against a pre-set limit of 0.592 px, which none of
999 scrambled controls reached. These numbers belong to its own measurements, not to the fit above. Its code,
data and limits are in [its repository](https://github.com/DrestinBlack/mh370-drone-video-shake-and-edits/tree/2b3e3b00c5dd51989d4e52fa6610e037b90cb400)
(`docs/SHAKE.md`); we read its documents and result files, and did not run its code.
