# The drone video stabilized with its own wiggle()

**In short.** The camera shake of the 2014 "drone" video is two After Effects `wiggle()` expressions, frame by
frame, with their sizes, a drift and the clock fitted (the [README](../README.md)). So the shake of every frame can
be computed, and taken out again. This page does
that for the first 62 seconds (frames 0-1488, to 1:02): each frame is moved back by the wiggle's offset for that frame,
times the zoom of the camera at that frame. The shape of the shake is fixed by the two expressions. Only its size is
fitted: two sizes on the wide shot, and the zoom of each later frame on the airliner. The zoom is one slowly changing
number for each frame that only scales the wiggle; with the zoom alone, nothing is removed. All the stabilization
comes from the 2014 wiggle (next section). The airliner and the wing then mostly hold still, and the faint overlay
brackets and the grain, which are fixed to the screen, move instead.

The same was done to a copy of the video with its Add Grain noise subtracted: the grain was taken out first, then the
shake. The grain removal is in the grain repository
([MH370-Noise-Generator, `docs/CLEAN.md`](https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/CLEAN.md));
the grain-free stabilized video is [below](#the-videos).

The last section is a how-to: make the offsets with the Python `wiggle()` and apply them in After Effects 2026.

## What is applied, and nothing else

**All the stabilization comes from the output of the 2014 `wiggle()`.** For each frame f, the picture is moved by

```
offset_x(f) = zoom(f) x -1.630 px x wiggle13(f)        offset_y(f) = zoom(f) x 2.426 px x wiggle12(f)
```

and nothing else is done to it: no tracking of the picture, no smoothing, no other adjustment of any frame.

- **The wiggles** are the two 2014 expressions, computed from their settings alone (section "How each frame is
  moved"). They give the direction and the size of every frame's offset, frame by frame.
- **The two sizes** (-1.630 px and 2.426 px) are two fixed numbers for the whole video, fitted once on the wide shot.
- **The zoom** is one positive number for each frame, the same for both directions. It has no direction and no
  frame-to-frame pattern of its own: it only scales the wiggle. It changes slowly, by a median of 0.14 % from one
  frame to the next; its largest change is the zoom step at frame 587 (32 %). Its values were measured by comparing the
  airliner's steps with the wiggle's steps (section "The zoom"), so they assume the wiggle. But they cannot supply the
  timing or the direction of the shake.

In numbers (`python3 tools/stabilize.py control`):

- **The zoom adds almost no motion of its own.** Of the offsets' frame-to-frame motion, the changes of the zoom give
  0.25 px RMS out of 16.9 px up-down, and 0.15 px out of 12.0 px left-right (0.02 % of the variance); the rest is
  the wiggle.
- **Only the right wiggle removes the shake.** With the zoom kept exactly as it is, of the candidates below only the
  2014 wiggle removes the shake: it leaves 18 % of it. Every wrong wiggle in the table leaves more shake than doing
  nothing.

The measure in the table is how much the airliner still jumps up and down from one frame to the next: for each of 16
windows of 48 frames, the standard deviation (SD) of its up-down frame steps, and then the median of the 16 windows.

| What is applied (the same zoom and sizes in every row) | The airliner's up-down shake that is left: median SD of its frame steps, 16 windows of 48 frames |
|---|---:|
| nothing | 15.6 px (100 %) |
| the zoom alone, with no wiggle | 15.6 px (100 %) |
| **zoom x the 2014 wiggle (this page)** | **2.9 px (18 %)** |
| zoom x the 2014 wiggle, 1 frame later | 25.4 px (163 %) |
| zoom x the 2014 wiggle, 2 frames later | 21.3 px (137 %) |
| zoom x the 2014 wiggle, 24 frames (1 s) later | 17.9 px (115 %) |
| zoom x the 2026 wiggle, same settings | 27.2 px (174 %) |
| zoom x the 2014 wiggle, seed 2 | 25.4 px (163 %) |
| zoom x the 2014 wiggle, seed 3 | 19.1 px (122 %) |

A wrong wiggle adds a second shake, so the picture shakes more than before. The step computes these from the
airliner's track in the original video; it renders nothing.

## The videos

**Original (left) and stabilized (right).** Below: the x and y offsets that were removed and the zoom, with a red
cursor at the current frame.

https://github.com/user-attachments/assets/5db4fb83-642e-4e7e-b0a4-1864a9541dae

`out/stabilize/comparison.mp4` of [`tools/stabilize.py`](../tools/stabilize.py) (1920 × 1080, 62 s)

**Grain removed (left), and grain removed and stabilized (right).** With the grain gone, the screen-fixed noise no
longer crawls across the stabilized picture.

https://github.com/user-attachments/assets/ec78f036-4b52-43f2-8097-5f2f4f596278

`out/stabilize/comparison_cleaned.mp4` (1920 × 1080, 62 s)

**Grain removed and stabilized, full size.**

https://github.com/user-attachments/assets/eca057c2-9ce2-4953-8039-d12d0bc151d1

`out/stabilize/stabilized_cleaned.mp4` (1280 × 720, 62 s)

What to look for:

- **The airliner and the wing mostly hold still in the stabilized picture.** The fast shake is gone in most of the
  clip. What remains is the slow motion of the scene (the airliner flies across the picture, and the view drifts),
  and some shake where the zoom is less sure (see Limits).
- **The overlay brackets and the grain move.** They are fixed to the screen, not to the scene. When the scene is held
  still, they take on the shake instead. In the version with the grain removed, only the brackets move.
- **Black edges.** The moved picture leaves black edges, up to about 60 px left-right and 95 px up-down in the close
  views.

## How each frame is moved

The shake ([README](../README.md), [`ALGORITHM.md`](ALGORITHM.md)):

- `wiggle(12, ...)` on X Rotation (up-down), seed 1;
- `wiggle(13, ...)` on Y Rotation (left-right), seed 2;
- both with the noise of After Effects CC 12.2.1 (January 2014);
- the first video frame is frame 36 of the timeline;
- the clock runs at 24 frames a second and reads the wiggle a quarter of a frame after each frame time.

`wiggle()` has no random part of its own. The same settings give the same numbers on every computer, so each
frame's shake can be computed:

```
time t      = (f + 36 + 0.25) / 24 s
offset_x(f) = zoom(f) x -1.630 px x wiggle(13 Hz, Y Rotation, seed 2, 2014 noise) at t
offset_y(f) = zoom(f) x  2.426 px x wiggle(12 Hz, X Rotation, seed 1, 2014 noise) at t
stabilized frame f = the original frame f moved by (-offset_x, -offset_y)
```

For example, frame 100 is in the wide shot, so its zoom is 1. Its time is t = (100 + 36 + 0.25) / 24 = 5.677 s. So
its up-down offset is 2.426 px times the value of the 12 Hz wiggle at 5.677 s, and the frame is moved back by that.

**One unit of a wiggle** is the value of `wiggle()` with amplitude 1, which stays within about ±1. The two sizes,
2.426 px and -1.630 px, are how far the wing (up-down) and the nose (left-right) move for one unit of each wiggle in
the wide shot, frames 0-239. They are in pixels of the 1280 × 720 video.

- **Where the sizes come from.** The fit of [`tools/fit_wiggle.py`](../tools/fit_wiggle.py) on the measured edges
  ([`data/measured_shake.csv`](../data/measured_shake.csv)), run with the clock above.
- **Why the README has other sizes.** The README uses the clock that the search found, so its sizes differ a little.
  The README's sizes, 2.406 px and -1.606 px, come from the same fit with the clock of 23.976 frames a second at the
  frame time; the clock above fits the edges a little better (r 0.997 and 0.951 against 0.989 and 0.940).
- **What is left out.** That fit also gives each direction a small share of the other wiggle (0.14 px and
  -0.35 px). It comes from the slant of the measured edges ([`METHOD.md`](METHOD.md), "Why two sizes for each
  direction?"), not from the motion of the picture, so it is left out here.
- **Sub-pixel moves.** The frame is moved with sub-pixel accuracy (Lanczos interpolation).

### Is it continuous from frame to frame?

In short: the clock runs on without a break, and the wiggle is a smooth curve. But each frame takes one point of that
curve, and neighboring points can be far apart, so the shake jumps from frame to frame. The figure below shows it.

**The time is one continuous timeline.** Every frame from 0 to 1488 uses the same clock, t = (f + 36 + 0.25) / 24 s.
There is no restart, no time shift for any stretch, and no time fitted to any section.

**The wiggle is a smooth curve, but the frame values jump.** `wiggle()` joins its noise points with a smooth S-shaped
curve, so the curve has no jumps or kinks: its largest change shrinks in step with the time step (1.25 units over one
frame, 0.15 over a tenth of a frame, 0.0016 over a thousandth). But at 12 and 13 Hz, read 24 times a second, the curve
goes up and down about once every two frames, and each frame takes one point of it. So neighboring frame values
correlate at only +0.39 (up-down) and +0.32 (left-right), and the typical step from one frame to the next (RMS 0.43
and 0.44 units) is as large as the values themselves (RMS 0.39 and 0.38). The shake is a jitter by its nature: a
smooth curve, read coarsely. The stabilization follows it frame by frame; nothing between the frames is used.

![The 2014 wiggle as a continuous curve, with the one value that each frame takes](figures/stabilize_wiggle_samples.png)

*The first two seconds, at the size of the wide shot (zoom 1). Light line: `wiggle()` evaluated between the frames too.
Dots: the value used for each frame.*

**The zoom changes in a few steps.** The offset is the zoom times that curve, so where the zoom jumps, the offset jumps
with it. The zoom changes by a median of 0.14 % from one frame to the next. It changes by more than 5 % at the two
fitted steps, frame 587 (+32 %; from the zoom alone the offset moves by up to 7.9 px there) and frame 719 (-7 %), and at
five places inside measured stretches where the measured zoom moves by 5-10 % from one frame to the next (frames 598,
1192, 1212, 1224 and 1406). These numbers come from `python3 tools/stabilize.py control`.

## The zoom

The camera zooms in and out, and the shake in pixels grows with the zoom. At 18 times the zoom of the wide shot, the
same wiggle moves the picture 18 times as many pixels. So each frame needs its zoom. No record of the original
project exists, so the zoom was measured with the airliner.

In one sentence: where the airliner can be seen, its up-down jumps from frame to frame are compared with the
wiggle's; their ratio, divided by the wide shot's ratio (2.426 px), gives the zoom. This uses the wiggle, so the
numbers "after" in the section "Result" are not an independent test. But the zoom gives only the size of the shake,
never its timing or its direction (section "What is applied, and nothing else"). How it was done:

- The airliner was tracked in every frame: the largest bright blob in the picture, its brightness-weighted center.
- In a window of 33 frames around each frame, its up-down frame steps were compared with the steps of the up-down
  wiggle. Their ratio, divided by the wide shot's 2.426 px, is the zoom. It is used where the two correlate at 0.8 or
  more, and then smoothed with a median over 9 frames.
- The zoom is measured on up-down only: the airliner's own motion is mostly sideways, and it would mix into a
  left-right measure.
- In a gap with a few airliner frames, one zoom step is tried at every frame of the gap, and the one that fits the
  airliner's steps best is kept: its up-down steps, and with a quarter of the weight its left-right steps. In a gap
  with nothing to measure, the zoom changes smoothly (in its logarithm) between its neighbors.

![The x and y offsets and the zoom of every frame](figures/stabilize_offsets_zoom.png)

*The offsets that are removed (px of the 1280 × 720 video) and the zoom (log scale; 1 = the wide shot). Gray: the
zoom is interpolated there, because the picture has no airliner and no detail to measure.*

| Frames | Zoom | From |
|---|---:|---|
| 0-239 | 1 | the wide shot (the calibration) |
| 240-376 | 1 to 5 | interpolated, except a few airliner frames (330-332: 3.4) |
| 377-458 | about 5 | the airliner |
| 459-480 | 5.6 to 9.7 | interpolated |
| 481-553 | 10-14 | the airliner |
| 554-586 | 13.6 | a gap with a few airliner frames: the best place for the step is the end of the gap, so the zoom keeps 13.6 to frame 586 and is 17.9 from frame 587 |
| 587-688 | 14-18 | the airliner |
| 689-703 | 14-15 | interpolated |
| 704-939 | 12-16 | the airliner, with one step in the gap 705-720 (15.6, then 14.5 from frame 719) |
| 940-1054 | 15 to 34 | interpolated (empty sky) |
| 1055-1281 | 34-42, then down to about 15 | the airliner, close up, then leaving the picture |
| 1282-1382 | 14 to 4 | interpolated (empty sky) |
| 1383-1415 | 3.3-4.0 | the wing tip at the left edge (the tracked bright blob there; the data file labels it "airliner (up-down)") |
| 1416-1488 | 3.4 | the last measured value, held (empty sky) |

In all: 240 frames of the wide shot, 740 measured on the tracked blob, 49 in the two fitted steps, 460 interpolated.
The zoom of every frame is in [`data/zoom_curve.csv`](../data/zoom_curve.csv), with its source.

**A check that the zoom is one factor.** Where the airliner allows both directions to be measured, they give about
the same zoom. Medians of the 33-frame windows around frames 504-528: 12.2 up-down and 12.5 left-right; 600-647: 16.8
and 16.1; 1104-1127: 37.8 and 36.9 (`out/stabilize/offsets.csv`, columns `zoom_updown_window` and
`zoom_leftright_window`).

**What did not work, and was dropped** (tests made in the analysis behind this repository; the tools here do not
repeat them):

- **A whole-frame motion measure** (phase correlation between frames). The grain is fixed to the screen and does not
  shake, so it pulls the measure toward zero. In the wide shot it read about half the shake that the wing edge gives
  (1.23 px against 2.41 px), and about zero in empty sky.
- **The zoom from the scene itself.** A Fourier-Mellin scale measure (a method that compares two pictures to find
  their difference of scale) and a brute-force scale search both failed their own tests on this video: the grain
  dominates the fine detail, and low-contrast cloud matches any scale. The airliner's length cannot serve either: it
  grows about 15 times from frames 360-432 to frame 1104, while the zoom measured from the shake grows about 7.5
  times. Its distance can change, so its length mixes size and zoom.
- **One fit of both directions together** made some windows worse (correlation after -0.5): the airliner's sideways
  motion inflated the left-right size.

## Result

**The test is the column "Before". The column "After" is not an independent test.** Why: "What this check shows",
below the table.

`python3 tools/stabilize.py check` tracks the airliner again in the stabilized video, and measures the wing and nose
edges of the wide shot with the method of step 2 of the [README](../README.md). "SD" is the standard deviation; "fast
part" is the edge position with a slow drift (a parabola) taken out, as in the fit.

| Measure | Before | After |
|---|---:|---:|
| Wide shot (frames 0-239), wing edge, up-down: SD of the fast part | 0.93 px (r +0.99 with the wiggle) | 0.08 px (r +0.01) |
| Wide shot, nose edge, left-right, mean of the rows | 0.66 px (r -0.92) | 0.21 px (r -0.01) |
| Wide shot, nose edge, left-right, median of the rows | 0.67 px (r -0.88) | 0.10 px (r +0.01) |
| Airliner, up-down frame steps against the wiggle's steps: correlation, 16 windows of 48 frames from 336 to 1295 | median +0.99 (+0.52 to +1.00) | median -0.04 (-0.36 to +0.17) |
| Airliner, up-down frame steps, SD, frames 528-575 / 1104-1151 / 1152-1199 | 19.7 / 40.3 / 48.2 px | 0.5 / 3.2 / 7.1 px |

The two nose measures differ after stabilization because the mean of the rows also follows small changes in the
nose's outline; neither keeps a correlation with the wiggle.

**What this check shows, and what it does not.** The numbers "after" are not an independent test. The two sizes were
fitted on the same wing and nose edges, and the zoom of each frame was fitted on the same airliner steps that the
check measures again; with one scale fitted in each window, a correlation near 0 after follows largely by construction.
The test is the column "before": the shape of the wiggle is fixed, and only a scale is fitted in each window, yet the
airliner's up-down steps follow it at a correlation of 0.90 or more in 13 of the 16 windows (median 0.99). The share of
the steps' variance that the scaled wiggle explains is the square of that correlation (0.98 at the median). The "after"
column shows how much shake that leaves.

![The airliner's fast up-down and left-right motion before and after stabilization](figures/stabilize_check.png)

*The airliner's position minus the mean of the 13 frames around it: gray before, blue after. Up-down, the fast shake
is almost gone. Left-right, much of what remains is the airliner's own sideways motion, but in the close view (frames
1080-1190) a frame-to-frame jitter of about ±20 px remains (step SD 6.4 and 8.8 px after): the left-right correction
is less good there. The spikes at the ends of each stretch come from the mean of 13 frames, which is one-sided at the
end of a stretch.*

## Limits

- **The zoom is measured, not given.** In 460 frames it is interpolated. Those frames are mostly empty sky, where
  the offset moves mainly the screen-fixed grain and overlay.
- **Some windows keep much of their shake.** Frames 672-719, which hold the zoom step at frame 719: up-down step SD
  20.0 px before, 13.2 px after. Frames 336-383, where the zoom is mostly interpolated: 8.0 px before, 6.8 px after. In
  frames 576-623 and 768-815 the correlation after is -0.32 and -0.36, so the zoom there is off.
- **Left-right is less sure than up-down.** The zoom comes from up-down, and left-right uses the same zoom.
- **The contrails still shake.** The offsets take out the wiggle a quarter of a frame after each frame time. That is
  where the airliner is drawn; the cause that fits is motion blur. Its contrails are drawn at the frame time itself
  ([`CONTRAILS.md`](CONTRAILS.md)). So where the airliner is held still, the contrails still move, by the difference
  of the two readings. Measured in frames 590-920, on frames moved by these offsets, with the slow drift taken out:
  the airliner's up-down frame steps fall from 15.5 px RMS to 1.4 px (the zoom was fitted on them, so that is by
  construction), and the contrails' only from 15.6 px to 5.8 px. With the same offsets read at the frame time it is
  the other way round: the contrails keep 1.5 px and the airliner 5.7 px. No number of the offsets was fitted on the
  contrails ([`CONTRAILS.md`](CONTRAILS.md), Result 6).
  `python3 tools/stabilize.py render --read-time 0 --out out/stabilize_frame_time` makes that video.
- **Only frames 0-1488** (the first 62 s) were done.

## Do it in After Effects 2026

What this section shows: the same stabilization made in After Effects itself. Today's After Effects cannot make the
2014 wiggle, so a script types in the offsets, one key for each frame. In a run in After Effects 26.5, given the same
offsets, its render matched the Python render to the limit of the measure.

The script applies exactly the offsets above, zoom(f) x size x the 2014 wiggle, as one Position key on each frame,
and nothing else: no tracker, no stabilizer effect, no smoothing.

After Effects 2026 cannot make these offsets with its own `wiggle()`. Its noise table changed after CC 12.2.1
(January 2014) and before 2025. With these settings the 2014 and the 2026 wiggles correlate at -0.57 and -0.72 over
frames 0-239 (-0.63 and -0.69 over frames 0-1488): alike in parts (a negative r means partly the same shape, upside
down), but far from the same numbers. So the offsets come from the Python rebuild of the 2014 function,
[`tools/ae_wiggle.py`](../tools/ae_wiggle.py), and a script puts them into After Effects as Position keys.

**Run in After Effects 26.5 on 30 November 2026** (by Mick West). The script set the 1,489 keys, read them back to
0.00003 px, and rendered the comp in 20 s. That render matches the Python render (`python3 tools/stabilize.py compare
--video <the render>`):

| Check | After Effects render against the Python render |
|---|---|
| Shift, every 4th frame with detail (239 frames) | mean (-0.007, -0.002) px, so no constant offset; median 0.065 px, 95th percentile 0.15 px, largest 0.52 px |
| Frame mapping | 1,485 of 1,489 frames match the same frame best; frames 811, 813, 935 and 973 match a neighbor about as well, because the source frames there are almost the same (0.3-0.5 gray levels apart) |
| `check` on the render: wing edge; airliner, 16 windows | 0.93 px to 0.08 px; correlation with the wiggle median -0.03 after (Python render: -0.04) |

The shifts are at the measuring limit. A control shows this: two Python renders whose offsets differed by up to
0.36 px gave the same median and 95th percentile. The two renders differ by interpolation (bicubic in After Effects,
Lanczos in Python) and encoding. If you run the script with another version of After Effects, please report the result
([`CONTRIBUTING.md`](../CONTRIBUTING.md)).

**Step 1: make the offsets and the script.** From this folder:

```
python3 tools/stabilize.py ae
```

It reads the zoom of each frame from [`data/zoom_curve.csv`](../data/zoom_curve.csv), computes the two wiggles, and
writes two files into `out/stabilize/`:

- `stabilize_offsets.csv`: for each frame, the time, the zoom, the two wiggle values and the two offsets;
- `stabilize_drone.jsx`: the After Effects script, with the offsets and the full path of `videos/drone.mp4` inside it.

It prints the range of the offsets: x -59.4 to +58.9 px, y -94.8 to +88.3 px.

You can change the zoom of any frame in a copy of `data/zoom_curve.csv` and pass it with `--zoom`. To make a script for
the grain-free copy of the video, pass its path with `--video`, and another folder with `--out`: the step always
writes `stabilize_drone.jsx`, so without `--out` it replaces the first script.

**Step 2: run the script.** In After Effects 2026, choose File > Scripts > Run Script File… and select
`out/stabilize/stabilize_drone.jsx`. If the script cannot find the video at the path it holds, it asks for the file. It:

- imports `drone.mp4`, and stops with a message if the file is not 1280 × 720 with at least 1489 frames;
- makes the comp **"drone stabilized"**: 1280 × 720, 24 frames a second, 1489 frames (62.04 s). The video layer gets
  one Position key on each frame, with the value (640 - offset_x, 360 - offset_y). The keys are Hold keys, so each
  frame gets exactly its own value. The layer is set to Best quality with bicubic sampling, for sub-pixel moves;
- reads the value back at five frames, and half a frame after each, and stops if it differs by more than 0.002 px;
- makes the comp **"drone original | stabilized"** (2560 × 720), with the two side by side, and opens it;
- asks whether to render "drone stabilized" now, to `drone_stabilized_ae.mp4` beside the script (H.264).

It writes `stabilize_drone_log.txt` beside itself, a line after each step. For the log, After Effects must allow
scripts to write files (Settings > Scripting & Expressions > Allow Scripts to Write Files and Access Network); the
stabilization works without it.

**Step 3: check.** Play "drone original | stabilized": the airliner and the wing should mostly hold still in the right
half, and the overlay brackets and the grain should move. To measure the render against the Python render, run
`python3 tools/stabilize.py render` once, then `python3 tools/stabilize.py compare --video out/stabilize/drone_stabilized_ae.mp4`.

## Run it

What the steps do, in one line: compute the 2014 wiggle from its settings, multiply it by the two fixed sizes and by
the zoom of each frame, and move each frame by the result. The tracking of the airliner serves only to measure the zoom
(`zoom`) and to check the result (`check`, `control`); it moves no frame.

You need what step 2 of the [README](../README.md) needs: FFmpeg, and the packages of
[`requirements.txt`](../requirements.txt). From this folder:

```
python3 tools/stabilize.py all          # about 4 minutes on a recent laptop -> out/stabilize/
```

The steps one by one: `track` (the airliner in every frame), `zoom` (the zoom curve and the offsets; it says whether
the curve is the same as [`data/zoom_curve.csv`](../data/zoom_curve.csv)), `render` (`stabilized.mp4`,
`comparison.mp4`), `check`, `figures`, `ae`, `control` (the table "What is applied, and nothing else"), and `compare`
(another render against `stabilized.mp4`). Our numbers are in [`EXPECTED.md`](EXPECTED.md). The tools gave the same
numbers in a fresh Python environment made only from `requirements.txt`.

For the grain-free version, first make `cleaned.mp4` with the grain repository (`python3 tools/clean_drone.py fit`,
then `clean`, in that repository's folder). Then, if the two repositories are in one parent folder under their own
names:

```
python3 tools/stabilize.py render --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --tag _cleaned
```

The videos on this page are these outputs, as the tool writes them (H.264, quality setting CRF 18). They are not
stored in this repository, which would grow by 75 MB; GitHub hosts the copies that play on this page. The tool makes
them again from `videos/drone.mp4`.

## Who did this

This page and [`tools/stabilize.py`](../tools/stabilize.py) were made on 30 November 2026 by Claude (Anthropic's AI
model, in the Claude Code tool), directed by Mick West, who asked for the stabilization, the version without the
grain, and the After Effects how-to, and ran the script in After Effects 26.5. Claude measured the zoom, wrote the
code, ran it, compared the After Effects render with the Python render, made the videos and figures, and wrote this
page. Two more Claude agents, in the role of readers new to the work, reviewed the page; their points
were corrected (among them: the check was presented as a test, and the sizes came from a fit with another clock). No
person outside the work has checked it.
