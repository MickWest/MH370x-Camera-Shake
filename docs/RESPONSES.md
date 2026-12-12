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
That is the grain result of the grain repository, and the grain test on other videos is answered there:
https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/RESPONSES.md. This page answers the camera shake.

**(a) The frequency does not make the match.** The frequency is one of several settings, and the frequency alone
gives no match:

- The same frequencies and the same settings with the noise table of today's After Effects fit at 0.57 and 0.70.
  The 2014 table, in the same fit, gives 0.99 and 0.94. Only the 2014 table gives the match.
- The same frequencies and settings at the other ~8,000 start frames of one noise cycle give at most 0.33 and 0.29,
  against 0.98 and 0.91 at start frame 36 (each wiggle alone). A start frame is a place in the wiggle's noise, not a
  frame of the video: it is the frame of the wiggle's timeline that lines up with the video's first frame. In plain
  words, `wiggle()` reads its numbers from a fixed list in the program, and the start frame is the place in that list
  where the video begins. The two start frames on each side of 36 are left out of that count: they give the same
  wiggle shifted by one or two frames, so they are not independent rivals (they reach 0.41 at most; entry 3, (c)).
  Within that cycle only start frame 36 gives the match. Far beyond it some starts fit nearly as well, and the grain
  of the same video decides: its frame offset, found first and by a different method in the grain repository
  (https://github.com/MickWest/MH370-Noise-Generator), is 36, and it does not fit those far starts. (The two 36s are
  one offset only if the grain layer starts at frame 0 of the timeline and runs at Animation Speed 1: the wiggle
  counts the time of the timeline, and Add Grain the time of its own layer. That condition was not tested; the
  README, "Why "36" again?".)
- 12.1 Hz in place of 12 Hz gives 0.36.

Nothing about the shape of the wiggle is fitted: it comes from a fixed table in Adobe's program code. For each
direction only two sizes and a slow drift are fitted, and the clock is chosen ([`METHOD.md`](METHOD.md), section 3).
The settings come from a search of 150,000 candidates, and a search on frames 0-119 alone finds the same settings,
which then predict frames 120-239 (0.96 and 0.95). The rebuilt 2026 version of the function gives the values of
After Effects 2026 itself in 78 of 78 tested cases. The 2014 version, which gives the match, was not run as an
application. Its tests are these:

- the video itself;
- the second AI audit's emulator runs of the 2014 noise routine ([`ALGORITHM.md`](ALGORITHM.md), section 6);
- Adobe's notice of 1 April 2014. It says that a bug made the old noise biased toward negative values (its values
  leaned below zero), and that the bug was fixed. The rebuilt 2014 function has that negative bias
  ([`ALGORITHM.md`](ALGORITHM.md), section 3). We rebuilt the 2014 version before we knew of the notice, so the
  notice tests the rebuild.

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
power check below. In plain words, the power check adds the drone's shake to the other video and checks that the test
then finds it. Only then is a low value from that video a real control.

**Corrected on 29 November 2026.** The first version of this page (commit `1983ab6`) gave numbers from a fault in
our tool. The tool now passes copies, and every window was run again; the numbers below are from that run. The
conclusion stays, but two values move: the drone video gives 0.93 and 0.83 (was 0.87 and 0.75), and the highest
control is 0.32 (was 0.28), in a window that has no power. The fault, for programmers: the tool passed each frame to
OpenCV's phase correlation twice, as the second picture of one pair and then as the first picture of the next, with
no copy. OpenCV 5.0.0 multiplies its input pictures by its window and writes the products back into the caller's
arrays when the picture size needs no Fourier padding. So with OpenCV 5.0.0, in every pair after the first, a
picture with the window applied twice was compared with a picture with the window applied once. With copies, OpenCV
5.0.0 and 5.1.0 give the same result. See [`../CHANGES.md`](../CHANGES.md).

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

**In short: where the test could have seen the drone's wiggles, the other videos reach 0.28 at most; the drone video
reaches 0.93 and 0.83.** How to read the table: "with power" means that the power check found the planted wiggles in
that window. Of the 46 windows, 29 have power (27 of real videos and 2 of other UFO videos), and 17 do not. The third
row is a part of the second row.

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
We tested 6 windows of 240 frames from it. The drone video's two wiggles give at most 0.28 at any start frame, and
the free search (the search of 7,500 settings of entry 1) gives at most 0.38. With the same measure, the MH370 drone
video gives 0.93 and 0.83. The power check found the planted wiggles in 4 of those 6 windows, with the overlay (the
text and symbols on the picture) held still: 0.98 and 0.97 to 0.99 and 0.99 in three of them, and 0.72 and 0.24 in
the fourth. In the other 2 windows the turret pans, so those windows say little. So in this Reaper video the test
would have seen the drone's wiggles, and it did not see them.

Five more military airborne sensor videos gave the same chance values: the two AARO "South Asia" videos, a video
shown at the Senate hearing of 19 April 2023, the Mexican Air Force FLIR video of 2004, and the Navy "Gimbal"
video. All rows are in the table above. The grain test on the same videos is in the grain repository
(https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/RESPONSES.md).

**"Gorgon Stare".** We have no public video that is known to come from a Gorgon Stare system (a multi-camera drone
surveillance system). The tools run on any video, so anyone who has one can test it in a few minutes and report the
result.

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

## 3. "Method Detects Periodic Motion, Not Synthetic Origin"

The post in full, as received:

```text
Testing Wiggle Method (Mick's Code): 
Does High r Prove Synthetic or Just Periodic Motion?
Observation: Method Detects Periodic Motion, Not Synthetic Origin

@MickWest 
Using your exact ae_wiggle.py code with NO modifications:
-----------------------------------
TEST 1 - AUTHENTIC PLANE FOOTAGE:
Result: Real Video PASSES Wiggle Test
https://www.youtube.com/shorts/qRNtVPSJlTs
Video: Authentic plane
Result: r = 0.82 (up-down) and r = 0.80 (left-right)
------------------------------------
TEST DRONE - YOUR OWN VIDEO, DIFFERENT SEGMENT:
Result: Your code shows Drone video is unrelated to AE, r<.50. Ref: Camera Shake test/docs/METHOD.md
Video: 44-54s 
Result: r = 0.43 (up-down) and r = 0.44 (left-right)
-------------------------------------
COMPARISON:
Failure case - Your Wiggle is not a scientific proof 
• Your segment - (0-8s): r = 0.98, 0.91 --> you claim this proves synthetic
• Same Drone video, different segment ( 44-54s): r = 0.43, 0.44--> Not Synthetic based on your "Methods.md" r value. 
• Authentic video: r = 0.82, 0.80 --> you claim authentic gets r < 0.50. 
----------------------------------------

Additional findings: 
- Your method appear to detects PERIODIC CAMERA MOTION, not synthetic origin. Drone first few seconds show periodic motion. 

- Cherry-picking segments yields high r or low r. The test is NOT proof of synthetic or real.

- Your claim that authentic footage gets r < 0.50 is false. I achieved r=0.82 on authentic plane footage using your exact code.
```

