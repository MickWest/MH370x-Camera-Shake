# The contrails and the airliner: one shake, read at two times

**In short.** From about frame 480 to frame 920 of the drone video, the airliner trails two contrails. The contrails
jump up and down against the airliner, by up to 15 px from one frame to the next. It looks as if the contrails had a
shake of their own. They do not. Both follow the same two `wiggle()` expressions of this repository (the
[README](../README.md)). What differs is the moment inside each frame at which each one takes its place from the
wiggle:

- **The contrails** sit where the wiggle is at the start of each frame (0.007 ± 0.004 frame after it).
- **The airliner** sits where the wiggle is about a quarter of a frame later (0.243 ± 0.004 frame).

The motion of the contrails against the airliner is the difference of those two readings of one wiggle. Computed
that way, it matches the measured motion frame by frame: the correlation r is 0.99 in frames 590-680 and 0.98 in
frames 710-920 (1 = the same shape). In the 14 steps that could be measured in frames 481-553 it is 0.91. This is a
check, not a blind prediction: the size of the shake and the two reading times were measured in the same frames.

The same shows when the wiggle is taken out of the video, as [`STABILIZE.md`](STABILIZE.md) does. Taken out a quarter
of a frame after each frame time, it holds the airliner still, and the contrails still jump: 5.8 px RMS from one frame
to the next, with the slow drift of the view taken out. Taken out at the frame time, it holds the contrails still (1.5
px), and the airliner jumps in their place (5.7 px). Halfway between the two times, each keeps about 3 px. No one
reading time holds both as well as its own time does (Result 6).

Why is the airliner a quarter of a frame late? The cause that fits is **motion blur**. The airliner's upper edge is
wider in the frames in which the wiggle moves the picture more across that edge. A smeared thing appears at its
average place during the smear, and that reads the wiggle late.

Three things are not shown.

- Nothing here was rendered in After Effects.
- How long the airliner's smear lasts. Three measures give about 0.26, 0.38, and 0.40 to 0.56 of a frame. They agree
  on its middle: about a quarter of a frame after the start of the frame.
- Whether the contrails have a short blur of their own, centered on the start of the frame. A smear over half a
  frame is excluded. A smear over a quarter of a frame is unlikely, and a shorter one cannot be tested.

A reader of the repositories proposed this explanation: the same wiggle a quarter of a frame apart, from motion blur
on the airliner and none on the contrails. This page tests it with our own measurements ("Who did this", at the
end).

Everything on this page comes from one tool, [`tools/contrail_blur.py`](../tools/contrail_blur.py). The page gives
the numbers for the published video. For the main results it gives, in square brackets, the same number for the copy
with the grain removed
([MH370-Noise-Generator, `docs/CLEAN.md`](https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/CLEAN.md)).
The grain-free copy holds the same frames, measured with less noise. It is not a second, independent video.

## What you can see in the video

In frames 590-920 the view is zoomed in 12 to 18 times against the wide shot at the start of the video. The camera
shake is large there: one unit of the up-down wiggle moves the picture by 31 to 45 px. The airliner and its two
contrails shake together, as one picture. But they do not stay in step. From one frame to the next, the contrails
move up or down against the airliner. In 4 of 10 frame steps they move by more than 5 px, and the largest step is
15 px.

Four explanations are possible. This page tests each one.

1. **A second shake.** The contrails have their own `wiggle()`, added to the camera's.
2. **No shake.** The contrails are fixed to the screen, and only the airliner shakes.
3. **A different size.** Both take the same wiggle at the same moment, but the contrails' shake is larger or smaller.
4. **A different moment.** Both take the same wiggle, but at different moments inside each frame. This is the
   reader's proposal.

## Words used on this page

- **px**: pixels of the 1280 × 720 video.
- **Element**: one of the things that the tool measures in the picture: the airliner, the contrails or an orb.
- **Frame time**: the moment at which a frame starts. Frame 600 has the frame time 600; half a frame later is
  600.5.
- **Frame step**: the change of a position from one frame to the next.
- **The wiggle**: the smooth, random curve that After Effects' `wiggle()` makes. It has a value at every moment,
  also between frame times. **One unit** of it is the amplitude that the expression was given.
- **To read the wiggle at a time**: to take the wiggle's value at that moment. "The contrails read the wiggle at
  the frame time" means that their place in frame 600 follows the wiggle's value at 600.0.
- **Zoom**: how much larger the picture is than in the wide shot at the start of the video. At zoom 14, a shake of
  1 px in the wide shot is 14 px.
- **Size**: how many px one unit of the wiggle moves the picture, at zoom 1. On this page "size" has only this
  meaning.
- **Fitted**: a number that the tool chose so that a curve matches the data as closely as it can. A fitted number
  is not a prediction. The page says each time what was fitted.
- **Computed**: what the formula of Result 2 gives for a frame. We do not say "predicted", because some of its
  inputs were measured on the same frames.
- **SD**: the standard deviation of a list of numbers. It says, as one number, how far they lie from their mean.
- **RMS**: the root of the mean of the squares of a list of numbers. For numbers with a mean near 0 it is the SD.
- **Median**: the middle one of a list of numbers, when they are in order.
- **What is left**: measured minus computed, as an RMS. If the computed steps were exact, nothing would be left.
- **r**: the correlation of two series. 1 means the same shape, 0 no relation, −1 the same shape upside down.
- **±**: the uncertainty of a number. The tool draws the frame steps (or the pairs of frames) again at random, in
  blocks of 12 neighbors, repeats the calculation, and takes the SD of the results. It does this 300 times for the
  steps, and 500, 1,000 or 2,000 times for the pictures. As a rough guide, a difference of less than 2 to 3 times
  its uncertainty can be chance.
- **Control**: the same calculation with an input that is known to be wrong. It shows what a result looks like when
  there is nothing to find.
- **Exposure**: the stretch of time over which a blurred picture is gathered, as in a camera while its shutter is
  open. It has a start and a length. Its **middle** is the start plus half the length.
- **Smear**: a blur along a path. During an exposure the wiggle moves the picture along a short path, and each
  point of a blurred element is drawn all along that path. A **round blur** has the same amount in all directions.
- **Travel**: the length of that path, in px.
- **Spread**: how far the points of a smear, or of an edge, lie from their mean place: the mean of the squares of
  their distances, in px². A steady travel of L px has a spread of L²/12. Spreads add: a smear adds its spread
  across an edge to the spread of that edge.
- **Width** (of an edge, or of a contrail): the root of its spread, in px.
- **Calm frames**: frames in which the picture travels less than 4 px during the exposure that a test names.
- **Grain**: the fine noise that was added to the whole video. The grain-free copy is the same video with our
  prediction of that noise taken out.

## What is measured

**The airliner.** In brightness, the airliner is the largest bright shape in the picture. The tool moves its picture
in one frame until it fits the picture in the next frame. That move is the airliner's frame step. The orbs are left
out of the fit.

**The contrails.** In brightness the contrails are faint: 38 against a sky of 33, on a scale of 0 to 255. But the
video is in false color, and the contrails are bluer than the sky. A video file stores brightness and two color
planes; the color planes have half the width and half the height. In the blue color plane the contrails stand out:
206 against 180. The tool cuts the picture between the airliner and the right edge into strips 24 px wide. In each
strip, the blue plane from top to bottom shows two bumps, one for each contrail. The tool fits two bell curves to
the two bumps. The center of each bell curve is the height of that contrail in that strip. The contrails' frame step
is the change of those centers, averaged over the strips that both frames have (at least 4), and over the two
contrails.

![Frame 650 in brightness and in the blue color plane, with the strips and the fitted centers of the two contrails; beside it the profile of one strip with two bell curves fitted to it.](figures/contrail_strips.png)

