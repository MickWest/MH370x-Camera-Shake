# The camera shake in the 2014 MH370 "drone" video is After Effects' wiggle()

A camera shake is the small, fast jitter that makes a picture look as if it came from a vibrating camera. This
repository shows that the shake in one of the 2014 MH370 "UFO" videos is the output of `wiggle()`, a function of the
video-editing program Adobe After Effects, and it finds the settings that reproduce the shake frame by frame. Words
used here are explained in the [Glossary](#glossary).

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status:** draft. No person outside the work has checked
it by hand; two outside replications, made with AI agents and their own code, found the same two settings
([Status](#status-who-made-this-and-who-checked-it)). **Who did the work:** AI agents, directed by the author. Claude (Anthropic's AI) measured the shake, rebuilt the
function, wrote the code and wrote the texts. Codex (OpenAI's AI) audited the work after the first version of this
repository was published: a second AI, not a person. The author ran After Effects 2026 for the check of the rebuilt
function and made the decisions. Details: [Status](#status-who-made-this-and-who-checked-it) below.

**A request:** two readers ran our test script in older versions of After Effects (CS6 and CS5.5), and both gave
our numbers on every line. Nobody has yet run it in CC 12.2.1, the version of the video's time. If you still have a
CC 12 (or another version from 2014 or earlier) installed, one run of a small script does that check in about 10
minutes: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md).

> **In memory of the 239 people aboard Malaysia Airlines Flight 370**, 227 passengers and 12 crew, lost on 8 March 2014
> on their way from Kuala Lumpur to Beijing. Their families have waited more than twelve years for a full answer, and
> the main wreckage has never been found.
>
> Videos that claim to show how they died, made to look like secret footage of their last moments, exploit that loss.
> They turn a real tragedy into entertainment, and sometimes into attention and money for those who make and spread
> them, and they put false stories in front of families who are still waiting for the truth. We condemn that
> exploitation, by whoever made these videos and by anyone who presents them as genuine footage of the flight. This
> repository exists to show, with evidence that anyone can check, how one of these videos was made.

## In five sentences

1. In 2014 an anonymous YouTube user posted a "drone" video that claimed to show MH370 being taken by three orbs; in
   its first 10 seconds the picture shakes by about one pixel.
2. That shake follows two `wiggle()` expressions of Adobe After Effects frame by frame: r = 0.99 up-down and 0.94
   left-right over frames 0-239 (1 = the same shape), where a search tried 150,000 settings of `wiggle()` (its
   frequency, the property that it moves, its seed and the frame rate) and no unrelated setting came above about 0.5.
3. `wiggle()` looks random, but it takes its numbers from a fixed table of random directions that is built into the
   program; in June 2014 Adobe fixed a bug in the way the program builds that table, and only the table of the
   versions before June 2014 gives the match.
4. The firm result covers frames 0-239; with the clock that fits best (24 frames a second, with the wiggle read a
   quarter of a frame late), the same wiggles are found in later windows of 120 frames up to frame 1319, which
   includes the frames where the airliner vanishes.
5. Earlier work showed that the video is a composite, and this shows that its camera shake, which makes the picture
   look like a real sensor, is software too; who made the video, and what the picture under the shake was, stay open.

## In one minute

In 2014 two videos appeared on YouTube that claimed to show the airliner MH370 being taken by three orbs. One of
them, the "drone" video (posted 12 June 2014), looks like the view of a thermal camera on a military drone. In its
first 10 seconds the drone's own wing and nose are in the picture, and the picture shakes a little, as if the
camera were vibrating.

That shake is not the motion of a camera. It is the output of **`wiggle()`**, the function that the editing
program Adobe After Effects offers to make a value wander at random; it is the usual way to add a camera shake in
that program. `wiggle()` looks random but is not: its numbers come from a fixed table inside the program, so the
same settings give the same numbers on every computer.

We measured how far the picture moves in each of the first 240 frames and rebuilt `wiggle()` from the program's
machine code. Then we searched 150,000 possible settings, each at every start frame of one cycle of the noise. Two
expressions fit.

A **start frame** is a place in the wiggle's noise, not a frame of the video. Think of the noise of one setting as a
very long tape of numbers, the same on every computer, marked in frames of the After Effects timeline. The tape
repeats only after one cycle, about 8,000 frames at 12 Hz. The start frame is the mark on the tape that lines up with
the video's first frame. "Start frame 36" means that the video's first frame shows the wiggle's value at timeline
frame 36, its second frame the value at frame 37, and so on. The video's own frames are always compared from its
first frame on.

Each expression has a few settings. The **property** is the value that the expression moves, here a rotation; the
table names the property that fits best, and neighboring property numbers fit nearly as well. The **seed** picks
which stretch of the noise the expression uses: it is the number of the expression's layer minus 1, or a number
that the expression sets itself.

| Direction of the shake | Expression | Best-fitting property (neighbors fit nearly as well) | Seed | Fit (r) |
|---|---|---|---|---|
| Up and down | `wiggle(12, ...)` | X Rotation (a tilt) | 1 | **0.99** |
| Left and right | `wiggle(13, ...)` | Y Rotation (a pan) | 2 | **0.94** |

**The model behind 0.99 and 0.94:** the two expressions with the noise table of After Effects CC 12.2.1 (January
2014), in a timeline of 23.976 frames a second whose frame 36 is the first frame of the video, as the search found
them. For each direction, two sizes and a slow drift are fitted. r is a correlation: 1 means the same shape. Each
wiggle alone gives 0.98 and 0.91, and in the search no unrelated setting gave more than 0.50. A clock of 24 frames
a second, with the wiggle sampled a quarter of a frame late, fits a little better and predicts later frames two to
three times better ("Which frame rate?" below). The "..." stands for the amplitude, which the video does not give.

The rebuilt 2026 version gives the same numbers as After Effects 2026 itself in 78 of 78 tested cases. After
Effects CC 12.2.1, the version of the video's time, was not run. Two older versions with the old noise ran our test
script, CS6 11.0.4 and CS5.5 10.5, and all 33 lines of each gave the numbers of the rebuilt 2014 function, also the
two lines with the settings of the video ([`docs/VERIFY_2014.md`](docs/VERIFY_2014.md), "Status"). A newer
version, CC 2015 13.5, also ran it and gave the numbers of the rebuilt 2026 function on every line, as expected
after the change. A second
AI audit (by Codex) ran the 2014 program's own noise routine in a CPU emulator (a
program that runs another program's machine code without the application), and it agrees with our rebuilt 2014
noise. So the 2014 noise was checked against Adobe's own code, not only against our reading of it.

Two more things come with it:

- **The version of the program shows.** Only the noise table of After Effects before CC 2014 gives the match; the
  table of today's After Effects fits the same shake at 0.57 and 0.70. Even a 0.58-pixel step between odd and even
  frames comes from the 2014 table. Adobe announced the change on 1 April 2014, and the rebuilt 2014 function has
  the negative bias that Adobe's notice describes ("Why does the version matter?" below). The new version, CC 2014,
  was released on 18 June 2014, six days after the video was posted.
- **The grain gives the same start.** The grain repository on these videos,
  [MH370-Noise-Generator](https://github.com/MickWest/MH370-Noise-Generator), found that the video's grain is the
  output of the Add Grain noise generator (in After Effects and other programs), with its frame counter 36 frames
  ahead of the video. That 36 was known before the shake search, and the same AI agents did both. Within one cycle of
  the noise, the shake alone picks start frame 36 of about 8,000; beyond that cycle, the grain decides. The two 36s
  are one offset only if the grain layer starts at frame 0 of the timeline ("Why "36" again?" below).

**What this means.** A camera shake was added to the published drone video with two `wiggle()` expressions of
After Effects' expression engine, with its noise of before CC 2014. Grain was added too; the second AI audit found
that the grain stays nearly fixed on the screen while the scene shakes, which favors grain put on after the shake.
Premiere Pro and Media Encoder carry the same engine, so this names the engine, not the program that rendered the
file. The result is firm in frames 0-239, where the wing and the nose can be measured. With the clock of 24 frames a
second, the same wiggles are found in later windows up to frame 1319. This repository does not show who made the
video or what the picture under the shake was, and it says nothing about what happened to MH370.

**What this adds.** Earlier work showed that the drone video is a composite: its portal is a stock explosion
effect, and the airliner of one frame is pasted from another (see the grain repository and its Timeline). This
shows that the camera shake, which makes the picture look like a real sensor, is software too.

![The measured shake and the two wiggles](docs/figures/wiggle_fit.png)

*The shake of the first 240 frames (blue) and the two `wiggle()` expressions (red). The settings of the two
expressions were found by the search; with them fixed, only two sizes for each red line (how far the picture moves
for one unit of each of the two wiggles) and a slow drift are fitted. The shape of each red line comes from the
program's table. The one large gap between the lines, at frames 36 and 37 of the lower panel, is a fault of the
measurement.*

![One start frame fits, and one version](docs/figures/start_frames.png)

*Left and middle: the same comparison at each start frame of one cycle of the noise, each direction against its
own wiggle alone. One of about 8,000 fits; the small panels show the first 80 start frames. Right: the fit with
both wiggles, with the noise table of the 2014 version and with that of the 2026 version.*

## How strong is this?

**Astronomically strong. By luck, a search would need far more tries than anyone could make.** A search only picks
the best of the settings that it tries, so the question is how many tries luck would need. To answer it, each
correlation is turned into **bits**. A correlation holds more bits when it is higher, and when it rests on more
independent samples. Each bit roughly halves the chance that luck gets that far, so reaching a number of bits by
luck is roughly as unlikely as a fair coin landing heads that many times in a row (this is a model of chance;
Details says how far it was tested). Counted in the way most generous to luck, the match holds 198 bits up-down and
118 left-right, and all our tries together could give luck about 41 (Details: how a correlation becomes bits). The
answer:

- **About 10<sup>60</sup> tries for the up-down shake, and 10<sup>35</sup> for the left-right shake**
  (2<sup>198</sup> and 2<sup>118</sup>). All our searches together tried at most about 10<sup>11</sup>. If every
  person on Earth had tested a million settings a second since the Big Bang, that would be about 10<sup>33</sup>
  tries: not enough for the left-right match, and far too few for the up-down match.
- **After paying for every try we made,** about 157 bits are left up-down and 78 left-right. So if the shake had
  nothing to do with `wiggle()`, the chance that our searches would find a match this good is about **1 in
  10<sup>47</sup>** up-down (roughly as unlikely as 157 heads in a row) and about **1 in 10<sup>23</sup>** left-right.
  These are figures of a model of chance, not bounds (Details: what the odds mean). Later frames of the video, which
  no search saw, add their own: about **1 in 10<sup>24</sup>** up-down and **1 in 10<sup>16</sup>** left-right (79 and
  52 bits), if those windows are independent of each other, which is not checked. (Corrected on 2 December 2026: this
  bullet said "the chance that the match is luck is at most about", and it added the later windows of both directions
  into one figure, 1 in 10<sup>39</sup>; [`CHANGES.md`](CHANGES.md).)
- **One start frame of about 8,000 fits, and it is 36,** the start that the grain of the video had already given
  (the grain repository, MH370-Noise-Generator).

Here each wiggle is compared alone, with nothing fitted: r = 0.98 up-down and 0.91 left-right. The headline 0.99 and
0.94 also fit two sizes and a slow drift for each direction.

![Random wiggles against the match](docs/figures/information_chance.png)

*Gray: 4,000 random wiggles, compared with the measured shake as the searches compare it. Dashed red: the highest
correlation that luck can give to all our searches together, about 10<sup>11</sup> tries (0.68). Red triangle: the
best unrelated setting that the searches really found. Blue: the match, 0.98 up-down and 0.91 left-right. The random
wiggles here have the rhythm with the widest spread, the case most favorable to luck.*

**Details:**

- **How a correlation becomes bits, worked through.** With a correlation r, each independent sample holds
  -1/2 log2(1 - r<sup>2</sup>) bits: about 2.3 bits at r = 0.98, only 0.21 bits at r = 0.5. The 240 frames are
  not 240 independent samples, because neighboring frames are tied together: they count as about 90 to 280,
  depending on the rhythm of the candidate. At each wiggle's own rhythm the match holds about 200 bits in each
  direction (199 up-down; 201 left-right, which has 156 independent samples there). To be generous to luck, the
  count gives every candidate the fewest independent samples of any rhythm, about 90. Then up-down (r = 0.976) holds
  about 2.2 bits for each of about 90 samples, 198 bits in all, and left-right (r = 0.912) about 1.3 bits for each
  of 92 samples, 118 bits in all.
- **How the search is paid for.** If the shake had nothing to do with the candidates, the best of N candidates
  would reach a given number of bits by chance about as often as the luckiest of N people, each tossing a coin until
  it lands tails, gets that many heads in a row. All our searches together tried about 10<sup>11</sup> candidates,
  and 2<sup>36.5</sup> is about 10<sup>11</sup>, so the searches buy luck 36.5 bits. 4 bits more pay for the free
  sign of r and the choices of the analysis: 40.5 bits, about 41. On this shake, 41 bits is a correlation of about
  0.68. The searches' best unrelated settings reached about 0.5.
- **What the odds mean.** They come from a model of chance: they are figures of that model, not bounds. The rule
  "each bit halves the chance" was checked on random wiggles out to about 19 bits (a chance of about 1 in 500,000),
  and there it gives luck more than luck took. The match lies far beyond that, where the rule is assumed, not tested.
  An outside replication ([pull request 4](audit/replication_20261201/README.md)) made its own model of chance: the
  measured shake with the timing of each of its frequencies made random. Five statistics reviewers (Claude agents)
  then calculated the far tail exactly under that model and others. In the main models, luck gets less chance than
  our rule gives it. But every such figure rests on about 90 to 100 independent pieces of the shake, and it shrinks
  fast if fewer are independent; ordinary choices, such as the clock or the tracker, also move it. So read the odds
  as "far beyond chance", not as exact values ([`docs/INFORMATION.md`](docs/INFORMATION.md), section 7). The two
  directions share the start frame and the clock, so their odds must not be multiplied. The hold-out, the hold-out
  block test and the ranks in later frames do not use this rule. The odds answer the question "if the shake were
  luck, how often would our searches find a match this good?". They do not answer "how likely is it that the match
  is luck?", and they are not a probability that the video is fake.
- **Other start frames.** Start frame 36 is the best of the first 8,183 start frames up-down and 7,554 left-right
  (one noise cycle), at 0.98 and 0.91 for each wiggle alone. More than 2 frames from 36, the best scores 0.33 and
  0.29. It is also the best in each half of the clip. Beyond one cycle, start frame 98,242 (68 minutes along the
  wiggle's timeline; the whole video is 137 seconds) fits nearly as well, 0.974 and 0.907, and at exactly 24 frames
  a second start frame 98,340 gives the same shake as 36. This is not a different match: both far starts lie 4,096
  seconds of the timeline after start frame 36, and after 4,096 seconds both wiggles repeat (the 12 Hz wiggle has
  made 12 cycles of 341 seconds, the 13 Hz wiggle 13 cycles of 315 seconds). The grain separates them: its counter
  fits at 36 (0.12), not at those far starts (about 0.02; audit).
- **Other settings.** One setting changed at a time, with the others left as they are: 12.1 Hz for 12.0 Hz drops
  the fit from 0.98 to 0.36, seed 2 for seed 1 to 0.34, and 25 frames a second (still at 12 Hz and start frame 36)
  to 0.02. That last number does not fix the frame rate. What the shake fixes is how many cycles the wiggle makes
  in each frame, and where the video starts in the noise. A timeline of 25 frames a second with the frequency
  raised in step (12.5125 Hz) reads the same stretch of the noise: it fits at 0.92 at its best whole start frame,
  and at 0.98 with a start between two frames. At 29.97 frames a second with 15 Hz it is 0.80 and 0.98
  (`tools/fit_wiggle.py`, section 3; the audit found this). So the frequency and the frame rate are known as a
  pair, not each alone. We name 12 and 13 Hz at 23.976 or 24 frames a second because both are whole numbers there,
  and because the start is then frame 36, the frame that the grain gives by another method; at 25 frames a second
  it would be frame 35.2, and at 30 it would be 31.4 (audit). That is the simplest reading, not a measurement of
  the frame rate (inferred). Neighbor property numbers (9 and 11) give 0.95 and 0.93. Seeds
  have exact twins (seeds larger by 40,960,000 give the same numbers), and property numbers have near twins
  (property number 30,289 gives 0.975 where 10 gives 0.976; audit): a twin is not a rival explanation, but another
  name for nearly the same numbers. So the settings name a stretch of the noise more
  securely than they name layers. Of the 150,000 candidates of the full search, each at
  every start frame of one cycle, only the two settings and their near relatives (the same stretch of noise through
  a neighbor property, seed or frame rate) stand above 0.50. The audit's search of the third parts reached 0.48 and
  0.47, and the full search on 15 scrambled copies of the measurement reached 0.51.
- **A hold-out.** A search that sees only frames 0-119 finds the same two settings. With them fixed, frames 120-239
  fit at 0.96 and 0.95.
- **A control that must be found.** A planted wiggle of another kind, in unrelated motion of the same strength, is
  found by a search of the same kind in 9 of 10 random trials, and in 2 of 10 with three times as much unrelated
  motion (audit).
- **Other videos.** The fixed settings on 46 windows of 19 other videos (real hand-held, dashcam and military sensor
  videos, among them a real MQ-9 Reaper video, and made-up or disputed UFO videos, three made with After Effects by
  their makers' own account; from the author's case files and an earlier collection, not a random sample). In the 29
  windows where a power check shows that the test would find the drone's wiggles, the best of all start frames is
  0.28 at most, against 0.93 and 0.83 for the drone video with the same measure (20 windows of 10 videos pass a
  stricter check, best still 0.28). In the 17 windows without power the best is 0.32; the 4 windows of the three
  After Effects hoaxes have no power. The free search of 7,500 settings reaches 0.64 and 0.67 on other videos, a
  smaller gap. Anyone can run the test on any video, and a critic can name videos in a Challenge issue
  ([`docs/RESPONSES.md`](docs/RESPONSES.md)).
- **What is left.** The two expressions explain 98 % of the up-down shake (0.14 px of 0.94 px is left) and 88 % of
  the left-right shake (95 % without the measurement fault; 0.23 px of 0.66 px is left).

The method, each control and the weak points: [`docs/METHOD.md`](docs/METHOD.md).

## What this shows, and what it does not show

In short: the shake is the output of `wiggle()`, with the noise of a version of After Effects before CC 2014, firmly in
frames 0-239. Who made the video, and what the picture under the shake was, stay open.

It shows:

- **The algorithm of `wiggle()`** in After Effects CC 12.2.1 (2014) and in After Effects 2025 and 2026, and the one
  difference between them ([`docs/ALGORITHM.md`](docs/ALGORITHM.md)).
- **The drone video, frames 0-239:** the drone's wing and nose, the parts of the picture that the tools here
  measure, move as two `wiggle()` expressions with the settings above. The audit measured the same edges again
  with its own code, on this file and on a second encode, and found the 12 Hz wiggle in the clouds of frames
  240-639 too. `wiggle()` is part of After Effects' expression engine, so this names that engine. Other Adobe
  programs carry the same engine library (Premiere Pro and Media Encoder 2025, checked by the audit) and can render
  After Effects compositions, so it does not name the program that rendered the file. (The grain alone could not
  name the engine: the same grain generator exists in other programs.)
- **Later frames:** the wing and the nose leave the picture after frame 239, so a general measure takes over: the
  step of the whole picture from one frame to the next. [`tools/whole_clip.py`](tools/whole_clip.py) splits frames
  0-1679 into 14 windows of 120 frames, uses the clock of 24 frames a second, sampled a quarter of a frame late
  (fitted on frames 0-119 only), and asks in each window which start frame fits best. Up-down, start frame 36 comes
  first of 8,192 starts in nine of the 14 windows: 0-239, 360-959 and 1080-1319 (r 0.56 to 0.98; 0.71 in 1200-1319).
  Left-right it is first of 7,562 in seven windows (0-239, 360-479, 600-959, 1080-1199), with r 0.19 to 0.93. The
  airliner vanishes in frames 1278-1280, inside the window 1200-1319. The measure finds each step with phase
  correlation (see the Glossary), which sometimes gives a wrong step. Steps that the phase correlation got wrong
  (more than 6 robust SDs from the median of the window; a robust SD is a standard deviation that a few wild values
  do not inflate) are left out, in the same way for every start frame; without that, one wrong step decided some
  windows, and which ones changed with the computer.
- **The contrails, frames 590-920:** the airliner's two contrails jump up and down against the airliner, by up to
  15 px from one frame to the next, as if they had a second shake. They have not. Both follow the same up-down
  wiggle, read at two times in each frame: the contrails at the frame time, and the airliner about a quarter of a
  frame later. The difference of the two readings gives the motion of the contrails against the airliner at r 0.99
  in frames 590-680 and 0.98 in frames 710-920 (0.91 in the 14 steps that could be measured before frame 590). This
  is a check, not a blind prediction: the size of the contrails' shake and the two reading times were measured in
  the same frames; no size and no time is fitted on the difference. The cause that fits the quarter frame is motion
  blur: the airliner's upper edge is wider in the frames in which the wiggle moves the picture more across it. The
  length of that blur is open, and none of this was tested in After Effects
  ([`docs/CONTRAILS.md`](docs/CONTRAILS.md)).
- **The 2014 noise, run:** the second AI audit ran the noise routines of the Mac and the Windows build of CC 12.2.1
  in a CPU emulator, on 4,096 random points and on the 480 points of the two shake series. Both agree with the
  rebuilt 2014 noise: the Mac run with [`tools/ae_wiggle.py`](tools/ae_wiggle.py) directly, the Windows run with the
  audit's own rebuild, which agrees with it to 8e-16 ([`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md),
  section 6).
- **A limit on the version:** the noise of After Effects before CC 2014, not today's. Adobe's notice of 1 April
  2014 says that the old noise was "biased toward negative results"; the rebuilt 2014 function is biased that way
  along the paths that `wiggle()` uses ([`tools/check_adobe_notice.py`](tools/check_adobe_notice.py)).

It does not show:

- **Who made the video.**
- **What the picture under the shake was:** a computer-made scene, real footage, or a mix. A wiggle moves whatever
  it is applied to. Other evidence addresses the scene: the stock explosion and the pasted airliner (the grain
  repository, https://github.com/MickWest/MH370-Noise-Generator, and its Timeline), and part of the distant clouds,
  which is a stock photo that was online in 2010 (https://github.com/MickWest/MH370x-Drone-Clouds). A test that could
  decide part of this was proposed: measure the zoom of the
  scene in each window and compare the size of the wiggle in pixels with it. One angle of wiggle for the whole clip
  would put the shake on the timeline's own camera, under its zoom; one pixel size across zoom changes would mean
  that a finished picture was shaken ([`docs/METHOD.md`](docs/METHOD.md), section 5). Since done in part: the
  stabilization measured the wiggle's pixel size in each stretch, and it grows about 40 times into the close views, so
  the shake does not have one pixel size. A 3D camera that zooms and a shaken picture that is enlarged afterwards both
  fit; the zoom of the scene apart from the shake, which could separate them, was not measured
  ([`docs/AFTER_EFFECTS_3D_2014.md`](docs/AFTER_EFFECTS_3D_2014.md), section 3). One more part is done: in frames
  590-920 the airliner and its contrails take the same shake at two different times inside each frame, a quarter of
  a frame apart. So there the airliner and the contrails were not one finished picture that was shaken as a whole;
  they were drawn separately, each moved by the same wiggle ([`docs/CONTRAILS.md`](docs/CONTRAILS.md)).
- **A date.** The old noise was the default until CC 2014 (18 June 2014). After Effects CC 2014.2 (13.2, December
  2014) still contains it behind a debug setting (`UseBuggyWiggleMath`, a hidden switch, off by default; audit).
  Settings files of After Effects 15.1 to 17.6 still list that switch, the last in February 2021; the versions
  25.6.6 and 26.5.0 do not have it ([`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md), section 5.5). So
  the old noise was still inside the program after June 2014, probably for more than six years, and the noise is
  consistent with the date of the video and does not prove it.
- **Frames after 1319, and three gaps.** The measurement of the wing and the nose ends at frame 239. After that,
  the general measure of [`tools/whole_clip.py`](tools/whole_clip.py) finds nothing in frames 240-359, 960-1079 and
  1320-1679 (start frame 36 ranks 9th to 5,656th up-down there), where the picture cuts or barely moves, or the measure fails. The audit's measure on the clouds
  ([`audit/pixels/CloudPhases.py`](audit/pixels/CloudPhases.py)) found the 12 Hz wiggle in frames 240-639 (start
  frame 36 first of 8,183; r 0.45 against 0.34 for the next). **Corrected on 30 November 2026:** our first texts
  said that the wiggle was not found in frames 640-959. That came from the clock with which the tools compute the
  settings (23.976 frames a second at the frame time): it drifts away from the better clock by 0.001 frame for each
  frame, and with it start frame 36 is lost after about frame 720 ([`CHANGES.md`](CHANGES.md)). The second outside
  replication ([Status](#status-who-made-this-and-who-checked-it)) reports the up-down wiggle in frames 1290-1488, the
  clouds after the flash (start frame 36 first of 8,192, r 0.57, and first in each half, with a clock of 24 frames a
  second), and not the left-right one. It also reports that the rest of the video has no new footage: two slow
  replays repeat frames 1242-1284 and 1263-1288, each frame exactly 5 or 20 times, with the grain of the frame that
  they repeat, and the close-ups are enlargements of earlier frames (its `docs/ENDING.md`). We have not checked these
  results.
- **A run of CC 12.2.1.** The After Effects of the video's time was not run. Two older versions with the old noise
  ran our test script, CS6 11.0.4 and CS5.5 10.5, and all 33 lines of each gave the numbers of the rebuilt 2014
  function, also the two lines with the settings of the video (+0.976 and -0.912 against the shake). So the step
  from a property, a layer and a time to a noise point, which we had read in the 2014 code, held in those two
  versions. For CC 12.2.1 it is still read from the code, not tested; the noise itself was run in an emulator
  (above). If that reading is wrong, the match stays, because the noise numbers at the 480 points of the shake are
  Adobe's own. What can change is what we say made them: which property, layer and start frame, and that the
  function is `wiggle()` ([`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 7). We ask anyone with a CC 12 to make
  that run: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md) has the steps and the script.
- **The satellite video.** It was not tested here, so whether one timeline made both videos is open.
- **Anything about the fate of MH370.**

## The video stabilized with its own wiggle()

What this section shows: if the shake is the wiggle, then taking the wiggle out must hold the scene still. In most of
the clip, it does.

Because the shake is known frame by frame (with its sizes, a drift and the clock fitted), it can be taken out again.
[`docs/STABILIZE.md`](docs/STABILIZE.md)
moves each of frames 0-1488 (the first 62 s) back by the wiggle's offset times the camera's zoom, which is measured on
the airliner. The zoom is how much the view is magnified: the video zooms in and out, so one unit of the wiggle moves
a close view by more pixels than a wide one. With the wiggle's shape fixed and only a scale fitted, the airliner's
up-down frame steps follow it at a median correlation of 0.99 (1 = the same shape) in 16 windows of 48 frames in the
zoomed views. All the stabilization comes from the 2014 wiggle's output: the zoom is one slowly changing number for
each frame that only scales it. With the same zoom and no wiggle, nothing of the shake is removed; with a wrong
wiggle, the shake grows.

What to see in the videos of that page: after stabilization the airliner and the wing mostly hold still, and the
screen-fixed overlay and grain move instead. They did not shake with the scene, so when the scene is held still,
they take on the shake. The page shows the original and the stabilized video side by side, also a version with the
grain removed first (made with the grain repository), and how to do the same in After Effects 2026 with
[`tools/stabilize.py`](tools/stabilize.py).

## The contrails and the airliner: one shake, read at two times

What this section shows: the contrails seem to shake on their own, against the airliner. They do not. One wiggle
moves both, at two moments inside each frame.

From about frame 480 to frame 920 the airliner trails two contrails, and the contrails jump up and down against it.
[`docs/CONTRAILS.md`](docs/CONTRAILS.md) measures both in frames 590-920 and tests four explanations. The contrails
follow the up-down wiggle of this page, read at each frame time (0.007 ± 0.004 frame after it). The airliner follows
the same wiggle, read 0.243 ± 0.004 frame after it. The two times stay the same when each is measured in the other
color plane, in each stretch of the video, and near to or far from the airliner. The difference of the two readings
gives the motion of the contrails against the airliner at r 0.99 (frames 590-680) and 0.98 (frames 710-920). One
number in it is new: the size of the contrails' shake, 2.512 px for one unit of the wiggle, which was fitted on the
contrails' own steps in the same frames. No size, no time and no constant is fitted on the difference itself, and
the size from one of the two stretches gives the same result on the other. So this is a check, not a blind
prediction. The 15 second wiggles on the contrails that were tried, contrails that do not shake, and a shake of
another size all fail.

The stabilized video shows the same ([`docs/CONTRAILS.md`](docs/CONTRAILS.md), Result 6). Its offsets, with the wiggle
read a quarter of a frame after each frame time, hold the airliner: 1.4 px RMS of its 15.5 px up-down frame steps are
left, with the slow drift taken out. That is by construction, because the zoom was fitted on the airliner. They do not
hold the contrails: 5.8 px of 15.6 px are left. The same offsets with the wiggle read at the frame time hold the
contrails (1.5 px) and not the airliner (5.7 px). Halfway between the two times, each keeps about 3 px. No number of
the offsets was fitted on the contrails. This is the measurement of the paragraph above with the offsets subtracted,
not a new one.

The cause that fits the quarter frame is motion blur on the airliner. Its upper edge is wider in the frames in
which the wiggle moves the picture more across that edge (r 0.77 over 120 pairs of neighboring frames; 0.03 and 0.15
with the motion of other frames). In the 24 pairs where that travel differs most, the frame with more travel has the
wider edge in all 24. The edge widens for travel across it and not for travel along it, as a smear along the path
makes it. The middle of the smear is about a quarter of a frame after the frame time. The orbs are read at the
airliner's time, not at the contrails'.

What follows: there is one camera shake, and the quarter frame of the clock
([Questions](#questions), "Which frame rate?") has a cause that fits. One exposure of one real camera cannot give
two parts of its picture two reading times, so the airliner and the contrails were drawn separately. Three things
are open. None of this was tested in After Effects. The length of the airliner's smear is not fixed: three measures
give about 0.26, 0.38, and 0.40 to 0.56 of a frame. And the contrails may have a short blur of their own, centered
on the frame time: a smear over half a frame is excluded, a shorter one is not.

## What 3D graphics After Effects could make in 2014

Why this section is here: the two properties that carry the shake, X and Y Rotation, belong to a 3D camera or a 3D
layer. So it matters what a maker could do in 3D with After Effects in 2014.

[`docs/AFTER_EFFECTS_3D_2014.md`](docs/AFTER_EFFECTS_3D_2014.md) lists, from dated and archived sources, the 3D tools
of After Effects and of the plug-ins sold for it when the videos were posted: 3D layers, cameras and lights, the
ray-traced renderer and the 3D Camera Tracker of CS6 (2012), CINEMA 4D Lite with CINEWARE (June 2013), and plug-ins
that render imported models, such as Element 3D (July 2012), whose JetStrike pack (October 2013) held two airliner
models. After Effects itself could import a model file only from 2023. For the drone video: X and Y Rotation, which
carry the wiggle, are properties of a 3D camera or a 3D layer, and the wiggle's pixel size grows about 40 times into
the close views ([`docs/STABILIZE.md`](docs/STABILIZE.md)): there, one unit of the wiggle moves the picture about 40
times as far as in the wide shot. That fits a 3D camera that zooms (the shake is a small turn of the camera, and a
magnified view shows that turn as more pixels), or a shaken picture that is enlarged afterwards (the enlargement
makes the shake larger with it); it does not fit a shake added at one pixel size. Whether the airliner is a 3D model
was not tested; the page names the tests that could decide it.

## Questions

**Could a real camera on a real drone shake like this?** A real shake has no reason to follow, frame by frame for
10 seconds, a table of numbers that is built into an editing program. With the searches' measure, the shake fits at
0.98 and 0.91 (0.99 and 0.94 in the fit above). In the rotation search, the settings other than the match and its
relatives reach 0.47 and 0.50, and the other searches 0.51 at most; a generous bound on chance for all of them is
about 0.68. That chance level belongs to this measured shake and these searches. It is not a rule for every camera:
it depends on how many independent samples a shake has, and a slow shake has few, so a search on it can reach a high
correlation by chance ([`docs/INFORMATION.md`](docs/INFORMATION.md), section 6). Could a real 12 Hz vibration match
by chance? We measured chance with random wiggles of the shake's own rhythm too, and counted every candidate as if it
had the fewest independent samples of any rhythm. (Corrected on 30 November 2026: this answer said "The chance level
of this comparison is a correlation of about 0.3 to 0.5", which read as a rule for any camera;
[`CHANGES.md`](CHANGES.md).)

**Could someone have added the shake to genuine footage?** Yes, as far as this result goes: a wiggle moves any
picture. What the result shows is that the shake of the published video was made by After Effects' expression
engine and did not come from a camera: firmly in the first 10 seconds, and with the better clock in later windows
up to frame 1319. The test that could say more is the size of the wiggle against the zoom of the scene ("It does
not show", above).

**`wiggle()` is built into After Effects. Why rebuild it in Python, and not test it in After Effects itself?** For
speed. The search tried about 150,000 settings, each at every start frame of one cycle of the noise (about 8,000):
billions of values, far more than After Effects can be scripted to give. But After Effects checks the Python: a
script run in After Effects 2026 wrote out `wiggle()` values for a set of layers, properties and settings
([`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt)), and the rebuilt function gives the same numbers in
78 of 78 cases, to 5 parts in 10 billion. (That file was made by an earlier version of
[`aftereffects/dump_wiggle.jsx`](aftereffects/dump_wiggle.jsx); the published script has not been run yet, and its
run would add the video's own up-down setting: [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md),
section 4.)

**The Python function was rebuilt in 2026. What shows that it gives the numbers of the 2014 program that made the
video?** The 2014 program itself was read, not only today's: After Effects CC 12.2.1, the build of January 2014
(Adobe's own server still has its installer; [`docs/SOURCES.md`](docs/SOURCES.md)). Its noise table differs from
today's, because the 2014 code reads one number as unsigned (the bug that Adobe fixed in June 2014; next question).
Four things tie the rebuilt 2014 function to the 2014 program:
- With today's table the right settings fit only at 0.57 and 0.70. With the 2014 table the same settings, unchanged,
  fit at 0.99 and 0.94. The settings were chosen before the 2014 table was read, so this is a prediction, not a fit.
- A second AI audit (by Codex) ran the 2014 program's own noise routine, its machine code, in a CPU emulator, and it
  gave the same numbers as the Python, on 4,096 random points and on the 480 points of the two shake series.
- The rebuilt 2014 function shows the bias toward negative values that Adobe's own notice of April 2014 describes
  (next question).
- It also predicts a step between odd and even frames of the measured shake (0.61 px predicted, 0.58 px measured).

What has not been done is to run After Effects CC 12.2.1 itself. Two older versions with the old noise, CS6 11.0.4
and CS5.5 10.5, ran the test script and gave the numbers of the rebuilt 2014 function on all 33 lines. A run of CC
12.2.1 needs someone who still has such a version installed: Adobe's update installer of 2014 did not work on a Mac
with no After Effects on it. The script
[`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx) is the test, and
[`docs/VERIFY_2014.md`](docs/VERIFY_2014.md) asks for that run and gives the steps. Every step of the
reading, with short fragments of the machine code (hex, disassembly, C++ and the matching Python):
[`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md).

**Why does the version matter?** Because the same settings give different numbers in the two versions, and only the
2014 numbers match the video. The first comparison used today's After Effects and fitted at 0.57 and 0.70: the
right settings, but they explained only a third (up-down) and a half (left-right) of the motion. With the program
of January 2014 the same settings fit at 0.99 and 0.94. The 2014 program reads one number of its noise table as
unsigned where today's reads it as signed ([`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 3). Read as unsigned,
a negative number becomes a very large positive one. That changes most of the table's 4,096 directions (530 stay the
same), so the same settings give other numbers. So the video carries the mark of the older table. Adobe changed it
in CC 2014 (June 2014) and said so in advance, on 1 April 2014, in a post by Todd Kopriva on its After Effects blog:
"The implementation of the Perlin noise algorithm used by After Effects has had a long-standing bug that caused
results to be biased toward negative results, as well as causing excessive flat regions in the function's graph.
This bug has been fixed." (Perlin noise is Ken Perlin's noise function of 1985, the noise that `wiggle()` reads.)
We rebuilt the 2014 function before we knew of this notice, so the notice tests it. Over 510 common settings the
rebuilt 2014 `wiggle()` has a mean of -0.049 (65 % of the settings negative), against -0.002 for the 2026 one; at
random points of the noise neither is biased. The "flat regions" show only weakly: 1.7 % against 1.5 % of frame
steps ([`tools/check_adobe_notice.py`](tools/check_adobe_notice.py); [`docs/SOURCES.md`](docs/SOURCES.md) links the
archived notice).

**Exactly how were the settings found?** By one rule, after searches that found nothing: in each direction, the
candidate with the largest |r| among 150,000 settings of the properties that turn or scale a camera. Before that,
four searches of Position, Anchor Point and effect parameters (about 400,000 settings) gave nothing above 0.51. The
start frame 36 came out of the search; it was not put in. Every step, in order, with its result and the command
that repeats it: [`docs/METHOD.md`](docs/METHOD.md#how-the-settings-were-found-step-by-step).

**Why 12 and 13, and seeds 1 and 2?** The frequencies are what a person typed; we cannot know why. The seed of a
wiggle is the number of its layer in the timeline minus 1 (the top layer has seed 0). So the two expressions were
on the second and the third layer (for example a camera and the layer that carries it, under one other layer), or
they called `seedRandom()` with 1 and 2. The video cannot say which. The rule was measured in the 2026 program;
for the 2014 program it is read from the code, which has the same routine.

**Which frame rate?** Most likely 24 frames a second, the rate of the file, with the wiggle sampled a quarter of a
frame late. Our first search found 23.976 frames a second, with the wiggle sampled at each frame time. That was a
fault of the search: it held the sampling time fixed. The audit let the sampling time be free for each rate, fitted
it and the sizes on frames 0-119, and predicted the frame steps of frames 120-239 with nothing more fitted. 24.000
frames a second (the rate of the file), sampled 0.25 frame late, predicts them two to three times better: 0.07 and
0.11 px against 0.22 and 0.22 px (three times up-down, two times left-right). Why does 23.976 fit nearly as well?
The two rates differ by only 0.1 %. Over 240 frames, 23.976 at the frame time imitates 24 with a time shift, but
that shift changes along the clip. So the timeline most likely ran at 24 frames a second. Step 3 prints this test.
Over the whole clip the difference between the two rates grows: the two clocks drift apart by 0.001
frame for each frame. With the 24 clock the wiggles are found up to frame 1319; with the 23.976 clock they are lost
after about frame 720 ([`tools/whole_clip.py`](tools/whole_clip.py)). The tools still compute the settings at
23.976, as the search found them, so that the published numbers stay checkable.

Where does the quarter frame come from? The first texts said that the data could not tell. Since 4 December 2026 a
cause fits, on the airliner in frames 590-920: motion blur. The airliner's picture is smeared along the wiggle's
path, with the middle of the smear about a quarter of a frame after the frame time, so the airliner sits where the
wiggle is on average during the smear. Its contrails are drawn at the frame time
([`docs/CONTRAILS.md`](docs/CONTRAILS.md)). For the wing and the nose of frames 0-239 the same cause is likely, but
their own smear was not measured.

**Why is the fit not exactly 1?** The edge positions are read from a compressed video to a few hundredths of a
pixel; the left-right edge is harder to read and has one fault; and the tools compute the wiggle at 23.976 frames
a second at the frame time, where 24 with a quarter-frame shift fits better (0.997 and 0.951).

**Isn't this just classic overfitting?** No. Overfitting happens when a model has so many adjustable numbers
("knobs") that it bends to follow the random noise of the data it is tuned on. The classic example: a curve with 10
knobs can pass exactly through any 10 points, but it tells you nothing about an 11th point. An overfit model looks
better on the data it was tuned on than it really is, and it does worse on new data. Picking the luckiest of many
tries is a kind of overfitting too. Three facts show that this match is not that:

- **Almost no knobs.** The shape of a wiggle cannot be adjusted: it comes from a fixed table inside After Effects,
  the same on every computer. In each direction we only chose a few settings from lists (a frequency, a property and
  which of its two parts, a seed, a frame rate and a start frame). With those, each wiggle alone matches the 240
  measured frames at 0.98 and 0.91, with no number fitted to it at all. (The headline 0.99 and 0.94 also fit 5
  numbers in each direction, two sizes and a slow drift, to 240 frames.)
- **It works on new data.** A search that saw only frames 0-119 found the same two settings. With those settings
  fixed, frames 120-239, which the search never saw, match at 0.96 and 0.95. A test with no model of chance agrees:
  cut those 120 frames of each direction into fifteen pieces of 8 frames. Of the 1.3 x 10<sup>12</sup> orders of the
  pieces, only the real order matches the fixed wiggle this well (with ten half-second pieces, the real order is the
  only one of 3.6 million). Its one assumption is that the pieces of an unrelated motion could come in any order: the
  shake's memory is a few frames, shorter than a piece, and a calibration on made shakes with the same rhythm shows
  that the test does not overstate ([`tools/holdout_blocks.py`](tools/holdout_blocks.py)). Later in the video, with
  a clock fitted on frames 0-119 and nothing refitted after that, the same settings come out first of about 8,000
  start frames in 12 of 24 more tests (12 windows of 120 frames, each direction), up to frame 1319.
- **The choosing is counted.** Trying many settings is the one way such a match could come by luck. So we counted
  every try, generously: all our searches together tried at most about 10<sup>11</sup> candidates (a setting at one
  start frame), the best unrelated setting reached about 0.5, and luck would need about 10<sup>60</sup> tries to
  match the up-down shake ([How strong is this?](#how-strong-is-this)).

An analogy: overfitting is like filing a blank key while you try it in a lock. In the end it turns, because you
shaped it to that lock. Here nobody shaped the key. We tried ready-cut keys from a ring (Adobe's table cut them),
we counted every key on the ring, and one key turned. Then the same key turned more locks, farther along the video,
that no search had seen.

**The function takes a frequency, a seed, a property and a time. With those as free values, couldn't you get a
"match" on the shake of almost any video, by trying values until one fits?** We tested that. Every wrong setting
gets the same 240 frames and the same freedom. The right ones are not just the best: they stand at 0.98 and 0.91
where 300,000 other series reach at most 0.50 (and the same search on randomized copies of the measurement at most
0.51), they are found again from half of the frames, and each needs its frequency, its seed and its start frame
exactly. On other videos:
- With the drone video's settings, 19 other videos (real camera footage, other UFO videos, After Effects hoaxes)
  give at most 0.28 where the test can see a planted wiggle, against 0.93 and 0.83 for the drone video with the same
  rough measure.
- With the settings free (a smaller search), the best on other videos is 0.64 and 0.67, against 0.93 and 0.83.

So on this shake a search always finds some setting that fits a little, and the unrelated settings stay at about
0.5. That is not true of every video. A slow shake has few independent samples, and on it a search can find a high
correlation by chance: a post of 30 November 2026 ran our search on a slow pan of an aircraft and found 0.82 and
0.80, both at 2 Hz. What tells a match from chance is not the size of r alone. It is r against the number of
independent samples and the size of the search ([`docs/INFORMATION.md`](docs/INFORMATION.md)), and whether the same
setting holds on frames that the search did not see. Here it does: the hold-out search, which saw frames 0-119 only,
finds the same two settings, and they fit frames 120-239; and the later windows rank them first with nothing refitted.
(Corrected on 30 November 2026: this paragraph said "it does not find 0.99", which read as a rule for any video;
[`CHANGES.md`](CHANGES.md).) And the settings are not knobs
tuned to the data: two round frequencies (12 and 13), the camera's two rotations (a tilt and a pan), seeds that are
layer numbers, and a start frame, 36, that the grain test had found before. With nothing refitted, the same wiggles
are found again in later parts of the video, up to frame 1319 ([`tools/whole_clip.py`](tools/whole_clip.py)).

**Is there a simple way to see why a search cannot fake this?** Count bits. If the shake had nothing to do with the
candidates, the best of N would reach only about log2(N) bits by chance: about 41 bits in each direction for all our
searches together (about 10^11 candidates, and 4 bits for the free sign of r and the choices of the analysis). On
this shake that is a correlation of at most about 0.68, and the searches showed about 0.5. The match holds about 200
bits in each direction. Even with every candidate counted at the fewest independent samples of any frequency and
frame rate (about 90), that is 157 bits up-down and 78 left-right more than chance can give to all our searches.
(Corrected on 30 November 2026: this answer said 414 and 230 bits, 378 and 194 more; that count used one pooled
number of samples for every candidate.) Details and diagrams:
[`docs/INFORMATION.md`](docs/INFORMATION.md).

**Why "36" again?** The grain search found it first, and the shake search found it again. Within one cycle of the
noise the shake alone picks it; beyond that cycle the grain decides (see "How strong is this?"). The same AI agents
did both searches, so this is not a check by a second team. The first frame of the published video is frame 36 of
the timeline that held the wiggles. (After Effects counts the time of a wiggle from the start of the timeline, also
for a layer that starts later; that was measured. What a timeline nested in another one does was not tested.)
The two 36s are counted in different times. The wiggle reads the time of the timeline (the composition). Add Grain
counts its frames in the time of its own layer: F = floor(Animation Speed x layer time in frames) (the grain
repository's [`docs/ALGORITHM.md`](https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/ALGORITHM.md)).
So they are one offset only if the grain layer starts at frame 0 of the timeline and runs at Animation Speed 1, the
default. That condition was not tested.

**Who checked this?** See "Status" below.

## Responses to public criticism

Criticisms posted in public, quoted and linked, with the answer and the work that each one led to:
[`docs/RESPONSES.md`](docs/RESPONSES.md).

- **"Forcing AI to mimic the wiggle frequency"; "make the same test on a random video"** (pyevwry on X, 29 November
  2026, https://x.com/pyevwry/status/2127144371040506345). The frequency alone gives no match (the same
  frequencies with today's noise table: 0.57 and 0.70; at other start frames: 0.33 at most). The same test on other
  videos: done, with a new tool and a power check; with the drone's settings nothing comes near the drone video.
- **"Run his repo on just a regular reaper video, it will tell you the same"** (marklarforever on X, 29 November
  2026, https://x.com/marklarforever/status/2127153916056158631). Done on a real MQ-9 turret video (DOW-UAP-PR051)
  and five more military airborne sensor videos: chance values only. In 4 of the 6 windows of the Reaper video,
  the power check shows that the test would have found the drone's wiggles.
- **"Method Detects Periodic Motion, Not Synthetic Origin"** (WSAdvisor_ on X, 30 November 2026,
  https://x.com/WSAdvisor_/status/2127372016584114270). In short: on a slow motion, a high r by itself can come by
  chance. One test that tells a match from chance: do the same settings also fit frames that the search did not
  see? On the drone video they do; on the post's clip they do not. The post ran our search on a clip of an airliner and
  got 0.82 and 0.80. We do not dispute the number: measured in our way the clip gives 0.90 and 0.87, which is what
  chance gives to a search of this size on a slow pan. The post led to three corrections of our texts, and to one
  thing that we had not said: with the whole-frame measure on positions, the same search gives 0.88 and 0.87 on the
  drone video too, so the best r of such a search cannot tell the videos apart. A high r alone is not the evidence.
  The settings that the search finds on frames 0-119 of the clip keep nothing on its second half (-0.21 and -0.13).
  The drone's two settings, found in the same way with the whole-frame measure, give +0.98 and +0.93 on frames
  120-239, and their start frame comes first of about 8,000 start frames (the places in the noise that the test
  tries). Vibrations that we made at 12 and 13 Hz (the shake's rhythm, with no wiggle in it) give at most 0.41
  against the two fixed settings, at no particular start frame: the rhythm alone does not make the match. In the
  post's own segment of the drone video (seconds 44 to 54), the two fixed settings rank first of about 8,000 start
  frames, with the clock of 24 frames a second that was fixed on the first 10 seconds. A new tool repeats each test
  ([`tools/challenge_tests.py`](tools/challenge_tests.py)).
- **"A yes-man": the settings given to the checker, and agents steered to After Effects** (Calliagh on X, 8 December
  2026, https://x.com/Calliagh/status/2130321324815847467). Right on the facts: [`docs/VERIFY.md`](docs/VERIFY.md)
  and every other page give the settings, the author directed the work and found the 2014 installer, and every later
  agent read the claim; no check is blind. But the search is not given the settings: over 150,000 settings it returns
  the same two, with the 2014 noise (0.976 and 0.912) and with today's (0.558 and 0.672), so the installer changed no
  setting. Found on frames 0-119, they give 0.961 and 0.947 on frames 120-239. The entry proposes a blind check.

The parts of these posts about the grain are answered in the grain repository,
https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/RESPONSES.md.

## Run it on GitHub, with nothing installed

On GitHub, press **Fork** to make your own copy of this repository, open the **Actions** tab of your copy and allow
workflows there (GitHub turns them off in a new fork), then choose **verify > Run workflow**.
GitHub's machines then run every step below (about 10 minutes), compare each result with
[`docs/EXPECTED.md`](docs/EXPECTED.md), and show a table of PASS and FAIL on the run's summary page. Each push runs the quick steps
(about 2 minutes). The workflow is [`.github/workflows/verify.yml`](.github/workflows/verify.yml); it runs the same commands as
[`tools/run.sh`](tools/run.sh).

## Run it on your computer

You do not need to run anything to follow the result. These steps are for readers who want to check it on their own
computer. A successful run of `bash tools/run.sh all` ends with the comparison of step 6, which marks each check
PASS.

You need Python 3.10 or later, FFmpeg 5.1 or later (for step 2 and for the contrails tool; they use its option
`-fps_mode`), and the
packages in [`requirements.txt`](requirements.txt), in a fresh Python environment (the headless OpenCV package, which
the tools that follow the picture need, clashes with a normal `opencv-python` in the same environment). This command
makes a separate Python environment in the folder `.venv`, switches to it, and installs the packages:
`python3 -m venv .venv && . .venv/bin/activate && python3 -m pip install -r requirements.txt`. Run every command
from this folder. `bash tools/run.sh quick` runs steps 1 to 4 (about 2 minutes), `bash tools/run.sh all` runs
everything and ends with the comparison of step 6. The Python tools write only into `out/`.

**Step 1. The rebuilt `wiggle()`** (seconds). The first command compares the function with values stored in the
tool: it shows that your Python gives our numbers. The second compares our 2026 version with the values that After
Effects 2026 itself gave ([`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt)). The third tests the
rebuilt 2014 version against Adobe's notice of 1 April 2014 (a negative bias):

```bash
python3 tools/ae_wiggle.py --selftest
python3 tools/check_after_effects.py
python3 tools/check_adobe_notice.py
```

**Step 2. Measure the shake** in [`videos/drone.mp4`](videos/drone.mp4) (seconds). It writes `out/measured_shake.csv` and compares it with
the table in [`data/`](data/):

```bash
python3 tools/measure_shake.py
```

**Step 3. The fit with fixed settings** (seconds): the 2014 and the 2026 noise, the start frames of one noise
cycle, each setting changed in turn, and the frame-rate test with a free sampling time. The second command runs the
same settings over frames 0-1679, in windows of 120 frames, with the clock of 24 frames a second that the first
command fits on frames 0-119.

```bash
python3 tools/fit_wiggle.py
python3 tools/whole_clip.py
python3 tools/information.py     # the count of information (docs/INFORMATION.md; about 1 minute)
```

**Step 4. A small search, a hold-out, the hold-out block test, the planted control and seed 0** (about 1 minute).
Seed 0 is the top layer of a timeline, which the other searches leave out. Each search writes its own table in
`out/`:

```bash
python3 tools/search_wiggle.py                        # 7,500 candidates, each at the start frames of one noise cycle
python3 tools/search_wiggle.py --frames 0-119         # the search with half of the frames
python3 tools/holdout_blocks.py                       # frames 120-239 in pieces, with no model of chance (20 seconds)
python3 tools/search_wiggle.py --plant --seeds 1-40   # a known wiggle that the search must find
python3 tools/search_wiggle.py --seeds 0-0 --props all  # the top layer (seed 0), which the other searches leave out
python3 tools/test_other_video.py --drone             # the measure of the other-video test must find the wiggles here
```

**Step 5. The full searches** (about 20 minutes each on one core; the tool uses up to 4):

```bash
python3 tools/search_wiggle.py --seeds 1-200 --out out/search_full.csv
python3 tools/search_wiggle.py --seeds 1-200 --version 2026 --out out/search_full_2026.csv
python3 tools/search_wiggle.py --props position,anchor --seeds 1-300 --out out/search_position.csv
```

**Step 6. Compare.** Our numbers are in [`docs/EXPECTED.md`](docs/EXPECTED.md); to work blind, read it only after your own run.
`python3 tools/compare_expected.py out/` checks the outputs in `out/`. [`tools/run.sh`](tools/run.sh) also saves what
the tools of steps 1 to 4 print, which the comparison reads for several rows; if you typed the commands by hand,
those rows say NOT RUN. [`docs/VERIFY.md`](docs/VERIFY.md) has the claims one by one, with a check for each that does not need our tools.

**The check against After Effects itself.** [`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt) holds the values that After Effects
26.5 (2026) gave on 29 November 2026 for 39 expressions, in each of its two expression engines: positions,
rotations, scale, opacity, effect parameters, several layers, frame rates and seeds. The author made it with an
earlier version of the script [`aftereffects/dump_wiggle.jsx`](aftereffects/dump_wiggle.jsx) (a few seconds; nothing
is rendered); the published script has not been run yet ([`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md),
section 4). All 78 lines agree with the rebuilt
function to the last decimal of the file (the largest difference is 5.0e-10, for amplitudes of 1, 30 and 100).
One of the lines is the left-right setting of the video; the program's own values for it give 0.672 against the
measured shake, as the rebuilt 2026 version does. The up-down setting is not in that file: the script that made
it had that wiggle on layer 1. The script here has it on layer 2; that one change has not been run.

With After Effects 2025 or 2026 you can make the file again: File > Scripts > Run Script File. The script writes
`wiggle_dump.txt` beside itself, so After Effects must allow scripts to write files (Settings > Scripting &
Expressions > Allow Scripts to Write Files and Access Network). This checks the 2026 noise and the formula, which
the 2014 version shares. It cannot check the 2014 noise table.

`python3 tools/make_figures.py` makes the figures of this page.

**The contrails.** `python3 tools/contrail_blur.py all` (about 2 minutes; also `bash tools/run.sh contrails`) makes
the numbers and the figures of [`docs/CONTRAILS.md`](docs/CONTRAILS.md), and ends with three PASS lines. It is not part
of the comparison of step 6; our numbers for it are in [`docs/EXPECTED.md`](docs/EXPECTED.md).

## Status: who made this, and who checked it

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status: draft. No person outside the work has checked the
analysis; two readers have run one test script in old versions of After Effects (below).**

Most of the analysis, code, figures and text were produced by AI coding agents, directed by the author:

- **Claude** (Anthropic's AI model, working in the Claude Code tool) measured the shake, read the machine code of
  After Effects (a static reading; Claude ran nothing of it), wrote the Python `wiggle()` and every tool in this
  repository, ran the searches and the tests, made the figures and wrote the documents.
- **A second Claude agent** was given only the disassembly of the 2026 program and the measured table, not the
  first agent's code. It wrote its own `wiggle()` and got the same numbers to six decimals. It had seen the first
  agent's claim, so this is a replication, not a blind test. It did not see the 2014 program.
- **Claude**, in the role of a reader who had not seen the analysis, reviewed the first figure twice, then ran
  this folder from a clean copy and reviewed its texts. Its points and what changed are in [`CHANGES.md`](CHANGES.md).
- **Codex** (OpenAI's AI coding agent), as a second AI auditor after the first publication: it repeated every
  step from the published revision, measured the edges again with its own code and on a second encode, ran the
  2014 Mac and Windows noise routines in a CPU emulator, and tested the claims with new controls. It found errors
  that are now corrected: the permutation formula in [`docs/ALGORITHM.md`](docs/ALGORITHM.md), the frame rate, the coverage of the
  start-frame search, the planted control, the date of the noise change, and faults in two checkers
  ([`CHANGES.md`](CHANGES.md)). Its report and tools are in [`audit/`](audit/); the report describes the first published revision.
  It had seen the hypothesis and the results, so it is not a blind test, and it is not a person.
- **An outside replication** (pull request 4, 1 December 2026, by `jeremydmcgowan-dev`;
  [`audit/replication_20261201/`](audit/replication_20261201/README.md)): Codex agents, directed by an outside
  contributor, measured the shake again from the video with their own code, found the same two settings from frames
  0-119 alone, predicted frames 120-239 with nothing refitted, ran Adobe's 2014 routine in an emulator, and tested
  chance under their own model (none of 999 random copies was as good as the match). In its own words it is
  AI-assisted and not blind, and no independent person reviewed it. A Claude agent ran it in an isolated container
  before the merge and got the same results.
- **A second outside replication** ([issue 3](https://github.com/MickWest/MH370x-Camera-Shake/issues/3), 1 December
  2026, by Alex Boge; his repository
  [`DrestinBlack/mh370-drone-video-shake-and-edits`](https://github.com/DrestinBlack/mh370-drone-video-shake-and-edits/tree/2b3e3b00c5dd51989d4e52fa6610e037b90cb400),
  read at commit `2b3e3b0`): Claude and ChatGPT (OpenAI's AI), working separately and directed by him. It ran our quick
  suite on Linux (19 PASS, 0 FAIL; the three hour-long searches not run). With its own measurement (phase correlation
  of image patches, not edge crossings) and its own 2014 noise code, the two settings fit at r 0.84 and 0.89 (0.47 and
  0.64 with today's noise), and start frame 36 ranks first of 8,183 and of 7,554. ChatGPT measured 22 tracks of its
  own, fitted frames 0-159 and predicted frames 160-239 (held-out error 0.553 px, below its pre-set limit of 0.592 px,
  which none of 999 scrambled controls reached). Alex Boge downloaded the 2014 installer from Adobe again: the same
  SHA-256 for the installer, its archive and `BEE.dylib`. ChatGPT ran the noise routines of the Windows builds of CS6
  11.0.2 (2012) and CC 12.2.1 in an emulator: the same noise. Its agents had read our settings before they wrote their
  code, so it is a replication, not a blind test; ChatGPT's own first search, which did not include start frame 36 or
  13 Hz, did not find the settings, and the report says so. We read its documents and result files; we did not run
  its code.
- **Claude**, in two more reviewer roles, on the published revision `b8556f9` (30 November 2026): a newspaper
  reporter new to the case, and AgentAshton, a critic that argues the view of a prominent advocate that the videos are
  authentic, from that advocate's documented public positions (an AI, not the person). AgentAshton found that the wiggle goes on after
  frame 239 with the better clock, which corrected our text; [`CHANGES.md`](CHANGES.md) lists every point that
  changed.
- **Claude**, as two agents with web search and a third that assembled their reports, wrote
  [`docs/AFTER_EFFECTS_3D_2014.md`](docs/AFTER_EFFECTS_3D_2014.md) (30 November 2026); it downloaded and viewed each
  archived image before use.
- **Claude** measured the contrails against the airliner and wrote [`docs/CONTRAILS.md`](docs/CONTRAILS.md) and its
  tool (4 December 2026), after the author saw that the two do not move together. A reader, who asked not to be
  named, had proposed the explanation that the page tests: the same wiggle a quarter of a frame apart, from motion
  blur on the airliner. The reader worked with an AI model (ChatGPT); we did not check the reader's numbers. Two
  more Claude agents reviewed the first version of the page, one as a first-time reader and one against the tool's
  output; the page has their corrections ([`CHANGES.md`](CHANGES.md)).
- **Two readers** ran [`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx) in old versions of After
  Effects, both reaching us on 5 December 2026: CS6 11.0.4 (one who asked not to be named,
  [issue 5](https://github.com/MickWest/MH370x-Camera-Shake/issues/5)) and CS5.5 10.5 (Blue Gold Armory, by e-mail).
  All 33 lines of each gave the numbers of the rebuilt 2014 function. A file cannot show which program made it, and
  we did not check the versions ([`docs/VERIFY_2014.md`](docs/VERIFY_2014.md), "Status").
- **The author** asked the question (is the camera shake an After Effects effect, and can it be reproduced?),
  found the After Effects update installer of January 2014 on Adobe's own server (by the link on MacUpdate's list
  of old versions) and downloaded it when the first fit, made with today's version, explained less than half of the
  shake, ran the script in After Effects 2026 that tests the rebuilt function,
  and made the decisions recorded here.

The order of the work matters for how to read it. The settings were found with the noise of After Effects 2026,
at a fit of 0.56 and 0.67 (each wiggle alone; 0.57 and 0.70 with both). The 2014 program was read afterwards, and the fit rose to 0.99 and 0.94 with no setting
changed.

The rebuilt 2026 version agrees with After Effects 2026 itself (78 of 78 tested cases). The first comparison
matched 2 of 78: that test corrected four of our readings, the most important being that the seed is the layer
number minus 1, not the layer number ([`CHANGES.md`](CHANGES.md)). The 2014 noise table was compared with Adobe's own 2014
noise routine run in a CPU emulator (by the second AI audit). CS6 11.0.4 and CS5.5 10.5, older versions with the same
noise, ran our test script and gave the numbers of the rebuilt 2014 function on all 33 lines; CC 12.2.1, the version
of the video's time, has not been run. No person
has yet repeated the measurements by hand: the two outside replications above repeated them with their own code,
written by AI agents that their authors directed.
[`docs/VERIFY.md`](docs/VERIFY.md) asks for exactly that, and [`CONTRIBUTING.md`](CONTRIBUTING.md) says how to report it.

## Timeline

| When | What |
|---|---|
| 28 Jan 2014 | Adobe signs After Effects CC 12.2.1 (its expression library: 29 January, 05:27 GMT, 28 January in California); Adobe's download server gives its update installer the date 12 February 2014 (audit) |
| 1 Apr 2014 | Adobe's After Effects blog (Todd Kopriva) announces that the next major version fixes a long-standing bug in its Perlin noise, which "caused results to be biased toward negative results", so that `wiggle()` renders differently (archived 6 April 2014) |
| 12 Jun 2014 | "RegicideAnon" posts the drone video on YouTube |
| 18 Jun 2014 | Adobe releases After Effects CC 2014 (13.0), with the new noise |
| 7 Jan 2019 | The Wayback Machine captures the drone video (YouTube's re-encode of 2016), the copy used here |
| 28 Nov 2026 | The grain of the video is traced to Add Grain, with a frame offset of 36 (the grain repository, MH370-Noise-Generator) |
| 29 Nov 2026 | The shake is measured; `wiggle()` is read from After Effects 2026 and fits in part; the 2014 installer, downloaded that day from Adobe's server, is read and the fit is nearly complete; the rebuilt function is checked against After Effects 26.5; this repository; the second AI audit (Codex) and its corrections; the test on other videos |
| 30 Nov 2026 | Two AI reviews (a reporter role and AgentAshton); the wiggle is found up to frame 1319 with the better clock; the rebuilt 2014 function is tested against Adobe's notice |
| 1 Dec 2026 | Two outside replications with AI agents and their own code: pull request 4 (merged on 2 December) and issue 3 (Alex Boge); both find the same two settings |
| 4 Dec 2026 | The motion of the contrails against the airliner is traced to one wiggle read at two times, a quarter of a frame apart; motion blur on the airliner fits ([`docs/CONTRAILS.md`](docs/CONTRAILS.md)) |

**What is new here:** the measurement of the shake, the algorithm of `wiggle()` in two versions and the difference
between them, the settings that reproduce the shake, and tools that let anyone repeat all of it. We have not
searched for earlier descriptions of the noise table of `wiggle()`.

## Glossary

| Word | Meaning here |
|---|---|
| Frame | One image of the video (24 a second), counted from 0 |
| Expression | A line of script on one property of a layer in After Effects, which computes the property's value |
| `wiggle(freq, amp)` | The expression function that makes a value wander: about `freq` times a second, by about `amp` |
| Property | A value of a layer: its position, a rotation, a parameter of an effect. Each has a number inside the program |
| X Rotation, Y Rotation | Rotations of a camera (or a 3D layer) about the sideways and the upright axis: a tilt and a pan |
| Layer | One item of an After Effects timeline: a picture, a camera, an empty carrier. Layers are numbered from 1 at the top |
| Seed | The number that picks which stretch of the noise a wiggle uses: the layer's number minus 1 (the top layer has seed 0), or the value given to `seedRandom()` |
| `wiggle(12, ...)` | The "..." stands for the amplitude (and optional values) that the video does not give |
| Grain | Fine random noise laid over a picture, to make it look like film or a sensor |
| Machine code | The compiled form of a program, as it is stored in its files. It can be read without running the program |
| Signed, unsigned | Two ways to read the same stored number: with or without negative values |
| Variance | The square of the standard deviation: the mean squared distance of a series from its mean. "98 % of the variance" = what is left has 2 % of it |
| Noise table | The fixed list of 4,096 directions inside the program from which `wiggle()` takes its numbers |
| Timeline (composition) | The After Effects sequence in which the video was put together; it has its own frame rate and start |
| Start frame | A place in the wiggle's noise, not a frame of the video: the frame of the After Effects timeline (and so the place in the noise) that lines up with the video's first frame (36 here). A search tries every start frame of one cycle of the noise |
| r | Correlation: 1 = the same shape, 0 = no relation, -1 = the same shape upside down |
| Relative | A candidate that runs through the same stretch of the noise as the best one, or its neighbor |
| Hold-out | A test on frames that the search did not use |
| Odd-even step | A fixed difference between the mean of the odd frames and the mean of the even frames |
| Cycle of the noise | The stretch after which a wiggle repeats: 4,096 units of the noise, 4096 / freq seconds (341 s at 12 Hz). The noise is a grid of 4,096 cells, and a wiggle moves through `freq` cells a second. One cycle holds about 8,000 start frames at 12 or 13 Hz |
| Clock | The frame rate of the timeline and the time inside each frame at which the wiggle is sampled |
| Chance level | The best value that unrelated settings, or randomized copies of the measurement, reach in the same search |
| Randomized copy (scrambled phases) | A copy of the measured series with the same spectrum but its Fourier phases made random: it has the same mix of slow and fast motion and no real shape. In plain words: the same amount of motion at each speed, with the timing of each part shuffled |
| Bit | One yes-or-no answer. Here, a measure of agreement: each bit halves the chance that luck reaches it, so 10 bits is about 1 in 1,000 ("How strong is this?") |
| Independent samples | The number of values that count as separate pieces of evidence. Neighboring frames are tied together, so the 240 frames count as about 90 to 280, depending on the rhythm of the candidate |
| Robust SD | A standard deviation that a few wild values do not inflate (here 1.4826 times the median absolute deviation) |
| Perlin noise | Ken Perlin's noise function of 1985, the noise that `wiggle()` reads |
| Power check | A test of the test: the drone's wiggles are added to another video, and the test must then find them. A control without power says little |
| Phase correlation | A standard way to find how far one picture is shifted against another, from their Fourier transforms |
| CPU emulator | A program that executes the machine code of another processor, here to run one routine of After Effects without the application |
| Debug setting | A hidden switch inside a program, for its makers; not shown in the normal menus |
| Second AI audit | The audit by Codex, OpenAI's AI coding agent, of the first published revision ([`audit/`](audit/)); not a person |

## Layout

| Path | Holds |
|---|---|
| [`videos/drone.mp4`](videos/drone.mp4) | The drone video, byte for byte as archived (YouTube's 2016 re-encode of the 2014 upload) |
| [`data/measured_shake.csv`](data/measured_shake.csv) | The measured shake of frames 0-239 |
| [`docs/ALGORITHM.md`](docs/ALGORITHM.md) | `wiggle()`: the noise, the two versions, the formula, and where it is in the program |
| [`docs/METHOD.md`](docs/METHOD.md) | Each step: what is measured, what is fitted, the controls, the weak points |
| [`docs/EXPECTED.md`](docs/EXPECTED.md) | Our numbers for each step |
| [`docs/SOURCES.md`](docs/SOURCES.md) | The video and the After Effects files, with SHA-256, and where version 12.2.1 can be had |
| [`docs/VERIFY.md`](docs/VERIFY.md) | The claims one by one, and how to check each independently |
| [`docs/figures/`](docs/figures/) | The figures of this page |
| [`tools/ae_wiggle.py`](tools/ae_wiggle.py) | The rebuilt `wiggle()`, both versions, with a self-test |
| [`tools/measure_shake.py`](tools/measure_shake.py) | Step 2: the measurement |
| [`tools/fit_wiggle.py`](tools/fit_wiggle.py) | Step 3: the fit with fixed settings |
| [`tools/whole_clip.py`](tools/whole_clip.py) | Step 3: the same settings over frames 0-1679, with the clock of 24 frames a second |
| [`docs/INFORMATION.md`](docs/INFORMATION.md), [`tools/information.py`](tools/information.py) | Why a search cannot make this match: the bits that a search can buy against the bits of the match, with three figures |
| [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md), [`tools/make_versions_figure.py`](tools/make_versions_figure.py) | How the 2014 `wiggle()` was read from the machine code and rebuilt in Python, step by step, with short fragments; the 2026 check; the differences between versions; what is and is not shown |
| [`tools/check_adobe_notice.py`](tools/check_adobe_notice.py) | Step 1: the rebuilt 2014 `wiggle()` against Adobe's notice of 1 April 2014 |
| [`tools/search_wiggle.py`](tools/search_wiggle.py) | Steps 4 and 5: the search, the hold-out, the planted control |
| [`tools/holdout_blocks.py`](tools/holdout_blocks.py) | Step 4: the hold-out block test of frames 120-239, with no model of chance |
| [`tools/check_after_effects.py`](tools/check_after_effects.py), [`aftereffects/dump_wiggle.jsx`](aftereffects/dump_wiggle.jsx), [`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt) | The rebuilt function against After Effects itself: the check, the script, and the values that After Effects 26.5 gave |
| [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md), [`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx) | A request to people who still have an After Effects of 2014 or earlier installed: the steps, and a script made for old versions. `tools/check_after_effects.py FILE --version both` reads the file that it writes |
| [`tools/run.sh`](tools/run.sh), [`tools/compare_expected.py`](tools/compare_expected.py) | Run the steps into `out/`; compare with [`docs/EXPECTED.md`](docs/EXPECTED.md) |
| [`tools/make_figures.py`](tools/make_figures.py), [`tools/common.py`](tools/common.py) | The figures; shared helpers |
| [`.github/workflows/verify.yml`](.github/workflows/verify.yml) | The steps on GitHub's machines |
| [`audit/`](audit/) | The second AI audit (Codex) of the first published revision: report, tools and results |
| [`audit/replication_20261201/`](audit/replication_20261201/README.md), [`tools/replication_20261201_figure.py`](tools/replication_20261201_figure.py) | The outside replication of 1 December 2026 (pull request 4), with its own tools and results |
| [`docs/RESPONSES.md`](docs/RESPONSES.md) | Public criticisms, quoted and linked, with the answers and the work they led to |
| [`docs/STABILIZE.md`](docs/STABILIZE.md), [`tools/stabilize.py`](tools/stabilize.py), [`data/zoom_curve.csv`](data/zoom_curve.csv) | The video stabilized with the wiggle and the measured zoom: the method, the videos, the check, and the After Effects script |
| [`docs/CONTRAILS.md`](docs/CONTRAILS.md), [`tools/contrail_blur.py`](tools/contrail_blur.py) | The contrails against the airliner in frames 590-920: one wiggle read at two times, and the motion blur on the airliner; the method, the tests of other explanations, and the figures |
| [`docs/AFTER_EFFECTS_3D_2014.md`](docs/AFTER_EFFECTS_3D_2014.md), [`tools/make_3d_figures.py`](tools/make_3d_figures.py), [`docs/archived/`](docs/archived/) | What 3D graphics After Effects and its plug-ins could make in 2014, and what that means for the drone video; its figures; the archived images of 2012-2014 that it shows, with their sources and SHA-256 |
| [`tools/test_other_video.py`](tools/test_other_video.py) | The shake test on any other video, with the power check |
| [`tools/challenge_tests.py`](tools/challenge_tests.py) | The tests of entry 3 of [`docs/RESPONSES.md`](docs/RESPONSES.md): made vibrations, a hold-out on any video, a motion run backward, the fixed settings in any segment of the drone video |
| [`data/other_videos_shake.tsv`](data/other_videos_shake.tsv) | Its results on 46 windows of 19 other videos, with the source and the SHA-256 of each video copy |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/), [`CHANGES.md`](CHANGES.md) | How to challenge, replicate or improve this work; what changed |
| [`LICENSE`](LICENSE) | MIT, with the exceptions for the video and other third-party material |

After Effects is not in this repository, and no part of it is ([`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt) holds numbers that
the program computed, not a part of the program). **License:** MIT for the code, documents, figures
and data made for this repository, with exceptions ([`LICENSE`](LICENSE)): the video belongs to its maker and is included,
unchanged, as fair use for scholarship and research, so that the analysis can be repeated on the exact file;
material measured from its frames, quotations of others, third-party software and names, and the archived images in
[`docs/archived/`](docs/archived/) are excluded too.

## Independent visualizations

Pictures and videos of these results that other people made with their own tools. Each one is its maker's work, and
the link goes to the maker's own post. For each one we say what it shows and what we checked. A listing here is not a
check of the maker's method, and it does not endorse anything else that the maker says. To add one, post the link in
an issue or in the Metabunk thread ([`CONTRIBUTING.md`](CONTRIBUTING.md)).

None is listed here yet. The other two repositories have lists of their own:
[the grain](https://github.com/MickWest/MH370-Noise-Generator#independent-visualizations) and
[the clouds](https://github.com/MickWest/MH370x-Drone-Clouds#independent-visualizations).

## Credits and responses

The frame offset of 36 was found in the grain analysis (https://github.com/MickWest/MH370-Noise-Generator). The main
thread on the videos is
https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/.

If you think the video is genuine, the strongest test of this work is your own: run the steps, try the controls,
and report what fails. How to raise a challenge, report a replication or propose a change:
[`CONTRIBUTING.md`](CONTRIBUTING.md).
