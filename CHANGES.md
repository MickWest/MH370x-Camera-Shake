# Changes after challenges and reviews

Each entry: the date, what prompted the change, and what changed. Withdrawn or corrected claims stay listed here. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to raise a challenge.

## 2026-11-29: a correction of the test on other videos (a fault in our tool, set off by OpenCV 5.0.0)

In the first version of `tools/test_other_video.py` (commit `1983ab6`) the result depended on the OpenCV version.
There were two parts:

- **The trigger, in OpenCV 5.0.0.** `cv2.phaseCorrelate(src1, src2, window)` takes `src1` and `src2` as input
  arrays, which it should not change. OpenCV 5.0.0 multiplies both pictures by the window and writes the products
  back into the caller's arrays: after the call, each array equals the original times the window (measured). It does
  this only when the picture size needs no padding for the Fourier transform (576 x 324 and 80 x 64 yes; 577 x 323
  and 81 x 63 no); for other sizes it works on a padded copy. OpenCV 5.1.0 does not change its inputs in our test.
  We have not checked OpenCV's change log.
- **The fault, in our code.** In `motion_of`, frame k+1 was `src2` of call k and `src1` of call k+1, and it was the
  same array both times, with no copy. With OpenCV 5.0.0, call k left it multiplied by the window, and call k+1
  multiplied it again. So in every pair after the first, a picture with the window applied twice was compared with
  a picture with the window applied once. Our own lessons from an earlier analysis already said to pass copies to
  `phaseCorrelate` in OpenCV 5.0; the tool did not.
- **What that did.** On the drone video the faulty steps still followed the correct ones (correlation 0.98), but
  they were 6 % too large up-down and 27 % too large left-right, with an extra error of about 0.1 px a step, against
  a shake of 0.44 and 0.33 px a step. The match confidence fell from 0.79 to 0.60. The rows that changed are exactly
  the videos whose crop needs no padding (20 of 20 videos); the others gave the same numbers to three decimals.
- **Why we did not see it.** `opencv-python-headless` was not in `requirements.txt`, and every run was on one
  computer with OpenCV 5.0.0. GitHub's run of `1983ab6` stopped on the missing package. A run in a fresh environment
  made from `requirements.txt` (OpenCV 5.1.0) then gave 0.931 and 0.829 on the drone video, where we had 0.870 and
  0.752. Both were found on the day of the commit.
- **The correction.** `motion_of` now passes copies (`a.copy(), b.copy()`), so OpenCV cannot change the stored
  frames, and OpenCV 5.0.0 and 5.1.0 give the same numbers. OpenCV is in `requirements.txt`. All 46 windows and the
  power check were run again, and
  [`data/other_videos_shake.tsv`](data/other_videos_shake.tsv), [`docs/RESPONSES.md`](docs/RESPONSES.md),
  [`docs/EXPECTED.md`](docs/EXPECTED.md) and the comparison have the new numbers. 39 of the 47 rows changed.
- **Effect.** The drone video: 0.931 and 0.829 (was 0.870 and 0.752). Windows with power: still 29 of 46, but not
  the same windows; there the highest control is 0.28, as before. Without power the highest is 0.32 (was 0.28), in
  the visual-effects studio's video. None of the After Effects hoax windows has power now (one had before). The free
  search: at most 0.64 and 0.67 (was 0.65 and 0.67). The Reaper video: power in 4 of 6 windows, as before. The
  conclusion does not change.

## 2026-11-29: the same test on other videos, after two public criticisms

Two posts on X asked for the same test on other videos, and one said that the result would be the same on an
ordinary MQ-9 Reaper video ([`docs/RESPONSES.md`](docs/RESPONSES.md) quotes and links both). Added:
`tools/test_other_video.py` (the shake test on any video, with a check on the drone video, which is now part of the
quick steps and of the comparison), and its results on other videos in `data/other_videos_shake.tsv`. No video came
near the drone video, among them a real MQ-9 turret video. No claim changed. The grain test on other videos, which
the same posts asked for, is in the grain repository, https://github.com/MickWest/MH370-Noise-Generator.

## 2026-11-29: after the first publication, an independent audit

Codex (an AI agent) audited the first published revision, `a175630`. Its report and tools are in
[`audit/`](audit/). It repeated every step (16 of 16 checks passed) and confirmed the match on the pixels, on a
second encode and with the 2014 Mac and Windows noise routines run in an emulator. It found these errors; each was
checked again with the tools of this repository before the text was changed:

- **The permutation formula** in `docs/ALGORITHM.md`, section 1, had a third lookup. Taken literally it matches 0
  of 78 lines of After Effects' own values. The tool had the right form. Corrected.
- **The frame rate.** The README said that a timeline of 23.976 fits better than 24. That held only with the
  sampling time fixed at the frame time. With the sampling time free and a hold-out (fit on frames 0-119, predict
  frames 120-239), 24 frames a second, 0.25 frame late, predicts three times better. `tools/fit_wiggle.py` has a
  new section 5 for this test, and the texts now give 24 as the likely rate.