*Frame 650. Top: in brightness the airliner and the orbs are clear, and the contrails are faint. Bottom: in the blue
color plane the contrails are clear (the airliner and the orbs are dark there, with a light rim). The thin lines
mark the strips, and the dots are the fitted centers of the upper and the lower contrail. Right: the levels of the
marked strip from top to bottom, and the two bell curves that the tool fitted.*

The two contrails are measured separately. From their difference, the tool finds how exact the measure is: the mean
of the two is uncertain by about 0.56 px in one frame step [0.26 px without the grain].

**The contrails against the airliner.** The contrails slope a little: they rise by 1 px for each 13 px to the right.
So when the picture moves sideways, the height of a contrail in a fixed strip changes too. The tool allows for that.
The **relative step** is the contrails' up-down step, minus the step that they would have if they moved exactly with
the airliner:

```
relative step = contrails' up-down step - (airliner's up-down step - slope x airliner's left-right step)
```

If the contrails moved exactly with the airliner, every relative step would be 0.

**The wiggle.** The two expressions, the start frame 36, the clock of 24 frames a second and the zoom of each frame
are those of the [README](../README.md) and of [`STABILIZE.md`](STABILIZE.md). They were found on the wing and the
nose in frames 0-239, and nothing about them is changed here.

**Which frames.** The tool tracks frames 470-930. The main tests use frames 590-920. A frame step counts when the
airliner is whole in both frames, both contrails are measured in both, and no orb crosses the airliner. That leaves
192 frame steps [195]. They end in frames 592-608, 616-621, 625-675, 711-790 (with gaps) and 844-911 (with gaps). In
the other frames the airliner is out of the picture or cut by its edge, or the contrails are too short. Before frame
590, only 14 steps could be measured (they end in frames 523-542) [19 without the grain].

**Orbs that cross the airliner.** When an orb passes in front of the airliner, the two bright shapes join into one,
and the tool cannot keep the orb out of the airliner's measure. The tool leaves those frames out by a rule: an orb
is within 44 px of the airliner in a frame before and in a frame after, at most 12 frames apart, and the frame
between them shows fewer orbs than both. The picture tests of Result 4 also leave out every frame with an orb within
44 px of the airliner.

## Result 1: each one follows the same wiggle, at its own time

The tool takes the up-down steps of the airliner alone, and the up-down steps of the contrails alone. For each, it
reads the up-down wiggle at a time that is free: from 0.6 frame before each frame time to 0.8 frame after it, in
steps of 0.01 frame. It keeps the time that fits best, and then finds the time between two steps from the three
lowest points. For each element the tool fits a size and a constant; for the contrails it also fits a share of the
left-right wiggle, because of their slope.

