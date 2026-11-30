# The camera shake in the 2014 MH370 "drone" video is After Effects' wiggle()

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status:** draft, not yet checked by an independent
person. Most of the work was done by AI agents directed by the author; who did what is in
[Status](#status-who-made-this-and-who-checked-it) below.

> **In memory of the 239 people aboard Malaysia Airlines Flight 370**, 227 passengers and 12 crew, lost on 8 March 2014
> on their way from Kuala Lumpur to Beijing. Their families have waited more than twelve years for a full answer, and
> the main wreckage has never been found.
>
> Videos that claim to show how they died, made to look like secret footage of their last moments, exploit that loss.
> They turn a real tragedy into entertainment, and sometimes into attention and money for those who make and spread
> them, and they put false stories in front of families who are still waiting for the truth. We condemn that
> exploitation, by whoever made these videos and by anyone who presents them as genuine footage of the flight. This
> repository exists to show, with evidence that anyone can check, how one of these videos was made.

## In one minute

In 2014 two videos appeared on YouTube that claimed to show the airliner MH370 being taken by three orbs. One of
them, the "drone" video (posted 12 June 2014), looks like the view of a thermal camera on a military drone. In its
first 10 seconds the drone's own wing and nose are in the picture, and the picture shakes a little, as if the
camera were vibrating.

That shake is not the motion of a camera. It is the output of **`wiggle()`**, the function that the editing
program Adobe After Effects offers to make a value wander at random; it is the usual way to add a camera shake in
that program. `wiggle()` looks random but is not: its numbers come from a fixed table inside the program, so the
same settings give the same numbers on every computer.

We measured how far the picture moves in each of the first 240 frames, rebuilt `wiggle()` from the program's
machine code, and searched 150,000 possible settings, each at the start frames of one cycle of the noise. Two
expressions fit:

| Direction of the shake | Expression | On | Seed | Fit (r) |
|---|---|---|---|---|
| Up and down | `wiggle(12, ...)` | X Rotation (a tilt) | 1 | **0.99** |
| Left and right | `wiggle(13, ...)` | Y Rotation (a pan) | 2 | **0.94** |

in a timeline of 24 frames a second (the rate of the file) in which the first frame of the video is frame 36 (1.5
seconds after the start), with the wiggle sampled about a quarter of a frame after each frame time. (Our first
search held the sampling time at the frame time and found 23.976 frames a second. An independent audit showed
that 24 with the shift predicts later frames three times better; see "Which frame rate?" below.) The "..." stands for the amplitude, which the video does not give by itself. The seed of a wiggle is the
number of its layer minus 1 (measured in the 2026 program, read in the code of the 2014 program), so seeds 1 and 2
are the second and the third layer of a timeline, or two expressions that call `seedRandom(1)` and
`seedRandom(2)`. r is a correlation: 1 means the same shape. 0.99 and 0.94 are the fit with both wiggles together (each measured edge is slanted and
takes a little of the other direction); each wiggle alone gives 0.98 and 0.91. These are the values that the
tools compute, for 23.976 at the frame time; at 24 frames a second with the quarter-frame shift they are 0.997 and
0.951. Every unrelated setting stays below 0.50; in randomized copies of the measurement the same search reached
0.51.

The rebuilt function was then compared with the program: After Effects 2026 itself gives the same numbers as our
2026 version, in 78 of 78 tested cases. The first comparison matched only 2 of 78; four of our readings of what
goes into the function were wrong and were corrected, and the function itself did not change
([`CHANGES.md`](CHANGES.md)). The 2014 version could not be run on the computers used here; its test is the video.

Two more things come with it:

- **The version of the program shows.** The numbers are those of After Effects CC 12.2.1, built in January 2014.
  The noise table of that version differs from the table of today's After Effects (2025, 2026), which fits the
  same shake at 0.57 and 0.70 only. Even a regular 0.58-pixel step between odd and even frames of the video is
  made by the 2014 table and not by today's. Adobe announced the change in April 2014: the next version fixes "a
  long-standing bug" in its Perlin noise, so that `wiggle()` renders differently. That version, CC 2014, was
  released on 18 June 2014, six days after the video was posted.
- **The same start as the grain.** The other repository on these videos,
  https://github.com/MickWest/MH370-Noise-Generator, found that the video's grain is the output of After Effects'
  Add Grain with its frame counter 36 frames ahead of the video. The shake gives the same 36, by a method that
  shares nothing with that one. The independent audit also measured that the grain it could identify stays
  nearly fixed on the screen while the scene shakes. That favors grain put on after the shake, or on a layer that
  does not shake; it does not cover every noise in the picture.

What this means: a camera shake was added to the published drone video with two `wiggle()` expressions of After
Effects' expression engine, with its noise of before CC 2014, and grain was added (the audit's measure favors
after the shake). This repository does not show who made the video or what the
picture under the shake was; and it says nothing about what happened to MH370.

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