- **The start-frame search** was described as complete. It covers the first cycle of the noise only; the sampled
  frames do not repeat after it, and frame 98,242 fits nearly as well (0.974 and 0.907). The grain rejects the far
  starts. The texts now say so, and "the best of the others" says that it leaves out the neighbors of 36.
- **The planted control.** One trial was called "the limit of the search". Ten trials give 9 of 10 found at half
  unrelated power and 2 of 10 at three quarters. Corrected.
- **Chance level.** On randomized copies of the measurement the full search reached 0.507, so "below 0.50" is the
  value for this measurement and not a ceiling of chance. Stated.
- **The date of the noise change.** We wrote that it was unknown. Adobe announced it on 1 April 2014 for CC 2014
  (18 June 2014); CC 2014.2 still has the old noise behind a debug setting. Stated, with Adobe's notice.
- **The program.** Premiere Pro and Media Encoder carry the same expression library, so the shake names After
  Effects' expression engine, not the program that rendered the file. Stated.
- **The grain** stays fixed on the screen while the scene shakes (measured by the audit). Added.
- **Octaves.** The rebuilt function computed at least one octave and had no upper limit; the program adds nothing
  for 0 or less and uses at most 10. The function now refuses values outside 0 to 10.
- **The checkers.** `tools/compare_expected.py` gave success on an empty folder and on a search table of three
  rows; it now fails when no check ran, checks the row count of each search table, uses tighter limits, and with
  `--all` fails on any check that did not run. `tools/check_after_effects.py` let a fallback search for another
  seed turn a corrupted line into a match, and dropped a zeroed third number of a 3D layer; a line now matches
  only at its stated reading, and the third number is dropped only for layers that the script makes as 2D. Its
  self-test now includes both corruptions. The workflow now fails when the comparison fails.

## 2026-11-29: before the first publication

- **The version of the program.** The first comparison used the noise of After Effects 2026 and found the two
  settings at a fit of 0.57 and 0.70. A draft conclusion at that point said that each expression explained less than
  half of the shake and that the rest, with an odd-even step of 0.58 px, was a second, unknown motion. That was
  wrong. The author's After Effects installer of January 2014 was then read: its noise table differs, and with it
  the same settings fit at 0.99 and 0.94, and the odd-even step is part of the wiggle.
- **The seed is the layer number minus 1.** The first texts said that the seed of a wiggle is the number of its
  layer, so that seeds 1 and 2 were layers 1 and 2. The check against After Effects 26.5 (the author ran the
  script) showed that the top layer has seed 0; the 2014 code has the same routine. So the two wiggles were on
  layers 2 and 3, or they called `seedRandom()` with 1 and 2. The fit does not change: it uses the seeds. The
  searches had begun at seed 1; a run with seed 0 was added (it finds only a relative of the up-down setting, at
  0.72).
- **The check against After Effects.** The first comparison matched 2 of 78 lines. The noise function and the
  formula were right; the comparison program read four things wrongly (the seed; the third number of a 2D layer;
  the frame time of a 23.976 composition; the limits of Opacity). With those corrected, 78 of 78 lines agree to
  5.0e-10. [`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 6.
- **A reader's review of the whole folder.** An AI reader who had not seen the analysis ran the folder from a clean
  copy and found 12 points. Changed for them: the three commands of step 4 wrote the same file, so that the
  comparison failed for a reader who typed them (each now writes its own); "each needs every one of its settings"
  was too strong (the frame rate and the property number are not sharp, and the texts now say so); "the timeline
  started 36 frames before" now says what the 36 counts from; "the whole picture is moved" now names what the
  tools measure; "the grain does not shake" was not tested here and is withdrawn; a count of left-out start frames
  was wrong in the text (34 to 38, not 35 and 37); the texts now say why 0.99 and 0.94 stand beside 0.98 and 0.91,
  and 150,000 beside 300,000; the limits (one Mac build of 2014, never run; no other program tested; the 24.000
  against 23.976 frames a second) are stated; the glossary has seven more words; the tools explain the sign of r;
  the second figure has close-up panels around start frame 36. A second pass of the same reader found that the
  README gave "78 of 78" without the first result of 2 of 78, and named layers 2 and 3 as a fact (for 2014 the
  seed rule is read from code, and two `seedRandom()` calls fit as well); both are now stated.
- **A review of the two figures** by a second AI reader: the label "largest of the other start frames" left out
  the neighbors of frame 36 without saying so (they score 0.3 to 0.4); the caption said that only sizes and a
  drift were fitted, without the search that chose the settings; "the one place where the lines part" is now "the
  one large gap"; the title of the second figure no longer says "only the 2014 version".
- **The figure.** Two reviews by an AI reader who had not seen the analysis: the title now gives the two values and
  says "fit"; the fault of the measurement at frames 36 and 37 is marked, with the fit without those frames; the
  fitted sizes, the chance level and the way the settings were found are in the note. The author asked for blue and
  red in place of blue and black.