![The share of each element's up-down steps that the wiggle explains, against the time at which the wiggle is read. The contrails' curve peaks at the frame time, the airliner's curve a quarter of a frame later.](figures/contrail_clocks.png)

*How well the wiggle fits each element's own steps, for each reading time. The contrails (red) fit best at the frame
time. The airliner (blue) fits best 0.24 frame later.*

| | The time that fits best, in frames after the frame time | Size | Share of its steps that the wiggle gives | The same share at the other one's time |
|---|---:|---:|---:|---:|
| airliner | +0.243 ± 0.004 [+0.243 ± 0.005] | 2.424 ± 0.022 px [2.417 ± 0.021] | 94.2 % | 82.5 % (at the frame time) |
| contrails | +0.007 ± 0.004 [+0.006 ± 0.003] | 2.512 ± 0.019 px [2.502 ± 0.018] | 96.0 % | 83.6 % (a quarter frame late) |

Three things follow.

- **Both follow the wiggle of the README.** The same expression, with the same start frame, gives 94 % and 96 % of
  the up-down steps of each. Neither needs a second wiggle.
- **The reading times differ by 0.236 ± 0.005 frame** [0.237 ± 0.003]. The contrails' time is the frame time, to
  within 0.01 frame.
- **The airliner's size is a little smaller:** 0.965 ± 0.007 of the contrails' [0.966 ± 0.005]. Result 4 comes back
  to this number.

### Is the difference made by the way we measure?

The two elements are measured in different ways: the airliner in brightness, by fitting its picture, and the
contrails in the blue color plane, by bell curves. They are also at different places in the picture. So the tool
repeats the measurement with each of those changed.

| Control | Airliner's time | Contrails' time |
|---|---:|---:|
| the main measure (airliner in brightness, contrails in the blue plane) | +0.243 ± 0.004 | +0.007 ± 0.004 |
| the airliner measured in the blue plane | +0.243 ± 0.004 [+0.245 ± 0.005] | |
| the contrails measured in brightness (191 steps) | | +0.016 ± 0.004 [+0.017 ± 0.004] |
| on those 191 steps, the contrails in the blue plane | | +0.008 ± 0.004 [+0.008 ± 0.003] |
| frames 590-680 only (74 steps) | +0.243 ± 0.007 | +0.006 ± 0.005 |
| frames 710-800 only (57 steps) | +0.245 ± 0.009 | +0.010 ± 0.006 |
| frames 840-920 only (61 steps) | +0.242 ± 0.002 | +0.004 ± 0.016 |
| the third of the contrails' strips nearest the airliner (x about 749 px) | | +0.005 ± 0.004 |
| the third of the strips farthest from it (x about 1,044 px) | | +0.008 ± 0.008 |
| one zoom (14) for all frames, in place of the zoom of each frame | +0.244 | +0.006 |

- **The color plane does not set the time.** The airliner reads the same time in the blue plane as in brightness.
  The contrails read 0.016 in brightness and 0.008 in the blue plane: both at the frame time.
- **The place in the picture does not set the time.** The near strips and the far strips read the same time. The
  airliner covers x 387 to 891 px in these frames, so the near strips are in columns that the airliner itself is
  in.
- **Each stretch of the video gives the same two times.** With about 60 steps there are only 5 blocks to draw, so
  the uncertainties of the three stretches are rough.
- **The zoom of each frame does not set the time.** One zoom for all frames gives the same two times.

One thing does change. Measured in brightness, the contrails' size is 0.985 ± 0.004 of their size in the blue plane.
We do not know why. With the brightness size, the airliner's size is 0.981 ± 0.008 of the contrails' [0.983 ±
0.007], not 0.965. Result 4 says what that means for the size argument.

**What is independent here, and what is not.** The zoom of each frame was measured on the airliner, with the wiggle
read a quarter of a frame late ([`STABILIZE.md`](STABILIZE.md), "The zoom"). So the airliner's size here, 2.424 px,
must come out near the 2.426 px of that page, and its reading time is not a new result. The contrails are new:
nothing in the zoom was measured on them. And a wrong zoom could not move a reading time: the zoom changes slowly
against the wiggle, and it scales a frame's step by the same factor whenever the wiggle is read. The last row of the
table shows that. The contrails' time and their larger size are measurements.

## Result 2: the difference of the two readings is the motion that you see

Each element is drawn at its own place plus the shake: zoom × size × its reading of the wiggle. Subtract the
airliner from the contrails, and their own places and the camera's slow motion drop out. What stays is the size
times the difference of the two readings.

For the airliner's reading we take the average of the wiggle over the first half of each frame. The wiggle is nearly
a straight line over so short a time, so its average over the first half of a frame is close to its value in the
middle of that half: a quarter of a frame after the frame time, which is near where Result 1 put the airliner.
Result 4 tests whether an average is the right description.

```
contrails minus airliner, at frame f = zoom(f) x 2.512 px x [ wiggle at the frame time - average of the wiggle over the first half of the frame ]
```

The relative step is the change of that from one frame to the next. Both elements get the same size, 2.512 px: one
camera shake moves everything in the picture by the same amount. (The tool also takes the left-right wiggle times
the slope into account; it is a small part.)

![One smooth wiggle curve over 9 frames. A red dot marks its value at each frame time, and a blue bar its average over the first half of each frame. Below, bars show the difference of the two for each frame.](figures/contrail_two_readings.png)

*One wiggle, read two ways. The curve is the up-down wiggle of frames 620-628, times the contrails' size and the
zoom of frame 624, so its scale is px. The red dots are its values at the frame times: the contrails. The blue bars
are its averages over the first half of each frame (the gray bands): the airliner. Where the curve is steep, the two
readings are far apart. Below: their difference, which is the place of the contrails against the airliner.*

**What was chosen with the data in view, and what was not.** On the relative steps themselves the tool fits no
size, no time and no constant. These are the inputs of the formula, and where each came from:

- The two wiggle expressions, the start frame and the clock: the README, from frames 0-239. Not changed.
- The zoom of each frame: [`STABILIZE.md`](STABILIZE.md), measured on the airliner in these frames.
- The size, 2.512 px: fitted on the contrails' own steps in these frames (Result 1).
- The contrails' reading time: set to exactly 0, the frame time, after Result 1 gave +0.007.
- The airliner's exposure, the first half of the frame: the README named it before this test as one possible cause
  of the quarter frame. We kept it after Result 1 gave the airliner a time of 0.24.
- The slope of the contrails: the median of straight-line fits in all tracked frames.
- The left-right size: not measured on the contrails. It is 2.512 px times the ratio of the two sizes of the wide
  shot.

So Result 2 is not a blind prediction. It is a check that one size and one exposure give the whole difference, step
by step.

![Above: the measured relative steps of frames 590-680 as dots on the computed line. Below: measured against computed steps for the three stretches, close to the line of equal values.](figures/contrail_relative.png)

*Above: the measured relative steps (dots) and the computed ones (line), frame by frame, in frames 590-680. Below:
measured against computed for all three stretches, with the line on which the two are equal.*

| Frames | Frame steps | Measured SD | Computed SD | r | Share explained | What is left |
|---|---:|---:|---:|---:|---:|---:|
| 590-680 | 74 | 6.05 px | 6.31 px | 0.989 | 97.6 % | 0.95 px |
| 710-920 | 118 | 5.17 px | 5.42 px | 0.976 | 94.7 % | 1.19 px |
| 481-553 | 14 | 4.43 px | 3.52 px | 0.915 | 82.3 % | 1.87 px |

"Share explained" is the share of the steps' mean square that the computed steps remove.

The same on the grain-free copy:

| Frames | Frame steps | r | Share explained | What is left |
|---|---:|---:|---:|---:|
| 590-680 | 74 | 0.996 | 98.9 % | 0.62 px |
| 710-920 | 121 | 0.992 | 98.0 % | 0.72 px |
| 481-553 | 19 | 0.995 | 97.2 % | 0.53 px |

The fit is closer on the grain-free copy. The likely reason is that the contrails are measured more exactly
without the grain: the measure's own noise falls from 0.56 to 0.26 px. Each contrail alone gives nearly the same: in
frames 590-680, r is 0.985 for the upper contrail and 0.984 for the lower one [0.996 and 0.996].

**The computed steps are about 6 % too large.** A straight line through measured against computed has a slope of
0.939 ± 0.020 in frames 590-920 [0.945 ± 0.012]. That is the same fact as the 0.236 frame of Result 1. The formula
puts the airliner's reading 0.25 frame after the contrails', and the measured difference is 0.236 frame:
0.236 / 0.25 = 0.94. So the airliner's exposure is not exactly the first half of the frame. Result 4 gives its
middle as 0.23 to 0.25 frame after the frame time.

**The size from one stretch, used on the other.** To see how much the result owes to the fitted size, the tool fits
the size on one stretch only and uses it on the other.

| Size fitted on frames | Size | Used on frames | r | Share explained | What is left |
|---|---:|---|---:|---:|---:|
| 590-680 | 2.518 px [2.511] | 710-920 | 0.976 [0.992] | 94.7 % [97.9 %] | 1.19 px [0.72] |
| 710-920 | 2.532 px [2.518] | 590-680 | 0.989 [0.996] | 97.5 % [98.8 %] | 0.96 px [0.64] |

The two stretches give the same size to about half a percent, and the result does not change. This tests the size
only. The reading times and the exposure were chosen with all frames in view.

## Result 3: the other explanations fail

Each row below is one explanation of the 192 relative steps of frames 590-920. Their RMS is 5.53 px. An explanation
that computes nothing right leaves all 5.53 px, or more.

`wiggle()` makes a different curve for each frequency, for each layer (the "seed" of the README) and for each
property that it is put on. The shake's up-down wiggle is `wiggle(12)` with seed 1 on X Rotation. For explanation 1
we tried 15 other curves as a second wiggle of the contrails, each with its best size.

| Explanation | r | What is left |
|---|---:|---:|
| **one shake: contrails at the frame time, airliner averaged over the first half of the frame (Result 2)** | **+0.982** | **1.10 px** |
| one shake: contrails at the frame time, airliner read once, a quarter frame late (Result 4 gives this one its own size) | +0.975 | 1.39 px |
| one shake: contrails at the frame time, airliner averaged over half a frame that is centered on the frame time | +0.097 | 5.51 px |
| one shake: contrails half a frame late | −0.802 | 11.13 px |
| one shake: contrails one frame early | +0.471 | 24.31 px |
| the contrails do not shake at all (explanation 2) | +0.194 | 15.31 px |
| the same reading time for both, with a larger or smaller size for the contrails (explanation 3; size fitted) | −0.192 | 5.42 px |
| a second `wiggle(12)` on the contrails, seed 0, 2, 3, 4 or 5 (explanation 1; size fitted) | −0.580 to +0.429 | 4.50 to 5.52 px |
| a second `wiggle()` on the contrails at 10, 11, 13, 14 or 24 Hz, seed 1 (explanation 1; size fitted) | −0.167 to +0.035 | 5.45 to 5.53 px |
| a second `wiggle(12)` on the contrails, seed 1, on Position, Scale, Rotation, Opacity or Orientation (explanation 1; size fitted) | −0.124 to +0.135 | 5.48 to 5.52 px |
| no wiggle at all: the airliner's measured step minus its step of the frame before (1 number fitted) | +0.568 | 4.55 px |
| no wiggle at all: the best mix of the airliner's measured steps of this frame, the frame before and the frame after (3 numbers fitted) | +0.903 | 2.38 px |
| the two readings, computed with the noise table of After Effects 2026 | −0.725 | 11.61 px |

The grain-free copy gives the same order: +0.994 and 0.68 px for the first row, +0.987 and 1.05 px for the second,
+0.103 for the third, and +0.912 and 2.22 px for the mix of three steps.

**The chance level.** The same calculation was made at 396 wrong start frames (3 to 200 frames early or late). The
r of those runs lies between −0.278 and +0.278, with an SD of 0.100. The true start frame gives +0.982.

**Three rows are far from the chance level, and are still wrong.** A second wiggle with seed 0 or seed 2 gives r
+0.43 and −0.58, and the 2026 table gives −0.73. These wiggles are relatives of the shake's own wiggle, so they are
not independent trials. The wiggle with seed 0 is close to the shake's own wiggle moved by about one frame (r 0.73
between the two), and the wiggle with seed 2 is close to it moved by one frame the other way (r 0.82). The wiggle of
the 2026 table is partly the shake's own wiggle upside down (r −0.61). A relative of the right curve, moved by a
frame, has a real relation to the relative steps, but it is the wrong curve: the best of these rows still leaves
4.50 px of the 5.53 px.

**The two rows with no wiggle.** If the contrails show the same motion as the airliner at another time, then the
relative steps must be related to the airliner's own steps of the frames around, with no formula at all. They are:
a mix of three measured steps gives r 0.90. That is a shift in time, seen with whole frames only. The wiggle is
needed for the part between the frames: it gives r 0.98 with nothing fitted on the relative steps, and leaves less
than half as much.

What the table says:

