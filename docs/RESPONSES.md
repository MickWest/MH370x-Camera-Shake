# Responses to public criticism

Each entry quotes a public post about this work, with its link and its date, and answers it with numbers and the
work that it led to. New work that a criticism led to is in this repository, so that anyone can repeat it. A
correction that a criticism leads to is also listed in [`../CHANGES.md`](../CHANGES.md). To raise a criticism here, see
[`../CONTRIBUTING.md`](../CONTRIBUTING.md).

## 1. "Forcing AI to mimic the wiggle frequency", and "a random video"

> If you don't see he's forcing AI to mimick the wiggle frequency, I don't know what to tell you.
>
> If he was sure of his noise debunk, he'd make the same test on a random video with same parameters, but he
> won't, same as @alexboge who only tested sat and drone, no random video.

pyevwry on X, 29 November 2026: https://x.com/pyevwry/status/2127144371040506345

**Two claims.** (a) The match is made by fitting the frequency. (b) Nobody ran the same test on other videos. The
second paragraph names the noise result and Alex Boge's check of it, which used the satellite and the drone video.
That is the grain result of the other repository, and the grain test on other videos is answered there:
https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/RESPONSES.md. This page answers the camera shake.

**(a) The frequency does not make the match.** The frequency is one of several settings, and the frequency alone
gives no match:

- The same frequencies and the same settings with the noise table of today's After Effects fit at 0.57 and 0.70.
  The 2014 table, in the same fit, gives 0.99 and 0.94. Only the 2014 table gives the match.
- The same frequencies and settings at the other ~8,000 start frames of one noise cycle (places in the wiggle's
  noise, not frames of the video: a start frame is the frame of the wiggle's timeline that lines up with the video's
  first frame) give at most 0.33 and 0.29 (each wiggle alone; 0.98 and 0.91 at start frame 36, apart from its two
  neighbors on each side). Within that
  cycle only start frame 36 gives the match. Far beyond it some starts fit nearly as well, and the grain of the same
  video decides: its frame offset, found first and by a different method in the other repository
  (https://github.com/MickWest/MH370-Noise-Generator), is 36, and it does not fit those far starts.
- 12.1 Hz in place of 12 Hz gives 0.36.

Nothing about the shape of the wiggle is fitted: it comes from a fixed table in Adobe's program code. For each
direction only two sizes and a slow drift are fitted, and the clock is chosen ([`METHOD.md`](METHOD.md), section 3). The settings come from a
search of 150,000 candidates, and a search on frames 0-119 alone finds the same settings, which then predict frames
120-239 (0.96 and 0.95). The rebuilt 2026 version of the function gives the values of After Effects 2026 itself in
78 of 78 tested cases. The 2014 version, which gives the match, was not run as an application. Its tests are the
video itself, the second AI audit's emulator runs of the 2014 noise routine ([`ALGORITHM.md`](ALGORITHM.md), section 6),
and Adobe's notice of 1 April 2014, which describes a negative bias that the rebuilt 2014 function has
([`ALGORITHM.md`](ALGORITHM.md), section 3).

AI agents wrote the code and the text, and the author directed them. The numbers come from running that code,
which is deterministic. GitHub's machines run it on every change, and anyone can run it ([`../README.md`](../README.md),
"Run it"). An audit by another AI agent measured the video again with its own code, and on a second encode, and
found the same match ([`../audit/Audit.md`](../audit/Audit.md)). That agent had seen the hypothesis, so it is not a blind
test and not a human review. No human has repeated the work yet.

**(b) The same test on other videos: done.** [`tools/test_other_video.py`](../tools/test_other_video.py) runs the
test of the camera shake, unchanged, on any video. It measures the frame-to-frame motion of the video (phase
correlation over 90 % of the frame). It compares that motion with the two wiggles of the drone video, with the same
settings, at every start frame of one noise cycle, and it runs the quick search of 7,500 candidate settings. The
check: on the drone video itself, this general measure finds the wiggles at start frame 36, the best of all start
frames (0.93 and 0.83; the edge measure of the main test gives 0.98 and 0.91). With `--plant` it also runs the
power check below.

**Corrected on 29 November 2026.** The first version of this page (commit `1983ab6`) gave numbers from a fault in
our tool. The tool passed each frame to OpenCV's phase correlation twice, as the second picture of one pair and then
as the first picture of the next, with no copy. OpenCV 5.0.0 multiplies its input pictures by its window and writes
the products back into the caller's arrays when the picture size needs no Fourier padding. So with OpenCV 5.0.0, in
every pair after the first, a picture with the window applied twice was compared with a picture with the window
applied once. The tool now passes copies, and OpenCV 5.0.0 and 5.1.0 give the same result. Every window was run
again; the numbers below are from that run. The conclusion stays, but two values move: the drone video gives 0.93 and 0.83 (was 0.87 and
0.75), and the highest control is 0.32 (was 0.28), in a window that has no power. See
[`../CHANGES.md`](../CHANGES.md).