- **Against chance.** With all settings fixed, start frame 36 is the best of the first 8,183 start frames up-down
  and of the first 7,554 left-right (one cycle of the noise); of the start frames more than 2 frames from 36, the
  best scores 0.33 and 0.29 (frame 37 scores about 0.41). It is also the best in each half of the clip taken alone.
  This is not every possible start: at 23.976 frames a second the sampled frames do not repeat exactly after one
  cycle, and a start 68 minutes later, frame 98,242, fits nearly as well (0.974 and 0.907). At exactly 24 frames a second the two wiggles repeat
 together after 98,304 frames, so start frame 98,340 gives the same shake as 36. The grain separates them: its counter fits
  at offset 36 (0.12) and not at those far starts (about 0.02; audit).
- **Against other settings.** One setting changed at a time: 12.1 Hz for 12.0 Hz drops the fit from 0.98 to 0.36;
  seed 2 for seed 1 to 0.34; 25 frames a second to 0.02. The neighbor numbers of the property, 9 and 11, give 0.95
  and 0.93. Seeds and property numbers also have exact mathematical twins (for example seeds larger by 40,960,000
  give the same numbers), so they describe a stretch of the noise more securely than they name layers. Of 150,000
  candidates (6 properties, 200 seeds, 25 frequencies, 5 frame rates, each at the start frames of one noise cycle;
  each gives two series, for its x and its y part, so 300,000 series, of which 100,000 are the unused second part
  of a one-number property; the audit also searched the third parts and found at most 0.48 and 0.47), only these
  two and their near relatives
  (the same stretch of the noise seen through a neighbor property, seed or frame rate) stand above 0.50. The
  audit ran the same full search on 15 randomized copies of the measurement (the same spectra, scrambled phases):
  the best reached 0.51, so 0.50 is not a ceiling of chance, and 0.98 and 0.91 stay far above it.
- **A hold-out.** A search that sees only frames 0-119 finds the same two settings; with them fixed, frames
  120-239 fit at 0.96 and 0.95.
- **A control that must be found.** A known wiggle of another kind, hidden in unrelated motion of the same
  strength, is found by a search of the same kind (5,000 Position candidates, which include the planted
  setting) in 9 of 10 random trials. With three times as much unrelated motion as
  wiggle it is found in 2 of 10 (audit; our first text gave one trial and called it the limit of the search).