- **Explanation 2 fails.** Contrails that do not shake would leave 15.3 px.
- **Explanation 3 fails.** A different size at the same reading time leaves 5.42 px.
- **Explanation 1 is not needed.** The 15 second wiggles that we tried, each with its best size, remove at most
  1.0 px of the 5.53 px. Fifteen curves are not all curves. The stronger argument is what is left after Result 2:
  0.95 to 1.19 px, against a noise of 0.56 px in the contrails' measure alone (the airliner's measure adds its own).
  On the grain-free copy 0.62 to 0.72 px is left. So little room remains for a second motion of the contrails.
- **The time must be right to a fraction of a frame.** Half a frame off, or one frame off, and the result is worse
  than computing nothing.
- **The airliner's reading is not centered on the frame time.** An average over half a frame that is centered on
  the frame time gives the wiggle's value at the frame time. Then the airliner and the contrails would agree, and
  there would be no relative motion: r 0.10.
- **The noise table of 2014 is needed.** With the 2026 table the result fails, as it does for the shake itself.

## Result 4: the airliner is smeared over time

Result 1 says that the airliner is drawn a quarter of a frame late. That alone could be a plain shift in time: the
airliner drawn sharp, at one later moment. Or it could be an average over a stretch of time: a smear, as motion blur
makes. A smear must show in the picture. So the picture is tested first, and the steps after it.

### 1. The picture: the airliner's edge is wider when the wiggle moves it more

If the airliner is smeared while the wiggle moves the picture, an edge is wider when the picture travels across it.
The tool measures the upper edge of the airliner's body, in the front half of the airliner. Across that edge the
brightness rises from the dark sky to the bright airliner. The tool measures the width of that rise. It also
computes, from the wiggle, the path of the picture during the first half of the frame, and the spread of that path
across the edge.

The airliner turns during the clip, and the zoom changes, so the edge itself changes slowly. In the 54 calm frames
[52] its width is 2.5 to 3.8 px (the range that holds 8 of 10 of them). From one frame to the next the airliner
hardly changes, but the travel does. So the tool compares neighboring frames only: 120 pairs [121], with the
airliner whole and no orb near it.

![Three pairs of neighboring frames of the airliner. In each pair, the frame with more travel shows a softer, smeared airliner.](figures/contrail_smear.png)

*Three pairs of neighboring frames, one pair in each column. Top: the frame in which the wiggle moves the picture
less across the upper edge during the first half of the frame. Bottom: its neighbor, in which it moves the picture
more. The tool chose the three pairs of frames 590-680 with the largest difference in travel that share no frame.
Brightness only, all at one scale.*

