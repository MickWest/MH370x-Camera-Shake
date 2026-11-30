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

The program's noise function takes a point (x, y, z) and returns one number. It is Ken Perlin's noise of 1985
(the function known as `noise3`):

1. Add 65536 to each coordinate. The whole part, taken modulo 4096, names a cell of a grid; the rest (0 to 1) is
   the place inside the cell.
2. Each of the 8 corners of the cell gets a gradient: a fixed direction from a table of 4096 directions. Which one
   is decided by a permutation table `p` of the numbers 0 to 4095: corner (i, j, k) uses gradient number
   `p[p[i] + j] + k` (the tables are repeated, so the sums need no reduction; with them reduced: `(p[(p[i] + j) %
   4096] + k) % 4096`). This is the form of Perlin's reference code. (The first published text had a third lookup,
   `p[p[p[i] + j] + k]`, which is wrong; the tool was right. Found by the audit.)
3. For each corner: the dot product of its gradient with the vector from that corner to the point.
4. Blend the 8 values with the weights s(t) = 3 t^2 - 2 t^3 along x, then y, then z.
5. Multiply the result. **The factor is 3.0 in the 2014 version and 2.4 in the 2025 and 2026 versions.**

The grid has 4096 cells in each direction, so the noise repeats after 4096 units.

## 2. The two tables

Both tables are made by the program itself, with a simple generator that starts from a fixed number:

    state = 0x496347CD                                 (the same in every version read)
    next:  state = state * 1103515245 + 12345          (modulo 2^32)

- **Gradients.** For each of the 4096 entries: three draws; each gives (low 13 bits of the state) - 4096, divided
  by 4096. The three numbers are then divided by their length, so that the gradient has length 1.
- **Permutation.** Start with 0, 1, ..., 4095. For i from 4095 down to 1: one draw; j = low 12 bits; swap entries i
  and j. The generator goes on from where the gradients left it.
- Both tables are then repeated once (plus two entries), so that the sums in step 2 above stay inside them.

## 3. The difference between the versions

"(low 13 bits) - 4096" is a number from -4096 to 4095.

- In **After Effects 2025 and 2026** it is used as a signed number. The gradient numbers are spread from -1 to 1,
  as Perlin's noise intends.
- In **After Effects CC 12.2.1 (January 2014)** it is read as an unsigned 32-bit number. A negative value then
  becomes a very large one (about 4.29 billion, or 1,048,575 after the division by 4096). When the gradient is
  made unit length, a large number becomes 1, 0.707 or 0.577 (if one, two or three of the three are large), and
  the other numbers of that gradient become almost 0. No gradient number is negative.

Of the 4096 gradients, 530 are the same in both versions (those with three positive numbers). The permutation
table is the same. So the two versions give different noise at the same point, although every other step is
the same.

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

So along the paths that `wiggle()` uses, the 2014 version is biased toward negative values, as the notice says,
and its spread is 16 % smaller. The "flat regions" show only weakly (a flat step here is one smaller than 2 % of
one unit for each cycle of the wiggle). At 200,000 random points neither noise is biased (means -0.001 and
+0.001), so the bias comes with the points that `wiggle()` uses, not with the noise as a whole. The result is for
these 510 settings; other settings can give other means.

## 4. From the expression to the noise point

`wiggle(freq, amp, octaves = 1, amp_mult = 0.5, t = time)` on a property, for part i of the property (0 for a
property with one number; 0, 1, 2 for the x, y, z parts of a position):

    a = P / 7.3923 + 0.17312
    b = i / 2.5271 + S * 0.3373 + 0.47512
    c = freq * (t + 0.761234) + S * 0.5123

    point = (c, b, a) for i = 0;  (a, c, b) for i = 1;  (a, b, c) for i = 2
    value of part i = its value without the expression + amp * noise(point)

- **t** is the time of the composition in seconds, also for a layer that starts later. So the wiggle moves along
  the noise at `freq` cells a second. A frame of a 23.976 composition lasts 1 / 23.976 s. Before this, the program
  rounds t to the layer's time scale and keeps it within -10,800 to +10,800 s (read in the 2014 code; in 2026 it is
  a call of `BEE_FpLongToTime`). For whole frames of the usual frame rates this changes nothing
  ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 2).
- **S, the seed,** is the number of the layer in its composition minus 1: After Effects shows the top layer as
  layer 1, and its seed is 0. If the expression calls `seedRandom(n)`, the seed is n.
