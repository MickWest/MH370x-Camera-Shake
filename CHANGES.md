# Changes after challenges and reviews

Each entry: the date, what prompted the change, and what changed. Withdrawn or corrected claims stay listed here. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to raise a challenge.

## 2026-12-11, later: 24 frames a second is the file's own clock, and 23.976 is ours

- **Why.** The owner asked us to check the clock of entry 5 of [`docs/RESPONSES.md`](docs/RESPONSES.md) again.
- **Corrected.** Entry 5 and the entry below called 24 frames a second "the clock that fits", and entry 5 said that
  it was fitted. It is the file's own rate: all 3,281 frame steps of `videos/drone.mp4` are 1/24 s. Only the delay of
  0.25 frame was fitted (on frames 0-119), and over frames 0-1488 start frame 36 ranks first at any delay from -0.25
  to +0.5 frame.
- **Added to entry 5.** The audit's clock, 23.976 frames a second at the frame time, is the default of our own tools
  ([`tools/common.py`](tools/common.py)); the audit took it from us. With it, start frame 36 ranks first up-down in 5
  of the 6 windows of 120 frames up to frame 719 and left-right in 3, and in no window from frame 720 to frame 1319.
  The runs in old After Effects cannot decide the clock: they end at frame 239.
- **Changed.** [`tools/plain_phase.py`](tools/plain_phase.py) now prints the file's frame times, the sweep of the
  delay, and the rank with the 23.976 clock in each window.

## 2026-12-11: the whole video, measured with a plain measure, after an outside audit

- **Why.** An audit by the X user @arwenevenstarr_, published on GitHub on 11 December 2026, measured the frame
  steps of the whole video with its own code and found that the match falls to r 0.16 and 0.08 over 3,282 frames and
  to 0.08 and 0.02 in the second half. In its words: "Without those post-hoc filters, the whole-clip correlation
  collapses."
- **Found.** A copy of the audit's measure, made from its description (no blur, no step left out), gives the audit's
  numbers to within 0.02. The fall has two causes: the 23.976 clock, which drifts away from the clock that fits by
  0.001 frame for each frame, and the slow replays after frame 1488, where 1,262 of 1,793 frame steps are below
  0.02 px (repeated frames). With the clock that fits (24, +0.25 frame) and nothing left out, start frame 36 ranks
  first of 8,192 up-down and of 7,562 left-right over frames 0-1488, and up-down in 10 of the 11 windows of 120
  frames up to frame 1319 (9 of 11 left-right). No result of this repository changed.