![For 120 pairs of neighboring frames, the change of the edge's width against the change of the travel. The points rise from lower left to upper right.](figures/contrail_edge.png)

*Each point is one pair of neighboring frames. To the right, the later frame has more travel across the edge than
the earlier one; upward, its edge is wider. The r of these plotted values is +0.69. The test below uses their
squares (the spreads), which add; that gives +0.77.*

- **More travel, wider edge.** The change of the edge's spread follows the change of the path's spread: r +0.77
  [+0.75].
- **Controls.** With the paths of 7 frames later and of 24 frames later in place of the frame's own, r is +0.03 and
  +0.15 [+0.01, +0.14].
- **Counted.** The frame with more travel has the wider edge in 87 of the 120 pairs [80 of 121]. Where the travel
  differs by less than 5 px: 46 of 75. By 5 to 8 px: 17 of 21. By 8 px or more: 24 of 24 [24 of 24], and there the
  edge is wider by 0.35 px (the median) [0.28].
- **It is the wiggle's motion inside the frame, not the airliner's step.** With the airliner's measured frame step
  in place of the wiggle's path, r is +0.26 for the step into the frame and +0.04 for the step out of it.
- **The direction.** The tool fits the edge's spread to the path's spread across the edge and to its spread along
  the edge, both at once. The edge gains +0.21 ± 0.04 of the spread across it, and −0.05 ± 0.03 of the spread along
  it [+0.20 ± 0.05, −0.04 ± 0.03]. A round blur that grew with the motion would widen the edge for travel in both
  directions. A smear along the path widens it only for travel across it. That is what the edge shows.
- **When in the frame.** For an exposure of half a frame, r is +0.56 if it starts a quarter of a frame before the
  frame time (centered on it), +0.70 an eighth before, +0.77 at the frame time, +0.63 an eighth after, and +0.37 a
  quarter after. For an exposure of a quarter of a frame, the best start is an eighth of a frame after the frame
  time (+0.76). Both put the middle of the smear about a quarter of a frame after the frame time. The first half of
  the frame is better than half a frame centered on the frame time by 0.21 ± 0.09 in r [0.19 ± 0.09]. That is 2 to
  2.5 times its uncertainty: by this test alone, a centered smear is unlikely but not excluded. The steps exclude
  it (Result 3).
- **This r shows the time, not the length.** For exposures of 0.02, 0.25, 0.5 and 1 frame with the same middle, r
  is +0.764, +0.765, +0.767 and +0.768. The gain shows the length, and part 5 uses it.

So the airliner's picture is smeared along the wiggle's path, by the wiggle's motion in its own frame. That is
motion blur.

### 2. The airliner's size, and the shape of its steps

A shake of the camera moves everything in the picture by the same number of px. So a plain shift in time would
leave the airliner's steps as large as the contrails'. An average over time does not: it smooths the curve, so the
steps come out a little smaller, and the fitted size with them. The tool computes how much smaller, for exposures of
several lengths, each with its middle a quarter of a frame late:

| Length of the exposure, in frames | 0 (one reading) | 0.25 | 0.375 | 0.5 | 0.625 | 0.75 | 1.0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Size, against one reading | 1 | 0.989 | 0.975 | 0.955 | 0.930 | 0.900 | 0.823 |

The measured ratio is 0.965 ± 0.007 [0.966 ± 0.005] with the contrails measured in the blue plane. That is near the
value for half a frame (0.955) and 5 times its uncertainty from 1. But with the contrails measured in brightness
the ratio is 0.981 ± 0.008 [0.983 ± 0.007], which lies between the two. The two measures of the contrails differ by
1.5 % in size, and the whole effect is 4 %. So the size is weak evidence. It rests on two different measures (a
picture fit for the airliner, bell curves for the contrails), and we tested neither with a planted motion.

The shape of the steps says a little more. Here each description of the airliner's reading is fitted to the
relative steps of frames 590-920.

| The airliner's reading | Fitted on the relative steps | Size, against the contrails' | What is left |
|---|---|---:|---:|
| the average over the first half of the frame | nothing | 1 | 1.102 px [0.681] |
| the average over the first half of the frame | its size | 1.002 [1.004] | 1.102 px [0.679] |
| an average over half a frame | its start and its size | 1.001 [1.003] | 1.042 px [0.601] |
| one reading at +0.24 frame | its time | 1 | 1.358 px [1.026] |
| one reading | its time and its size | 0.956 [0.957] | 1.158 px [0.765] |

With the same freedom for both (a time and a size each), one late reading leaves 0.116 ± 0.048 px more than an
average over half a frame [0.164 ± 0.038]. That is 2.4 times its uncertainty in the published video, and 4.3 times
in the grain-free copy. So the steps favor an average, but not strongly. The evidence for a smear is the picture
(part 1), then the shape of the steps, then the size.

### 3. The exposure, from the steps

If the airliner's place is the average of the wiggle over an exposure, which exposure fits best? The tool tries
every start from −0.30 to +0.30 frame (in steps of 0.01) and every length from 0 to 1 frame (in steps of 0.02).

| Fitted to | The airliner's size | Start | Length (the range that holds 9 of 10 draws) | Middle | What is left |
|---|---|---:|---:|---:|---:|
| the relative steps | the contrails' size | −0.02 ± 0.02 | 0.50 ± 0.03 (0.44 to 0.54) | +0.230 ± 0.005 | 1.043 px |
| the relative steps | free | −0.02 ± 0.02 | 0.50 ± 0.05 (0.40 to 0.56) | +0.230 ± 0.006 | 1.042 px |
| the relative steps, contrails measured in brightness | the contrails' size in brightness | −0.01 ± 0.02 | 0.46 ± 0.03 | +0.220 ± 0.006 | 1.148 px |
| the airliner's own steps | the contrails' size | +0.01 ± 0.02 | 0.46 ± 0.03 (0.42 to 0.50) | +0.240 ± 0.005 | 3.800 px |

The grain-free copy gives lengths of 0.48 ± 0.02, 0.48 ± 0.02 (0.46 to 0.52), 0.46 ± 0.03 and 0.46 ± 0.03, and
middles of +0.240, +0.240, +0.230 and +0.240. With the size free, the fitted size is 1.001 ± 0.009 of the contrails'
[0.999 ± 0.004].

So the steps give an exposure that starts at about the frame time and lasts 0.4 to 0.56 of a frame, with its middle
0.23 to 0.24 frame after the frame time. Three cautions belong to the length.

- **With the contrails' size for the airliner, the length follows the size ratio of part 2.** It is then not a
  second measure. If one of the two measures read all steps a little too large or too small, the length would move:
  with the airliner's steps multiplied by 0.97, 0.98, 0.99, 1, 1.01, 1.02 and 1.03, the best length is 0.60, 0.56,
  0.54, 0.50, 0.46, 0.42 and 0.38 frame. An error of 1 % in either measure moves the length by 0.04 frame.
- **With the size free, the length comes from the shape of the steps alone,** and it is less sure: 0.40 to 0.56.
- **The length assumes that the contrails have no smear.** Result 5 comes back to this.

More is left on the airliner's own steps (3.80 px) than on the relative steps (1.04 px). The airliner's own steps
also hold the motion of the view across the sky, which the wiggle does not describe. The contrails share that
motion, so it drops out of the difference.

### 4. The picture again: two frames, each smeared with the other's path

A second test of the picture uses the whole airliner. It takes two neighboring frames, A and B. For a trial
exposure, it computes the path that the wiggle moves the picture along during the exposure of each frame. Then it
smears frame A along the path of frame B, and frame B along the path of frame A, lines the two up again, and
measures how much they still differ. If the trial exposure is the true one, both pictures now hold the same two
smears, and they differ least. Any blur at all hides some of the difference, so the controls matter here.

The test takes the size from the contrails (2.512 px) and the zoom from the airliner's steps. The trial exposures
start from −0.5 to +0.5 frame and last from 0.125 to 1 frame, in steps of 0.125.

Over 118 pairs of frames [119]:

| Blur put on each frame | Difference that is left (1 = with no blur) |
|---|---:|
| **the best grid point: the exposure starts 0.125 frame after the frame time and lasts 0.375 frame** | **0.747** [0.745] |
| the grid point beside it: starts at the frame time, lasts 0.375 frame | 0.758 [0.757] |
| the first half of the frame | 0.775 [0.781] |
| half a frame, centered on the frame time | 0.967 [0.980] |
| the best exposure, up-down wiggle only | 0.807 |
| the best exposure, left-right wiggle only | 0.929 |
| control: the paths of the best exposure, turned by a quarter turn | 0.915 |
| control: a round blur with the same spread as the best exposure | 0.767 [0.763] |
| control: the best exposure, with the paths of the next frame | 1.009 |
| control: with the paths of 2, 7 and 24 frames later | 0.915, 0.965, 1.007 |

The best exposure lowers the difference in 111 of the 118 pairs [111 of 119].

- **The blur belongs to the frame's own wiggle motion.** Smears along the paths of other frames lower the
  difference by a tenth at most, or not at all. A smear centered on the frame time does no better than those
  controls.
- **This test cannot tell a smear along the path from a round blur.** A round blur of the same spread leaves 0.767,
  which is 0.019 ± 0.013 above the best exposure, and it is the worse of the two in only 58 of the 118 pairs. The
  paths turned by a quarter turn are clearly worse (by 0.167 ± 0.028). So the blur must have its spread along the
  path, but this test does not show that it has none across the path. Part 1 shows that.
- **Between the grid points.** The grid is coarse: its steps are 0.125 frame, and the two best grid points have
  their middles at +0.31 and +0.19 frame. The tool fits a smooth surface through the best grid point and its 8
  neighbors and takes the lowest point of that surface: the exposure starts 0.06 ± 0.02 frame after the frame time
  and lasts 0.38 ± 0.03 frame (0.33 to 0.42 in 9 of 10 draws), with its middle at +0.25 ± 0.02 frame [start 0.06 ±
  0.02, length 0.37 ± 0.03, middle +0.25 ± 0.02].

### 5. How long is the exposure? Three measures agree on its middle, not on its length

![Two maps of exposure start against exposure length, and the curves along their valleys. The steps fit best at a start near 0 and a length of 0.5 frame; the picture at a start of 0.06 and a length of 0.38.](figures/contrail_exposure.png)

*Left: the relative steps that are left, for each start and length of the exposure. Middle: the difference of the
airliner's picture between neighboring frames that is left after the smears. In both, the cross is the lowest point
(in the middle map, between the grid points), and the circle is the first half of the frame. Right: the lowest value
of each map for each length. The two blue curves are the steps, with the contrails' size (solid) and with the
airliner's size free (dashed), on the left scale. The red curve is the picture, on the right scale.*

| Measure | Middle, in frames after the frame time | Length, in frames |
|---|---:|---:|
| the steps (part 3) | +0.23 to +0.24 (± 0.005) | 0.40 to 0.56 |
| the picture, two frames smeared (part 4) | +0.25 ± 0.02 | 0.38 ± 0.03 |
| the picture, the edge's width (part 1) | about +0.25 | about 0.26 |

**The middle.** All three put it about a quarter of a frame after the frame time, and all three reject a smear
centered on the frame time.

**The length from the edge's width.** The tool first planted a known smear in the 54 calm frames [52]: it smeared
each one along the path of another frame. The measure recorded 0.78 of the planted spread [0.78]. The video's edge
gains only 0.21 ± 0.04 of the spread that a smear over the whole first half of the frame would give [0.20 ± 0.04].
The spread of a steady smear grows with the square of its length. So that is the gain of a smear over about
0.5 × √(0.21 / 0.78) = 0.26 frame [0.25].

**The steps hardly tell these lengths apart.** With an exposure close to the one that fits the picture best
(start +0.05, length 0.38), the relative steps leave 1.106 px, against 1.043 px with their own best exposure [0.682
against 0.601]. With the airliner's size free, they leave 1.069 px against 1.042 px [0.631 against 0.601]. So the
steps and the two-frame test are not in conflict. The edge's width gives a shorter smear than both.

We do not know the cause of the difference. Both picture measures assume that brightness records a smear as a plain
average. This video is in false color; if the colors were put on after the blur, brightness is not a plain average
of what was blurred, and both picture measures could read the smear short. We did not test that. The video's
compression is another unknown. And the length from the steps has the three cautions of part 3.

### 6. The orbs move with the airliner

The orbs are bright, like the airliner. Do they move with the airliner or with the contrails? The tool follows each
orb over three frames (323 times) [329]. It takes the orb's step against the airliner's step, and then the change of
that from one step to the next, which removes the orb's own steady motion. If the orbs were read like the
contrails, the result would hold the difference of the two readings, with an SD of 9.2 px up-down and 9.0 px
left-right. The measured SD is 2.3 px in each direction, and the share of that difference in it is −0.08 ± 0.01
up-down and −0.04 ± 0.02 left-right (0 = with the airliner, 1 = with the contrails).

So the orbs read the wiggle at the airliner's time, in both directions. This test is about their timing only. It
does not show whether the orbs are smeared. It also covers the left-right direction, which the contrails cannot
test well.

## Result 5: the contrails are drawn at the frame time

The contrails read the wiggle at the frame time, to within 0.01 frame (Result 1). Two descriptions fit that:

- **No blur.** The contrails are drawn sharp, at the frame time.
- **A blur centered on the frame time.** A smear that starts before the frame time and ends as long after it has
  its average at the frame time too.

**The steps cannot tell these apart.** With an exposure of a quarter of a frame centered on the frame time, as much
is left of the contrails' own steps as with none (3.17 px); with half a frame, 3.22 px; only a whole frame is
clearly worse (4.01 px).

**The picture says more.** A smear makes the contrails wider when the picture travels across them, as it does for
the airliner's edge. The contrails are wide already: their bell curves have a width of 13.6 px. So the tool
compares neighboring frames again (237 pairs [236]): the change of the contrails' spread against the change of the
path's spread, for three trial exposures. To learn what the measure records, the tool also planted a known smear in
75 calm frames [74]: the bell-curve fit recorded 1.10 of the planted spread [1.05].

| Trial exposure of the contrails | Share of the full smear that the contrails show (1 = smeared over this exposure, 0 = no such smear) |
|---|---:|
| half a frame, centered on the frame time | +0.01 ± 0.10 [−0.06 ± 0.05] |
| a quarter of a frame, centered on the frame time | +0.04 ± 0.36 [−0.23 ± 0.20] |
| the first half of the frame, like the airliner | +0.06 ± 0.11 [−0.07 ± 0.04] |

- **The contrails are not smeared over half a frame,** centered or like the airliner. Both shares are close to 0,
  and about 9 times their uncertainty from 1 [about 20 times].
- **A centered smear over a quarter of a frame is unlikely.** Its share is 2.7 times its uncertainty from 1 in the
  published video, and 6 times in the grain-free copy. The test is weak there: in a quarter of a frame the picture
  travels 3.0 px (the median), against a width of 13.6 px.
- **A shorter centered smear cannot be tested this way.**

**The size ties the two exposures together.** The size ratio of part 2 compares the airliner's smear with the
contrails'. If the contrails had a centered smear, their own steps would be a little too small as well, and the
airliner's exposure would be longer than part 3 says:

| If the contrails had a centered exposure of | 0 (no smear) | 0.25 frame | 0.5 frame |
|---|---:|---:|---:|
| the airliner's size would be this share of the true size | 0.961 | 0.950 | 0.918 |
| which is the share of an exposure of | 0.47 frame | 0.53 frame | 0.67 frame |

So the "half a frame" of the steps holds if the contrails are sharp. With a centered quarter frame on the contrails
it would be 0.53 frame. (The first share is 0.961, not the 0.965 of Result 1, because this fit reads the contrails
at exactly the frame time.)

So the contrails have no blur, or a short one that is centered on the frame time. Either way they are not drawn as
the airliner is: their reading time differs from the airliner's by 0.236 ± 0.005 frame, and they do not show the
airliner's smear.

## Result 6: take the wiggle out at each time, and each one is held in turn

The stabilized video of [`STABILIZE.md`](STABILIZE.md) moves every frame back by an offset: the wiggle times the zoom.
It reads the wiggle a quarter of a frame after each frame time, because that fits the airliner. Results 1 and 2 say
what must follow. Read a quarter of a frame late, the offsets hold the airliner still, and leave the contrails with
their motion against the airliner. Read at the frame time, they hold the contrails still, and the airliner moves in
their place, by nearly the same steps the other way.

The reader who proposed the explanation also proposed this test ("Who did this"). The tool runs it in two ways. First,
by subtraction: it takes the measured frame steps of Result 1 and subtracts the steps of the offsets, with the wiggle
read at the chosen time. No frame is moved. Second, as a check of the measure: it moves each frame of frames 470-930
by the offsets, and measures the airliner and the contrails again, as in "What is measured". The two ways agree: one
step of the airliner differs by 0.16 px RMS between them, and one step of the contrails by 0.36 px. The sizes and the
zoom are those of the published stabilization at every reading time. Only the reading time differs.

**What was fitted, and on what.** No number of the offsets was fitted on the contrails. The two sizes come from the
wing and the nose in frames 0-239, and the zoom was measured on the airliner. So nothing in the contrails' column is
by construction. It is still not a new measurement (see "What this test adds", below). The airliner's column is by
construction at its own time: the zoom of each frame was fitted on the airliner's up-down steps in these same frames,
against the wiggle read a quarter of a frame late, so the airliner must come out held there
([`STABILIZE.md`](STABILIZE.md) says the same of its own check). The reading time 0 is the plain frame time. It is
also the time that Result 1 found for the contrails in these frames (+0.007).

**The slow drift is taken out first.** The airliner and the contrails also move slowly through the picture, as the
view follows them. That motion is not part of the shake, and it is in every version. The table therefore gives each
step minus the mean of the measured steps around it, from 12 steps before to 12 steps after (25 steps where all are
measured). We chose that length; a table further down shows other choices.

The table gives the RMS of the up-down frame steps in frames 590-920, in px, from the frames that were moved and
measured again. Of the 192 steps of Result 1, 186 are measured in all four versions [191 of 195].

| Version of the video | Airliner | Contrails | Contrails against the airliner |
|---|---:|---:|---:|
| as it is | 15.5 [15.3] | 15.6 [15.4] | 5.54 [5.35] |
| the wiggle taken out a quarter of a frame after each frame time (the published stabilization) | 1.4 [1.4] | 5.8 [5.7] | 5.53 [5.36] |
| the wiggle taken out halfway, an eighth of a frame after each frame time | 3.0 [2.9] | 3.2 [3.1] | 5.53 [5.34] |
| the wiggle taken out at each frame time | 5.7 [5.6] | 1.5 [1.3] | 5.49 [5.35] |

By subtraction, with no frame moved, the last three rows are 1.46 and 5.86 px, 3.00 and 3.21 px, 5.68 and 1.50 px for
the airliner and the contrails.

![The up-down frame steps of the airliner and of the contrails in three versions of the video: as it is, with the wiggle taken out a quarter of a frame late, and with the wiggle taken out at the frame time](figures/contrail_held.png)

*Frames 590-680: the up-down step from each frame to the next, with the slow drift taken out. Blue: the airliner. Red:
the contrails. Top: the video as it is. Middle: the wiggle taken out a quarter of a frame after each frame time, as in
the published stabilized video. Bottom: the wiggle taken out at each frame time. The RMS values in the panels are for
these frames. Gaps: frames in which the airliner is cut by the picture's edge, an orb crosses it, or the contrails
could not be measured.*

![What is left of the up-down frame steps of the airliner and of the contrails, for each time at which the wiggle is read](figures/contrail_held_times.png)

*What each one keeps, for every reading time from −0.30 to +0.60 frame (frames 590-920, the slow drift taken out).
Lines: by subtraction. Circles: the frames moved and measured again, at the three times of the table. Dotted lines:
the frame time (red) and a quarter of a frame later (blue). Dashed line: the video as it is.*

- **Each is held at its own time.** With the wiggle read at the frame time, 1.5 px of the contrails' 15.6 px are left
  [1.3 of 15.4]. With the wiggle read a quarter of a frame late, 1.4 px of the airliner's 15.5 px are left [1.4 of
  15.3]; that one is by construction (above).
