# Changes after challenges and reviews

Each entry: the date, what prompted the change, and what changed. Withdrawn or corrected claims stay listed here. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to raise a challenge.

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