**The videos and the windows.** The test used videos with camera motion from the author's other case files,
leaving out still webcams and videos shorter than 240 frames. It also used six made-up or disputed UFO videos that
the author had collected for an earlier test and, after the second post below, the military sensor videos of the
author's archive. So the set is the author's choice, not a random sample. It has 19 videos; two of them are two
different videos of one claimed sighting in Jerusalem in 2011, posted by two accounts as views from two places (not
two copies of one file). The windows of 240 frames start at evenly spaced frames, set before each run.
Every window is in the table, with the source of each video and the SHA-256 of the copy used. For three videos our
records have no link to an official file (the Senate hearing video, the Gimbal copy and the dashcam video); the
table says so. The videos themselves are not in this repository; they belong to their makers. Readers who get the
same files from the sources can repeat each row. **A critic can choose the set:** name the videos in a Challenge
issue ([`../CONTRIBUTING.md`](../CONTRIBUTING.md)), or run the tool on them and report the rows.

**The power check.** A window is a control only if the test could have found the wiggles in it. The `--plant`
option adds the drone video's two wiggles to the scene of the same frames, at the size of the drone's shake. It
keeps still the pixels that do not change, such as the text and symbols of an overlay and black borders. Then it
runs the test again. In 29 of 46 windows the test then finds the wiggles at start frame 36 on both axes. In those
windows a wiggle would have shown, so their values are real controls. In the other 17 windows the video's own
motion hides a shake of 1 px: pans and strong hand-held shake. Their median frame-to-frame motion (the larger of
the two directions, in a frame 640 px wide) is 7.3 px in the real videos, 8.5 px in the After Effects videos and
22 px in the other UFO videos, against 0.44 px in the drone video. Those windows say little.

The rule "found at start frame 36" is a weak one: in 6 of the 29 windows the planted wiggles rank first at start
frame 36 but reach r below 0.5 on one axis (for example 0.14 left-right in the Jerusalem video, frame 600). With a
strict rule, r 0.8 or more on both axes, 20 windows of 10 real videos remain (third row of the table below). The
power check plants the drone's own settings, so it measures the power of the test with fixed settings, not of the
free search.

Results (all rows: [`../data/other_videos_shake.tsv`](../data/other_videos_shake.tsv)):

| Camera shake: the same settings, best of all ~8,000 start frames | Up-down | Left-right |
|---|---|---|
| The MH370 drone video (the check) | **0.931** (at frame 36) | **0.829** (at frame 36) |
| 27 windows of 12 real videos, with power | median 0.20, highest 0.28 | median 0.20, highest 0.28 |
| 20 of them, with strict power (planted wiggles found at r 0.8 or more on both axes), 10 videos | median 0.21, highest 0.28 | median 0.21, highest 0.28 |
| 2 windows of 2 other UFO videos, with power | highest 0.20 | highest 0.19 |
| 17 windows without power (their own motion is large) | highest 0.32 | highest 0.28 |

None of the 4 windows of the three After Effects hoaxes has power: their own motion is large, so they say little.
The highest value of all, 0.32 up-down, is in a window without power, from the visual-effects studio's video.

The real videos are hand-held phone and camcorder videos (by day, at dusk and through night vision), a dashcam, a
hand-held camera on a walk, and military airborne sensor videos. Among them are a real MQ-9 Reaper turret video
(DOW-UAP-PR051) and the Navy "Gimbal" video. Of the six UFO videos, three are hoaxes whose makers say, in the title
or the description of the upload, that they used After Effects. The other three are a made-up video by a
visual-effects studio, which does not name its tools, and two videos of one claimed sighting in Jerusalem in 2011,
whose tools are not known. (Our first text called these two "two uploads of a 2011 video". They are two different
videos, 47 s and 104 s long, posted by two accounts as views from two places.)