- **At the other's time, each keeps the difference.** In the published stabilization the contrails keep 5.8 px [5.7].
  With the wiggle read at the frame time the airliner keeps 5.7 px [5.6]. Both are close to the relative steps of
  "What is measured": what the contrails keep follows them at r +0.977 [+0.976], and what the airliner keeps follows
  them with the sign turned, at r −0.951 [−0.960]. These two values follow from the table and from its last column.
  They are not a second finding.
- **No one time holds both as well as its own time does.** Halfway, the airliner keeps 3.0 px and the contrails 3.2 px
  [2.9 and 3.1]: about twice what each keeps at its own time. Over the reading times from −0.30 to +0.60 frame (second
  figure), the airliner keeps least at +0.24 frame (1.45 px) and the contrails at +0.01 frame (1.47 px) [+0.24 and
  +0.01 frame]. They keep the same at +0.12 frame: 3.1 px each [+0.12 frame; 3.0 and 3.0 px].
- **Each stretch alone gives the same.** The airliner and the contrails in frames 590-680: 17.2 px and 17.4 px as it
  is, 1.5 px and 6.4 px a quarter of a frame late, 6.1 px and 1.5 px at the frame time. In frames 710-920: 14.3 px and
  14.3 px, 1.4 px and 5.4 px, 5.4 px and 1.4 px.