WSAdvisor_ on X, 30 November 2026: https://x.com/WSAdvisor_/status/2127372016584114270. The post answers the
author's request on X of 29 November to test this result ("Now do this one"). It has three pictures of a report and
the 8-second clip of its test 1. The report shows what "exact code" means: our `wiggle()` code and our search,
unchanged, and a measure of the motion that the poster made (a "custom optical flow"), because, in the report's
words, our "edge detection only works on specific drone videos". That is so, and it is a fair way to test another
video.

AI agents, directed by the author, ran the tests of this entry and wrote it. AI reviewers read it. No person has yet
repeated the measurements ("Limits", below). The terms that this entry uses (start frame, full search, hold-out,
power check) are explained under "Words used here", just after the summary.

**In short.**

- The poster did what the author asked. We do not dispute the numbers, and we thank the poster for the test.
- The post is right on its main point: a high r from our search does not show, by itself, that a shake was made in
  After Effects. Two sentences of our README said otherwise. They are corrected, with one count that we found wrong
  while we checked ([`../CHANGES.md`](../CHANGES.md)).
- On the post's clip, our search fits the slow pan of the camera, at the slowest rhythm that it tries (2 Hz).
  Measured in the same whole-picture way, the drone video gets the same value from the same search (0.88 and 0.87,
  against 0.90 and 0.87 for the clip). So that number cannot tell the two videos apart.
- A different test does: find the settings on the first half of a segment, then see if they predict the second half.
  The drone's settings do (+0.98 and +0.93). The clip's keep nothing (-0.21 and -0.13). Vibrations that we made at
  12 and 13 Hz do not (+0.51 at most).