**What the free search shows with this rough measure.** The 7,500-candidate search may choose any of its settings.
On other videos it reaches up to 0.67, with other settings each time. Its highest values come with its slowest
frequencies, 2 and 2.5 Hz: one noise cycle at 2 Hz has up to 61,440 start frames, against about 8,000 at 12 Hz, so
the slowest frequencies get the most chances. On the drone video the search finds the drone's own settings (12 and
13 Hz, seeds 1 and 2, start frame 36) at 0.93 and 0.83. So the test with the same settings separates the drone
video clearly from every other video: 0.83 and more, against 0.28 at most where the test has power (0.32 in a window
without power). The free search with this rough measure separates it less: 0.93 against at most 0.64 up-down, and
0.83 against at most 0.67 left-right, a gap of only 0.16. With the edge
measure of the main test, the free search separates it widely: 0.98 and 0.91 against a chance level near 0.5
([`METHOD.md`](METHOD.md), section 2). The free search on other videos is narrower than the search that found the
drone's settings (7,500 settings, seeds 1-10, the 2014 noise only, against 150,000 settings for each of two noise
tables). Not done yet: the full grid on the windows with power, and a planted wiggle with other settings that the
free search must find there. [`METHOD.md`](METHOD.md), section 2, lists every search that ran before the drone's
settings were chosen.

**What this shows and does not show.** It shows that the test with the drone video's settings does not find its
wiggles in videos that do not contain them, also where the power check shows that it would have found them. It
does not show that no other video contains them. A
video that someone made with the same After Effects settings would match: that is the point of the test. If you
have a video that you think matches, run the tools on it and report the result
([`../CONTRIBUTING.md`](../CONTRIBUTING.md)).

The work: the tool and the table above. The drone check of the shake tool is part of the quick steps and of the
comparison (`tools/run.sh quick`, [`EXPECTED.md`](EXPECTED.md)).

## 2. "Run his repo on just a regular reaper video"

> Micks work is hallucinating - seriously Run his repo on just a regular reaper video , it will tell you the same..
> find one that looks to be gorgon stare. The AI thinks its something else .. easy to compare .. do it?

marklarforever on X, 29 November 2026: https://x.com/marklarforever/status/2127153916056158631

**The claim:** the tests would find the same result in an ordinary video from an MQ-9 Reaper drone.

**Done, and they do not.** DOW-UAP-PR051 is an infrared video from an MQ-9 turret (2021), which the Department of
War released on 22 May 2026 (https://www.dvidshub.net/video/1007707/dow-uap-pr051-syrian-uap-instant-acceleration).
We tested 6 windows of 240 frames from it. The drone video's two wiggles give at most
0.28 at any start frame, and the free search gives at most 0.38. With the same measure, the MH370 drone video gives
0.93 and 0.83. The power check found the planted wiggles in 4 of those 6 windows, with the overlay held still: 0.98
and 0.97 to 0.99 and 0.99 in three of them, and 0.72 and 0.24 in the fourth. In the other 2 windows the turret pans,
so those windows say little. So in this Reaper video the test would have seen the drone's wiggles, and it did not
see them.

Five more military airborne sensor videos gave the same chance values: the two AARO "South Asia" videos, a video
shown at the Senate hearing of 19 April 2023, the Mexican Air Force FLIR video of 2004, and the Navy "Gimbal"
video. All rows are in the table above. The grain test on the same videos is in the other repository
(https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/RESPONSES.md).

**"Gorgon Stare".** We have no public video that is known to come from a Gorgon Stare system. The tools run on any
video, so anyone who has one can test it in a few minutes and report the result.

**"Hallucinating".** AI agents did make errors in this work, and we list them. In the days around the first
publication, [`../CHANGES.md`](../CHANGES.md) records a wrong formula in a document, a seed read one too high (the
first check against After Effects matched 2 of 78 lines), a wrong conclusion about the frame rate, a checker that
passed an empty folder, a misuse of OpenCV that changed 39 of 47 rows of the test on other videos, and a wrong limit
on where the wiggle is found (corrected on 30 November 2026). AI agents also chose the measures, the search space
and the controls, and wrote these texts.

What guards the results now:

- The numbers come from code that is deterministic and public. The measurement reads the archived video, whose
  SHA-256 each run checks.
- GitHub's machines run the quick steps on every push, and the comparison fails when a value moves beyond a small
  tolerance, when a ranking changes, when a search table has the wrong number of rows, when no check ran, or, in a
  full run, when any check did not run.
- The checks include tests that can fail: a hold-out on frames that the search did not see, a planted wiggle that
  the search must find, randomized copies of the measurement, the 2026 noise as a rival, the test on other videos
  with a power check, and a comparison with After Effects 2026 itself.
- Every correction stays listed in [`../CHANGES.md`](../CHANGES.md), and the audit and the reviews are kept.

What does not guard them yet: no person has repeated the work with their own code, and the 2014 application was not
run. A test that hallucinated a match would also find it in the Reaper video. It does not, although the power check
shows that it finds the drone's wiggles there when they are added.
