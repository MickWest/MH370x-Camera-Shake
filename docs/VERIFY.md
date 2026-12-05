# How to check this independently

The strongest check is one that does not use our tools. The claims, one by one. (A "start frame" is a place in the
wiggle's noise, not a frame of the video: the frame of the wiggle's timeline that lines up with the video's first
frame.)

The six claims in plain words:

- **S1:** The video really shakes. In its first 240 frames, the drone's wing and nose move by about a pixel from frame
  to frame.
- **S2:** `wiggle()` computes its numbers as [`ALGORITHM.md`](ALGORITHM.md) says, and its noise differs between the
  2014 version and today's.
- **S3:** Two `wiggle()` expressions follow that shake: r 0.99 up-down and 0.94 left-right, where 1 is the same
  shape. These are the headline numbers: they use the clock that the search found and that the tools compute. A clock
  of 24 frames a second, sampled a quarter of a frame late, fits a little better (0.997 and 0.951) and predicts frames
  that it did not fit two to three times better.
- **S4:** Nothing else fits as well. No other start frame of one cycle of the noise does, and of the 150,000 settings
  searched, only these two and their near relatives score above 0.50. Far later start frames that fit nearly as well
  are ruled out by the grain.
- **S5:** Only the 2014 noise fits. The noise of the 2025 and 2026 programs fits at 0.57 and 0.70 only, and it does
  not make the odd-even step.
- **S6:** The shake's start frame, 36, is the same as the frame offset of the video's grain, which the other
  repository found.

| Claim | What it says | A check with our tools | A check without them |
|---|---|---|---|
| **S1** The shake | In frames 0-239 of the drone video the edges of the drone's wing and nose move from frame to frame: standard deviation 0.94 px up-down and 0.66 px left-right, and in up-down the odd frames sit 0.58 px lower than the even frames | `python3 tools/measure_shake.py` | Measure the place of the wing edge and of the nose edge in each frame with your own method (an edge fit, a template match, an image registration) |
| **S2** The algorithm | `wiggle()` works as [`ALGORITHM.md`](ALGORITHM.md) says, and its noise differs between CC 12.2.1 (2014) and the 2025 and 2026 versions | `python3 tools/ae_wiggle.py --selftest`; `python3 tools/check_after_effects.py` (the 2026 version against the values that After Effects 26.5 gave, [`aftereffects/wiggle_dump.txt`](../aftereffects/wiggle_dump.txt)); with After Effects 2025 or 2026 you can make those values again with [`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx) | Write the function from [`ALGORITHM.md`](ALGORITHM.md) in your own code and compare the eight values of [`EXPECTED.md`](EXPECTED.md), step 1. Or, where the license and the law where you live allow it, read your own copy of the program at the places that section 5 of [`ALGORITHM.md`](ALGORITHM.md) names |
| **S3** The fit | With the 2014 noise, `wiggle(12, ...)` on X Rotation with seed 1 and `wiggle(13, ...)` on Y Rotation with seed 2, in a timeline whose frame 36 is the first frame of the video, fit the measured shake: at 23.976 fps at the frame time (as the search found it, and as the tools compute it) at r 0.99 and 0.94; at 24 fps sampled 0.25 frame late (the better model, which predicts held-out frames two to three times better) at 0.997 and 0.951. With that clock, start frame 36 also ranks first up-down in later windows up to frame 1319 | `python3 tools/fit_wiggle.py`; `python3 tools/whole_clip.py` | Correlate your own measurement of S1 with your own function of S2 |
| **S4** Nothing else fits | Start frame 36 is first of the about 8,000 start frames of one noise cycle, in each half of the clip; far later starts (frame 98,242) fit nearly as well and the grain rejects them; of 150,000 candidate settings only these two and their relatives stand above 0.50 (on randomized copies of the measurement the search reached 0.51) | `python3 tools/fit_wiggle.py`; `python3 tools/search_wiggle.py --seeds 1-200` | Your own scan of start frames and settings. A candidate that fits as well with other settings would refute this |
| **S5** The version | The noise of the 2025 and 2026 programs fits at 0.57 and 0.70 only, and makes no odd-even step; the 2014 noise makes the measured one (0.61 against 0.58 px) | `python3 tools/fit_wiggle.py` | The same as S3 with the other gradient table |
| **S6** The same start as the grain | The start frame of the shake, 36, is the frame offset of the video's grain | compare with the drone search of https://github.com/MickWest/MH370-Noise-Generator | - |

**The best test that has not been done:** a render from After Effects CC 12.2.1 itself (or another CC 12 version)
with `wiggle(12, a)` on the X Rotation of layer 2 and `wiggle(13, b)` on the Y Rotation of layer 3 (3D layers
or a camera), in a 24 fps composition (and, to compare, a 23.976 one). Its picture must move as [`data/measured_shake.csv`](../data/measured_shake.csv) does from frame
36 on. If you have such a version, a table of the two rotation values for frames 36 to 275 is enough.
[`aftereffects/verify_wiggle.jsx`](../aftereffects/verify_wiggle.jsx) writes such a table, and it was written for
old versions. **[`VERIFY_2014.md`](VERIFY_2014.md) is the request for this run,** to people who still have such a
version installed: the steps, and how to send the result. Adobe's update installers of that time need the program
to be there already: one of them did not work on a Mac with no After Effects on it. (The older
[`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx) is for today's versions.) The noise routine of
that version has been run in a CPU emulator by the second AI audit ([`ALGORITHM.md`](ALGORITHM.md), section 6) and
again by AI agents in two outside replications (the README, "Status"), but the application has not been run. Two
older versions with the old noise have: on 5 December 2026 After Effects CS6 11.0.4 and CS5.5 10.5 ran the script, and
all 33 lines of each gave the numbers of the rebuilt 2014 function ([`VERIFY_2014.md`](VERIFY_2014.md), "Status").

**The next best:** a person's own code, written from [`ALGORITHM.md`](ALGORITHM.md) alone, that gives the eight
values of [`EXPECTED.md`](EXPECTED.md), step 1 (the values of `wiggle(12, 1)` on X Rotation with seed 1 at frames 36
to 43 of a 23.976 fps timeline, where a frame lasts 1 / 23.976 s, for each version, to within
0.000002), and then the fit of S3 with that person's own measurement of S1.
Every check so far was made by AI agents.

## Report form

Please open a "Replication report" issue ([`CONTRIBUTING.md`](../CONTRIBUTING.md)) with:

- which claims (S1-S6) you checked, and whether with our tools, your own code, or both;
- whether you had read [`EXPECTED.md`](EXPECTED.md) before your run;
- your system and versions (operating system, processor, Python, NumPy, FFmpeg; After Effects if you used it);
- your numbers beside ours, and every difference, however small.