- **Added.** [`tools/plain_phase.py`](tools/plain_phase.py), the plain measure by segment, clock and window, and
  [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 5, which answers the audit point by point.

## 2026-12-05, fourth: a run in After Effects CC 2015 (13.5)

- **Why.** @frankcavallino on X ran the old-version script (version 2) in After Effects CC 2015 13.5.0.347 on
  Windows, and posted the text and a picture of the About box.
- **Added: [`aftereffects/runs/wiggle_values_13.5x347_20261206_111822.txt`](aftereffects/runs/wiggle_values_13.5x347_20261206_111822.txt)**,
  the text, with the empty line that the copy added after each line taken out (no value changed).
- **Result.** All 33 lines give the numbers of the rebuilt 2026 function (largest difference 5e-10). So 13.5 has the
  new noise, as we expected for CC 2014 and later. The two settings of the video give -0.558 and +0.672 there.
  [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md) ("Which versions help", "Status") and the README say so.
- **The window said NEITHER**, where it should have said "NEW noise". That is the fault of script version 2 that
  version 3 corrects (the entry below); this run is the first that shows it in After Effects.
- **Added: the run with script version 3** in the same program, by the same reader
  ([`aftereffects/runs/wiggle_values_13.5x347_20261206_124225.txt`](aftereffects/runs/wiggle_values_13.5x347_20261206_124225.txt)).
  The window said "NEW noise", and every value is the same as in the version-2 run.
- **Not changed:** any result. The hidden switch is not tested, and a run of CC 12.2.1 is still open.

## 2026-12-05, third: a review against the case and the other two repositories

- **Why.** A Claude agent reviewed this repository against the case notes and the two other repositories on these
  videos ([MH370-Noise-Generator](https://github.com/MickWest/MH370-Noise-Generator), the grain, and
  [MH370x-Drone-Clouds](https://github.com/MickWest/MH370x-Drone-Clouds), the clouds). It found pages that the two
  runs of today had left behind, one script fault, and smaller points.
- **Corrected: the runs in CS6 and CS5.5 were missing from most pages.** The README,
  [`docs/ALGORITHM.md`](docs/ALGORITHM.md), [`docs/METHOD.md`](docs/METHOD.md), [`docs/VERIFY.md`](docs/VERIFY.md) and
  [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md) still said that the step from a property, a layer and a
  time to a noise point was "not tested" for 2014, or "measured in the 2026 program only". They now say that it ran
  and matched in CS6 11.0.4 and CS5.5 10.5, and that CC 12.2.1 is still not run. The README's Status lists the two
  readers.
- **Corrected: one frame time everywhere for step 1.** [`tools/ae_wiggle.py`](tools/ae_wiggle.py), its self-test and
  [`docs/EXPECTED.md`](docs/EXPECTED.md) (step 1) used a frame of 1001/24000 s; After Effects uses 1/23.976 s. They
  now use 1/23.976 s, and step 1 gives its values for that, with a tolerance (0.000002). The worked example of
  [`docs/ALGORITHM.md`](docs/ALGORITHM.md) now gives +0.629230 (it gave +0.629239). ALGORITHM said that the difference
  was one "which no result here can see". It moves step 1 in the fifth decimal, and at start frame 98,242 it moves r
  from 0.974 and 0.907 to 0.952 and 0.877; the page now says so. The fit tools still use 24000/1001, so no number of
  steps 2 to 5 changed: the quick run gives the same result files (apart from run times and the wording below). A
  trial with 1/23.976 in the fits changed no r of start frame 36 in frames 0-239 in the third decimal.
- **Corrected: [`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx), version 3.** Its window compares
  four values to choose OLD noise, NEW noise or NEITHER. Version 2 had the values for 1001/24000 s. The old noise
  passed (0.000019 against a limit of 0.00002), but the second new value was 0.000027 off, so a version with the new
  noise (CC 2014 and later) would have shown NEITHER. Only those four values changed; the values that the script
  writes, and the checker, did not.
- **Corrected: "number for number"** was still in [`docs/STABILIZE.md`](docs/STABILIZE.md) and in the README's section
  on the stabilized video, though it was withdrawn on 30 November. Both now say "frame by frame", with the sizes, a
  drift and the clock fitted.
- **Corrected: the grain.** The README and [`docs/METHOD.md`](docs/METHOD.md) said that the grain "is the output of
  After Effects' Add Grain". The grain repository shows the Add Grain noise generator, which is in After Effects and
  other programs; the pages now say that.
- **Added: a condition on the two 36s.** The wiggle counts the time of the timeline; Add Grain counts the time of its
  own layer (the grain repository's `docs/ALGORITHM.md`). So the two 36s are one offset only if the grain layer starts
  at frame 0 of the timeline and runs at Animation Speed 1, the default. That was not tested. The README ("Why "36"
  again?"), [`docs/METHOD.md`](docs/METHOD.md) and [`docs/RESPONSES.md`](docs/RESPONSES.md) now say so.
- **Changed: "the other repository"** now names the repository that is meant, and the README's list of other evidence
  on the scene adds the clouds: part of the distant clouds is a stock photo that was online in 2010
  ([MH370x-Drone-Clouds](https://github.com/MickWest/MH370x-Drone-Clouds)).
- **Changed: [`docs/STABILIZE.md`](docs/STABILIZE.md)** said that the version with the grain removed "is in the grain
  repository". The grain removal is there; the grain-free stabilized video is on this page. The entry of 30 November
  (night) below says the same as the old page; it is not changed.
- **Changed: smaller points.** [`tools/information.py`](tools/information.py) printed "a chance of at most 2^-157" and
  "2^-78", which the entry of 2 December corrected in the texts; it now prints "about ... under this model". The
  README's odds for the later windows are now rounded to the nearest power of ten, as the others are: 79 bits is about
  1 in 10<sup>24</sup> (it said 10<sup>23</sup>), 52 bits about 1 in 10<sup>16</sup> (it said 10<sup>15</sup>).
  [`docs/METHOD.md`](docs/METHOD.md) gave pull request 4's results as "r 0.986 and 0.997" with no direction, in the
  reverse of this repository's order; it now gives 0.997 up-down and 0.986 left-right. METHOD now says which search
  "the first search" is (step 9). The README's steps by hand now include `tools/information.py` and
  `tools/test_other_video.py --drone`, which the comparison reads. [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md) says
  that the run texts give the system as "Windows 7/64 6.2" (probably how these old versions see Windows 10; not
  checked), and that we named the CS5.5 file. [`LICENSE`](LICENSE), exception 2, now also names
  [`data/zoom_curve.csv`](data/zoom_curve.csv), which is measured from the video.
- **Not changed:** any result. CC 12.2.1 is still not run.

## 2026-12-05, second: a second run, in After Effects CS5.5

- **Why.** Blue Gold Armory (@BlueGoldArmory on X) ran [`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx)
  in After Effects CS5.5 10.5.0.253 on Windows 10 and sent the text by e-mail.
- **Result.** [`tools/check_after_effects.py`](tools/check_after_effects.py) `--version both` gives the same result as
  for CS6: all 33 lines give the numbers of the rebuilt 2014 function (largest difference 5e-10), 28 of 33 do not
  match the 2026 function, and the two lines with the settings of the video correlate with the measured shake at
  +0.976 and -0.912. Every value equals the value of the CS6 run to the last printed digit; only the line with the
  version and the time differs. That is what one function gives, and it also means that the text alone cannot show
  which version made it. The sender has offered a picture of the run.
- **Added: [`aftereffects/runs/`](aftereffects/runs/)**, the texts of both runs: the CS6 file as attached to
  [issue 5](https://github.com/MickWest/MH370x-Camera-Shake/issues/5), and the CS5.5 text as sent in the e-mail.
- **Changed: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md)**: the summary at the top, the "Why we ask" section, the
  CS6 row of "Which versions help", and the status.
- **Not changed:** any result. CC 12.2.1, the version that we read, is still not run.

## 2026-12-05: the first run in an After Effects from before June 2014

- **Why.** A reader, who asked not to be named, ran [`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx)
  in After Effects CS6 11.0.4.2 on Windows 10 and sent the file that it wrote
  ([issue 5](https://github.com/MickWest/MH370x-Camera-Shake/issues/5)).
- **Result.** [`tools/check_after_effects.py`](tools/check_after_effects.py) `--version both` reads the file: all 33
  lines give the numbers of the rebuilt 2014 function (largest difference 5e-10; the file prints 9 decimals). With
  the 2026 function, 28 of the 33 lines do not match; the 5 that do print only the time. The two lines with the
  settings of the video correlate with the measured shake at +0.976 and -0.912. So this version has the old noise,
  and it puts the inputs together as we read them in the 2014 code, also Anchor Point as property number 2, which
  we had read only in the code.
- **Still open.** CC 12.2.1, the version that we read, has not run; CS6 is older. We did not check the reader's
  version or system, and a file cannot show which program made it.
- **Corrected: the table of expected values in [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md).** It was made with a
  frame of 1001/24000 s, because the command line of [`tools/ae_wiggle.py`](tools/ae_wiggle.py) uses that for any
  rate near 23.976. After Effects uses 1/23.976 s (the dump of version 26.5 of 29 November showed it, and the
  checker uses it). So the first result differed from the table in the fifth decimal (at most 0.00005). The table
  now gives the values for 1/23.976 s, and the page says what it gave before. The expectations in words did not
  change. `tools/ae_wiggle.py`, its self-test and [`docs/EXPECTED.md`](docs/EXPECTED.md) (step 1) still use
  1001/24000 s; a change there changes values that GitHub's checks compare, so it is not part of this change.
- **Changed: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md)**: the summary at the top, the CS6 row of "Which versions
  help", and the status (this run; the script has run once in After Effects, with the setting; without it, not yet).
- **Not changed:** any result. The README and the other pages still ask for a run of CC 12.2.1, which is still open.

## 2026-12-04, fifth: the contrails follow the same shake, read at another time

- **Why.** Mick West saw that in frames 590-920 the contrails and the airliner do not move together, and asked
  whether the contrails have a shake of their own. A reader, who asked not to be named, had proposed an answer in a
  private message: both follow the same wiggle, a quarter of a frame apart, because the airliner has motion blur and
  the contrails have none. The reader had worked with an AI model (ChatGPT). We did not check the reader's numbers;
  we measured the question with our own tool.
- **Added: [`docs/CONTRAILS.md`](docs/CONTRAILS.md) and [`tools/contrail_blur.py`](tools/contrail_blur.py).** The
  contrails follow the up-down wiggle read at the frame time (0.007 ± 0.004 frame after it), and the airliner
  follows it 0.243 ± 0.004 frame after it. The difference of the two readings gives the motion of the contrails
  against the airliner at r 0.989 (frames 590-680), 0.976 (710-920) and 0.915 (481-553, 14 steps); on the grain-free
  copy 0.996, 0.992 and 0.995. No size, time or constant is fitted on that difference. The size of the contrails'
  shake (2.512 px) was fitted on the contrails' own steps in the same frames, and the size from one stretch gives
  the same result on the other. So this is a check, not a blind prediction. The 15 second wiggles that were tried,
  contrails that do not shake, another size, and a blur centered on the frame time all fail. The orbs are read at
  the airliner's time.
- **Added: the cause that fits is motion blur on the airliner.** Its upper edge is wider in the frames in which the
  wiggle moves the picture more across it: over 120 pairs of neighboring frames the change of the edge's spread
  follows the change of the path's spread (r 0.77; with the paths of other frames 0.03 and 0.15), and in the 24
  pairs with a large difference the frame with more travel has the wider edge every time. The edge gains from
  travel across it (+0.21 ± 0.04) and not from travel along it (−0.05 ± 0.03), as a smear along the path makes it.
  The middle of the smear is about a quarter of a frame after the frame time.
- **Corrected: the cause of the quarter frame.** The README ("Which frame rate?") said that the quarter-frame shift
  could come from motion blur or from another timing setting, and that the data did not say which. It now says that
  motion blur fits on the airliner of frames 590-920, and that for the wing and the nose of frames 0-239 it is
  inferred. [`docs/METHOD.md`](docs/METHOD.md) ("The clock", "The frame rate") says the same.
- **Corrected before publication, after a first round of two AI reviews** (one Claude agent as a first-time
  reader, one against the tool's output and code):
  - The first version compared "an average over half a frame" with "one late reading" at the contrails' size, and
    counted the result several times as evidence for a blur. The comparison now gives both the same freedom (a time
    and a size each): the late reading leaves 0.116 ± 0.048 px more [0.164 ± 0.038 on the grain-free copy]. The
    page says that the evidence for a smear is the airliner's picture, then the shape of its steps, then their
    size.
  - It said that the contrails are not blurred. A reading at the frame time cannot tell no blur from a blur that is
    centered on the frame time. The page now says so, and bases "drawn separately" on the two reading times.
  - It said that a wrong exposure makes two smeared frames differ more than before. Any blur lowers the difference
    a little; the controls show how much. A row for a smear centered on the frame time was added (0.967).
  - It gave reading times as "0.000 ± 0.005" from a grid of 0.01 frame, and exposure lengths from a grid with no
    cell at 0.50. The times are now refined between grid points, and the exposure grid is finer (start every 0.01,
    length every 0.02 frame).
  - It wrote "frames 481-920" for steps that do not cover those frames, "the whole motion" for 95 to 98 %, and
    "nothing fitted" without naming the fitted size.
  - Added on their request: the size from one stretch used on the other, the noise of the contrail measure, the
    edge-width measure with a planted smear, a figure that shows how the contrails are measured, and a list of the
    words that the page uses.
- **Corrected before publication, after a second round** (one more Claude agent, on the corrected page; 24 points):
  - The page said that the steps reject the exposure that the picture gives (2.0 px left against 1.1 px). That came
    from a coarse grid. The two-frame picture test has grid steps of 0.125 frame, and its best grid point has its
    middle at +0.31 frame. A fit between the grid points puts the middle at +0.25 ± 0.02 frame, where the steps put
    it. With that exposure the steps leave 1.106 px against 1.043 px. The three measures now agree on the middle
    of the smear; only its length is open.
  - The page counted "half a frame" from the steps as a fact of its own. With the contrails' size given to the
    airliner, that length follows the ratio of the two sizes. The page now says so, gives the length with the size
    free (0.50 ± 0.05; 0.40 to 0.56 in 9 of 10 draws), and shows that an error of 1 % in either measure moves the
    length by 0.04 frame. It also says that the length assumes sharp contrails.
  - There was no control for the way of measuring. The airliner is measured in brightness and the contrails in the
    blue color plane, at different places. Each is now also measured in the other plane (airliner +0.243, contrails
    +0.016 frame), in three stretches, near to and far from the airliner, and with one zoom for all frames. The two
    reading times hold. One thing changed: the contrails' size is 1.5 % smaller in brightness, so the size ratio is
    0.965 or 0.981, and the page now calls the size weak evidence.
  - Frames in which an orb crosses the airliner were in the measurement, and one was in a figure. A rule now leaves
    them out. The frame steps fell from 237 to 192, and every number moved a little (r 0.990, 0.975 to 0.989,
    0.976).
  - The page could not say whether the airliner's blur is a smear along the wiggle's path or a round blur that
    grows with the motion. The edge test now fits the travel across the edge and along it separately. A control
    with a round blur was added to the two-frame test, which cannot tell the two apart (0.767 against 0.747).
  - The test of the contrails' own blur compared calm frames with fast frames across the whole clip. It now
    compares neighboring frames and has a planted smear as its calibration: a smear of the contrails over half a
    frame is excluded (+0.01 ± 0.10 of a full smear), one over a quarter of a frame is unlikely (+0.04 ± 0.36;
    −0.23 ± 0.20 on the grain-free copy).
  - The computed steps are 6 % too large (slope 0.939 ± 0.020). The page now says so, and why: the two reading
    times are 0.236 frame apart, not 0.25.
  - Added on its request: five more second wiggles (on other properties), two rows that use no wiggle at all,
    uncertainties from blocks of neighbors for every picture test, the meaning of each ±, and definitions of the
    words "spread", "width", "travel", "calm frames", "size", "SD" and "median". "Predicted" became "computed", and
    the summaries now say "a check, not a blind prediction".
- **Added on 5 December 2026, before publication: the wiggle taken out at other reading times
  ([`docs/CONTRAILS.md`](docs/CONTRAILS.md), Result 6).** The same reader proposed it in a second message: run the
  stabilization with the wiggle read at the frame time, and keep everything else. The reader sent a short script that
  does this with [`tools/stabilize.py`](tools/stabilize.py), and a render. We checked the script (its offsets are the
  same as our tool's) and measured the question with a new step, `held`, of
  [`tools/contrail_blur.py`](tools/contrail_blur.py). In frames 590-920, with the slow drift taken out, the airliner's
  up-down frame steps are 15.5 px RMS and the contrails' 15.6 px. With the wiggle taken out a quarter of a frame after
  each frame time (the published stabilization), 1.4 px of the airliner's and 5.8 px of the contrails' are left. With
  the wiggle taken out at the frame time, 1.5 px of the contrails' and 5.7 px of the airliner's are left. Halfway, 3.0
  and 3.2 px [grain-free copy: 1.4 and 5.7; 1.3 and 5.6; 2.9 and 3.1]. No number of the offsets was fitted on the
  contrails. The airliner's value at its own time is by construction, because the zoom was fitted on it. The test is
  the series of Results 1 and 2 with the offsets subtracted, not a new measurement.
  [`tools/stabilize.py`](tools/stabilize.py) has a new option, `--read-time`, which renders the stabilized video with
  another reading time. [`docs/STABILIZE.md`](docs/STABILIZE.md) and the page said that this "was not measured"; both
  now give the numbers. The tool moves the frames in memory; we also rendered the versions as video files and measured
  those, with the same result within 0.1 px (that check is not part of the tool's output). The other output lines of
  the tool did not change.
- **Corrected before publication, after a third round** (one more Claude agent, on Result 6 and its code only). It
  found no fault in the code or in the numbers. It found these faults in the text:
  - The first version said "nothing is fitted in this test". The zoom of each frame was fitted on the airliner's
    up-down steps in these frames, against the wiggle read a quarter of a frame late, so the airliner's value at that
    time follows by construction. The page now says that no number was fitted on the contrails, and that the
    airliner's value is not a test. A control was added: with one zoom for all frames, 2.4 and 2.3 px are left at each
    one's own time in place of 1.5 and 1.5 px (by subtraction).
  - It said "no one reading time holds both", with two reading times run. Halfway between them each keeps about 3 px,
    which the tool's first rule would have called "held". The halfway time is now a row of the table, a scan of the
    reading times from -0.30 to +0.60 frame is a figure, and the sentence is "no one time holds both as well as its
    own time does".
  - It did not say that moving the frames adds only a check of the tracker: the same numbers come from the steps of
    Result 1 minus the steps of the offsets (to 0.16 px for one step of the airliner and 0.36 px for one step of the
    contrails). The page now gives both, and says that the two correlations follow from the table.
  - It did not say what the slow drift is, or that the amounts depend on how it is taken out. With the drift left in,
    3.7 px of the airliner's 16.1 px and 3.2 px of the contrails' 16.0 px are left at each one's own time, which is
    close to the 94 % and 96 % of Result 1's fit. A table now gives four ways. The order does not change; the amounts
    do.
  - Added on its request: five wrong offsets (all leave more than the video as it is), the contrails' own size as a
    control for what they keep at the frame time, the left-right steps by stretch, the steps that could not be
    measured in a moved version, and a check in the tool that `--video` is the video of the track. "The same steps
    with the sign turned" became "nearly the same steps". The comparison video of `--read-time` now shows the reading
    time.
  - The same agent then read the corrected Result 6 once more. It found no fault in the code or the numbers, and eight
    places where the wording was not exact. The main four: the comparison with the shares of Result 1 used other steps
    (the page now gives both on the same steps, from the tool: 94.2 % and 95.8 % for the offsets, 94.2 % and 96.0 %
    for the fit); the summary at the top of the page did not say that the slow drift is taken out; the row of
    [`docs/VERIFY.md`](docs/VERIFY.md) had lost "by construction"; and "the contrails' column is a test" did not say
    of what. Those are corrected, and no reviewer has read them again.
- **Open, and said so on the page:** the length of the airliner's smear. Its steps give 0.40 to 0.56 of a frame;
  its picture gives 0.38 frame (two frames, each smeared with the other's path) and about 0.26 frame (the edge's
  width).
- **Added to the README:** a section on the contrails, a point under "It shows", a sentence under "What the picture
  under the shake was" (the airliner and its contrails were drawn separately, each moved by the same wiggle), and
  lines in the layout, the status and the timeline.
- **Added:** a limit in [`docs/STABILIZE.md`](docs/STABILIZE.md) (the contrails still shake where the airliner is
  held still; measured in Result 6), our numbers in
  [`docs/EXPECTED.md`](docs/EXPECTED.md), three sources on After Effects' shutter settings in
  [`docs/SOURCES.md`](docs/SOURCES.md), claim S7 in [`docs/VERIFY.md`](docs/VERIFY.md) (and "S1-S7" in
  [`CONTRIBUTING.md`](CONTRIBUTING.md) and in the challenge form), and `bash tools/run.sh contrails`.
- **Not tested:** nothing was rendered in After Effects. The page gives the exposure in After Effects' terms from
  published descriptions, not from a run. The tool was run on macOS only, with the system Python and in a fresh
  environment made from `requirements.txt`; not on Linux.
- **Not changed:** any earlier result, the settings of the video, or the steps of the comparison.

## 2026-12-04, fourth: the script runs without the right to write files

- **Why.** The script needed the setting "Allow Scripts to Write Files and Access Network". Mick West said that
  some people will not want to turn that on, and asked for a way without it.
- **Changed: [`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx), version 2.** It no longer needs the
  setting. It ends with a window that gives the first check, sixteen numbers, and all the values as text to copy.
  With the setting off it writes nothing; with the setting on it also writes the same text to a file. A picture of
  the window is enough for the main check. The text has a new form (items in braces, short lines), so that a paste
  into a web form or an e-mail does not break it. It is shorter: 276 frames for the two settings of the video, 12
  for most of the other properties, about 25,000 characters.
- **Changed: [`tools/check_after_effects.py`](tools/check_after_effects.py)** reads that form as well as the old
  one. It also reads a text with the quote marks of an e-mail, with other line ends or with wrapped lines, and it
  reports a text whose end is missing. Its self-test covers each of these.
- **Changed: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md)** gives the steps in two ways: without the setting
  (nothing is written) and with it (one file). The issue form takes the pasted text or the file.
- **Tested:** against a stand-in for After Effects only, as before: a file allowed, a file refused in two ways,
  Windows line ends, and no window support. The window is the part that a stand-in tests least.
- **Not changed:** any result.

## 2026-12-04, late: the request is for people who have an old After Effects installed

- **Why.** Mick West ran Adobe's Mac update installer of After Effects CC 12.2.1 on an old Mac with no After
  Effects on it. It did not work. The request page had listed the update installers under "Where to get the
  version of 2014" and said only that we did not know whether one installs the program from nothing.
- **Corrected: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md).** It now says at the top that the old version must be
  installed already, and that the update installers will almost certainly not put it on a computer that lacks it.
  The six addresses stay, for the record, with that warning. Only the Mac file of 12.2.1 was tried.
- **Corrected:** the README (the request near the top, the question on the 2014 program, which said that "anyone
  with the 2014 installer can run" the test, and the layout table), [`docs/VERIFY.md`](docs/VERIFY.md),
  [`docs/ALGORITHM.md`](docs/ALGORITHM.md) (section 7), [`docs/METHOD.md`](docs/METHOD.md) (section 5, which said
  that the installer means the test "can be done") and [`docs/SOURCES.md`](docs/SOURCES.md).
- **Not changed:** any result, the script or the steps.

## 2026-12-04, later: the frame rate is not fixed apart from the frequency

- **Why.** A review by an AI assistant (Grok), which Mick West passed on, said that the README still gave "25 frames
  a second" as a setting that drops the fit to 0.02, although the second AI audit had shown that the frame rate is
  not fixed when the frequency changes with it.
- **Checked.** The 0.02 is right, but only with the frequency left at 12 Hz and the start frame left at 36. With the
  frequency changed in step, so that the wiggle makes the same cycles in each frame, 25 frames a second fits at
  0.92 and 0.83 at its best whole start frame, and at 0.98 and 0.92 with the start between two frames. The audit's
  file [`audit/results/SearchAudit.json`](audit/results/SearchAudit.json) has the same 0.92 and 0.83.
- **Corrected:** the README ("Other settings") and [`docs/METHOD.md`](docs/METHOD.md) ("Wrong settings"), which
  said that a change of the frame rate breaks the fit. They now say that the shake fixes the cycles in each frame
  and the place in the noise, and why we name 12 and 13 Hz at 23.976 or 24 frames a second (whole numbers, and
  start frame 36, which the grain also gives; inferred).
- **Added:** rows in section 3 of [`tools/fit_wiggle.py`](tools/fit_wiggle.py) that make these numbers, and a row in
  [`docs/EXPECTED.md`](docs/EXPECTED.md).
- **Not taken from the review:** its replacement sentence. It gave 0.92 for 12.5 Hz at 25 frames a second and for
  15 Hz at 29.97. The tool gives 0.92 for 12.5125 Hz at 25, and 0.80 for 15 Hz at 29.97.
- **Not changed:** any result. The settings of the video are named as before.

## 2026-12-04: a public request for one run in an After Effects of 2014 or earlier

- **Why.** One check has been open since the first publication: nobody has run the After Effects of 2014 itself.
  Mick West asked for a page that asks readers who still have such a version to do it.
- **Added: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md)**, the request: why the run matters and what it can
  change, which versions help, the addresses of the update installers of 12.2, 12.2.1 and 13.2 on Adobe's own
  server for Mac and Windows (six files; each answered on 4 December 2026 with the size and date shown), the
  steps, how to send the file (a new issue form, or e-mail), what we expect before any result, and the steps of a
  second test of the hidden switch `UseBuggyWiggleMath` for versions 13.0 to 17.6.
- **Added: [`aftereffects/verify_wiggle.jsx`](aftereffects/verify_wiggle.jsx)**, a script for that run. The older
  `dump_wiggle.jsx` sets the expression engine, which versions before 16 do not have. The new script does not
  need it, writes its file again after every line, and ends with a message that says which noise the program has.
  It writes 33 lines: the two settings of the video (300 frames each), and lines that test each reading of what
  goes into the formula. **It has not yet run in After Effects.** It ran against a stand-in for After Effects'
  script objects, which checks its own logic and the form of its output, not After Effects.
- **Changed: [`tools/check_after_effects.py`](tools/check_after_effects.py)** has a new option, `--version 2014`,
  `2026` or `both`. With `both` it compares a file with each version of the rebuilt function and says which noise
  the file has. With no option it does what it did. Its self-test now also makes a file of the 2014 function and
  checks that it matches the 2014 function only.
- **Added:** the issue form "Wiggle values from an old After Effects", and links to the request from the README,
  `CONTRIBUTING.md`, and five pages of `docs/`.
- **Not changed:** any result.

## 2026-12-03: a second outside replication (issue 3)

- **Why.** Alex Boge sent a replication report ([issue 3](https://github.com/MickWest/MH370x-Camera-Shake/issues/3),
  1 December 2026), with code and data in
  [his repository](https://github.com/DrestinBlack/mh370-drone-video-shake-and-edits/tree/2b3e3b00c5dd51989d4e52fa6610e037b90cb400).
  Claude and ChatGPT did the work, separately, directed by him. Our quick suite passed on Linux (19 PASS, 0 FAIL, the
  three hour-long searches not run). His own measurement and noise code found the same two settings (r 0.84 and 0.89,
  start frame 36 first in each direction), and ChatGPT's own tracks predicted frames 160-239 from a fit of frames 0-159.
  He hashed a second full download of the 2014 installer (the same SHA-256), and ChatGPT ran the noise routines of the
  Windows builds of CS6 11.0.2 and CC 12.2.1 in an emulator (the same noise). It also reports the up-down wiggle in
  frames 1290-1488, and that the rest of the video is replays and enlargements of earlier frames.
- **Checked by us:** the three SHA-256 values against [`docs/SOURCES.md`](docs/SOURCES.md) and
  [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md) (all equal, in full), and its table of our suite (19
  PASS, 3 NOT RUN). We read its documents and result files and did not run its code. Its other numbers are its own.
- **Changed:** the README (the status line at the top, a new item in "Status", the last paragraph of that section,
  "Frames after 1319" and a timeline row), [`docs/METHOD.md`](docs/METHOD.md) (the section of outside replications),
  [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md) (section 1.2, and three items of section 6.9, of which
  "no second full download" is now done) and [`docs/VERIFY.md`](docs/VERIFY.md) (who ran the emulator).
- **Not changed:** the results and the conclusion. Still open: a run of the 2014 application, and a check by a person
  by hand.

## 2026-12-02: the odds are figures of a model, after an outside replication and five statistics reviewers

- **Why.** Pull request 4, by `jeremydmcgowan-dev`, is an outside replication made with Codex agents
  ([`audit/replication_20261201/`](audit/replication_20261201/README.md)). It measured the shake again, found the same
  settings from frames 0-119 alone, and tested chance under its own model: the measured shake with the timing of
  each of its frequencies made random (none of 999 random copies as good as the match). Its notes said that our odds
  are a model figure, and that the later windows are counted as if independent. Mick West asked for a review: a
  Claude agent ran the pull request in an isolated container (the same results), and five statistics reviewers
  (Claude agents) checked our odds under that model and others.
- **Found.** The README said "the chance that the match is luck is at most about 1 in 10<sup>47</sup>". The figures
  come from a model, so "at most" was wrong, and the words turned the question round: the figures are the chance of a
  match this good if the shake were luck, not the chance that it is luck. Figure 3 of
  [`docs/INFORMATION.md`](docs/INFORMATION.md) added the two directions, which share the start frame and the clock
  (under the replication's joint model they hold 325 bits together, not 490). The 131 bits of the later windows
  added both directions too.
- **Changed:** the README ("How strong is this?", its first line, and "What the odds mean") and
  [`docs/INFORMATION.md`](docs/INFORMATION.md) ("In short", sections 5 and 7, and figure 3, which now shows each
  direction alone). The later windows are given for each direction: 79 bits up-down and 52 left-right (131 together,
  as before), with the caveat that the windows are counted as independent. The README's status list names the
  outside replication.
- **Shortened:** the section that pull request 4 added at the end of [`docs/METHOD.md`](docs/METHOD.md) is now one
  paragraph with a link to its report, which holds the same numbers and the fitted gains.
- **Added:** [`tools/holdout_blocks.py`](tools/holdout_blocks.py), a test of frames 120-239 with no model of chance,
  in `tools/run.sh quick` and in the comparison. With the settings and their sign fixed by frames 0-119, frames
  120-239 are cut into 15 pieces of 8 frames: only the real order of the 1.3 x 10<sup>12</sup> orders of the pieces
  matches the fixed wiggle this well, in each direction (with 10 half-second pieces, the only one of 3.6 million). A
  calibration on 2,000 made shakes shows that the test does not overstate.
- **Not changed:** the margins of 157 and 78 bits, and the conclusion. In the main models that the reviewers
  calculated exactly, luck gets less chance than our rule gives it; variants made hard on the match give less margin
  (section 7 of [`docs/INFORMATION.md`](docs/INFORMATION.md) gives the numbers).
- **Open:** whether the later windows are independent of each other under chance.

## 2026-12-01, fifth: the hidden switch for the old noise in later versions

- **Why.** The texts said that it "was not established" whether a user of a later version could switch the old
  noise on. Mick West asked for a look at the After Effects on his own Mac.
- **Added: [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md), section 5.5.** A Claude agent read the two
  installed versions and the settings files; nothing was run. The versions 25.6.6 and 26.5.0 do not have the switch
  `UseBuggyWiggleMath`: the name is in no file of either application, the noise function has no call and no branch,
  and the table set-up converts signed numbers only. But the author's settings folders hold debug-settings files of
  After Effects 15.1 to 17.6 and of Media Encoder 13.0 that list the switch, switched off (8 of 39 files, the last
  changed on 1 February 2021); the 31 files from 17.7 on do not. So the switch stayed in the program for more than
  six years after 13.2, in a text file that a user can open and change. Step 8 of that document's section 7 repeats
  the checks on a reader's own Mac.
- **Changed:** "whether a user could set it was not established" is now "a user who knew the name could probably
  set it until at least early 2021; not tested", in [`docs/ALGORITHM.md`](docs/ALGORITHM.md) (section 7), the README
  ("A date"), [`docs/METHOD.md`](docs/METHOD.md) (section 5) and section 6.9 of the reverse-engineering document.
  This is the worst case that those texts already took: the old noise does not date a file. No result changed.
- **Not tested:** that the value true gives the old noise in a version after 13.2. No version with the switch was
  run. The test is named in section 5.5.

## 2026-12-01, fourth: what the two open tests could change, at worst

- **Why.** Mick West asked what the worst case of each open point in [`docs/ALGORITHM.md`](docs/ALGORITHM.md),
  section 7, would change. The texts named the two points and did not say.
- **Added:** the worst case of each point, in [`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 7, with one
  sentence each in the README ("It does not show"), [`docs/METHOD.md`](docs/METHOD.md) (the limits) and
  [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md), section 6.9. Neither can change the match: the audit
  ran Adobe's own 2014 noise routine at the 480 points of the two shake series, and those numbers give the
  published fit. If the 2014 step from a property, a layer and a time to a noise point differs from our reading,
  what can change is what we say made the numbers: the property, the layer and the start frame, that the function
  is `wiggle()`, and the tie of the start frame to the grain. If a user could switch the old noise on in a later
  version, the noise does not date a file, which the texts already said. No result changed.
- **Reworded:** the summary at the top of that section 7, for a reader new to the subject.

## 2026-12-01, third: how the settings were found, step by step

- **Why.** A reader asked for the exact steps that gave the settings of the two wiggles. The steps were in four
  places (the README's "Status" and "Timeline", [`docs/METHOD.md`](docs/METHOD.md) sections 1 to 3, and
  [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md)), and some were not written down.
- **Added: [`docs/METHOD.md`](docs/METHOD.md), "How the settings were found, step by step"**, 16 steps in the order
  of the record of the work session, each with its result and the command that repeats it, and a README question
  that links to it. New in it: the rule that picked the two settings (the largest |r| in each direction; the start
  frame was an output); a first quick search of Position (10,500 candidates, nothing); that the first searches also
  took out the mean of the even and of the odd frames; and the searches for a second motion after the choice, with
  the 2026 noise, which found nothing and changed no setting.
- **Corrected:** [`docs/METHOD.md`](docs/METHOD.md), section 2, gave the result of the first rotation search as 0.56
  and 0.67. The search gave 0.58 and 0.67; 0.56 is the value of this repository's search and of the test with fixed
  settings, which do not take out the even and odd means. The section now also lists the 25 frequencies.

## 2026-12-01, later: every page rewritten for a reader new to the subject, and a question on overfitting

- **Why.** Mick West asked for pages that a high-school reader can follow: a reader who knows algebra and a first
  class in statistics, but no programming. He also asked for an answer to "Isn't this just classic overfitting?".
- **How.** A Claude agent in that role read every section of the README, `CONTRIBUTING.md` and `docs/` (not
  `docs/EXPECTED.md`, which `tools/compare_expected.py` reads, and not the audit's own record in `audit/`) and said
  which sections were clear, partly clear or confusing. Claude agents rewrote each confusing section to start with a
  plain explanation, the key number and, where it helps, an analogy or a worked example, with the details after it;
  partly clear sections got only the fixes that the reader asked for. In
  [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md) each section got a plain lead in front of its unchanged
  machine code, and the top got a reading guide. Every number, claim and caveat was kept. The same reader then read
  the new text, and no section was confusing. Other Claude agents, and then Codex, checked the rewrite against the
  sources and the tools; they found errors that the rewrite had made (dropped "inferred" labels, claims made
  stronger, a description of the 78-line check as a prediction), and those are corrected.
- **Added: the README question "Isn't this just classic overfitting?"**, with the hold-out, the later windows and
  the count of every try. Two of its first facts were wrong before publication (four settings where the search also
  chose the frame rate; 10<sup>11</sup> "settings" where it counts candidates) and were corrected.
- **Corrected: errors that were in the text before this rewrite.**
  - [`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 4: it said that the property numbers are the same in 2014 and
    2026. Anchor Point differs, and the rule for effect parameters was measured in 2026 only. The video is not
    affected: its wiggles are on X and Y Rotation, 10 and 11 in both versions.
  - [`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 3: it said that every step but the gradients is the same. The
    last factor differs too (3.0 against 2.4), which changes only the size of the noise. The same section said that
    the 530 unchanged gradients have "three positive numbers"; they have no negative number (a 0 is possible).
  - [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md), section 5.3, difference i: "c from 27 to 161" is
    for frames 0-239. At the last frame of the video c is below 1,810, still far below the 32-bit range.
  - README, "Other settings": seeds have exact twins, but property numbers only near twins (30,289 gives 0.975
    where 10 gives 0.976, audit). It said that both have exact twins.
- **Added: [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 2, says what Gorgon Stare is** (a multi-camera drone
  surveillance system), as the other repository now does.
- **Updated: [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 3 (b).** It said that the shake of seconds 44 to 54 is
  20 to 28 times larger "and we do not know why". The zoom that [`docs/STABILIZE.md`](docs/STABILIZE.md) measured
  later (34 to 42, then down to about 15, in frames 1056-1295) explains the size. The zoom is measured with the
  wiggle, so this agrees with the size but does not test it. The part of the steps that does not follow the wiggle
  stays open.
- **Added: [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md), section 8, says that none of its points
  changes the result**, and why. A reader had asked.

## 2026-12-01: "How strong is this?" says the strength first

- **Rewritten: the README section "How strong is this?".** Mick West asked for a section that says at the start how
  strong the match is, and is shorter after that. It now starts with the numbers of
  [`docs/INFORMATION.md`](docs/INFORMATION.md): luck would need about 10<sup>60</sup> tries up-down and
  10<sup>35</sup> left-right, where all our searches tried about 10<sup>11</sup>; after paying for those tries, the
  chance of the match by luck is at most about 1 in 10<sup>47</sup> and 1 in 10<sup>23</sup>. It shows the figure
  `docs/figures/information_chance.png` and gives the other numbers in shorter points. No number changed. Detail
  that left the README (the two Jerusalem videos, the count of series, the planted control's first trial, what the
  power check does not test) is in [`docs/METHOD.md`](docs/METHOD.md), [`docs/RESPONSES.md`](docs/RESPONSES.md) and
  the entries below.

## 2026-11-30, late: what 3D graphics After Effects could make in 2014

- **Why.** Mick West asked what 3D graphics After Effects could make in 2014, and asked for the answer in this
  repository.
- **Added: [`docs/AFTER_EFFECTS_3D_2014.md`](docs/AFTER_EFFECTS_3D_2014.md),** with three figures
  ([`tools/make_3d_figures.py`](tools/make_3d_figures.py)) and 12 archived images of 2012-2014
  ([`docs/archived/`](docs/archived/), with their sources and SHA-256; [`LICENSE`](LICENSE), exception 5). The README
  links it in a new section.
- **Changed: the open test "the scene under the shake"** in the README ("It does not show") and in
  [`docs/METHOD.md`](docs/METHOD.md), section 5, which said that the test had not been done. The stabilization has
  since measured the wiggle's pixel size in each stretch: it grows about 40 times into the close views, so the shake
  does not have one pixel size. The zoom of the scene apart from the shake was not measured, so a zooming 3D camera
  and a shaken picture enlarged afterwards both still fit.

## 2026-11-30, late: is the stabilization continuous from frame to frame?

- **Why.** Mick West asked whether the stabilization from the wiggles is continuous from frame to frame.
- **Added: the subsection "Is it continuous from frame to frame?" in [`docs/STABILIZE.md`](docs/STABILIZE.md),** with a
  figure (`docs/figures/stabilize_wiggle_samples.png`, step `figures`) and its numbers (step `control`). The time is
  one timeline; the wiggle is a smooth curve, but at 12 and 13 Hz each of the 24 frames a second takes one point of it,
  so neighboring frame values correlate at only +0.39 and +0.32; the zoom changes in a few steps (frame 587: +32 %).

## 2026-11-30, late: what the zoom does, and what the wiggle does

- **Why.** Mick West asked that the page make plain that the stabilization applies only the wiggle times the zoom, and
  that the zoom, one number for each frame, cannot stabilize anything by itself.
- **Added: the section "What is applied, and nothing else" in [`docs/STABILIZE.md`](docs/STABILIZE.md), and the step
  `control`** of [`tools/stabilize.py`](tools/stabilize.py). Of the offsets' frame-to-frame motion, the changes of the
  zoom give 0.25 px RMS out of 16.9 px up-down (0.02 % of the variance). With the same zoom, the airliner's up-down
  shake left is 15.6 px with no wiggle (the original: 15.6 px), 2.9 px with the 2014 wiggle, and 17.9-27.2 px with
  wrong wiggles (shifted in time, the 2026 noise, other seeds). The README section and the two reproduction sections
  say the same in short.

## 2026-11-30, late: the After Effects script run in After Effects 26.5

- **Why.** The entry "the video stabilized with its own wiggle()" below said that nobody had run the After Effects
  script. Mick West ran it in After Effects 26.5.
- **Result ([`docs/STABILIZE.md`](docs/STABILIZE.md)).** The script set the 1,489 keys and read them back to 0.00003 px.
  Its render matches the Python render: no constant offset (-0.007, -0.002 px), shifts at the measuring limit (median
  0.065 px), and every frame on its own frame except four near-ties.
- **Changed: the script** ([`tools/stabilize.py`](tools/stabilize.py), step `ae`) now writes a log line after each step,
  checks the video and the keys and stops with a message if they are wrong, and can render the comp. The log of the
  first run had no line breaks (ExtendScript writes old Mac line ends unless told otherwise); fixed.
- **Added: the step `compare`**, which measures another render against the Python render, frame by frame.

## 2026-11-30: GitHub's run of the answer failed on one r of the whole-clip check

- **Why.** GitHub's run of commit `195b4f7` failed in the comparison, twice. In window 1080-1199 the whole-clip tool
  gave r 0.68 up-down, where [`docs/EXPECTED.md`](docs/EXPECTED.md) has 0.78 and the comparison allowed 0.08. Start
  frame 36 ranked first in all six windows of the check. The run of the commit before, on another of GitHub's
  machines, gave 0.80, with the same FFmpeg, OpenCV and NumPy. The frame steps of a fast window differ a little
  between computers, and in this window one large step is left out by the rule on one machine and kept on the other.
  The commit did not change the measure: on our computer the tool gives its table byte for byte as before.
- **Corrected: "r within 0.07".** [`docs/EXPECTED.md`](docs/EXPECTED.md) and [`docs/METHOD.md`](docs/METHOD.md) said
  that a Linux computer gives the same ranks and r within 0.07 of ours. Three computers now give 0.68, 0.78 and 0.80
  in that window. The texts say "within about 0.1". The comparison
  ([`tools/compare_expected.py`](tools/compare_expected.py)) allows 0.12 for r and still asks for the first rank in
  all six windows.
- **Added to entry 3 of [`docs/RESPONSES.md`](docs/RESPONSES.md):** the r values of the post's segment are from our
  computer; what we expect on another computer is the first rank, not the same r.

## 2026-11-30, night: the video stabilized with its own wiggle()

- **Added: [`docs/STABILIZE.md`](docs/STABILIZE.md) and [`tools/stabilize.py`](tools/stabilize.py).** Mick West asked
  for the drone video to be stabilized with the wiggle, end to end, with the camera's zoom. The tool tracks the
  airliner, measures the zoom of each frame from its up-down shake ([`data/zoom_curve.csv`](data/zoom_curve.csv)),
  renders the stabilized video and a comparison, checks what is left, and writes an After Effects script that applies
  the same offsets. The page links to the grain repository for the version with the grain removed.
- **Not yet run in After Effects.** The script's offsets equal those of the Python render to 0.001 px, and its syntax
  was checked; nobody has run it in After Effects yet.
- **Corrected before publication, after a review by a second AI agent:** the page presented the check after
  stabilization as a test, but the sizes and the zoom were fitted on the same edges and airliner steps; it now says so,
  and names the column "before" as the test. And the sizes came from the README's fit with the clock of 23.976 frames
  a second, while the offsets use the clock of 24 frames a second read 0.25 frame late; the tool now fits the sizes
  with its own clock (2.426 px and -1.630 px against 2.406 px and -1.606 px; the offsets changed by 0.4 px at most).

## 2026-11-30: the full answer to the challenge on X, with a tool that repeats its tests

- **Why.** The entry below lists the three corrections that the post of WSAdvisor_ led to
  (https://x.com/WSAdvisor_/status/2127372016584114270). It did not answer the post's claims one by one, and the
  tests behind our answer were not in this repository.
- **Added: [`docs/RESPONSES.md`](docs/RESPONSES.md), entry 3.** It gives the post in full and answers its claims.
  The high r on a clip of an airliner: we do not dispute the number; measured in our way the clip gives 0.90 and
  0.87, which is what chance gives to a search of this size on a slow pan. The low r on seconds 44 to 54 of the drone video: a
  search finds little there, as the post says; the two fixed settings rank first there of about 8,000 start frames,
  with the clock of 24 frames a second that was fixed on the first 10 seconds. "Method Detects Periodic Motion":
  part of it is right (the first seconds have a rhythm, and a search answers to a rhythm); the test with fixed settings asks
  for one sequence, and vibrations that we made at 12 and 13 Hz reach 0.41 at most against the two settings, with no
  start frame first. Cherry-picked segments: every window is reported. The entry also lists what the post got
  right, and names a test that could show us wrong.
- **Corrected: the entry below** said that the post "quoted two sentences of the README". The post quotes neither and
  does not name the README; it cites `docs/METHOD.md`. The entry below now says so.
- **New, and stated in the entry: a search on whole-frame positions has no power.** With the whole-frame measure of
  `tools/test_other_video.py` on positions, the full search gives 0.88 and 0.87 on drone frames 0-239, at 2 Hz:
  chance settings, not the result's (the post's clip: 0.90 and 0.87). The hold-out on those positions fails for the
  drone video too (0.96 and 0.95 on frames 0-119, then +0.07 and +0.42). The scene drifts slowly, and a slow motion
  has few independent samples. The result came from the edges of the wing and the nose. With the whole-frame measure
  it holds on frame steps: the search of frames 0-119 finds the two settings at start frame 36, and on the later
  frames they give +0.98 and +0.93, at the first of all start frames. The clip's best settings give -0.21 and -0.13
  there. The count of information is not touched: it was made on the edge measure.
- **Changed: the docstring of [`tools/test_other_video.py`](tools/test_other_video.py).** It said that a high value of
  the search on another video "would be a finding about that video". A slow motion gives a high value by chance, so
  the docstring now says that a high value is not a finding by itself and names the hold-out.
- **Added: [`tools/challenge_tests.py`](tools/challenge_tests.py),** with six commands: made vibrations against the
  fixed settings (with a full search and a hold-out on them), the shake with its frame-to-frame alternation taken
  out, the fixed settings in any 240 frames of the drone video (with other clocks, with every step kept, the size
  of the shake, and any one setting at every start frame), the fixed settings and the power check on a video of 200
  to 240 frames, a hold-out on any video (search frames 0-119, then the later frames, with the sign kept and the rank
  of the start frame), and the full search on a video's motion as filmed and run backward. `bash tools/run.sh
  challenge` runs the three that need no other video. Our numbers are in [`docs/EXPECTED.md`](docs/EXPECTED.md).
  These tests are not part of `bash tools/run.sh all` or of the comparison that GitHub runs.
- **Changed: [`tools/whole_clip.py`](tools/whole_clip.py).** The sliding correlation that leaves out large steps is
  now a function of its own (`slide_kept`), and `rank_of_36` takes the limit of that rule as an argument, so that
  the new tool can use both. The results of `tools/whole_clip.py` do not change (its table is the same file, byte
  for byte).
- **Reviews before publication (AI reviewers, not people), in two rounds.** A fact and code check, AgentAshton (an
  AI critic that argues from the public positions of a prominent advocate of the videos; not the person) and a
  reader new to the case; then a second verifier and a second new reader on the rewritten text. Their points that
  changed the entry: the post is quoted in full (a cut had removed two of its claims); "the number is right" became
  "we do not dispute the number", because we tested our series of the clip and not the post's; the first rank in
  the post's segment names its clock; the hold-out keeps the sign and gives the rank of the start frame, and it ran
  on the made vibrations (a steady rhythm keeps up to +0.51 on the second half, with a start frame that is not
  first); the size of the shake in the post's segment (20 to 28 times that of frames 0-239) is stated; a wrong
  half-sentence about frame rates is gone; a sentence that the entry's own table contradicted ("a vibration cannot
  depend on the version") is gone; the 13 Hz part of the left-right shake was taken out as a test (start frame 36
  stays first); the word "proven" in the author's own post on X has an answer; the summary is in plain words and
  says no more than the body; and the limit of 0.8 in "A test that could show us wrong" is marked as our choice,
  made after the runs.
- **Not in this repository.** The post's clip belongs to its maker. Anyone can get it from the post and run the
  tests on it; the entry gives the SHA-256 of the copy that we used.

## 2026-11-30, evening: three corrections after a challenge on X

- **Why.** A post on X (WSAdvisor_, 30 November 2026: https://x.com/WSAdvisor_/status/2127372016584114270) ran our
  search on a video of a slow pan of an aircraft and found 0.82 and 0.80, both at 2 Hz. It quoted two sentences of
  the README as rules for any video: "The chance level of this comparison is a correlation of about 0.3 to 0.5", and
  that a search "does not find 0.99". (**Corrected later on 30 November 2026:** the post did not quote these
  sentences and does not name the README. It says "you claim authentic gets r < 0.50" and gives `docs/METHOD.md` as
  its source. We found the two README sentences when we looked for what could be read in that way; see the entry
  above.) Both sentences were about this shake and our searches, but they did not say
  so, and a slow shake can reach a high correlation by chance. Our check of the post (by AI agents) then found a
  third fault, in the count of information. A fresh AI reviewer read the corrections before publication, and its
  points are in them. Thanks to the poster.
- **Corrected: the README, "Could a real camera on a real drone shake like this?".** It now gives the chance level
  of this shake and our searches (0.47 and 0.50 in the rotation search, 0.51 in the others, about 0.68 at most), and
  says that it is not a rule for every camera: it depends on how many independent samples a shake has.
- **Corrected: the README, the answer about free values.** "It does not find 0.99" is replaced: what tells a match
  from chance is r against the number of independent samples and the size of the search, and whether the setting
  holds on frames that the search did not see.
- **Corrected: the count of information** ([`docs/INFORMATION.md`](docs/INFORMATION.md),
  [`tools/information.py`](tools/information.py), its three figures, [`docs/EXPECTED.md`](docs/EXPECTED.md) and the
  check in [`tools/compare_expected.py`](tools/compare_expected.py)). The tool counted every candidate with one pooled
  number of independent samples (188 up-down, 179 left-right) and gave the match 414 and 230 bits, 378 and 194 above
  chance. The number depends on the frequency and the frame rate of the candidate, so the tool now measures it at
  each of the 125 rates of the searches' grid, with 4,000 random wiggles for each. Up-down it is 90 at the match's
  own rate, not "about 185"; the fewest of any rate are 89 and 92. The budget of all the searches is now 40.5 bits,
  not 36.5: the generous count of start frames did not cover the free sign of r and the choices of the analysis.
  The match holds 199 and 201 bits at its own rate. With every candidate counted at the fewest samples, that is 157
  and 78 bits more than all the searches can reach by chance. Counted rate by rate, the rule predicts more than the
  rotation search found (0.58 and 0.59 against 0.474 and 0.496), and the largest of the 500,000 random wiggles holds
  15.5 bits where the rule allows 18.9: near the chance level the rule errs on the side of chance. The conclusion
  does not change.
- **Corrected: the later windows.** The choice of which windows to count now costs one bit for each of the 24
  windows (any subset could have been picked), not 19 bits: 131 bits, not 136.
- **Corrected: frame steps.** INFORMATION said that frame step against frame step gives more bits (525 and 311). At
  the match's own rate a wiggle alternates from frame to frame, as the measured up-down steps do, so its chance
  correlations with the steps spread as for only 17 independent samples. The count now uses positions only.
- **Not changed.** The post also says that the method finds periodic camera motion, not a made shake. The settings
  hold on frames that no search saw, and only with the noise table of 2014 (README, Questions); this entry does not
  change that.

## 2026-11-30: how the 2014 `wiggle()` was read, step by step, and what that reading corrected

- **Added: [`docs/REVERSE_ENGINEERING.md`](docs/REVERSE_ENGINEERING.md),** at the author's request: how `wiggle()` of
  After Effects CC 12.2.1 was read from the machine code and rebuilt in [`tools/ae_wiggle.py`](tools/ae_wiggle.py),
  with short fragments of the code (hex dumps and their disassembly, with the matching C++ and Python), the check of
  the 2026 version against After Effects 26.5, the differences between the versions, and what is and is not shown.
  Four AI reviewers read the draft (a forensic provenance expert, an expert reverse engineer, a skeptical reader with
  no programming, and AgentAshton); their points were answered before publication. A figure
  ([`docs/figures/re_versions.png`](docs/figures/re_versions.png), [`tools/make_versions_figure.py`](tools/make_versions_figure.py))
  shows the shake against both versions at the same settings.
- **Added: Adobe's code signature** as the evidence that the bytes read are Adobe's: every page hash of the 2014
  expression library matches, and the signature, by "Developer ID Application: Adobe Systems, Inc.", verifies.
- **Corrected: the build date.** The texts said "built 28 January 2014" and, for a few hours, "29 January". The
  date in the file is the signing time, 29 January 2014 at 05:27 GMT, which is 28 January in California.
- **Corrected: where the 2014 installer came from.** The author downloaded it on 29 November 2026 from Adobe's own
  server, by the link on MacUpdate's list of old versions (the file's download record). The texts now say so.
- **Corrected: the After Effects check.** The dump in `aftereffects/wiggle_dump.txt` was made by an earlier version
  of `aftereffects/dump_wiggle.jsx`; the published script has not been run yet, and a run of it would add the video's
  own up-down setting. The README, ALGORITHM and SOURCES said that the published script made the file.
- **Corrected: the emulator runs.** The Mac run of the audit was compared with `tools/ae_wiggle.py` directly; the
  Windows run with the audit's own rebuild, which agrees with it to 8e-16. The README now says so.
- **Added to ALGORITHM, section 4:** the program rounds the time to the layer's time scale and keeps it within
  +-10,800 s; for whole frames of the usual frame rates this changes nothing.
- **Changed: the license and the contribution rules.** The repository now quotes short fragments of Adobe's machine
  code (LICENSE, exception 4); it holds no program file and no full disassembly. CONTRIBUTING and the pull request
  template accept a short fragment that shows one point.

## 2026-11-30, later: the whole-clip measure leaves out steps that the phase correlation got wrong

- **Why.** GitHub's run of the push of 30 November failed on `tools/whole_clip.py`: in window 1200-1319 start frame
  36 ranked 7,230th there, and first on our computer. In fast pans the phase correlation sometimes jumps to a false
  peak tens or hundreds of px away; which frames do so changes a little with the computer (the FFmpeg scaling
  differs), and one such step decides a plain correlation.
- **Changed.** The tool now leaves out the steps that are more than 6 robust SDs (1.4826 times the median absolute
  deviation) from the median of their window, in the same way for every start frame. The windows with a match lose
  0 to 5 steps.
- **Result.** Start frame 36 ranks first up-down in nine windows of 120 frames (0-239, 360-959, 1080-1319; r 0.71 in
  1200-1319, where the airliner vanishes) and left-right in seven. A Linux computer (x86-64, FFmpeg 7.1) gives the
  same windows. The entry below says "up-down in frames 0-239, 600-839 and 1080-1319" and that window 840-959 gives
  nothing; those came from wrong steps. The PASS line still needs the same six windows.
- **Added: [`docs/INFORMATION.md`](docs/INFORMATION.md)** and [`tools/information.py`](tools/information.py), after a
  critic wrote that the result is "easy to mimic on most videos once you have the parameters". It counts the bits
  that all our searches can reach by chance (about 37 for each direction) against the bits of the match (414 and
  230, so 378 and 194 more), and checks the rule against the chance level of the rotation search (predicted 0.46 and
  0.47, found 0.474 and 0.496) and of 20,000 random wiggles. A fresh AI reader's review corrected the first draft
  (a bound on chance, not on the data; each search with its own count; a cost for the choice of later windows). A
  short answer is in the README's Questions.

## 2026-11-30: Corrected: the wiggle does not stop at frame 640 (found by the AgentAshton review)

Two AI reviewers read the published revision `b8556f9`: Claude in the role of a newspaper reporter new to the case,
and AgentAshton, a critic (also Claude) that argues the view of a prominent advocate that the videos are authentic,
from that advocate's documented public positions (an AI, not the person). Each number that they gave was checked against the
data of this repository before a text changed.

- **Corrected: where the wiggle is found.** The README ("The rest of the video") and `docs/METHOD.md` (section 5)
  said that a measure on the clouds finds the 12 Hz wiggle in frames 240-639 "and not in frames 640-959". That is
  wrong. AgentAshton found it, and we confirmed it with a script of our own. **The cause was our tools' clock:** they
  compute the wiggle at 23.976 frames a second at the frame time, as the search found it, and the cloud test used
  that clock. It drifts away from the clock that `tools/fit_wiggle.py`, section 5, fits on frames 0-119 (24 frames a
  second, sampled 0.25 frame late) by 0.001 frame for each frame, so near frame 700 it is about half a frame off.
  With the 24 clock and nothing fitted, start frame 36 ranks first of 8,192 up-down in frames 0-239, 600-839 and
  1080-1319, and first of 7,562 left-right in every window from 0 to 1439 except 240-359 and 840-959. Frames
  1278-1280, where the airliner vanishes, are in the window 1200-1319. Windows 240-359, 840-959 and 1440-1679 give
  nothing (cuts, zooms, fast motion). New tool: `tools/whole_clip.py`, in the quick steps and in the comparison.
  Every existing tool default and every existing expected value stays the same.
- **Adobe's notice, quoted in full and tested.** The texts quoted parts of Adobe's notice of 1 April 2014 (a post by
  Todd Kopriva). The whole sentence also says that the bug "caused results to be biased toward negative results, as
  well as causing excessive flat regions in the function's graph". The reporter asked us to test that. New tool:
  `tools/check_adobe_notice.py`. Over 510 common settings the rebuilt 2014 `wiggle()` has a mean of -0.049 (65 % of
  the settings negative) against -0.002 for the 2026 one; its spread is 16 % smaller; flat steps 1.7 % against
  1.5 %. At random points neither noise is biased. So the rebuilt 2014 function shows the negative bias, and the flat
  regions only weakly.
- **Who checked what.** "An independent audit" could read as a person. It is now "the second AI audit (Codex)"
  everywhere, and the top of the README says who did what. The emulator runs of the 2014 noise by that audit are now
  stated as evidence (`docs/ALGORITHM.md`, section 6); `docs/SOURCES.md` no longer says that nothing of the Adobe
  files was run.
- **Scope.** The title stays. A five-sentence summary at the top gives the scope: firm in frames 0-239; with the 24
  clock in windows up to frame 1319; the expression engine, which Premiere Pro and Media Encoder also carry. One
  pair of numbers (0.99 and 0.94) is given with its model; the sentence that put 0.99 and 0.94 in "a timeline of 24
  frames a second" is gone (they are values at 23.976).
- **"Three times better"** was true up-down only (0.218 against 0.072 px); left-right it is two times (0.221 against
  0.106 px). Now "two to three times" in the README, `docs/METHOD.md` and `docs/VERIFY.md`. The entry of 29
  November below keeps the old words.
- **The property column** of the README table is now "best-fitting property (neighbors fit nearly as well)".
  Property 9 gives 0.95 up-down and Y Rotation 0.93.
- **"The same 36, by a method that shares nothing"** counted one start twice. The grain's 36 was known before the
  shake search, and the same AI agents did both. Now: within the first cycle of the noise the shake alone picks 36;
  beyond it, the grain decides.
- **"Number for number"** said too much: two sizes and a drift are fitted for each direction, and the clock is
  chosen. Now "frame by frame, with the sizes, a drift and the clock fitted" (`docs/ALGORITHM.md`,
  `tools/ae_wiggle.py`, `docs/METHOD.md` section 3).
- **The other videos.** The README now gives the free search (0.64 and 0.67 on other videos against 0.93 and 0.83),
  a strict power count (planted wiggles found at r 0.8 or more on both axes: 20 windows of 10 videos, best control
  0.28), how the set was chosen, and that a critic can choose a set. The reporter read two of the videos as two
  uploads of one 2011 video, and so did our own text in `docs/RESPONSES.md`. Their pages show two different videos
  (47 s and 104 s) of one claimed sighting in Jerusalem, posted by two accounts as views from two places; so the
  count of 19 videos stands, and the texts now say what the two are. Sources: a link for DOW-UAP-PR051 (DVIDS);
  for the Gimbal copy, the Senate hearing video and the dashcam video the table now says that our records have no
  link to an official file (the dashcam row had said "posted online", which our records do not show). `docs/METHOD.md`, section 2, lists
  every search that ran before the drone's settings were chosen; section 5 says what the controls do not test.
- **"No step depends on an AI's judgment"** (`docs/RESPONSES.md`) was too glib. It now lists the errors that AI
  agents made and that this file records, and says what guards the work now and what does not.
- **Sources.** `docs/SOURCES.md` names Adobe's own download server first for the 12.2.1 installer (the audit
  compared four samples of it with the copy read here, which was downloaded from it), and the Timeline dates the installer from Adobe's server,
  not from MacUpdate.
- **Plain words.** A glossary entry for each of: cycle of the noise, clock, chance level, randomized copy, power
  check, phase correlation, CPU emulator, debug setting, second AI audit. The 86-word sentence of "How strong is
  this?" is now six short ones. A "What this adds" paragraph.
- **The comparison.** Two new checks (21 in all). `docs/EXPECTED.md` had said "15 pass and 4 not run" for the
  quick steps; the tools gave 16 and 3. Now 18 and 3.
- **Open, proposed tests (not claims).** Whether the size of the wiggle follows the zoom of the scene (which would put
  the shake on the timeline's own camera), the full search grid on the control windows with power, and a test of the
  satellite video. `docs/METHOD.md`, section 5.

## 2026-11-29: a correction of the test on other videos (a fault in our tool, set off by OpenCV 5.0.0)

In the first version of `tools/test_other_video.py` (commit `1983ab6`) the result depended on the OpenCV version.
There were two parts:

- **The trigger, in OpenCV 5.0.0.** `cv2.phaseCorrelate(src1, src2, window)` takes `src1` and `src2` as input
  arrays, which it should not change. OpenCV 5.0.0 multiplies both pictures by the window and writes the products
  back into the caller's arrays: after the call, each array equals the original times the window (measured). It does
  this only when the picture size needs no padding for the Fourier transform (576 x 324 and 80 x 64 yes; 577 x 323
  and 81 x 63 no); for other sizes it works on a padded copy. OpenCV 5.1.0 does not change its inputs in our test.
  We have not checked OpenCV's change log.
- **The fault, in our code.** In `motion_of`, frame k+1 was `src2` of call k and `src1` of call k+1, and it was the
  same array both times, with no copy. With OpenCV 5.0.0, call k left it multiplied by the window, and call k+1
  multiplied it again. So in every pair after the first, a picture with the window applied twice was compared with
  a picture with the window applied once. Our own lessons from an earlier analysis already said to pass copies to
  `phaseCorrelate` in OpenCV 5.0; the tool did not.
- **What that did.** On the drone video the faulty steps still followed the correct ones (correlation 0.98), but
  they were 6 % too large up-down and 27 % too large left-right, with an extra error of about 0.1 px a step, against
  a shake of 0.44 and 0.33 px a step. The match confidence fell from 0.79 to 0.60. The rows that changed are exactly
  the videos whose crop needs no padding (20 of 20 videos); the others gave the same numbers to three decimals.
- **Why we did not see it.** `opencv-python-headless` was not in `requirements.txt`, and every run was on one
  computer with OpenCV 5.0.0. GitHub's run of `1983ab6` stopped on the missing package. A run in a fresh environment
  made from `requirements.txt` (OpenCV 5.1.0) then gave 0.931 and 0.829 on the drone video, where we had 0.870 and
  0.752. Both were found on the day of the commit.
- **The correction.** `motion_of` now passes copies (`a.copy(), b.copy()`), so OpenCV cannot change the stored
  frames, and OpenCV 5.0.0 and 5.1.0 give the same numbers. OpenCV is in `requirements.txt`. All 46 windows and the
  power check were run again, and
  [`data/other_videos_shake.tsv`](data/other_videos_shake.tsv), [`docs/RESPONSES.md`](docs/RESPONSES.md),
  [`docs/EXPECTED.md`](docs/EXPECTED.md) and the comparison have the new numbers. 39 of the 47 rows changed.
- **Effect.** The drone video: 0.931 and 0.829 (was 0.870 and 0.752). Windows with power: still 29 of 46, but not
  the same windows; there the highest control is 0.28, as before. Without power the highest is 0.32 (was 0.28), in
  the visual-effects studio's video. None of the After Effects hoax windows has power now (one had before). The free
  search: at most 0.64 and 0.67 (was 0.65 and 0.67). The Reaper video: power in 4 of 6 windows, as before. The
  conclusion does not change.

## 2026-11-29: the same test on other videos, after two public criticisms

Two posts on X asked for the same test on other videos, and one said that the result would be the same on an
ordinary MQ-9 Reaper video ([`docs/RESPONSES.md`](docs/RESPONSES.md) quotes and links both). Added:
`tools/test_other_video.py` (the shake test on any video, with a check on the drone video, which is now part of the
quick steps and of the comparison), and its results on other videos in `data/other_videos_shake.tsv`. No video came
near the drone video, among them a real MQ-9 turret video. No claim changed. The grain test on other videos, which
the same posts asked for, is in the grain repository, https://github.com/MickWest/MH370-Noise-Generator.

## 2026-11-29: after the first publication, a second AI audit (Codex)

Codex (an AI agent, not a person) audited the first published revision, `a175630`. Its report and tools are in
[`audit/`](audit/). It repeated every step (16 of 16 checks passed) and confirmed the match on the pixels, on a
second encode and with the 2014 Mac and Windows noise routines run in an emulator. It found these errors; each was
checked again with the tools of this repository before the text was changed:

- **The permutation formula** in `docs/ALGORITHM.md`, section 1, had a third lookup. Taken literally it matches 0
  of 78 lines of After Effects' own values. The tool had the right form. Corrected.
- **The frame rate.** The README said that a timeline of 23.976 fits better than 24. That held only with the
  sampling time fixed at the frame time. With the sampling time free and a hold-out (fit on frames 0-119, predict
  frames 120-239), 24 frames a second, 0.25 frame late, predicts three times better. `tools/fit_wiggle.py` has a
  new section 5 for this test, and the texts now give 24 as the likely rate.
- **The start-frame search** was described as complete. It covers the first cycle of the noise only; the sampled
  frames do not repeat after it, and frame 98,242 fits nearly as well (0.974 and 0.907). The grain rejects the far
  starts. The texts now say so, and "the best of the others" says that it leaves out the neighbors of 36.
- **The planted control.** One trial was called "the limit of the search". Ten trials give 9 of 10 found at half
  unrelated power and 2 of 10 at three quarters. Corrected.
- **Chance level.** On randomized copies of the measurement the full search reached 0.507, so "below 0.50" is the
  value for this measurement and not a ceiling of chance. Stated.
- **The date of the noise change.** We wrote that it was unknown. Adobe announced it on 1 April 2014 for CC 2014
  (18 June 2014); CC 2014.2 still has the old noise behind a debug setting. Stated, with Adobe's notice.
- **The program.** Premiere Pro and Media Encoder carry the same expression library, so the shake names After
  Effects' expression engine, not the program that rendered the file. Stated.
- **The grain** stays fixed on the screen while the scene shakes (measured by the audit). Added.
- **Octaves.** The rebuilt function computed at least one octave and had no upper limit; the program adds nothing
  for 0 or less and uses at most 10. The function now refuses values outside 0 to 10.
- **The checkers.** `tools/compare_expected.py` gave success on an empty folder and on a search table of three
  rows; it now fails when no check ran, checks the row count of each search table, uses tighter limits, and with
  `--all` fails on any check that did not run. `tools/check_after_effects.py` let a fallback search for another
  seed turn a corrupted line into a match, and dropped a zeroed third number of a 3D layer; a line now matches
  only at its stated reading, and the third number is dropped only for layers that the script makes as 2D. Its
  self-test now includes both corruptions. The workflow now fails when the comparison fails.

## 2026-11-29: before the first publication

- **The version of the program.** The first comparison used the noise of After Effects 2026 and found the two
  settings at a fit of 0.57 and 0.70. A draft conclusion at that point said that each expression explained less than
  half of the shake and that the rest, with an odd-even step of 0.58 px, was a second, unknown motion. That was
  wrong. The After Effects installer of January 2014, downloaded from Adobe's server, was then read: its noise table differs, and with it
  the same settings fit at 0.99 and 0.94, and the odd-even step is part of the wiggle.
- **The seed is the layer number minus 1.** The first texts said that the seed of a wiggle is the number of its
  layer, so that seeds 1 and 2 were layers 1 and 2. The check against After Effects 26.5 (the author ran the
  script) showed that the top layer has seed 0; the 2014 code has the same routine. So the two wiggles were on
  layers 2 and 3, or they called `seedRandom()` with 1 and 2. The fit does not change: it uses the seeds. The
  searches had begun at seed 1; a run with seed 0 was added (it finds only a relative of the up-down setting, at
  0.72).
- **The check against After Effects.** The first comparison matched 2 of 78 lines. The noise function and the
  formula were right; the comparison program read four things wrongly (the seed; the third number of a 2D layer;
  the frame time of a 23.976 composition; the limits of Opacity). With those corrected, 78 of 78 lines agree to
  5.0e-10. [`docs/ALGORITHM.md`](docs/ALGORITHM.md), section 6.
- **A reader's review of the whole folder.** An AI reader who had not seen the analysis ran the folder from a clean
  copy and found 12 points. Changed for them: the three commands of step 4 wrote the same file, so that the
  comparison failed for a reader who typed them (each now writes its own); "each needs every one of its settings"
  was too strong (the frame rate and the property number are not sharp, and the texts now say so); "the timeline
  started 36 frames before" now says what the 36 counts from; "the whole picture is moved" now names what the
  tools measure; "the grain does not shake" was not tested here and is withdrawn; a count of left-out start frames
  was wrong in the text (34 to 38, not 35 and 37); the texts now say why 0.99 and 0.94 stand beside 0.98 and 0.91,
  and 150,000 beside 300,000; the limits (one Mac build of 2014, never run; no other program tested; the 24.000
  against 23.976 frames a second) are stated; the glossary has seven more words; the tools explain the sign of r;
  the second figure has close-up panels around start frame 36. A second pass of the same reader found that the
  README gave "78 of 78" without the first result of 2 of 78, and named layers 2 and 3 as a fact (for 2014 the
  seed rule is read from code, and two `seedRandom()` calls fit as well); both are now stated.
- **A review of the two figures** by a second AI reader: the label "largest of the other start frames" left out
  the neighbors of frame 36 without saying so (they score 0.3 to 0.4); the caption said that only sizes and a
  drift were fitted, without the search that chose the settings; "the one place where the lines part" is now "the
  one large gap"; the title of the second figure no longer says "only the 2014 version".
- **The figure.** Two reviews by an AI reader who had not seen the analysis: the title now gives the two values and
  says "fit"; the fault of the measurement at frames 36 and 37 is marked, with the fit without those frames; the
  fitted sizes, the chance level and the way the settings were found are in the note. The author asked for blue and
  red in place of blue and black.