- **The largest single step,** with the slow drift taken out. For the contrails: 17.9 px in the published
  stabilization, 4.2 px at the frame time [17.6 and 4.8]. For the airliner: 6.9 px and 15.1 px [7.0 and 15.0]. The
  contrails' 17.9 px is more than the 15 px of "In short", because what the airliner keeps is added to it.
- **The last column does not change,** and it must not: a shift of the whole frame moves the airliner and the
  contrails by the same amount. This is a check of the measurement, not a result.
- **6 of the 192 steps are not in the table.** They could not be measured in one of the moved versions (the rule for
  an orb that crosses the airliner, or the number of strips, changes when a frame is moved). No step is left out for
  its size.

**Wrong offsets make both worse.** The same subtraction with offsets that should not fit, read at the frame time (RMS
in px, frames 590-920, the slow drift taken out):

| Offsets | Airliner | Contrails |
|---|---:|---:|
| none (the video as it is) | 15.5 | 15.6 |
| the wiggles of one frame later | 21.6 | 24.0 |
| the wiggles of 24 frames later | 17.7 | 17.9 |
| another seed for the up-down wiggle (2) | 22.1 | 24.3 |
| the 2026 noise | 28.2 | 28.6 |
| the right offsets, added in place of taken out | 29.9 | 30.5 |

**One zoom for all frames.** The zoom of each frame was fitted on the airliner. With one zoom for all frames in place
of it (14.4, the median of the fitted zooms, which run from 12.2 to 17.8 in these steps), the airliner and the
contrails keep 2.4 and 6.1 px a quarter of a frame late, and 5.9 and 2.3 px at the frame time [2.3 and 5.9; 5.8 and
2.3]. So the zoom of each frame lowers what each keeps at its own time: for the airliner from 2.4 px to 1.5 px, and
for the contrails from 2.3 px to 1.5 px (all four by subtraction). It does as much for the contrails as for the
airliner. The result does not need the zoom of each frame.

**How much depends on the slow drift.** The same rows of the table, with the drift taken out in other ways (airliner /
contrails, px):

| The slow drift | As it is | A quarter of a frame late | At the frame time |
|---|---:|---:|---:|
| left in (each series minus its mean) | 16.1 / 16.0 | 3.7 / 6.4 | 6.7 / 3.2 |
| minus the mean of 13 steps | 15.5 / 15.7 | 0.9 / 5.8 | 5.5 / 1.2 |
| minus the mean of 25 steps (the table above) | 15.5 / 15.6 | 1.4 / 5.8 | 5.7 / 1.5 |
| minus the mean of 49 steps | 15.6 / 15.6 | 2.5 / 5.9 | 6.0 / 2.0 |

The order is the same in every row: each keeps least at its own time. The amounts are not. With the drift left in, the
airliner keeps 3.7 px of 16.1 px at its own time and the contrails 3.2 px of 16.0 px at theirs. The values in the
table at the top of this result are smaller, because the slow drift is left out there.

**The same as shares, beside Result 1.** With the drift left in, and by subtraction, the offsets take out 94.6 % of
the airliner's steps and 95.9 % of the contrails' in these 186 steps [94.5 % and 96.2 % in 191]. In the 192 steps of
Result 1 they take out 94.2 % and 95.8 % [94.3 % and 96.1 % in 195]. Result 1's fit, with the size and the time free,
took out 94.2 % and 96.0 % of those steps [94.3 % and 96.3 %]. For the airliner the two are nearly the same
calculation, because the zoom was fitted on it. For the contrails nothing of the offsets was fitted on them, and the
offsets take out nearly as much as the fit.

- **What the contrails keep at the frame time is partly explained.** The contrail measure's own noise is about 0.6 px
  [0.3] ("What is measured"). The offsets use the size of the wide shot, 2.426 px, where the contrails' own size is
  2.512 px [2.502] (Result 1). With the contrails' own size, 1.36 px are left in place of 1.50 px [1.13 in place of
  1.26]; these four values are by subtraction, and that size was fitted on the contrails, so this control is not part
  of the test. Some of the rest is slower motion that the mean of 25 steps leaves in: with the mean of 13 steps taken
  out, 1.2 px are left in place of 1.5 px [0.9 in place of 1.3]. We did not look further.
- **Left-right, the two stretches differ.** The contrails are lines, so only the airliner has a left-right measure. In
  frames 590-680 its left-right steps are 13.0 px as it is, 3.7 px in the published stabilization and 6.4 px with the
  wiggle read at the frame time: the same order as up-down. In frames 710-920 they are 13.2 px, 8.9 px and 9.9 px:
  much is left at both times. We did not look for the cause; this page measures up-down ("Limits").

**What this test adds, and what it does not.** It is the series of Result 1 with the offsets subtracted, so it is not
a new measurement, and for the airliner it repeats the check of [`STABILIZE.md`](STABILIZE.md). It adds two things for
the contrails. First, no number of the offsets was fitted on them, and the offsets still hold them when the wiggle is
read at the plain frame time. Second, it can be seen. This command makes the video with the wiggles read at the frame
time (about a minute; `stabilized.mp4` and `comparison.mp4` in that folder):

```
python3 tools/stabilize.py render --read-time 0 --out out/stabilize_frame_time
```

In frames 590-920 of that video the contrails are steady and the airliner shakes. In the published stabilized video
([`STABILIZE.md`](STABILIZE.md)) it is the other way round. The tool's numbers above come from frames that it moves in
memory, not from these video files.

## What this means

**There is one camera shake.** The contrails have no shake of their own. The two `wiggle()` expressions of the
README, with the settings found on the wing and the nose in frames 0-239, give 95 to 98 % of the up-down motion of
the contrails against the airliner in the two long stretches (82 % in the 14 early steps). No new setting of the
wiggle is needed: not a frequency, not a seed, not a start frame. Two numbers are new: the contrails' size, and the
airliner's exposure.

**The quarter frame fits motion blur.** The README found that the wing and the nose read the wiggle a quarter of a
frame late, and said that the data could not tell the cause. On the airliner of frames 590-920 a cause fits: its
picture is smeared along the wiggle's path, and the middle of the smear is a quarter of a frame after the frame
time. For the wing and the nose the same cause is likely, but their own smear was not measured. The second AI audit
tried it with their positions. It fitted on one part of the frame steps and tested on steps that the fit had not
used: an average over the first half of each frame gave those steps to 0.065 and 0.100 px, and one reading a quarter
of a frame late to 0.072 and 0.106 px. The audit judged that this difference is too small to name the cause
([`audit/Audit.md`](../audit/Audit.md), [`audit/results/ShutterAudit.json`](../audit/results/ShutterAudit.json)). The
wing and the nose move by about 1 px from frame to frame. The contrails move by up to 15 px against the airliner,
and the airliner's picture is large enough to show its smear.

