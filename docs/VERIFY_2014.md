# A request: run one script in an old After Effects

**In short.** If you still have a version of Adobe After Effects from 2014 or earlier installed (CC 12 or CS6, for
example), you can do the one check of this work that is still open. Run one small script, which takes a few
seconds, and send us the text that it shows. A result that disagrees with ours is as welcome as one that
agrees.

**Two runs have reached us** (CS6 11.0.4 and CS5.5 10.5, both on Windows, 5 December 2026). Both give our numbers
on every line ([status](#status)). A run of CC 12, the version of the video's time, is the one that we still need
most.

- **Time:** about 10 minutes.
- **You need:** After Effects in a version before CC 2014 (before 18 June 2014), **already installed**, on a Mac or
  on Windows. Adobe's old update installers will almost certainly not install it on a computer that lacks it
  ([below](#you-need-a-copy-that-is-already-installed)).
- **You do:** six steps, [below](#the-steps). No setting of After Effects has to change: the script can run
  without the right to write files.
- **You send:** the text that the script shows, as a [GitHub issue](#how-to-send-the-result) or by e-mail to
  mick@mickwest.com.

A second check, for versions from CC 2014 (13.0) to 17.6, is
[further down](#a-second-check-the-hidden-switch-versions-130-to-176).

## Why we ask

This repository says that the camera shake of the 2014 "drone" video is the output of `wiggle()`, a function of After
Effects, with the noise that After Effects had before June 2014 (the [README](../README.md)).

`wiggle()` has two parts. One part chooses where to read the noise, from the property, the layer and the time. The
other part is the noise itself. We know the first part from today's After Effects, which we ran, and from a reading
of the 2014 program's machine code. We know the old noise from Adobe's own 2014 code, which ran in an emulator (a
program that executes another program's machine code). **But nobody has run the 2014 program (CC 12.2.1) itself.** So one thing
is read and not tested: that the 2014 program puts the two parts together as we say
([`ALGORITHM.md`](ALGORITHM.md), section 7). Two older versions, CS6 and CS5.5, have now run the script and put them
together in that way ([status](#status)); CC 12.2.1 is still not run.

A run of this script in an old After Effects tests exactly that, with Adobe's own program, number by number.

**What a result can change.** The match between the video and Adobe's old noise does not depend on this run: Adobe's
own noise numbers fit the video. What the run tests is what we say made those numbers: `wiggle(12, 1)` on the X
Rotation of layer 2 and `wiggle(13, 1)` on the Y Rotation of layer 3, in a timeline that starts 36 frames before the
video. If the old program gives other numbers for these settings, we will say so here and correct the texts.

## Which versions help

| Your version | What the run tests |
|---|---|
| **CC 12** (12.0 to 12.2.1, June 2013 to early 2014). Best: **12.2.1**, the version that we read | The request above: the whole function in the program of the video's time |
| **CS6** (11.x) and earlier | The same, for an older version. Runs of CS6 11.0.4 and CS5.5 10.5, both on Windows, gave the old noise on every line ([status](#status)). A run on a Mac or of another version still helps |
| **CC 2014 (13.0) to 17.6** (2014 to early 2021) | The new noise, and the [hidden switch](#a-second-check-the-hidden-switch-versions-130-to-176) for the old one. A run of CC 2015 13.5 on Windows gave the new noise on every line ([status](#status)); the switch is not yet tested |
| 17.7 and later | Nothing new: version 26.5 was run, and it gives the new noise. A run is still welcome as a check of the script |

The version is in the About box: **After Effects > About After Effects** on a Mac, **Help > About After Effects** on
Windows.

## You need a copy that is already installed

**This request is for people who still have an old After Effects installed:** on an old computer, in a studio that
kept its old versions, or beside a newer version. If that is you, you need no download: go to
[the steps](#the-steps).

**If you do not have it installed, we know of no way to get it today.** Adobe's download server still holds the
update installers of that time, but an update needs the program to be there already. On 4 December 2026 the author
ran the Mac update installer of 12.2.1 on an old Mac with no After Effects on it, and it did not work. So these
files will almost certainly not put After Effects on a computer that lacks it. Please do not spend your time on
that route: a copy that is installed already is what counts.

Use only a copy that you have a licence for. We do not ask anyone to get round a licence check, and please do not
send us any file of Adobe's.

**The update installers, for the record.** They are of use only on a computer that has After Effects CC 12 (or
CC 2014, for 13.2) and lacks the last update. Any version 12 serves this request, so even there you do not need
them. We read these addresses on 4 December 2026; each answered with the size and the date shown.

| Version | Mac | Windows |
|---|---|---|
| CC 12.2.1 (the version that we read) | [AfterEffects_CC_12_2_1_ftr.dmg](https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg) (415,375,792 bytes, 12 February 2014) | [AfterEffects_CC_12_2_1_ftr.zip](https://download.adobe.com/pub/adobe/aftereffects/win/12.x/AfterEffects_CC_12_2_1_ftr.zip) (305,865,066 bytes, 12 February 2014) |
| CC 12.2 | [AfterEffects_CC_12_2_ftr.dmg](https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_ftr.dmg) (415,308,861 bytes, 13 December 2013) | [AfterEffects_CC_12_2_ftr.zip](https://download.adobe.com/pub/adobe/aftereffects/win/12.x/AfterEffects_CC_12_2_ftr.zip) (305,859,907 bytes, 13 December 2013) |
| CC 2014.2 (13.2), for the second check | [AfterEffects_CC_13_2_ftr.dmg](https://download.adobe.com/pub/adobe/aftereffects/mac/13.x/AfterEffects_CC_13_2_ftr.dmg) (528,691,637 bytes, 15 December 2014) | [AfterEffects_CC_13_2_ftr.zip](https://download.adobe.com/pub/adobe/aftereffects/win/13.x/AfterEffects_CC_13_2_ftr.zip) (461,774,114 bytes, 15 December 2014) |

- **Only the Mac file of 12.2.1 was tried,** on a Mac with no After Effects, as said above. We have not tried the
  Windows files or the other Mac files.
- **The Mac file of 12.2.1 has a known fingerprint:** its SHA-256 is in [`SOURCES.md`](SOURCES.md), and an outside
  replication got the same value from its own download. We have no such value for the other five files.
- **A Creative Cloud subscription** may offer older versions in the Creative Cloud app (the "Other versions" entry
  of an app). We do not know how far back that list goes today.

## The steps

The script runs in two ways, and the result is the same text. Choose one.

| | Way 1: nothing is written | Way 2: one file is written |
|---|---|---|
| The setting "Allow Scripts to Write Files and Access Network" | stays off | you turn it on |
| What the script does | reads values inside After Effects and shows them in a window | the same, and it writes one text file |
| What you send | the text that you copy from the window, or a picture of the window | the file |

Two steps come first in both ways:

1. **Get the script.** Save
   [`verify_wiggle.jsx`](https://raw.githubusercontent.com/MickWest/MH370x-Camera-Shake/main/aftereffects/verify_wiggle.jsx)
   to a folder of your own, such as the Desktop (right-click the link, then "Save Link As" or "Download Linked
   File"). It is a text file of about 320 lines, and you can read it first:
   [`aftereffects/verify_wiggle.jsx`](../aftereffects/verify_wiggle.jsx).
2. **Start After Effects, and save your work.** The script makes a new, empty project. After Effects asks to save an
   open project first.

### Way 1: without the setting (nothing is written)

Use this way if you do not want to let a script write files. The setting "Allow Scripts to Write Files and Access
Network" is off unless you once turned it on (step 3 of way 2 says where it is). With it off, After Effects does not
let a script write a file or use the network: that is what the setting is for.

3. **Run the script.** Choose **File > Scripts > Run Script File...** and pick `verify_wiggle.jsx`.
4. **Wait a few seconds.** A window appears. Its first lines say which noise this After Effects has, and give
   sixteen numbers. Under them is a box with all the numbers as text.
5. **Copy the text.** Click in the box, then press Ctrl+A and Ctrl+C (Cmd+A and Cmd+C on a Mac).
6. **Send us the text** ([below](#how-to-send-the-result)). It ends with `{done=33 lines}`. If your copy does not
   end that way, a part is missing.

If the copy does not work in your version, take a screenshot or a photo of the window. Its first lines hold the main
result.

### Way 2: with the setting (one text file is written)

3. **Allow scripts to write files.** Turn on "Allow Scripts to Write Files and Access Network".
   - Versions up to about 2018: **Preferences > General**. (Preferences is in the **After Effects** menu on a Mac and
     in the **Edit** menu on Windows.)
   - Later versions: **Preferences** (or **Settings**) **> Scripting & Expressions**.
4. **Run the script.** Choose **File > Scripts > Run Script File...** and pick `verify_wiggle.jsx`.
5. **Wait a few seconds.** The same window appears, and it names the file that the script wrote. The name of the
   file starts with `wiggle_values_`. It is beside the script, or on the Desktop if the script could not write there.
6. **Send us the file** ([below](#how-to-send-the-result)). You can then turn the setting off again.

In both ways you can close the project without saving.

### What the script does, and what the window says

**What the script does.** It makes eight small compositions with plain layers, puts one `wiggle()` expression on each
tested property, and asks After Effects for the value at each frame. It renders nothing, reads none of your files,
saves no project and does not use the network. In way 1 it writes nothing at all; in way 2 it writes one text file.
The text holds the version of After Effects, the name of the operating system, the date and time, and the numbers.
It holds no name and no folder path. (In way 2 the window shows where the file is. Leave that line out of a picture
if you do not want your folder names seen.)

**What the window says.** Its second line is one of three things:

| First check | Meaning |
|---|---|
| "OLD noise" | The numbers are those of our rebuilt 2014 function. This is what we expect before CC 2014 |
| "NEW noise" | The numbers are those of our rebuilt 2026 function. This is what we expect from CC 2014 on |
| "NEITHER" | The numbers are neither. This is the most useful result: the program does something that we did not read |

**The form of the text.** Every item is in braces, and the lines are short, so that the text survives a paste into
a web form or an e-mail. Quote marks, wrapped lines and other line ends do not matter to our reader.

**If something goes wrong,** send us what you have: the text of an error message, a picture of the window, or a text
that stops early.

## How to send the result

- **On GitHub (preferred, because it is public):**
  [open an issue with the form "Wiggle values from an old After Effects"](https://github.com/MickWest/MH370x-Camera-Shake/issues/new?template=old_version_run.md).
  Paste the text into the form where it says so, or drag the file into the box to attach it. Fill in the version and
  the system, and submit.
- **By e-mail:** send the text or the file to mick@mickwest.com, with the version of After Effects and the system.

Tell us if you want to be named. We record each result in [`CHANGES.md`](../CHANGES.md), with credit unless you ask
for none.

## What we expect

We write this before any result, so that a result can be read against it.

`wiggle(12, 1)` on the X Rotation of layer 2, and `wiggle(13, 1)` on the Y Rotation of layer 3, in a timeline of
23.976 frames a second, at frames 36 to 43:

| Noise | X Rotation of layer 2 | Y Rotation of layer 3 |
|---|---|---|
| Old (2014) | +0.629230 +0.437091 -0.103951 +0.115796 -0.283785 +0.241261 -0.437105 -0.566776 | +0.134800 -0.297265 +0.397701 +0.709587 +0.097062 -0.119669 -0.921983 -0.216736 |
| New (2026) | -0.878535 -0.403665 -0.018409 -0.124745 -0.014052 -0.403203 +0.182181 +0.357824 | -0.341135 -0.009622 -0.684919 -0.309754 +0.125348 +0.356849 +1.108734 +0.624687 |

The window shows these eight values for each of the two. In the text they are the 37th to 44th value of the first
two properties. The numbers come from the rebuilt functions of [`tools/ae_wiggle.py`](../tools/ae_wiggle.py), with a
frame of 1/23.976 s, as After Effects counts it and as `tools/check_after_effects.py` reads it.

**Corrected on 5 December 2026, after the first result.** The table first gave the values for a frame of
1001/24000 s, because the command line of `tools/ae_wiggle.py` uses that for any rate near 23.976 (so do its
self-test and [`EXPECTED.md`](EXPECTED.md), step 1). The first run gave the values for 1/23.976 s. The old values
differed from these by at most 0.00005; for example, the old noise on X Rotation was +0.629239 +0.437110 -0.103944
+0.115804 -0.283781 +0.241251 -0.437059 -0.566815. Nothing else in this section changed. (Later on 5 December the
tool, its self-test, `EXPECTED.md` and the script were changed to 1/23.976 s too: [`CHANGES.md`](../CHANGES.md).)

1. **CC 12 (12.0 to 12.2.1):** the old numbers, on every line with `wiggle()`. The other lines of the file test what
   goes into the formula: other properties, other layers, a layer that starts later, `seedRandom()`, octaves and
   five frame rates. We expect each of them to agree with the rebuilt 2014 function, with the readings that today's
   After Effects confirmed. One reading is from the 2014 code alone: Anchor Point has the fixed number 2 there.
2. **CS6 and earlier:** the old numbers, but we hold this loosely. An outside replication ran the noise routine of
   CS6 11.0.2 in an emulator and got the old noise; we did not check that run, and we read nothing else of CS6.
3. **CC 2014 (13.0) to 17.6:** the new numbers, and the old numbers with the hidden switch on (below).
4. **17.7 and later:** the new numbers.

**If a result differs.** The text tells us where. If the first two lines differ, the settings that we name for the
video are wrong for that version, and we will say so at the top of the README. If only other lines differ, one
reading of an input is wrong for that version, and we will correct it in [`ALGORITHM.md`](ALGORITHM.md). In each
case the result goes into [`CHANGES.md`](../CHANGES.md) as it is.

**How we read a result.** With a tool of this repository, which anyone can run on the file, or on the text saved
as a file:

```bash
python3 tools/check_after_effects.py wiggle_values_YOUR_FILE.txt --version both
```

It compares each property with the rebuilt 2014 function and with the rebuilt 2026 function, and says which one
the text follows. For the first two lines it also gives the correlation with the shake that we measured in the video:
0.98 and -0.91 with the old noise, -0.56 and 0.67 with the new.

## A second check: the hidden switch (versions 13.0 to 17.6)

Adobe changed the noise in CC 2014 (13.0, June 2014). Version 13.2 still holds the old noise behind a hidden debug
setting, `UseBuggyWiggleMath`, and settings files of versions up to 17.6 (February 2021) still list that setting
([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 5.5). We think that a user who knew the name could
switch the old noise on. **We have not tested it,** because we have no version with the switch. If you have a
version from 13.0 to 17.6 installed, you can.

1. Run the script as above. Keep the text or the file. We expect "NEW noise".
2. Quit After Effects.
3. Find the file `Debug Database.txt` in the settings folder of that version:
   - Mac: `~/Library/Preferences/Adobe/After Effects/<version>/`
   - Windows: probably `%APPDATA%\Adobe\After Effects\<version>\` (we have not seen a Windows copy)
4. Make a copy of that file, so that you can put it back.
5. Open it in a plain text editor and find the line that starts with `UseBuggyWiggleMath`. The line has the name,
   then the value, then the default value, with a tab between them. Change the first `false` to `true`, and save.
6. Start After Effects and run the script again. If the switch works, the message now says "OLD noise".
7. Quit After Effects and put your copy of `Debug Database.txt` back.

Send us both results, and say which run had the switch on. Tell us also if the line was not there, or if the change
did nothing: that answers the question too. Some versions have a console panel with a "Debug Database View" that
may change the same setting; we have not used it.

## Status

- **4 December 2026:** the request is open. No run of an old version has reached us.
- **4 December 2026, later:** the author ran the Mac update installer of 12.2.1 on an old Mac with no After Effects
  on it. It did not work. The request is now for people who have an old version installed already.
- **5 December 2026:** the first run, by a reader who asked not to be named
  ([issue 5](https://github.com/MickWest/MH370x-Camera-Shake/issues/5)): After Effects CS6 11.0.4.2 on Windows 10,
  with the setting (way 2). The window said "OLD noise". `tools/check_after_effects.py --version both` reads the
  file: all 33 lines give the numbers of the rebuilt 2014 function (largest difference 5e-10; the file prints 9
  decimals). With the 2026 function, 28 of the 33 lines do not match; the 5 that do print only the time. The two
  lines with the settings of the video correlate with the measured shake at +0.976 and -0.912. So CS6 has the old
  noise, and it puts the inputs together as we read them in the 2014 code, also Anchor Point as property number
  2, which we had read only in the code. We did not check the version or the system, and a file cannot show which
  program made it. A run of CC 12.2.1 is still open.
- **5 December 2026, second run:** by Blue Gold Armory (@BlueGoldArmory on X), by e-mail, who keeps an old Creative
  Suite installed "as a backup for legacy client projects": After Effects CS5.5 10.5.0.253 on Windows 10. The text
  ends with "OLD noise". The checker gives the same result as for CS6: 33 of 33 lines match the rebuilt 2014
  function, and the two lines with the settings of the video give +0.976 and -0.912. Every value equals the value
  of the CS6 run to the last printed digit; only the line with the version and the time differs. That is what one
  function gives. It also means that the text alone cannot show which version made it; the sender has offered a
  picture of the run. Both texts are in [`aftereffects/runs/`](../aftereffects/runs/): the CS6 file as attached
  to issue 5, and the CS5.5 text as sent in the e-mail. We gave the CS5.5 file its name, in the form that the
  script uses for its own files. Both texts give the system as "Windows 7/64 6.2", where the senders gave Windows
  10. That is probably how these old versions see Windows 10: Windows reports version 6.2 to programs made before
  Windows 8.1. We have not checked this.
- **5 December 2026, third run:** by @frankcavallino on X, with a picture of the About box ("Adobe After Effects
  CC, 2015.0 Release, Version 13.5.0.347"): After Effects CC 2015 13.5.0.347 on Windows, with script version 2.
  The window said "NEITHER". The checker reads the text: all 33 lines give the numbers of the rebuilt 2026
  function (largest difference 5e-10), and with the 2014 function only the 5 lines that print the time match. So
  13.5 has the new noise, as we expected for CC 2014 and later, and the rebuilt 2026 function holds in a program
  of 2015. The two lines with the settings of the video correlate with the measured shake at -0.558 and +0.672,
  not at +0.976 and -0.912 as in CS6 and CS5.5. The window should have said "NEW noise". The "NEITHER" is the
  fault of version 2 that version 3 corrects (below): frame 37 was 0.0000267 from the value that version 2 stored,
  and the limit is 0.00002. Every value differs from the CS6 text on the 28 lines with a wiggle, so this text is
  not a copy of an earlier one. But anyone can compute these numbers with our tools, so only the picture of the
  About box shows the version. The same reader then ran version 3 in the same program: the window said "NEW
  noise", and every value is the same as in the version-2 run. The hidden switch was not tested in these runs.
  Both texts are in [`aftereffects/runs/`](../aftereffects/runs/), with the empty line that the copy added after
  each line taken out (no value changed).
- **The script** (version 2) was written for this request. Before 5 December 2026 it ran only against a stand-in
  for After Effects. There it runs to its end with and without the right to write files, and the checker reads the
  text of the file and of the window, also after the damage of an e-mail. In After Effects it has run twice: way 2
  ran to its end in CS6 11.0.4 on Windows, and the window showed the result; CS5.5 10.5 on Windows gave the whole
  text (the way was not stated). Way 1 (without the right to write files) is not known to have run in After
  Effects. If it fails in your version, the error message is what we need.
- **The script, version 3** (5 December 2026): only the four values that the window compares for its verdict
  changed. Version 2 had the values for a frame of 1001/24000 s. They were near enough for the old noise, but in a
  version with the new noise (CC 2014 and later) the window would have said NEITHER. The run of 13.5 above shows
  it, and version 3 in the same 13.5 says "NEW noise". The values that the script writes, and the checker, did not
  change.
- **Related:** the list of all checks, with and without our tools, is in [`VERIFY.md`](VERIFY.md). How we handle
  reports is in [`CONTRIBUTING.md`](../CONTRIBUTING.md).