- **P** is a number that the program gives the property: Position 3, Scale 4, Rotation (Z) 5, Opacity 6,
  X Rotation 10, Y Rotation 11, Zoom (of a camera) 12, Orientation 28. A parameter of an effect gets
  639 + 128 x (place of the effect on the layer, counted from 0) + (place of the parameter in the effect, counted
  from 1). Other properties get a sum over the letters of their internal names; Anchor Point is one of them in
  2026, and has the number 2 in the 2014 code.
- **A 2D layer** uses the first two parts of a property only. **Opacity** is kept inside 0 to 100 after the wiggle
  is added.
- **Octaves:** for each more octave, `amp` is multiplied by `amp_mult`, c is doubled (only c), and the noise is
  added again. The number of octaves is the smallest whole number not below `octaves`. The program adds nothing
  for `octaves` of 0 or less and uses at most 10 (read by the audit); the rebuilt function accepts only values
  above 0 and up to 10. The video uses one octave.

These seven constants and the property numbers are the same in the 2014 and the 2026 version.

**The noise repeats** after 4096 units of c, that is after 4096 / freq seconds: 341 seconds at 12 Hz. One such
stretch holds every value that a wiggle with given settings can ever take.

## 5. Where this is in the program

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

An earlier version of [`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx) was run in After Effects 26.5 (2026); the published script
has not been run yet ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 4). It puts `wiggle()` on 39 properties (positions,
rotations, scale, opacity, anchor point, effect parameters; several layers, frame rates and seeds; 2D layers, a 3D
layer, a camera) and writes the values that the program computes, for each of its two expression engines:
[`aftereffects/wiggle_dump.txt`](../aftereffects/wiggle_dump.txt). [`tools/check_after_effects.py`](../tools/check_after_effects.py) predicts each line with the rebuilt 2026
version. **All 78 lines agree; the largest difference is 5.0e-10** (the file has 9 decimals), each line at its
first reading. The script in this repository differs in one place from the one that made the file: its "rig"
comp has the two wiggles of the video on layers 2 and 3. That change has not been run.

The first comparison matched only 2 lines. The noise function and the formula were right; four readings of what
goes into the formula were wrong, and the program's own values corrected them:

- **The seed is the layer number minus 1.** We had read it as the layer number. The routine that gives the seed
  counts the layers from 0; the 2014 code has the same routine.
- **A 2D layer** leaves the third part of a property alone.
- **Opacity** is kept inside 0 to 100 (and an Orientation inside one full turn).
- **A frame of a 23.976 composition lasts 1 / 23.976 s.** The program reports that rate as 23.975998. (The tools
  of steps 3 to 5 use 24000/1001 frames a second for "23.976". The two differ by one part in a million, which no
  result here can see.)

It also settled four things that the code alone had left open: t is the time of the composition, also for a layer
that starts later; `seedRandom(n)` makes the seed n; the effect is counted from 0 and its parameter from 1; and
both expression engines give the same values.

**The 2014 noise, run in an emulator (the second AI audit, after the first publication).** A CPU emulator is a
program that executes another processor's machine code. Codex, a second AI agent, ran the noise routines of the Mac
and the Windows build of CC 12.2.1 in one, in a Linux container, on 4,096 random points and on the 480 points of the
two shake series. Both agree with the rebuilt 2014 noise; the 2026 table, as a control, does not (RMS error 0.742 on
the random points). No Adobe application was run, and no Adobe file is in this repository; the audit's
scripts read them from the reader's own copy ([`audit/Audit.md`](../audit/Audit.md), "What actually runs in the
historical software"). This is evidence for the 2014 table, the factor 3.0 and the noise function, from Adobe's own
code. It does not test the step from a property, a layer and a time to a noise point (section 4): for 2014 that step
is read from the code, and it was measured in the 2026 program.

## 7. What is not known

- **The 2014 version in the running application.** After Effects CC 12.2.1 was not run as an application. Its
  noise ran in an emulator (section 6). The step from a property, a layer and a time to a noise point, and the seed
  routine, are read from the 2014 code only. The test is a run of the 2014 application with
  [`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx) ([`VERIFY.md`](VERIFY.md)); the installer is on
  Adobe's own server ([`SOURCES.md`](SOURCES.md)).
- **When the noise changed.** Adobe announced on 1 April 2014 that the next major version fixes "a long-standing
  bug" in its Perlin noise (section 3), and that `wiggle()` renders differently. That version, CC 2014 (13.0), was released on
  18 June 2014. CC 2014.2 (13.2, December 2014) contains both noises; the old one is chosen by a debug setting,
  `UseBuggyWiggleMath`, which is off by default (audit). Whether a user could set it in the normal interface was
  not established.
- **The other random functions** (`random()`, `gaussRandom()`) are not part of this.
