# The algorithm of wiggle()

`wiggle(freq, amp)` is an expression function of Adobe After Effects. An expression is a line of script on one
property of a layer (its position, its rotation, a parameter of an effect, ...). `wiggle(12, 3)` on a property
makes its value wander around the value it has, about 12 times a second, by about 3 units. It is the usual way to
add a camera shake in After Effects.

The function looks random, but it has no random part. Its numbers come from a noise table that is built into the
program. So the same expression on the same property of the same layer gives the same numbers on every computer.
That is why a wiggle in a video can be recognized frame by frame, once its sizes, a slow drift and the clock are
fitted ([`METHOD.md`](METHOD.md), section 3).

Everything below was found by a static reading of the compiled program: its machine code was read with standard
tools, and we ran nothing of it. It is rebuilt in [`tools/ae_wiggle.py`](../tools/ae_wiggle.py). No program file is in this
repository; [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md) shows each step of the reading with short fragments of
the machine code. Two checks came later: the 2026 version was compared with the values that After Effects 2026 itself
gives, and a second AI audit (Codex) ran the noise routine of the 2014 builds in a CPU emulator (section 6).

## 1. The noise function

**What this section shows:** how the program turns a point in space into one smooth number that looks random. A
wiggle reads these numbers one after the other along a line (section 4), so they give the shape of the shake. You can
skip the recipe below; it is here so that anyone can rebuild the function.

In one dimension the idea is simple. Each whole number gets a fixed slope, taken from a table. Between two whole
numbers, the curve blends smoothly from one slope to the next. The result is a smooth, bumpy curve that looks random,
but it is the same every time. The program does this in three dimensions: the whole numbers become the corners of a
grid of small cubes (the cells), and the slopes become directions (the gradients).

The program's noise function takes a point (x, y, z) and returns one number. It is Ken Perlin's noise of 1985
(the function known as `noise3`):

1. Add 65536 to each coordinate. The whole part, taken modulo 4096 (that is, its remainder after division by 4096),
   names a cell of a grid; the rest (0 to 1) is the place inside the cell.
2. Each of the 8 corners of the cell (a cube has 8 corners) gets a gradient: a fixed direction from a table of 4096
   directions. Which one is decided by a permutation table `p` of the numbers 0 to 4095 (the same numbers in a
   shuffled order; `p[n]` means entry number n of the table): corner (i, j, k) uses gradient number
   `p[p[i] + j] + k` (the tables are repeated, so the sums need no reduction; with them reduced: `(p[(p[i] + j) %
   4096] + k) % 4096`). This is the form of Perlin's reference code. (The first published text had a third lookup,
   `p[p[p[i] + j] + k]`, which is wrong; the tool was right. Found by the audit.)