**The contrails and the airliner were drawn separately.** A real camera has one shutter. Everything in its picture
is gathered over the same exposure, so every part reads the shake at the same time. Here two parts of one picture
read the shake 0.24 frame apart: the airliner and the orbs at one time, the contrails at another. One exposure of
one camera cannot give that. Some cameras read their rows or columns one after another, which gives each row or
column its own time. That does not help here: the contrails and the airliner are in the same rows, and the
contrails read the same time in the columns near the airliner as in the columns far from it (Result 1). A program
that builds a picture from separate parts can give it: it computes the blur of each moving part, and it can leave a
part out, or draw a part by another method.

**In After Effects' terms.** After Effects sets the motion blur of a composition (one scene with its layers) with
two numbers. The shutter angle is the length of the exposure: 360 degrees is a whole frame, so 180 degrees is half a
frame. The shutter phase is the time at which the exposure starts, against the frame time. Our measures fix the
middle of the exposure: about a quarter of a frame after the frame time, which is a phase plus half the angle of
about 85 to 90 degrees. They do not fix the angle: the steps give about 145 to 200 degrees with a phase near 0, the
two-frame test about 135 degrees with a phase of about +20, and the edge's width about 95 degrees. Published sources
describe these settings ([`SOURCES.md`](SOURCES.md), "Motion blur"). Two of them say that a phase of minus half the
angle (−90 with 180) centers the blur on the frame time. One of them, of 2008, says that this became the default
with After Effects CS3, and that before CS3 the default phase was 0: the blur started at the frame time and ran
forward. We found no source for the default of the 2014 version. If it was still the centered one, the measured
exposure is not the default: every measure here rejects a centered blur. We have not tested any of this in After
Effects, and we do not know what set the phase: a setting that the maker changed, an old project or template, or a
plug-in with its own blur.

## Limits, and what is open

- **Not run in After Effects.** No part of this page was rendered in After Effects. A test would be a camera with
  the two wiggles, one layer with motion blur and one without, and the same measurement on the render. It would also
  show which shutter angle and phase give the measured exposure.
- **Which frames.** The measured steps end in frames 523-542 (14 steps) and in frames 592-911 (192 steps, with
  gaps). Frames before 470 and after 930 were not tracked, so the later close views were not measured.
- **The zoom was measured on the airliner** (Result 1). The airliner's own fit is therefore not independent of
  [`STABILIZE.md`](STABILIZE.md), and the two-frame test (Result 4, part 4) uses that zoom too. The contrails'
  reading time does not depend on it.
- **Result 2 is a check, not a blind prediction** ("What was chosen with the data in view"). Its computed steps are
  about 6 % too large, because the airliner's reading is 0.236 frame after the contrails', not 0.25.
- **Up-down only.** The contrails run nearly left to right, so a step along them cannot be seen. The left-right
  direction is tested only through the contrails' slope and through the orbs.
- **The length of the airliner's exposure is open** (Result 4, part 5): 0.40 to 0.56 frame from the steps, 0.38
  from one picture test and about 0.26 from the other.
- **The size argument is weak** (Result 4, part 2). The contrails' size differs by 1.5 % between the blue plane and
  brightness, and we do not know why. Neither measure was tested with a planted motion.
- **The uncertainties are rough.** They come from drawing blocks of 12 neighbors again. A stretch of 60 steps has
  only 5 such blocks. The two-frame test has a grid of 0.125 frame, and its numbers between the grid points come
  from a smooth surface through 9 grid points.
- **The second wiggles that we tried are 15 curves,** not all that `wiggle()` can make (Result 3).
- **The orbs' small negative shares** (−0.08 and −0.04) are 5.6 and 1.9 times their uncertainty. We do not know the
  cause of the first. Both are far from 1, so the conclusion stands: the orbs are read at the airliner's time.
- **What made the contrails.** The measurements say that the contrails are drawn at the frame time, with no smear
  like the airliner's. They cannot tell a part whose motion blur was left off from a part with a short centered
  blur, or from a part made by an effect or a plug-in that draws its picture at the frame time.
- **The wing and the nose.** Their quarter frame (frames 0-239) is measured in the README. That it is motion blur
  is inferred from the airliner of frames 590-920. Their own smear was not measured.
- **The stabilized video.** [`STABILIZE.md`](STABILIZE.md) takes out the wiggle a quarter of a frame after the frame
  time, which holds the airliner still. The contrails still shake there. Result 6 measures this, on frames that the
  tool moves in memory with the same offsets, not on the published video file.
- **Who checked this.** One AI agent made the measurements and this page. Four more AI agents then reviewed it, in
  three rounds. The first round (a first-time reader, and a check against the tool's output and code) found that the
  first version compared an average with a late reading at the wrong size, called the contrails "not blurred" on
  evidence that cannot show it, and described the picture test wrongly. The second round (one agent, on the corrected
  page) found that the page still said more than its tests: it counted the length of the exposure from the steps as a
  fact of its own, when it follows the size ratio; it said that the steps reject the picture's exposure, when that
  came from a coarse grid; it had no control for the color plane or the place in the picture; it kept frames in which
  an orb crosses the airliner; and it could not say whether the blur is a smear along the path or a round one. The
  third round (one agent, on Result 6 and its code only; Result 6 was added on 5 December 2026) found no fault in the
  code or the numbers, and two sentences that said more than the test: "nothing is fitted", when the zoom was fitted
  on the airliner in these frames, and "no one reading time holds both", when only two times had been run. It also
  found that the test is the series of Result 1 with the offsets subtracted, and that its amounts depend on how the
  slow drift is taken out. This version has the corrections and the tests that the three rounds asked for
  ([`CHANGES.md`](../CHANGES.md)). The agent of the third round then read the corrected Result 6 once more. It found
  no fault in the code or the numbers, and eight places where the wording was not exact. Those are corrected, and no
  reviewer has read them again. No person has checked the code.

## Run it

```
python3 tools/contrail_blur.py all      # about 2 minutes on a recent laptop: track, tests, blur, held, figures -> out/contrails/
python3 tools/contrail_blur.py tests    # seconds, after track
```

The steps one by one: `track` (the airliner, the orbs and the contrails in frames 470-930); `tests` (A: Result 1 and
its controls; B: Result 2; C: Result 3; D: Result 4, parts 2 and 3; E: the orbs; F: Result 5); `blur` (Result 4, parts
1, 4 and 5, and the planted smears); `held` (Result 6); and `figures`. The `tests`, `blur` and `held` steps each end
with a PASS or FAIL line. Our numbers are in [`EXPECTED.md`](EXPECTED.md).

For the grain-free copy, first make `cleaned.mp4` with the grain repository (`python3 tools/clean_drone.py fit`,
then `clean`, in that repository's folder). Then, if the two repositories are in one parent folder under their own
names:

```
python3 tools/contrail_blur.py all --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --out out/contrails_cleaned
```

## Who did this

A reader, who asked not to be named, proposed in a private message that the contrails and the airliner follow the
same wiggle a quarter of a frame apart, and that the cause is motion blur on the airliner and none on the
contrails. The reader had worked on it with an AI model (ChatGPT) and the two repositories. We did not check the
reader's numbers. The measurements here are our own.

On 5 December 2026 the same reader proposed the test of Result 6: run our stabilization with the wiggle read at the
frame time, and keep everything else. The reader sent a short script that does this with
[`tools/stabilize.py`](../tools/stabilize.py), and a render of a grain-free copy made with it. The script's offsets
are the same as our tool's, and our measure gives the same result on the reader's render as on our own. Those two
checks are not part of the tool. The numbers of Result 6 are our own.

This page and [`tools/contrail_blur.py`](../tools/contrail_blur.py) were made on 4 December 2026 by Claude
(Anthropic's AI model, in the Claude Code tool), directed by Mick West, who saw that the contrails and the airliner
do not move together and asked what the contrails do against the airliner. Claude measured the contrails and the
airliner, tested the explanations, wrote the code and ran it, made the figures, and wrote this page. Result 6 was
added on 5 December 2026. No person outside the work has checked it.