- In the segment that the post tested (seconds 44 to 54), a search finds little, as the post says. The two settings
  of the first 10 seconds, with nothing fitted, fit that segment better than each of about 8,000 other alignments
  (one cycle of the wiggle's noise). That rests on choices that answer (b), below, lists. Over the rest of the video
  the same test finds the wiggles in about half of the windows.
- Our claim: the shake of the first 10 seconds of the drone video follows After Effects' `wiggle()`, and the same
  two wiggles are found in some later parts. That does not say what the picture under the shake was. The author's
  post on X said "proven"; this repository is a draft that no person outside the work has checked.

**Words used here.**

- **r**: a correlation. 1 means the same shape, 0 means no relation, and a minus sign means the opposite shape.
- **`wiggle()`**: the function of After Effects that makes a value wander at random. Its numbers come from a fixed
  table inside the program, the **noise table**. Adobe changed the table in June 2014: the **2014 table** and the
  **2026 table** (today's).
- **The result** of this repository: in frames 0-239 of the 2014 "drone" video, the picture shakes as `wiggle(12,
  ...)` on X Rotation with seed 1 (up-down) and `wiggle(13, ...)` on Y Rotation with seed 2 (left-right). These are
  **the two settings**. Frames 0-239 are the first 10 seconds of the video; the post calls them "0-8s", because its
  report counts 240 frames at 30 frames a second.
- **Start frame**: a place in the wiggle's noise, not a frame of the video; an alignment of the wiggle with the
  video. One cycle of the noise has about 8,000 start frames at 12 and 13 Hz, and up to about 61,400 at 2 Hz. The
  result is at start frame 36.
- **Full search**: try 150,000 settings, each at every start frame, and keep the best r. **Test with fixed
  settings**: try no other setting, and ask where start frame 36 ranks among all start frames. (Entries 1 and 2 call
  a smaller search of 7,500 settings the free search.)
- **Positions** and **frame steps**: where the picture is in each frame, and how far it moved since the frame
  before.
- **Edge measure**: the motion of the drone's own wing and nose, which only the drone video has
  ([`METHOD.md`](METHOD.md), section 1). **Whole-frame measure**: the motion of the whole picture, for any video
  ([`tools/test_other_video.py`](../tools/test_other_video.py)). Its px are px of a frame 640 px wide.
- **Hold-out**: find the settings on frames 0-119, then test them, with their sign, on the second half (frames
  120-239).
- **Power check**: add the drone's two wiggles to another video, at the size of the drone's shake, and see if the
  test finds them (entry 1). If the test cannot find them there, that video is a weak control.
- **Clock**: the frame rate of the After Effects timeline, and the moment in each frame at which the wiggle is read.
  Together they decide which value of the wiggle each video frame shows.

The table below compares the drone video, the post's clip and vibrations that we made, test by test. The first row
cannot tell them apart. The second row, the hold-out, can. The idea of the hold-out: if a shake was made with
`wiggle()`, its numbers come from one place in a fixed list. If the search finds those settings on the first half,
they go on to fit the second half, because the list goes on. A fit that a search found by chance has no reason to go
on. It is like a claim that a list of numbers was copied from a page of a book of random numbers: find the page from
the first half of the list, read on, and the book must also give the second half. A steady rhythm can match part of
the way, so the test also asks that the start frame rank first.

Values are up-down / left-right. "Not run" means that the test was not run.

| Test | The drone video, frames 0-239 | The post's clip | Vibrations that we made at 12 and 13 Hz |
|---|---|---|---|
| The full search on positions, whole-frame measure: its best r. (This cannot tell the videos apart.) | 0.88 / 0.87, at 2 Hz (not the result's settings) | 0.90 / 0.87, at 2 Hz | 0.39 to 0.60 (4 kinds, one draw each) |
| The hold-out on frame steps, whole-frame measure: the best setting of frames 0-119, with its sign, on the second half. (This can.) | **+0.98 / +0.93**; its start frame ranks 1st / 1st of about 8,000 | **-0.21 / -0.13**; its start frame ranks 55,514th / 46,487th of about 61,400 | -0.01 to +0.51 (4 kinds, one draw each); its start frame ranks 415th to 3,954th |
| The drone's two settings at every start frame | best at start frame 36 in both directions: 0.98 / 0.91 on the edges (positions), and 0.93 / 0.83 with the whole-frame measure (frame steps). The next best start frame, not counting the four beside 36: 0.33 / 0.29, and 0.48 / 0.35 | best at start frames 489 and 6,649, at 0.14 / 0.12 (frame steps). A weak control: see (a) | best 0.17 to 0.37 (median of 20 draws of made positions), 0.41 at most; no start frame leads |
| The same two settings with the 2026 table | on the edges, still best at start frame 36, at 0.56 / 0.67 | not run | 0.09 to 0.20 (median), 0.27 at most |

**What the post got right, and what we found wrong in our own work when we checked it.**

- **A high r from a search is not evidence by itself.** The post cites [`METHOD.md`](METHOD.md), which calls 0.47
  and 0.50 "the chance level" of the search that found the result. Our README said the same more broadly: "The
  chance level of this comparison is a correlation of about 0.3 to 0.5", and that a search "does not find 0.99". The
  post showed the first sentence wrong as a statement about any video, and the second was too general. Both were
  true only of the drone's shake and our searches. Both are corrected.
- **One of our counts was too high.** While we checked the post, we found that our count of how far the match is
  above chance was too high, up-down by a factor of two. It is corrected ([`INFORMATION.md`](INFORMATION.md);
  [`../CHANGES.md`](../CHANGES.md)).
- **A search on whole-frame positions has no power.** This is new in this entry, and we found it when we gave the
  drone video the post's test: the full search gives 0.88 and 0.87 on the drone video too, and misses the wiggle
  that is there ((a) below). The count above is not touched by this; it was made on the edge measure.
- **The first seconds of the drone video do have a rhythm.** The post says "Drone first few seconds show periodic
  motion". That is so: the frame steps have a strong line at 12 Hz up-down, half the frame rate, and a weaker one
  left-right at 13 Hz ((c) below).
- **Our edge measure works on this video only.** The post's report says so. No other video can have the test of the
  README's headline.

**The post's claims, and our answers.** (a) "Real Video PASSES Wiggle Test": an authentic clip gets 0.82 and 0.80.
(b) "Your code shows Drone video is unrelated to AE, r<.50": seconds 44 to 54 get 0.43 and 0.44. (c) "Method Detects
Periodic Motion, Not Synthetic Origin." (d) "Cherry-picking segments yields high r or low r", and the test is "not a
scientific proof". Each answer below starts with the letter and the words of its claim.

**(a) "Real Video PASSES Wiggle Test".** We do not dispute the number. **In our measure, the clip's high r comes from
a slow pan of the camera, and the drone video gets the same kind of value from the same search.** A search with
hundreds of millions of tries can find a close fit to a slow motion by chance. By the tests below, the value that we
get on this clip is a chance value. We expect the same of the post's value; we could not test the post's own series.

- **The key numbers.** The full search on whole-frame positions gives 0.90 and 0.87 on the clip, and 0.88 and 0.87
  on the drone video, so it cannot tell the two apart. The hold-out on frame steps can: on the second half the
  clip's settings keep -0.21 and -0.13, and the drone's keep +0.98 and +0.93.
- **An analogy.** If 100 million people each guess 22 coin tosses, about 24 of them get all 22 right by luck. If each
  guesses 239 tosses (as if every one of 239 frames were an independent sample), the chance that anyone gets all of
  them right is about 1 in 10<sup>64</sup>. A slow motion is like the short game: its 239 frames hold only about 22 to
  26 independent samples ("Why a search reaches 0.9 on a slow motion", below).

We could not reproduce the post's number exactly. The report names its measure, but gives neither its code nor its
series. Our whole-frame measure of the same clip gives a higher value from the same search: 0.90 and 0.87. The two
agree in one thing: the post's two best settings are at 2.0 Hz, the slowest frequency of the search, and so are
ours. The sizes differ. The report gives the shake of the clip as an SD of 0.114 and 0.650 px. In our measure the
picture moves over 146 and 280 px in the 8 seconds, with frame steps of 1.1 and 2.2 px (SD). We do not know which
quantity the report's SD is.

The report describes the shake of the clip as "Periodic (propeller-induced vibration)". In the copy that X serves we
see this: an airliner in flight above water and boathouses, and a camera that is not on the aircraft and follows it.
In our measure, 80 % and 90 % of the energy of the frame steps is below 3 Hz. That is a slow pan. A fast vibration
does not give a best fit at 2 Hz; the high r of the clip comes from the pan.

- **Why a search reaches 0.9 on a slow motion.** A high correlation is easy to reach by chance when a series has few
  values that can change on their own (independent samples). A slow motion changes little from one frame to the
  next, so neighboring frames are not separate samples. Against wiggles of 2 Hz, the 239 frames of the clip hold
  only about 22 and 26 independent samples. At 2 Hz the search tries hundreds of millions of series in each
  direction and keeps the best. [`INFORMATION.md`](INFORMATION.md) gives a rule for the best r that chance reaches,
  from the number of tries and the number of independent samples. For that many tries and that few samples, the rule
  predicts a best r of 0.92 and 0.89. The search found 0.90 and 0.87. The same search on the same motion run
  backward gives 0.88 and 0.85. A wiggle run backward is not a sequence of the noise table, so that is a chance
  value.
- **The drone video gets the same from this search.** The whole picture of the drone video also drifts slowly (31 px
  in 10 seconds), and that drift is much larger than the shake. A full search on those positions fits the drift, not
  the shake: 0.88 and 0.87 at 2 Hz as filmed, 0.88 and 0.88 backward. The hold-out on those positions fails for the
  drone video too: the search of frames 0-119 finds one 2 Hz setting at 0.96 and 0.95, and on the second half it
  gives +0.07 and +0.42. The search that found the result measured the shake on the edges of the drone's own wing
  and nose, which do not drift with the scene. There the same search leaves the unrelated settings at about 0.5.
- **Frame steps take the drift out, and then the two videos differ.** The first half does not separate the videos;
  the second half does. With the same whole-frame measure, on the frame steps of frames 0-119, the search finds the
  result's two settings in the drone video, at start frame 36 (0.94 and 0.80), and two settings at 2 Hz in the clip
  (0.81 and 0.86). On the second half, the drone's settings give +0.98 and +0.93, and their start frame is the best
  of all start frames (the best other: +0.54 and +0.44). The clip's settings keep nothing: -0.21 and -0.13, and
  their start frame ranks 55,514th and 46,487th of about 61,400, which is inside chance.
  [`tools/test_other_video.py`](../tools/test_other_video.py) has used frame steps since 29 November for this
  reason; we chose them for the hold-out after we saw that positions fail.
- **One timeline.** Two `wiggle()` expressions in one After Effects timeline share its frame rate and its start. In
  the post's report, the clip's up-down setting is at 30 frames a second and its left-right setting at 25. The
  drone's two settings were searched apart, and both came out at the same start frame, 36.
- **The drone's two settings on the clip.** They fit the clip at no start frame (0.14 and 0.12 at best). The clip is
  a weak control for this test: when the drone's two wiggles are added to the clip at the size of the drone's shake,
  the test finds them at start frame 36, but only at 0.53 and 0.23, because the clip's own frame steps are large. By
  the strict rule of entry 1 (0.8 or more), the test could not have seen the wiggles in this clip.

**(b) "Your code shows Drone video is unrelated to AE, r<.50."** **A full search finds little in this segment, as the
post says. But the test with the two fixed settings finds both wiggles there.** That test is not a search. It takes
the two settings of the first 10 seconds, continues them to the later frames with nothing fitted, and asks where
start frame 36 ranks among all start frames.

- **The key numbers.** In the post's segment, frames 1056-1295, start frame 36 ranks first of about 8,000 in both
  directions: r 0.72 and 0.62, where the best other start frame gives 0.45 and 0.27. By chance, a first rank has a
  probability of 1 in about 8,000 in each direction.
- **What it rests on.** The clock that fits best and, left-right, a rule that leaves out three large steps. Two
  things are not explained: why the post's search gives 0.43 up-down where ours gives 0.71, and why the shake is 20
  to 28 times larger here. The points at the end of this answer give the details.

By the chance level that [`METHOD.md`](METHOD.md) gives for the search that found the result (0.47 and 0.50), a best
value of 0.43 and 0.44 reads as "nothing found". That is a fair reading of our text. Until 30 November our README
also limited the result to the first 10 seconds and said that the wiggle was not found in frames 640-959; we changed
that about two hours before the post (commit `15b6e98`). What our texts did not say clearly is that the test of the
later frames is another test.

One thing in the post's own report points the same way: in this segment its search chose 12.0 Hz up-down and 13.0 Hz
left-right, of 25 frequencies. Those are the two frequencies of the result.

The test of the later frames is [`tools/whole_clip.py`](../tools/whole_clip.py) ([`METHOD.md`](METHOD.md), section
4). The r values above are from our computer. Where the picture moves fast, the whole-frame measure changes a little
with the computer: in window 1080-1199, which is inside this segment, two of GitHub's machines gave 0.68 and 0.80
where ours gives 0.78, with the first rank on all three. So expect the first rank on another computer, not the same
r. The conditions, and what does not hold:

- **The clock.** The clock decides which value of the wiggle each frame shows. Two clocks fit the first 10 seconds
  almost equally well, and by this segment they are about one frame apart. So the start frame that ranks first here
  depends on the clock: 36 with one, 35 with the other. In detail: the rank holds with a clock of 24 frames a second,
  with the wiggle read 0.25 frame late. That clock comes from frames 0-239 only ([`METHOD.md`](METHOD.md), section 4,
  "The clock"). The search that found the result held the reading time at the frame time, with 23.976 frames a
  second, and did not try 24 with a shift. Over the first 240 frames the two clocks differ by a quarter of a frame at
  most, and their fits differ little (0.99 and 0.94 against 0.997 and 0.951). In this segment they are about one
  frame apart (0.84 to 1.08). With the clock of the search, the two wiggles are at start frame 35 in this segment
  (0.71 and 0.62, both first), and start frame 36 ranks 2,447th and 465th. At 24 frames a second, any reading time
  from 0.25 frame early to 0.5 frame late gives a first rank.
- **Left-right rests on a rule.** Three steps of 270, 239 and 70 px in one frame are left out by the rule of
  `tools/whole_clip.py` (more than 6 robust SDs from the median; a robust SD is a measure of spread that a few
  extreme values do not inflate). We made that rule about half an hour before the post, not after it (commit
  `ca44e4f`), after a run failed on a window that overlaps this segment. Without the rule the first rank holds, at a
  lower r: with every step kept, r is 0.31, and start frame 36 is still first (the best other: 0.22).
- **A full search of our own finds one of the two.** On the frame steps of this segment, our full search finds the
  result's up-down setting as its best (0.71; the best setting of another rhythm: 0.42). Left-right it does not find
  the setting (best 0.35, another setting). So left-right we agree with the post: a search finds nothing there, and
  only the test with the fixed setting does. We do not know why the post's search gives 0.43 up-down where ours
  gives 0.71. The report gives the shake of this segment as an SD of 0.389 and 0.448 px, where the frame steps of
  our measure have an SD of 14 and 12 px (left-right without the three large steps); the two measures differ.
- **The post's left-right setting is a similar setting to the result's.** The report gives it as Zoom, seed 2, 13
  Hz, 24 frames a second; the result's is Y Rotation, seed 2, 13 Hz. On our frame steps the post's setting fits
  best, of 7,561 start frames, at start frame 1,092, which is 1056 + 36 (0.51; the best other 0.27). The post gives
  no start frame, so we cannot say that its search was at that place. Its up-down setting (Scale, seed 6, 12 Hz) is
  not a similar setting; on our frame steps it gives 0.43, as in the post.
- **The shake is 20 to 28 times larger here, because the camera is zoomed in.** In plain words: for the same value
  of the wiggle, the picture moves about 20 to 28 times as far here as in the first 10 seconds. For one unit of the
  wiggle, the picture moves 23.7 and 17.7 px in this segment, against 0.89 and 0.63 px in frames 0-239 with the same
  whole-frame measure: 26.5 and 27.9 times. Against the edge measure of frames 0-239, which reads that shake larger
  (2.41 and 1.61 px of the 1280-px video for one unit), it is about 20 and 22 times.
  - *Why.* [`STABILIZE.md`](STABILIZE.md), section "The zoom", measured the zoom of each frame from the airliner's
    up-down jumps. In frames 1056-1295 it is 34 to 42 times the wide shot, then falls to about 15 (median 34, range
    12 to 42; [`../data/zoom_curve.csv`](../data/zoom_curve.csv)). A camera zoomed in N times moves the picture N
    times as far for the same wiggle. One size fitted over a window whose zoom falls from about 42 to 12 lands in
    between, as 20 to 28 does. The zoom is measured with the wiggle itself. It fixes only the size of the shake, never
    its timing, so it agrees with the 20 to 28 times but is not an independent test of it.
  - *Still open.* The part of the frame steps that does not follow the wiggle is as large as the part that does (9.4
    and 9.8 px against 9.7 and 7.8 px). We did not test whether that rest is real motion or error of the measure
    ([`METHOD.md`](METHOD.md), section 5, names the test).
  - *Updated on 1 December 2026:* this point said "we do not know why" the shake is larger. The zoom measurement of
    [`STABILIZE.md`](STABILIZE.md) came later.

**(c) "Method Detects Periodic Motion, Not Synthetic Origin."** Part of this is right. The first seconds have a
rhythm, and on a made rhythm a full search often picks a wiggle of the same frequency. It gets no high r from it.
The test with fixed settings does not answer to a rhythm: it asks for one sequence of numbers.

- **What a full search does with a rhythm.** On the vibrations that we made, the full search returns a wiggle of the
  vibration's own frequency in 5 of 8 cases, at 0.48 to 0.60 (the other three: 0.39 to 0.48). That is near the level
  of unrelated settings on the drone's shake (about 0.5).
- **`wiggle(12, ...)` is not a 12 Hz tone.** The 12 is the speed at which the function moves through its table of
  random directions: 12 cells a second ([`ALGORITHM.md`](ALGORITHM.md), section 4). (The table holds 4,096 fixed
  directions, which the program makes from a fixed starting number, so it is the same on every computer;
  [`ALGORITHM.md`](ALGORITHM.md), sections 1 and 2.) Its output is noise. A match means that the picture follows the
  numbers of that table, frame by frame, from one place in it.
- **The same rhythm with another sequence does not fit.** The second AI audit ran the full search on 15 copies of
  the measured shake with the same spectrum, rhythm included, and scrambled phases. The best reached 0.51
  ([`METHOD.md`](METHOD.md), section 2). This control has no choice of ours in it.
- **The same frequency at another place in the table does not fit.** Every other start frame of the same setting has
  the same frequency and the same spectrum; only the numbers differ. Start frame 36 gives 0.98 and 0.91. Of the
  other start frames of one cycle of the noise (8,178 and 7,549), none gives more than 0.33 and 0.29. (The four
  beside 36 are left out of that count; they reach 0.41.)
- **The two tables.** The 2014 table fits better than today's. That alone does not separate a wiggle from a
  vibration; the level of the fit does. With today's table the same two settings are still best at start frame 36,
  at 0.56 and 0.67 (the next best: 0.33 and 0.27; each wiggle alone, where entry 1 gives 0.57 and 0.70 for the fit
  with both wiggles). The two tables are close relatives: the order of their entries is the same, and 530 of the
  4,096 directions are the same ([`ALGORITHM.md`](ALGORITHM.md), section 3). The 2014 table raises the fit to 0.98
  and 0.91. A made vibration also scores higher with the 2014 table: a pure tone gets 0.37 and 0.29 with it, against
  0.09 and 0.11 with today's. The reason: the 2014 wiggle has a steady part at its own frequency, like a faint steady
  tone inside the noise, and today's has none. That part holds about 5 % of the power of the 2014 wiggle (power here
  is the strength of a motion, not the power of a test). The level separates them, with the first rank: 0.98 and
  0.91 at one start frame, against 0.41 at most for the made vibrations, with no start frame first.
- **Vibrations that we made.** Four kinds at 12 Hz (up-down) and 13 Hz (left-right), 20 random draws of each: a pure
  tone, an engine with a wandering frequency and harmonics, an engine line at 6 and 6.5 Hz, and a mount resonance.
  Against the two settings they reach 0.17 to 0.37 (medians; 0.41 at most), with no start frame first: the best
  start frame leads the next best by 0.003 to 0.010 (medians; 0.031 at most), where the drone's start frame 36 leads
  by 0.65 and 0.62. They are our designs, made after we knew the result; change them in `made_vibration()` to test
  your own.
- **The hold-out on the made vibrations** (the first draw of each kind). On the second half the three steady kinds
  keep +0.28 to +0.51, and the resonance keeps nothing. So a steady rhythm does keep some r: any wiggle of the same
  rhythm keeps that rhythm. But the start frame that the search found is not special there. It ranks 415th to
  3,954th, and other start frames give up to +0.78. The drone's two settings keep +0.98 and +0.93, and their start
  frame is the first.
- **The periodic parts of the shake, and why the match does not need them.** Up-down, the odd frames of the drone
  video sit 0.58 px lower than the even frames (px of the 1280-px video). The 2014 `wiggle(12, ...)` does the same
  (0.61 px; [`EXPECTED.md`](EXPECTED.md), step 3). With that alternating part taken out of the measured shake, start
  frame 36 is still first of all start frames: 0.92 on positions (the next best: 0.30) and 0.80 on frame steps
  (0.27). Left-right there is almost no alternation, but there is a 13 Hz part. With a steady 13 Hz tone taken out,
  start frame 36 is still first: 0.88 on positions (0.29) and 0.83 on frame steps (0.23).

**(d) "Cherry-picking segments yields high r or low r", and "not a scientific proof".** For a full search the first
part is true, and (a) shows why: its best r depends on the motion in the segment.

- **Frames 0-239 were not chosen by their r.** They are the frames in which the drone's wing and nose are in the
  picture, so that the motion can be measured on sharp edges ([`METHOD.md`](METHOD.md), section 1).
- **After frame 239 we report every window.** `tools/whole_clip.py` runs the two fixed settings on all 14 windows of
  120 frames of the first 70 seconds, and [`EXPECTED.md`](EXPECTED.md) has the whole table. After frame 239, start
  frame 36 ranks first in 7 of 12 windows up-down and in 5 of 12 left-right. In the other windows it does not. The
  README gives the causes as a cut, a picture that barely moves, or a failure of the measure; we have not shown the
  cause for each window, and window 1320-1439 (steps of 0.25 px, near those of frames 0-239; ranks 9 and 558) is not
  explained.
- **"The test is NOT proof of synthetic or real."** A low r from a search means only that the search found nothing.
  It does not show that a video is real. A high r from a search does not show that a video is made. Our texts did
  not make that plain.
- **"Not a scientific proof."** The author's post on X of 29 November said that the shake "has been proven to use
  Adobe After Effects from 2014". The repository says less: it is a draft that no person outside the work has
  checked, and its claim is about the shake, not about the scene (the README says that the shake could have been
  added to genuine footage, as far as this result goes). The post's objection to the word "proof" is fair. What can
  be asked of such a claim is a test that could show it wrong.

**A test that could show us wrong.** `python3 tools/challenge_tests.py holdout VIDEO` searches frames 0-119 of any
video and continues the best setting to the second half. A counterexample to our reading is a video whose shake was
not made with `wiggle()` and that gives, in both directions, +0.8 or more on the second half and a start frame that
ranks first there. The first-rank part is the rule that we use for our own later windows. The limit of 0.8 is our
choice, and we set it after the runs of this entry (the drone video: +0.98 and +0.93, first; the clip: both
negative; the made vibrations: +0.51 at most, with a start frame that ranks 415th at best). A video that ranks first
in both directions below +0.8 is not a counterexample by this rule, but we will show it here too. We invite the
poster, and anyone else, to run the test. If the poster gives the series or the code of the report's measure, we
will run the same tests on it and add the result here.

**Limits.**

- The tests of the clip are tests of our measurement of it. The copy is the largest video that X serves for the post
  (X's own encode, 1280 x 2712, 239 frames that decode, SHA-256
  `38841776e94b61d54ffbeac5c44fe5dd0e185f3a8cee0dafe78b5ce8b41809d2`). We did not examine the poster's file or the
  YouTube video. The clip is not in this repository; it belongs to its maker.
- The vibrations are made, not filmed, and they are our designs. No video of a real, fast vibration at 12 or 13 Hz
  has had these tests. The 19 other videos of entry 1 had the test with fixed settings and a smaller search.
- The hold-out on frame steps is weak for a 12 Hz rhythm up-down: a wiggle of that rhythm and the steps both
  alternate, so such steps hold few independent samples ([`INFORMATION.md`](INFORMATION.md), section 4). That is why
  the test above asks for the first rank too.
- The 2014 table was read from the program, and its noise routine was run in a CPU emulator. After Effects of 2014
  itself was not run (entries 1 and 2).
- No person has yet repeated the measurements of this entry.

**The work.** [`tools/challenge_tests.py`](../tools/challenge_tests.py). Each command is named beside our numbers
for it in [`EXPECTED.md`](EXPECTED.md) ("The tests of the challenge of 30 November 2026"). `bash tools/run.sh
challenge` runs the three commands that need no other video.

## 4. "A yes-man": the settings given to the checker, and agents steered to After Effects

The post, as received:

```text
And since you have no idea what I tasked you to look at, check for yourself:

1. MH370x-Camera-Shake/docs/VERIFY.md (Claim S3)
The verification table hands the checker the exact target model up front (wiggle(12, ...) on X Rotation seed 1, wiggle(13, ...) on Y Rotation seed 2, frame 36, 24 fps at +0.25 frame) and tells them to check whether it matches.

2. MH370x-Camera-Shake/README.md (lines 310–325)
This is where West explicitly describes steering the agents into the After Effects hypothesis… including handing Claude his 2014 installer when the 2026 version didn't fit.. and letting every follow-up agent see the prior claim first.

These models are designed to pattern-match and reach the narrow goal that the user requests. Ie; this is a yes-man.
```

Calliagh on X, 8 December 2026: https://x.com/Calliagh/status/2130321324815847467

**What the post gets right.**

- S3 of [`VERIFY.md`](VERIFY.md) gives the settings and asks the checker to test them. So does every other page of
  this repository, also the worked example of [`ALGORITHM.md`](ALGORITHM.md). A reader of these pages cannot check S3
  blind.
- The author asked whether the shake is an After Effects effect. When the fit with the noise of today's program
  explained less than half of the shake, he found the 2014 update installer on Adobe's server and downloaded it for
  the agent to read. Every agent after the first read the claim before it worked. The README says each of these
  (section "Status", which holds the text that the post describes), and it calls none of the checks blind. No person
  has yet made a blind check.

**Why the match does not rest on those.** The search numbers below are from new runs of the tools on 8 December 2026,
and they are the same as in [`EXPECTED.md`](EXPECTED.md).

- **The search is not given the settings.** [`tools/search_wiggle.py`](../tools/search_wiggle.py) gets only the
  measured shake. It tries 150,000 settings (6 properties, seeds 1 to 200, 25 frequencies from 2 to 30 Hz, 5 frame
  rates), each at every start frame of one cycle of the noise, and prints the best. It returns X Rotation, seed 1, 12
  Hz, start frame 36 up-down (r 0.976), and Y Rotation, seed 2, 13 Hz, start frame 36 left-right (r 0.912). Of the
  settings that are not near relatives of these (the same frequency for each frame, a seed within 1), the best gives
  0.474 and 0.496. The searches on other properties (Position and Anchor Point, 75,000 settings; best 0.547 and
  0.472, the first a weak relative of the X Rotation setting) are in [`EXPECTED.md`](EXPECTED.md), and
  [`INFORMATION.md`](INFORMATION.md) counts every search in its level of chance.
- **The settings predict frames that the search did not see.** Searched on frames 0-119 alone (7,500 settings, seeds
  1 to 10), the same two settings come first. With nothing fitted again (the sign of r too is taken from frames
  0-119), they give r 0.961 and 0.947 on frames 120-239 ([`tools/holdout_blocks.py`](../tools/holdout_blocks.py)).
- **The 2014 installer did not choose the settings.** With the noise of After Effects 2026, the same search of
  150,000 settings returns the same two settings first, at 0.558 and 0.672 (the best others: 0.463 and 0.484). The
  2014 noise, with no setting changed, gives 0.976 and 0.912. Adobe's programs have two versions of this noise, not a
  family to choose from: the old one, and the one that Adobe fixed in After Effects CC 2014 (18 June 2014). They
  differ in how one number is read (unsigned in the old one) and in one factor ([`ALGORITHM.md`](ALGORITHM.md),
  section 3). The video was posted on 12 June 2014, when the old noise was the default.
- **The numbers of some checks come from Adobe's programs, not from an AI.** After Effects 26.5 itself gave 78
  values, and the rebuilt 2026 function gives all 78. Two readers ran our script in After Effects CS6 11.0.4 and
  CS5.5 10.5, which have the old noise: all 33 lines of each gave the numbers of the rebuilt 2014 function (we did
  not check their versions; [`VERIFY_2014.md`](VERIFY_2014.md)).
- **An agent cannot raise a correlation.** For one setting, r is computed from the measured motion and a function
  with no free value (r does not change with the wiggle's amplitude). A wrong setting gives a low r, whoever computes
  it: the other start frames of the same settings give at most 0.33 and 0.29 (entry 1), and with the drone's settings
  a real MQ-9 video gives at most 0.28 (entry 2). Results that went against the hypothesis are published too: 0.57
  and 0.70 with today's noise, and a first comparison with After Effects 2026 that matched 2 of 78 lines and
  corrected four of our readings ([`../CHANGES.md`](../CHANGES.md)).

**A blind check.** Give a person (or an agent) who has not read this repository the video and `wiggle()`, from After
Effects or from sections 1 to 4 of [`ALGORITHM.md`](ALGORITHM.md) without the worked example. Ask them to measure the
shake with their own code, to search settings of their own choice, and to report the ranges that they searched before
they read our settings. Such a report is welcome ([`../CONTRIBUTING.md`](../CONTRIBUTING.md)). It would also test
whether our choice of ranges hides a better setting.

To repeat the runs (about 2 minutes with 5 workers; 20 minutes on one core):

```bash
python3 tools/search_wiggle.py --seeds 1-200 --workers 5
python3 tools/search_wiggle.py --seeds 1-200 --version 2026 --workers 5
python3 tools/search_wiggle.py --frames 0-119
python3 tools/holdout_blocks.py
```

## 5. "Without those post-hoc filters, the whole-clip correlation collapses"

The X user @arwenevenstarr_ published an audit of this repository on GitHub on 11 December 2026:
https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake (we read its commit `d52493e`). It audits the
repository as it was on 1 December 2026, in two parts. The first part says that our texts steer human and AI readers:
the memorial at the top, AI reviews that look like peer review, strong summaries before the limits, and the start
frame 36 that the grain repository gave first. The second part measures the video with the audit's own code (not
public) and three control videos (a tripod clip, and two flight clips from YouTube). In our words, its main finding
on the video: the shake match is real in frames 0-239, but over the whole video, without what it calls our post-hoc
adjustments (the fixed edge boxes, the blur, the drift removal, the rule for wrong steps and the windows left out),
it falls to r +0.157 and -0.076 (3,282 frames), and to +0.075 and -0.022 in the second half. The heading quotes its
sentence on this.

### In short

**The audit's own code finds the match.** With none of our code and none of our filters, the audit finds start frame
36 first of 8,183 start frames up-down and of 7,554 left-right in frames 0-239 (r +0.80 and -0.72). Its three control
videos give at most 0.102 at start frame 36, and at most 0.275 at any start frame outside 34-38. A blind search of
its own (144 settings, every start frame, on frames 0-118) finds our settings and start frame 36, and on the frames
that the search did not see (120-238) they give +0.86 and -0.84. A larger search on its tripod video finds 0.58 and
0.56, which fall to 0.01 and 0.10 on the frames that it did not see. This is the test of entries 1 and 3, made by a
critic with a measure and controls of their own.

**The collapse over the whole video has two causes, and neither is a filter.**

1. **The clock.** The audit computes the wiggle at 23.976 frames a second, at each frame time. It took that clock
   from us: our tools still compute the settings at 23.976 ([`../tools/common.py`](../tools/common.py)), the rate at which the first
   search found them. The file itself has 24 frames a second: all 3,281 of its frame steps are 1/24 s.
   [`../tools/whole_clip.py`](../tools/whole_clip.py) reads the wiggle at 24 frames a second, 0.25 frame after each frame time (a delay that
   [`../tools/fit_wiggle.py`](../tools/fit_wiggle.py) fits on frames 0-119 only); below, "the file's clock" is this clock. The delay does not
   decide the result: over frames 0-1488, start frame 36 ranks first at 24 frames a second with any delay from -0.25
   to +0.5 frame. The two clocks drift apart by 0.001 frame for each frame. With 23.976, start frame 36 ranks first
   up-down in 5 of the 6 windows of 120 frames up to frame 719 and left-right in 3, and from frame 720 to frame 1319
   in none (842nd to 6,702nd). The README says that the 23.976 clock loses the wiggle after about frame 720, in
   "Which frame rate?" and in its list "It does not show"; its summary (point 4) gives the 24 clock and the end at
   frame 1319. The audit's own best start over its first half, 35, is this drift: under the 23.976 clock, the start
   that matches start 36 of the file's clock is 36.2 at frame 0, 35.5 at frame 700 and 35.0 at frame 1200 (a
   calculation). The runs of our script in old After Effects (CS6 and CS5.5) give the values of our function at
   23.976 frames a second up to frame 239 of the video, and at 24 frames a second for 24 frames ([`VERIFY_2014.md`](VERIFY_2014.md)).
   Up to frame 239 the two clocks differ by less than 0.3 frame (a calculation), so these runs cannot tell the clocks
   apart.
2. **The replays.** After frame 1488 the video shows two slow replays and enlargements of earlier frames (an outside
   replication reports this; README). 1,262 of the 1,793 frame steps after frame 1488 are below 0.02 px in both
   directions: the frame is repeated. A shake with one start frame cannot go on there, and the README does not say
   that it does. The audit's second half (steps 1640-3280, from 68 s to the end at 137 s) is all in this part. The
   audit does not mention the replays: it explains the fall by "rapid camera pans, zooms, scene/angle cuts, and
   cloud/airliner parallax".

**Measured with the audit's method.** [`../tools/plain_phase.py`](../tools/plain_phase.py) repeats the measure that the audit describes:
NumPy's FFT phase correlation over the middle 90 % of a 640-px frame under a Hann window, a parabola for the
sub-pixel peak, and no blur, no step left out and no drift taken out. With the audit's clock it gives the audit's
numbers. With the file's clock, and still nothing left out, start frame 36 comes first over the whole part at
normal speed.

| Frames | Clock | Up-down: r at start 36, rank | Left-right: r at start 36, rank | The audit |
|---|---|---|---|---|
| 0-239 | 23.976 | 0.797, 1st of 8,184 | 0.710, 1st of 7,554 | 0.800 and 0.716, 1st |
| steps 0-1639 (the audit's half 1) | 23.976, start 35 | 0.385 | 0.218 | 0.390 and 0.199 |
| steps 1640-3280 (the audit's half 2) | 23.976, start 35 | 0.068 | 0.021 | 0.075 and 0.022 |
| 0-3281 (the whole video) | 23.976, start 35 | 0.153 | 0.081 | 0.157 and 0.076 |
| 0-1488 (normal speed) | 23.976 | 0.021, 7,357th | 0.038, 1,294th | |
| 0-1488 (normal speed) | 24, +0.25 frame | 0.511, 1st of 8,192 | 0.307, 1st of 7,562 | |
| 1489-3281 (replays) | 24, +0.25 frame | 0.014, 6,989th | 0.013, 4,668th | |
| 0-3281 (the whole video) | 24, +0.25 frame | 0.125, 1st of 8,192 | 0.096, 1st of 7,562 | |

(The sign of r depends on the direction in which a measure counts a step; the table gives r without it. One noise
cycle at 23.976 is 8,183.8 start frames: the audit counts 8,183, our tool 8,184.) The audit says that windows of 120
frames will show "where the signal holds", but it gives no window result. Our copy of its measure gives them: with
the file's clock and nothing left out, start frame 36 ranks first up-down in 10 of the 11 windows from frame 0 to
frame 1319 (not 960-1079, where it is 16th), and left-right in 9 of the 11 (not 240-359, 1,180th, and 960-1079, 2nd).
After frame 1319 it is first in no window. This plain measure finds the wiggle in more windows than
[`../tools/whole_clip.py`](../tools/whole_clip.py) does with its rule for wrong steps (up-down 9 of 14, left-right 7). So the result does not
need that rule.

### What the audit gets right

- **The checks were AI checks, not blind, and no person outside the work has checked the result.** Right. The first
  lines of the README say that no person outside the work has checked it by hand, that the two outside replications
  were made with AI agents, and that the checker was a second AI, not a person (the first lines of the versions of 1
  December say the same of the checker). Entry 4 says that no check was blind.
- **The rule that leaves out wrong steps (6 robust SDs) came after a failed run on GitHub** (CHANGES.md, 30 November
  2026). Right. On the plain measure's steps, that rule leaves out up to 53 of 119 steps in a window before frame
  1320, and start frame 36 then loses its first place in three windows in each direction. The plain measure finds the
  wiggle with no rule (above).
- **No After Effects of the video's time (CC 12.2.1) was run.** Right. Since the audit's copy of 1 December, two
  readers ran our test script in CS6 11.0.4 and CS5.5 10.5 (on Windows), older versions with the same old noise, and
  both got our numbers on every line ([`VERIFY_2014.md`](VERIFY_2014.md)). A second AI audit ran the noise routine of the 2014
  program in a CPU emulator (README).
- **The published dump script did not make the dump file.** Right: [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md) says so, and names the
  earlier script that made it.
- **The match does not date the video, name the program, tell what the picture under the shake was, or show how the
  file was passed on.** Right. The README says that the match does not name the program that rendered the file ("What
  this shows, and what it does not show"), and its list "It does not show" names the date and the picture under the
  shake. The copy used here is YouTube's re-encode of 2016, and the README says that too. The README says nothing
  about how the file was passed on before the upload of 2014: that is open.
- **The odds far out in the tail are a formula, not a test.** Right; the README says "assumed, not tested".
- **Changes after runs and challenges** (a wider tolerance between computers, fewer bits after a challenge, a
  threshold set after runs). Right; [`../CHANGES.md`](../CHANGES.md) lists each with its reason.

### Where the audit is wrong

- **That the fall comes from leaving out our filters.** The fall is real: with the file's clock and no filter, the
  whole video gives only 0.125 and 0.096, because the replays, more than half of the steps, give 0.014 and 0.013. But
  start frame 36 is still first of about 8,000 there, and our copy of the audit's measure, with no filter, finds it
  first over frames 0-1488 and in 10 (up-down) and 9 (left-right) of the 11 windows up to frame 1319 (table above).
  The causes of the fall are the clock and the replays, not the filters.
- **That the repository relied on filters to make the match look continuous over the whole clip.** The repository
  does not say that the match is continuous: the README's list "It does not show" names the frames after 1319 and
  three gaps.
- **That a parabola taken out of the drift, and windows left out, came after GitHub's failed run.** The parabola
  (`flat` in [`../tools/common.py`](../tools/common.py)) is in the first public commit (`a175630`, 29 November 2026), and it is used on
  the edge measure of frames 0-239; `whole_clip.py` does not use it. The end of `whole_clip.py` at frame 1680 is in
  its first version (`15b6e98`, 30 November, 01:35 Pacific). Only the rule for wrong steps came after the failed run
  (`ca44e4f`, 03:23 Pacific).
- **That the fixed boxes of `measure_shake.py` overfit.** The audit's own measure, with no boxes, finds the same
  match in frames 0-239.
- **That start frame 36 is circular.** The grain gives 36 from its noise pattern, and the shake gives 36 from the
  camera motion; the audit's own blind search found 36 from the motion. It is right that the same agents did both and
  that 36 was known before the shake search, and the README says so.

The memorial at the top and the order of the summaries are the author's choices. No number rests on them, and this
entry does not answer them.

### The limits

- **Our copy of the audit's measure is a reconstruction** from its description; its code is not public. It gives the
  audit's numbers to within 0.02 in each case of the table.
- **The delay of 0.25 frame was fitted** on frames 0-119, after the first search had given 23.976, by an AI agent
  that knew the result. The rate, 24 frames a second, is the file's own, and the result does not depend on the delay
  (above). Nothing was fitted on later frames.
- **Frames 1320-1488**, the clouds after the flash: this measure does not find the wiggle there. An outside
  replication reports the up-down wiggle in frames 1290-1488 (README).
- **Predictions.** We wrote five in our working notes before the run, after we had read the audit's numbers (they are
  not in this repository; here they are in short). (1) Frames 0-239 with the audit's clock give its r to within 0.05,
  at rank 1: held (within 0.01). (2) The whole video with that clock gives |r| below 0.25: held. (3) The replays give
  |r| below 0.1: held. (4) Frames 0-1488 with the file's clock give a larger |r| than (2): held (0.511 and 0.307).
  (5) A few large steps decide the whole-video r, so that the largest 1 % of the steps change |r| by more than 0.1:
  failed. With them set to the median, |r| changed by less than 0.03.
- **An AI agent (Claude) made these runs and wrote this entry.** No person has checked them.

To repeat it (about 11 seconds on our computer):

```bash
python3 tools/plain_phase.py
```