3. For each corner: the dot product of its gradient with the vector from that corner to the point. (This is the
   "slope" of the one-dimensional picture above: the value grows as the point moves along the gradient's direction.)
4. Blend the 8 values with the weights s(t) = 3 t^2 - 2 t^3 along x, then y, then z. (To blend is to take a weighted
   average, in which a nearer corner counts more. s(t) goes smoothly from 0 at t = 0 to 1 at t = 1.)
5. Multiply the result. **The factor is 3.0 in the 2014 version and 2.4 in the 2025 and 2026 versions.**

The grid has 4096 cells in each direction, so the noise repeats after 4096 units, as a clock face repeats after 12
hours.

## 2. The two tables

**The program makes its two tables itself, with a fixed recipe that starts from a fixed number. So every copy of a
version makes the same tables, and so the same noise.** This is why the same expression gives the same numbers on
every computer, and why a rebuilt function can match the program number for number.

- **The fixed number** is `0x496347CD` in every version read. It is written in hexadecimal (base 16), the usual way
  to write numbers in machine code; in decimal it is 1,231,243,213.
- **The recipe** is a simple number generator. Each step multiplies the number (the "state") by 1103515245, adds
  12345, and keeps the remainder after division by 2^32 (about 4.29 billion). Each step gives one "draw".

The shuffle of the permutation table works like a deck of cards shuffled by written instructions that say which two
cards to swap at each step: the deck ends in the same order every time.

**Details:**

    state = 0x496347CD                                 (the same in every version read)
    next:  state = state * 1103515245 + 12345          (modulo 2^32)

- **Gradients.** For each of the 4096 entries: three draws; each gives (low 13 bits of the state) - 4096, divided
  by 4096. The three numbers are then divided by their length, so that the gradient has length 1. (The low 13 bits
  of a number are its remainder after division by 2^13 = 8192, so "(low 13 bits) - 4096" is a number from -4096 to
  4095; section 3 shows how each version reads it. A gradient of length 1 is an arrow that gives only a direction.)
- **Permutation.** Start with 0, 1, ..., 4095. For i from 4095 down to 1: one draw; j = low 12 bits; swap entries i
  and j. The generator goes on from where the gradients left it. (The low 12 bits are the remainder after division by
  2^12 = 4096: a number from 0 to 4095.)
- Both tables are then repeated once (plus two entries), so that the sums in step 2 above stay inside them.

## 3. The difference between the versions

**In short: when the 2014 version makes its gradient table, it reads a negative number as a very large positive one,
so none of its gradient numbers is negative.** (The factor of section 1, step 5, differs too: 3.0 against 2.4.) Adobe
announced a fix of a "long-standing bug" in its noise on 1 April 2014 (below), and the fixed noise came with CC 2014
(13.0, 18 June 2014; section 7). This is how the shake shows the version: only the old table gives the match (the
[README](../README.md)).

"(low 13 bits) - 4096" is a number from -4096 to 4095.

- In **After Effects 2025 and 2026** it is used as a signed number. The gradient numbers are spread from -1 to 1,
  as Perlin's noise intends.
- In **After Effects CC 12.2.1 (January 2014)** it is read as an unsigned 32-bit number. A negative value then
  becomes a very large one (about 4.29 billion, or 1,048,575 after the division by 4096). When the gradient is
  made unit length, a large number becomes 1, 0.707 or 0.577 (if one, two or three of the three are large), and
  the other numbers of that gradient become almost 0. No gradient number is negative.

In plain words: the program stores the number in 32 bits (binary digits). The same 32 bits can be read in two ways:
signed (with negative values) or unsigned (without them). For example, -4096 is stored with the same bits as
4,294,963,200 (2^32 - 4096). Divided by 4096 that is 1,048,575, where the 2026 version gets -1. An arrow with one
huge part points along that one axis, so that part becomes 1. With two huge parts (and they are nearly equal), each
becomes 1/√2 = 0.707; with three, each becomes 1/√3 = 0.577.

Of the 4096 gradients, 530 are the same in both versions (those with no negative number). The permutation
table is the same. One more step differs: the last factor of the noise is 3.0 in 2014 and 2.4 in 2026
([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 5.3, difference b), which changes only the size of the
noise. So the two versions give different noise at the same point, and the difference of shape comes from the
gradients.

One effect of the 2014 table can be seen with the eye: its gradients do not average to zero (their mean is about
0.43, 0.45, 0.44). The mean of the noise then depends on the place inside a cell. If a wiggle moves by exactly
half a cell from one frame to the next (12 Hz at about 24 frames a second), the even frames always sit at one
place of a cell and the odd frames at another, and the two sets of frames have different means: an odd-even step.
The 2026 noise has no such step.

**Adobe's notice.** On 1 April 2014, a post by Todd Kopriva on Adobe's After Effects blog announced the fix: "The
implementation of the Perlin noise algorithm used by After Effects has had a long-standing bug that caused results
to be biased toward negative results, as well as causing excessive flat regions in the function's graph. This bug
has been fixed." ([`SOURCES.md`](SOURCES.md) links the archived copy.) We rebuilt the 2014 version before we knew of
the notice, so the notice tests it. [`tools/check_adobe_notice.py`](../tools/check_adobe_notice.py) computes both
versions over 510 common settings (9 property numbers with all their parts, seeds 0 to 9, and frequencies of 2, 5
and 12 Hz; 2 minutes each at 24 frames a second):

| | Mean | Settings with a negative mean | Time below 0 | Standard deviation | Flat frame steps |
|---|---|---|---|---|---|
| 2014 version | -0.049 | 65 % | 56 % | 0.372 | 1.7 % |
| 2026 version | -0.002 | 57 % | 50 % | 0.442 | 1.5 % |

**The headline:** the mean of the 2014 noise is -0.049, against -0.002 for the 2026 noise, and the 2014 noise is
below 0 for 56 % of the time, against 50 %. The columns: "Mean" is the average value; "Time below 0" is the share of
the time with a negative value; "Standard deviation" is the spread; "Flat frame steps" is the share of the steps from
one frame to the next that are almost zero (defined below).

So along the paths that `wiggle()` uses, the 2014 version is biased toward negative values, as the notice says,
and its spread is 16 % smaller. The "flat regions" show only weakly (a flat step here is one smaller than 2 % of
one unit for each cycle of the wiggle: at 12 Hz and 24 frames a second, a step smaller than 0.01). At 200,000
random points neither noise is biased (means -0.001 and +0.001), so the bias comes with the points that `wiggle()`
uses, not with the noise as a whole. The result is for these 510 settings; other settings can give other means.

## 4. From the expression to the noise point

**What this section shows:** how `wiggle()` chooses where to read the noise. The noise fills a 3D space (section 1),
and the expression reads it along a straight line. The property (and its part) and the seed fix where the line is;
the time moves the reading point along the line, `freq` cells each second. So a given layer and property always read
the same line, and a layer with another seed reads another line.

For the video, four inputs matter: the property (X Rotation and Y Rotation, numbers 10 and 11 below), the seed (1 and
2), the frequency (12 and 13 Hz), and the time, which the start frame and the clock (the frame rate) set.

`wiggle(freq, amp, octaves = 1, amp_mult = 0.5, t = time)` on a property, for part i of the property (0 for a
property with one number; 0, 1, 2 for the x, y, z parts of a position). In the formulas, i is that part, S is the
seed, P is the property's number, and t is the time; the list below the formulas explains each:

    a = P / 7.3923 + 0.17312
    b = i / 2.5271 + S * 0.3373 + 0.47512
    c = freq * (t + 0.761234) + S * 0.5123

    point = (c, b, a) for i = 0;  (a, c, b) for i = 1;  (a, b, c) for i = 2
    value of part i = its value without the expression + amp * noise(point)

**A worked example:** the up-down wiggle of the video at its start frame, with amplitude 1 (the video's amplitude is
not known). This is `wiggle(12, 1)` on X Rotation (P = 10; one number, so i = 0) with seed 1 (S = 1), at frame 36 of
a 23.976 timeline, so t = 36 / 23.976 = 1.5015 s. Then a = 1.526, b = 0.812 and c = 27.665, and the point is
(c, b, a) = (27.665, 0.812, 1.526). The 2014 noise there is +0.629230, so the wiggle adds 0.629 to the rotation
([`EXPECTED.md`](EXPECTED.md), step 1). One frame later, t grows by 1 / 23.976 s, and c grows by 0.5005: about half
a cell for each frame. Only c changes; a and b stay the same in every frame.

- **t** is the time of the composition in seconds, also for a layer that starts later. So the wiggle moves along
  the noise at `freq` cells a second. A frame of a 23.976 composition lasts 1 / 23.976 s. Before this, the program
  rounds t to the layer's time scale and keeps it within -10,800 to +10,800 s (read in the 2014 code; in 2026 this
  step is a call to another routine of the program, `BEE_FpLongToTime`). For whole frames of the usual frame rates
  this changes nothing ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 2).
