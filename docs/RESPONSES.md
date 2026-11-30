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
- The same frequencies and settings at the other ~8,000 start frames of one noise cycle give at most 0.33 and 0.29
  (each wiggle alone; 0.98 and 0.91 at start frame 36). Only start frame 36 gives the match. The grain of the same
  video has its frame offset at 36 too, found by a different method in the other repository
  (https://github.com/MickWest/MH370-Noise-Generator).
- 12.1 Hz in place of 12 Hz gives 0.36.

Nothing about the shape of the wiggle is fitted: it comes from a fixed table in Adobe's program code. For each
direction only two sizes and a slow drift are fitted ([`METHOD.md`](METHOD.md), section 3). The settings come from a
search of 150,000 candidates, and a search on frames 0-119 alone finds the same settings, which then predict frames
120-239 (0.96 and 0.95). The rebuilt 2026 version of the function gives the values of After Effects 2026 itself in
78 of 78 tested cases. The 2014 version, which gives the match, could not be run as a program. Its tests are the
video itself and the audit's emulator runs of the 2014 noise routine ([`ALGORITHM.md`](ALGORITHM.md), section 7).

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
author's archive. The windows of 240 frames start at evenly spaced frames, set before each run. Every window is in the
table, with the source of each video and the SHA-256 of the copy used. The videos themselves are not in this
repository; they belong to their makers. Readers who get the same files from the sources can repeat each row.

**The power check.** A window is a control only if the test could have found the wiggles in it. The `--plant`
option adds the drone video's two wiggles to the scene of the same frames, at the size of the drone's shake. It
keeps still the pixels that do not change, such as the text and symbols of an overlay and black borders. Then it
runs the test again. In 29 of 46 windows the test then finds the wiggles at start frame 36 on both axes. In those
windows a wiggle would have shown, so their values are real controls. In the other 17 windows the video's own
motion hides a shake of 1 px: pans and strong hand-held shake. Their median frame-to-frame motion (the larger of
the two directions, in a frame 640 px wide) is 7.3 px in the real videos, 8.5 px in the After Effects videos and
22 px in the other UFO videos, against 0.44 px in the drone video. Those windows say little.

Results (all rows: [`../data/other_videos_shake.tsv`](../data/other_videos_shake.tsv)):

| Camera shake: the same settings, best of all ~8,000 start frames | Up-down | Left-right |
|---|---|---|
| The MH370 drone video (the check) | **0.931** (at frame 36) | **0.829** (at frame 36) |
| 27 windows of 12 real videos, with power | median 0.20, highest 0.28 | median 0.20, highest 0.28 |
| 2 windows of 2 other UFO videos, with power | highest 0.20 | highest 0.19 |
| 17 windows without power (their own motion is large) | highest 0.32 | highest 0.28 |

None of the 4 windows of the three After Effects hoaxes has power: their own motion is large, so they say little.
The highest value of all, 0.32 up-down, is in a window without power, from the visual-effects studio's video.

The real videos are hand-held phone and camcorder videos (by day, at dusk and through night vision), a dashcam, a
hand-held camera on a walk, and military airborne sensor videos. Among them are a real MQ-9 Reaper turret video
(DOW-UAP-PR051) and the Navy "Gimbal" video. Of the six UFO videos, three are hoaxes whose makers say, in the title
or the description of the upload, that they used After Effects. The other three are a made-up video by a
visual-effects studio, which does not name its tools, and two uploads of a 2011 video from Jerusalem whose tool is
not known.

**What the free search shows with this rough measure.** The 7,500-candidate search may choose any of its settings.
On other videos it reaches up to 0.67, with other settings each time. Its highest values come with its slowest
frequencies, 2 and 2.5 Hz: one noise cycle at 2 Hz has up to 61,440 start frames, against about 8,000 at 12 Hz, so
the slowest frequencies get the most chances. On the drone video the search finds the drone's own settings (12 and
13 Hz, seeds 1 and 2, start frame 36) at 0.93 and 0.83. So the test with the same settings separates the drone
video clearly from every other video: 0.83 and more, against 0.28 at most where the test has power (0.32 in a window
without power). The free search with this rough measure separates it less: 0.93 against at most 0.64 up-down, and
0.83 against at most 0.67 left-right. With the edge
measure of the main test, the free search separates it widely: 0.98 and 0.91 against a chance level near 0.5
([`METHOD.md`](METHOD.md), section 2).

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
War released on 22 May 2026. We tested 6 windows of 240 frames from it. The drone video's two wiggles give at most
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

**"Hallucinating".** The results are numbers that code computes from the video file. No step depends on an AI's
judgment of a picture, and GitHub's machines repeat every step from the archived video. A test that hallucinated a
match would also find it in the Reaper video. It does not, although the power check shows that it finds the drone's
wiggles there when they are added.