- **Other videos.** The same test, with the same settings, on 46 windows of 19 other videos (real hand-held,
  dashcam and military sensor video, among it a real MQ-9 Reaper video, and six made-up or disputed UFO videos,
  three of them made with After Effects by their makers' own account). In 29 of those windows a power check (the
  drone's wiggles added to the video) shows that the test would have found them, and there the best of all start
  frames is at most 0.28, against 0.93 and 0.83 for the drone video with the same measure. In the 17 windows
  without power it is at most 0.32. Anyone can run the test on any video ([`docs/RESPONSES.md`](docs/RESPONSES.md)).
- **What is left.** Up-down, the two expressions explain 98 % of the variance of the shake, and 0.14 px of 0.94 px
  is left. Left-right 88 % (95 % without the measurement fault), with 0.23 px of 0.66 px left.

Nothing here is a probability that the video is fake. The method, each control and the weak points:
[`docs/METHOD.md`](docs/METHOD.md).

## What this shows, and what it does not show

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
- **A limit on the version:** the noise of After Effects before CC 2014, not today's.

It does not show:

- **Who made the video.**
- **What the picture under the shake was:** a computer-made scene, real footage, or a mix. A wiggle moves whatever
  it is applied to. Other evidence addresses the scene (the stock explosion and the pasted airliner; see the other
  repository and its Timeline).
- **A date.** The old noise was the default until CC 2014 (18 June 2014). After Effects CC 2014.2 (13.2, December
  2014) still contains it behind a debug setting (`UseBuggyWiggleMath`, off by default; audit). So the noise is
  consistent with the date of the video and does not prove it.
- **The rest of the video.** The measurement needs the drone's wing and nose, which leave the picture after about
  10 seconds. The audit's measure on the clouds ([`audit/pixels/CloudPhases.py`](audit/pixels/CloudPhases.py)) finds the 12 Hz wiggle in
  frames 240-639 (start frame 36 first of 8,183; r 0.45 against 0.34 for the next) and not in frames 640-959.
- **A run of the 2014 program.** No 2014 program was run as an application. The audit ran the noise routines of
  the Mac and the Windows build of CC 12.2.1 in a CPU emulator; both agree with the rebuilt 2014 noise.
- **The satellite video.** It was not tested here.
- **Anything about the fate of MH370.**

## Questions

**Could a real camera on a real drone shake like this?** A real shake has no reason to follow, frame by frame for
10 seconds, a table of numbers that is built into an editing program. The chance level of this comparison is a
correlation of about 0.3 to 0.5; the shake fits at 0.99 and 0.94.

**Could someone have added the shake to genuine footage?** Yes, as far as this result goes: a wiggle moves any
picture. What the result shows is that the shake of the first 10 seconds of the published video was made by
After Effects' expression engine and did not come from a camera.

**Why does the version matter?** The first comparison used today's After Effects and fitted at 0.57 and 0.70: the
right settings, but they explained only a third (up-down) and a half (left-right) of the motion. With the program
of January 2014 the same settings fit at 0.99 and 0.94. The 2014 program reads one number of its noise table as unsigned where today's reads it as signed
([`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 3). So the video carries the mark of the older table. Adobe changed it in CC 2014
(June 2014) and said so in advance.

**Why 12 and 13, and seeds 1 and 2?** The frequencies are what a person typed; we cannot know why. The seed of a
wiggle is the number of its layer in the timeline minus 1 (the top layer has seed 0). So the two expressions were
on the second and the third layer (for example a camera and the layer that carries it, under one other layer), or
they called `seedRandom()` with 1 and 2. The video cannot say which. The rule was measured in the 2026 program;
for the 2014 program it is read from the code, which has the same routine.

**Which frame rate?** Our first search found 23.976 frames a second, with the wiggle sampled at each frame time.
That was a fault of the search: it held the sampling time fixed. The audit let the sampling time be free for each
rate, fitted it and the sizes on frames 0-119, and predicted the frame steps of frames 120-239 with nothing more
fitted. 24.000 frames a second (the rate of the file), sampled 0.25 frame late, predicts them three times better:
0.07 and 0.11 px against 0.22 and 0.22 px. Over 240 frames, 23.976 at the frame time imitates 24 with a shift
that changes along the clip. So the timeline most likely ran at 24 frames a second. Step 3 prints this test. A
shift of a quarter frame can come from motion blur over the first half of each frame, or from another timing
setting; the data do not say which.

**Why is the fit not exactly 1?** The edge positions are read from a compressed video to a few hundredths of a
pixel; the left-right edge is harder to read and has one fault; and the tools compute the wiggle at 23.976 frames
a second at the frame time, where 24 with a quarter-frame shift fits better (0.997 and 0.951).

**Couldn't you find a "match" by trying enough settings?** Every wrong setting gets the same 240 frames and the
same freedom. The right ones are not just the best: they stand at 0.98 and 0.91 where 300,000 other series reach at
most 0.50 (and the same search on randomized copies of the measurement at most 0.51), they are found again from
half of the frames, and each needs its frequency, its seed and its start frame exactly.

**Why "36" again?** It is what both searches found. The first frame of the published video is frame 36 of the
timeline that held the wiggles. (After Effects counts the time of a wiggle from the start of the timeline, also
for a layer that starts later; that was measured. What a timeline nested in another one does was not tested.)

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

You need Python 3.10 or later, FFmpeg 5.1 or later (for step 2 only; the tool uses its option `-fps_mode`), and the
packages in [`requirements.txt`](requirements.txt), in a fresh Python environment (the headless OpenCV package, which
only the test for other videos needs, clashes with a normal `opencv-python` in the same environment):
`python3 -m venv .venv && . .venv/bin/activate && python3 -m pip install -r requirements.txt`. Run every command
from this folder. `bash tools/run.sh quick` runs steps 1 to 4 (about 2 minutes), `bash tools/run.sh all` runs
everything and ends with the comparison of step 6. The Python tools write only into `out/`.

**Step 1. The rebuilt `wiggle()`** (seconds). The first command compares the function with values stored in the
tool: it shows that your Python gives our numbers. The second compares our 2026 version with the values that After
Effects 2026 itself gave ([`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt)):

```bash
python3 tools/ae_wiggle.py --selftest
python3 tools/check_after_effects.py
```

**Step 2. Measure the shake** in [`videos/drone.mp4`](videos/drone.mp4) (seconds). It writes `out/measured_shake.csv` and compares it with
the table in [`data/`](data/):

```bash
python3 tools/measure_shake.py
```

**Step 3. The fit with fixed settings** (seconds): the 2014 and the 2026 noise, the start frames of one noise
cycle, each setting changed in turn, and the frame-rate test with a free sampling time.

```bash
python3 tools/fit_wiggle.py
```

**Step 4. A small search, a hold-out, the planted control and seed 0** (about 1 minute). Each command writes its
own table in `out/`:

```bash
python3 tools/search_wiggle.py                        # 7,500 candidates, each at the start frames of one noise cycle
python3 tools/search_wiggle.py --frames 0-119         # the search with half of the frames
python3 tools/search_wiggle.py --plant --seeds 1-40   # a known wiggle that the search must find
python3 tools/search_wiggle.py --seeds 0-0 --props all  # the top layer (seed 0), which the other searches leave out
```

**Step 5. The full searches** (about 20 minutes each on one core; the tool uses up to 4):

```bash
python3 tools/search_wiggle.py --seeds 1-200 --out out/search_full.csv
python3 tools/search_wiggle.py --seeds 1-200 --version 2026 --out out/search_full_2026.csv
python3 tools/search_wiggle.py --props position,anchor --seeds 1-300 --out out/search_position.csv
```

**Step 6. Compare.** Our numbers are in [`docs/EXPECTED.md`](docs/EXPECTED.md); to work blind, read it only after your own run.
`python3 tools/compare_expected.py out/` checks the outputs in `out/`. [`tools/run.sh`](tools/run.sh) also saves what steps 1
and 2 print, which the comparison needs; if you typed the commands by hand, those rows say NOT RUN. [`docs/VERIFY.md`](docs/VERIFY.md)
has the claims one by one, with a check for each that does not need our tools.

**The check against After Effects itself.** [`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt) holds the values that After Effects
26.5 (2026) gave on 29 November 2026 for 39 expressions, in each of its two expression engines: positions,
rotations, scale, opacity, effect parameters, several layers, frame rates and seeds. The author made it with the
script [`aftereffects/dump_wiggle.jsx`](aftereffects/dump_wiggle.jsx) (a few seconds; nothing is rendered). All 78 lines agree with the rebuilt
function to the last decimal of the file (the largest difference is 5.0e-10, for amplitudes of 1, 30 and 100).
One of the lines is the left-right setting of the video; the program's own values for it give 0.672 against the
measured shake, as the rebuilt 2026 version does. The up-down setting is not in that file: the script that made
it had that wiggle on layer 1. The script here has it on layer 2; that one change has not been run.

With After Effects 2025 or 2026 you can make the file again: File > Scripts > Run Script File. The script writes
`wiggle_dump.txt` beside itself, so After Effects must allow scripts to write files (Settings > Scripting &
Expressions > Allow Scripts to Write Files and Access Network). This checks the 2026 noise and the formula, which
the 2014 version shares. It cannot check the 2014 noise table.

`python3 tools/make_figures.py` makes the figures of this page.

## Status: who made this, and who checked it

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status: draft, not yet checked by an independent person.**

Most of the analysis, code, figures and text were produced by AI coding agents, directed by the author:

- **Claude** (Anthropic's AI model, working in the Claude Code tool) measured the shake, read the machine code of
  After Effects (a static reading; nothing of it was run), wrote the Python `wiggle()` and every tool in this
  repository, ran the searches and the tests, made the figures and wrote the documents.
- **A second Claude agent** was given only the disassembly of the 2026 program and the measured table, not the
  first agent's code. It wrote its own `wiggle()` and got the same numbers to six decimals. It had seen the first
  agent's claim, so this is a replication, not a blind test. It did not see the 2014 program.
- **Claude**, in the role of a reader who had not seen the analysis, reviewed the first figure twice, then ran
  this folder from a clean copy and reviewed its texts. Its points and what changed are in [`CHANGES.md`](CHANGES.md).
- **Codex** (OpenAI's AI coding agent), as an independent auditor after the first publication: it repeated every
  step from the published revision, measured the edges again with its own code and on a second encode, ran the
  2014 Mac and Windows noise routines in a CPU emulator, and tested the claims with new controls. It found errors
  that are now corrected: the permutation formula in [`docs/ALGORITHM.md`](docs/ALGORITHM.md), the frame rate, the coverage of the
  start-frame search, the planted control, the date of the noise change, and faults in two checkers
  ([`CHANGES.md`](CHANGES.md)). Its report and tools are in [`audit/`](audit/); the report describes the first published revision.
  It had seen the hypothesis and the results, so it is not a blind test.
- **The author** asked the question (is the camera shake an After Effects effect, and can it be reproduced?),
  found and supplied his After Effects installer of January 2014 when the first fit, made with today's version,
  explained less than half of the shake, ran the script in After Effects 2026 that tests the rebuilt function,
  and made the decisions recorded here.

The order of the work matters for how to read it. The settings were found with the noise of After Effects 2026,
at a fit of 0.56 and 0.67 (each wiggle alone; 0.57 and 0.70 with both). The 2014 program was read afterwards, and the fit rose to 0.99 and 0.94 with no setting
changed.

The rebuilt 2026 version agrees with After Effects 2026 itself (78 of 78 tested cases). The first comparison
matched 2 of 78: that test corrected four of our readings, the most important being that the seed is the layer
number minus 1, not the layer number ([`CHANGES.md`](CHANGES.md)). The 2014 noise table could not be compared with a running
program. No person has yet repeated the measurements with their own code.
[`docs/VERIFY.md`](docs/VERIFY.md) asks for exactly that, and [`CONTRIBUTING.md`](CONTRIBUTING.md) says how to report it.

## Timeline

| When | What |
|---|---|
| 28 Jan 2014 | Adobe builds After Effects CC 12.2.1; the installer's entry on MacUpdate is dated 14 February 2014 |
| 1 Apr 2014 | Adobe announces that the next major version fixes a long-standing bug in its Perlin noise, so that `wiggle()` renders differently (archived 6 April 2014) |
| 12 Jun 2014 | "RegicideAnon" posts the drone video on YouTube |
| 18 Jun 2014 | Adobe releases After Effects CC 2014 (13.0), with the new noise |
| 7 Jan 2019 | The Wayback Machine captures the drone video (YouTube's re-encode of 2016), the copy used here |
| 28 Nov 2026 | The grain of the video is traced to Add Grain, with a frame offset of 36 (the other repository) |
| 29 Nov 2026 | The shake is measured; `wiggle()` is read from After Effects 2026 and fits in part; the author's 2014 installer is read and the fit is nearly complete; the rebuilt function is checked against After Effects 26.5; this repository |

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
| Variance | The mean squared distance of a series from its mean. "98 % of the variance" = what is left has 2 % of it |
| Noise table | The fixed list of 4,096 directions inside the program from which `wiggle()` takes its numbers |
| Timeline (composition) | The After Effects sequence in which the video was put together; it has its own frame rate and start |
| Start frame | The frame of the timeline that the first frame of the video shows (36 here) |
| r | Correlation: 1 = the same shape, 0 = no relation, -1 = the same shape upside down |
| Relative | A candidate that runs through the same stretch of the noise as the best one, or its neighbor |
| Hold-out | A test on frames that the search did not use |
| Odd-even step | A fixed difference between the mean of the odd frames and the mean of the even frames |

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
| [`tools/search_wiggle.py`](tools/search_wiggle.py) | Steps 4 and 5: the search, the hold-out, the planted control |
| [`tools/check_after_effects.py`](tools/check_after_effects.py), [`aftereffects/dump_wiggle.jsx`](aftereffects/dump_wiggle.jsx), [`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt) | The rebuilt function against After Effects itself: the check, the script, and the values that After Effects 26.5 gave |
| [`tools/run.sh`](tools/run.sh), [`tools/compare_expected.py`](tools/compare_expected.py) | Run the steps into `out/`; compare with [`docs/EXPECTED.md`](docs/EXPECTED.md) |
| [`tools/make_figures.py`](tools/make_figures.py), [`tools/common.py`](tools/common.py) | The figures; shared helpers |
| [`.github/workflows/verify.yml`](.github/workflows/verify.yml) | The steps on GitHub's machines |
| [`audit/`](audit/) | The independent audit of the first published revision: report, tools and results |
| [`docs/RESPONSES.md`](docs/RESPONSES.md) | Public criticisms, quoted and linked, with the answers and the work they led to |
| [`tools/test_other_video.py`](tools/test_other_video.py) | The shake test on any other video, with the power check |
| [`data/other_videos_shake.tsv`](data/other_videos_shake.tsv) | Its results on 46 windows of 19 other videos, with the source and the SHA-256 of each video copy |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/), [`CHANGES.md`](CHANGES.md) | How to challenge, replicate or improve this work; what changed |
| [`LICENSE`](LICENSE) | MIT, with the exceptions for the video and other third-party material |

After Effects is not in this repository, and no part of it is ([`aftereffects/wiggle_dump.txt`](aftereffects/wiggle_dump.txt) holds numbers that
the program computed, not a part of the program). **License:** MIT for the code, documents, figures
and data made for this repository, with exceptions ([`LICENSE`](LICENSE)): the video belongs to its maker and is included,
unchanged, as fair use for scholarship and research, so that the analysis can be repeated on the exact file;
material measured from its frames, quotations of others and third-party software and names are excluded too.

## Credits and responses

The frame offset of 36 was found in the grain analysis (https://github.com/MickWest/MH370-Noise-Generator). The main
thread on the videos is
https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/.

If you think the video is genuine, the strongest test of this work is your own: run the steps, try the controls,
and report what fails. How to raise a challenge, report a replication or propose a change:
[`CONTRIBUTING.md`](CONTRIBUTING.md).