- **S, the seed,** is the number of the layer in its composition minus 1: After Effects shows the top layer as
  layer 1, and its seed is 0. If the expression calls `seedRandom(n)`, the seed is n.
- **P** is a number that the program gives the property: Position 3, Scale 4, Rotation (Z) 5, Opacity 6,
  X Rotation 10, Y Rotation 11, Zoom (of a camera) 12, Orientation 28. A parameter of an effect gets
  639 + 128 x (place of the effect on the layer, counted from 0) + (place of the parameter in the effect, counted
  from 1). Other properties get a sum over the letters of their internal names; Anchor Point is one of them in
  2026, and has the number 2 in the 2014 code. So a wiggle on Anchor Point reads another line in 2014 than in 2026.
  This does not touch the video: its wiggles are on X and Y Rotation, which have the numbers 10 and 11 in both
  versions ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 5.3).
- **A 2D layer** uses the first two parts of a property only. **Opacity** is kept inside 0 to 100 after the wiggle
  is added.
- **Octaves:** for each more octave, `amp` is multiplied by `amp_mult`, c is doubled (only c), and the noise is
  added again. The number of octaves is the smallest whole number not below `octaves`. The program adds nothing
  for `octaves` of 0 or less and uses at most 10 (read by the audit); the rebuilt function accepts only values
  above 0 and up to 10. The video uses one octave.

These seven constants are the same in the 2014 and the 2026 version, and so are the property numbers, except Anchor
Point (above). The rule for the parameters of an effect was measured in the 2026 version only.

**The noise repeats** after 4096 units of c, that is after 4096 / freq seconds: 341 seconds at 12 Hz. One such
stretch holds every value that a wiggle with given settings can ever take.

## 5. Where this is in the program

**For experts.** You do not need this section to follow the result. It is for a reader who has one of these
programs and wants to check our reading of its machine code. The table names the program file and the routines
(functions) in it; the list below says what each routine must contain. Two words in the list: a *mask* keeps only the
low bits of a number (the mask 4095 keeps the low 12 bits, the same as the remainder after division by 4096: the
"modulo 4096" of section 1 and the "low 12 bits" of section 2; the mask 8191 keeps the low 13 bits of section 2), and
a *register* is a storage place inside the processor.

| Version | File | Functions (their names are in the file) |
|---|---|---|
| After Effects CC 12.2.1, signed by Adobe on 29 January 2014 at 05:27 GMT (28 January in California), Mac, 64-bit Intel | `BEE.dylib`, 7,978,448 bytes | `BEEp_Noise3` (the tables are made at its first call), `BEEp_CPropertyDispatcher::wiggle`, `BEEp_StreamIDPathToSeed`, `BEE_LayerIndex` |
| After Effects 2025 (25.6.6) and 2026 (26.5.0), Mac, Apple silicon | `BEE.dylib`, 31,373,056 and 23,027,952 bytes | `BEEp_Noise3`, the start-up code of `BEE_Eval.cpp` (the tables), `wiggle` for each of the two expression engines, `BEEp_StreamIDPathToSeed`, `BEE_LayerIndex` |

SHA-256 of the three files: [`SOURCES.md`](SOURCES.md). The 2014 file came from Adobe's own update installer for CC 12.2.1,
which holds the whole application. If you have one of these versions, you can check the reading:

- The function names can be listed with the system tool `nm`.
- In `BEEp_Noise3`: the mask 4095 on each coordinate, the constant 65536, and at the end the factor 3.0 (2014) or
  2.4 (2026).
- In the table code: the multiplier 1103515245, the increment 12345, the masks 8191 and 4095, and the start value
  0x496347CD in the data of the file.
- In the 2014 file, the three gradient numbers are converted to floating point from a 64-bit register that was
  just written as a 32-bit value (the way a compiler converts an unsigned 32-bit number). In the 2026 file the
  same step is a signed conversion.
- In `wiggle`: the seven constants of section 4, as double-precision numbers.
- In `BEE_LayerIndex`, which gives `wiggle` its seed: the place of the layer in the list of layers, counted from 0.

## 6. The checks against Adobe's own code (29 November 2026)

**What was tested, in short:**

- **The 2026 version: the whole function, against the running program.** After Effects 2026 itself computed the
  values, and the rebuilt function predicts all 78 lines.
- **The 2014 version: the noise, from Adobe's own 2014 machine code.** The table, the factor 3.0 and the noise
  function ran in an emulator, and they agree with the rebuilt 2014 noise. The step from a property, a layer and a
  time to a noise point (section 4) was not run in CC 12.2.1; it is read from the 2014 code.
- **Two older versions with the old noise: the whole function, against the running program (5 December 2026).**
  After Effects CS6 11.0.4 and CS5.5 10.5 ran [`aftereffects/verify_wiggle.jsx`](../aftereffects/verify_wiggle.jsx),
  and all 33 lines of each gave the numbers of the rebuilt 2014 function, also Anchor Point as property number 2
  ([`VERIFY_2014.md`](VERIFY_2014.md), "Status").

An earlier version of [`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx) was run in After Effects 26.5 (2026); the published script
has not been run yet ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 4). It puts `wiggle()` on 39 properties (positions,
rotations, scale, opacity, anchor point, effect parameters; several layers, frame rates and seeds; 2D layers, a 3D
layer, a camera) and writes the values that the program computes, for each of its two expression engines:
[`aftereffects/wiggle_dump.txt`](../aftereffects/wiggle_dump.txt). [`tools/check_after_effects.py`](../tools/check_after_effects.py) predicts each line with the rebuilt 2026
version. **All 78 lines agree; the largest difference is 5.0e-10** (the file has 9 decimals), each line at its
first reading. The file was made by the earlier version of the script. The script in this repository differs from it
in one place: its "rig" comp has the two wiggles of the video on layers 2 and 3. The script in this repository, with
that change, has not been run.

The first comparison matched only 2 lines. The noise function and the formula were right; four readings of what
goes into the formula were wrong, and the program's own values corrected them:

- **The seed is the layer number minus 1.** We had read it as the layer number. The routine that gives the seed
  counts the layers from 0; the 2014 code has the same routine.
- **A 2D layer** leaves the third part of a property alone.
- **Opacity** is kept inside 0 to 100 (and an Orientation inside one full turn).
- **A frame of a 23.976 composition lasts 1 / 23.976 s.** The program reports that rate as 23.975998. (The tools
  of steps 3 to 5 use 24000/1001 frames a second for "23.976". The two differ by one part in a million. That moves
  the values of [`EXPECTED.md`](EXPECTED.md), step 1, by up to 0.00005, so since 5 December 2026 that step, the
  self-test of `tools/ae_wiggle.py` and `aftereffects/verify_wiggle.jsx` use 1 / 23.976 s. In the fits of the 240
  frames it does not change the r of start frame 36 in the third decimal. The difference grows with the frame
  number: start frame 98,242, 68 minutes later on the timeline, gives r 0.974 and 0.907 with 24000/1001 and 0.952
  and 0.877 with 1 / 23.976.)

It also settled four things that the code alone had left open: t is the time of the composition, also for a layer
that starts later; `seedRandom(n)` makes the seed n; the effect is counted from 0 and its parameter from 1; and
both expression engines give the same values.

**The 2014 noise, run in an emulator (the second AI audit, after the first publication).** A CPU emulator is a
program that executes another processor's machine code. So it runs Adobe's own machine code, from the program files,
without the application: the numbers come from Adobe's code, not from our rebuild. Codex, a second AI agent, ran the
noise routines of the Mac and the Windows build of CC 12.2.1 in one, in a Linux container, on 4,096 random points and
on the 480 points of the two shake series. Both agree with the rebuilt 2014 noise; the 2026 table, as a control, does
not (RMS error 0.742 on the random points; the RMS error is the typical size of the differences, and full agreement
gives 0). No Adobe application was run, and no Adobe file is in this repository; the audit's
scripts read them from the reader's own copy ([`audit/Audit.md`](../audit/Audit.md), "What actually runs in the
historical software"). This is evidence for the 2014 table, the factor 3.0 and the noise function, from Adobe's own
code. It does not test the step from a property, a layer and a time to a noise point (section 4): for CC 12.2.1 that
step is read from the code. It was measured in the 2026 program, and in CS6 and CS5.5, which have the old noise.

## 7. What is not known

**In short:** two things are not yet tested. First, `wiggle()` has two parts. One part chooses where to read the
noise, from the property, the layer and the time. The other part is the noise itself. For CC 12.2.1, the noise was
run from Adobe's own code (section 6), but the first part was only read in the code; in CS6 and CS5.5, older versions
with the same noise, the whole function was run and matched. Second, later versions kept the
old noise behind a hidden setting, until at least 2021. A user who knew its name could probably turn it on, but
that was not tested.

**Neither can change the match.** The match is between the video and the numbers of Adobe's own 2014 noise routine.
The audit ran that routine at the 480 points of the two shake series, and its numbers fit the video at r 0.99 and
0.94 ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 6.3). The worst case of each point is given
below. It changes a name or a date limit, not the match.

- **The 2014 version in the running application.** After Effects CC 12.2.1 was not run as an application. Its
  noise ran in an emulator (section 6). The step from a property, a layer and a time to a noise point, and the seed
  routine, are read from the 2014 code. The same step was measured in the 2026 program, and in CS6 11.0.4 and CS5.5
  10.5, which have the old noise: all 33 lines of each matched the rebuilt 2014 function. The 2014 code has the same
  seven constants and the same seed routine (sections 4 and 6). The test is a run of the 2014 application with
  [`aftereffects/verify_wiggle.jsx`](../aftereffects/verify_wiggle.jsx), a script made for old versions. We ask
  anyone who still has such a version installed to make that run: [`VERIFY_2014.md`](VERIFY_2014.md) has the
  steps. Adobe's update installers of that time do not help on a computer without the program: the author tried
  one, and it did not work.

  **The worst case** is that the 2014 step differs from our reading. The match stays, because the numbers at the
  480 points are Adobe's own. What can change is what we say made them: which property, which layer and which start
  frame, and that the function is `wiggle()` and not one of the five other functions that use the same noise. The
  start frame also ties the shake to the video's grain (the [README](../README.md)), so that tie rests on this step
  too. The first reading of the 2026 code had four errors of this kind, in what goes into the formula, and none in
  the noise or in the formula (section 6). Details: [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), sections
  2.8, 6.1 and 6.5.
- **When the noise changed.** Adobe announced on 1 April 2014 that the next major version fixes "a long-standing
  bug" in its Perlin noise (section 3), and that `wiggle()` renders differently. That version, CC 2014 (13.0), was released on
  18 June 2014. CC 2014.2 (13.2, December 2014) contains both noises; the old one is chosen by a debug setting
  (a hidden switch for the program's makers), `UseBuggyWiggleMath`, which is off by default (found by the second AI
  audit).

  The switch is not in the normal menus. It is one of the program's debug settings, and After Effects keeps those
  in a text file in the user's settings folder. In the author's folders, the files of versions 15.1 to 17.6 list the
  switch, switched off; the last of them was changed in February 2021. The files from 17.7 on do not list it. The
  versions 25.6.6 and 26.5.0, which are installed there, do not have it: their noise code has no choice in it. So a
  user who knew the name could probably switch the old noise on until at least early 2021. That was not tested,
  because no version with the switch was run ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 5.5).
  [`VERIFY_2014.md`](VERIFY_2014.md) gives the steps of that test, for anyone with a version from 13.0 to 17.6.

  **The worst case** is that a user could, and that is the probable case. Then the old noise does not show that a
  file was made before June 2014. This page and the [README](../README.md) ("What this shows, and what it does not
  show") already take that case: the old noise is consistent with the date of the video, but does not prove it. The
  match does not use the date.
- **The other random functions** (`random()`, `gaussRandom()`) are not part of this page, which describes `wiggle()`
  only.
