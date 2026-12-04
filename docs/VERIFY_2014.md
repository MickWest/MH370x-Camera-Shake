# A request: run one script in an old After Effects

**In short.** If you still have a version of Adobe After Effects from 2014 or earlier installed (CC 12 or CS6, for
example), you can do the one check of this work that nobody has done. Run one small script, which takes a few
seconds, and send us the text file that it writes. A result that disagrees with ours is as welcome as one that
agrees.

- **Time:** about 10 minutes.
- **You need:** After Effects in a version before CC 2014 (before 18 June 2014), **already installed**, on a Mac or
  on Windows. Adobe's old update installers will almost certainly not install it on a computer that lacks it
  ([below](#you-need-a-copy-that-is-already-installed)).
- **You do:** steps 1 to 6 [below](#the-steps).
- **You send:** one text file, as a [GitHub issue](#how-to-send-the-file) or by e-mail to mick@mickwest.com.

A second check, for versions from CC 2014 (13.0) to 17.6, is [further down](#a-second-check-the-hidden-switch-versions-130-to-176).

## Why we ask

This repository says that the camera shake of the 2014 "drone" video is the output of `wiggle()`, a function of After
Effects, with the noise that After Effects had before June 2014 (the [README](../README.md)).

`wiggle()` has two parts. One part chooses where to read the noise, from the property, the layer and the time. The
other part is the noise itself. We know the first part from today's After Effects, which we ran, and from a reading
of the 2014 program's machine code. We know the old noise from Adobe's own 2014 code, which ran in an emulator (a
program that executes another program's machine code). **But nobody has run the 2014 program itself.** So one thing
is read and not tested: that the 2014 program puts the two parts together as we say
([`ALGORITHM.md`](ALGORITHM.md), section 7).

A run of this script in an old After Effects tests exactly that, with Adobe's own program, number by number.

**What a result can change.** The match between the video and Adobe's old noise does not depend on this run: Adobe's
own noise numbers fit the video. What the run tests is what we say made those numbers: `wiggle(12, 1)` on the X
Rotation of layer 2 and `wiggle(13, 1)` on the Y Rotation of layer 3, in a timeline that starts 36 frames before the
video. If the old program gives other numbers for these settings, we will say so here and correct the texts.

## Which versions help

| Your version | What the run tests |
|---|---|
| **CC 12** (12.0 to 12.2.1, June 2013 to early 2014). Best: **12.2.1**, the version that we read | The request above: the whole function in the program of the video's time |
| **CS6** (11.x) and earlier | The same, for an older version. We expect the old noise, but we read nothing of these versions ourselves |
| **CC 2014 (13.0) to 17.6** (2014 to early 2021) | The new noise, and the [hidden switch](#a-second-check-the-hidden-switch-versions-130-to-176) for the old one |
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

1. **Get the script.** Save
   [`verify_wiggle.jsx`](https://raw.githubusercontent.com/MickWest/MH370x-Camera-Shake/main/aftereffects/verify_wiggle.jsx)
   to a folder that you can write to, such as the Desktop (right-click the link, then "Save Link As" or "Download
   Linked File"). It is a text file of about 270 lines, and you can read it first:
   [`aftereffects/verify_wiggle.jsx`](../aftereffects/verify_wiggle.jsx).
2. **Start After Effects, and save your work.** The script makes a new, empty project. After Effects asks to save an
   open project first.
3. **Allow scripts to write files.** Turn on "Allow Scripts to Write Files and Access Network".
   - Versions up to about 2018: **Preferences > General**. (Preferences is in the **After Effects** menu on a Mac and
     in the **Edit** menu on Windows.)
   - Later versions: **Preferences** (or **Settings**) **> Scripting & Expressions**.
4. **Run the script.** Choose **File > Scripts > Run Script File...** and pick `verify_wiggle.jsx`.
5. **Wait a few seconds.** A message appears. It says which noise this After Effects has, and where the file is.
6. **Send us the file.** Its name starts with `wiggle_values_`. It is beside the script, or on the Desktop if the
   script could not write there.

You can then close the project without saving, and turn the setting of step 3 off again.

**What the script does.** It makes eight small compositions with plain layers, puts one `wiggle()` expression on each
tested property, and asks After Effects for the value at each frame. It renders nothing, reads none of your files,
saves no project and does not use the network. The file that it writes holds the version of After Effects, the name
of the operating system, the date and time, and the numbers. It holds no name and no folder path.

**What the message says.** One of three things:

| Message | Meaning |
|---|---|
| "OLD noise" | The numbers are those of our rebuilt 2014 function. This is what we expect before CC 2014 |
| "NEW noise" | The numbers are those of our rebuilt 2026 function. This is what we expect from CC 2014 on |
| "NEITHER" | The numbers are neither. This is the most useful result: the program does something that we did not read |

**If something goes wrong,** send us what you have: the text of an error message, or a file that stops early. The
script writes the file again after every line, so a run that stops still leaves the lines before the stop.

## How to send the file

- **On GitHub (preferred, because it is public):**
  [open an issue with the form "Wiggle values from an old After Effects"](https://github.com/MickWest/MH370x-Camera-Shake/issues/new?template=old_version_run.md).
  Drag the text file into the text box to attach it, fill in the version and the system, and submit.
- **By e-mail:** send the file to mick@mickwest.com, with the version of After Effects and the system.

Tell us if you want to be named. We record each result in [`CHANGES.md`](../CHANGES.md), with credit unless you ask
for none.

## What we expect

We write this before any result, so that a result can be read against it.

`wiggle(12, 1)` on the X Rotation of layer 2, and `wiggle(13, 1)` on the Y Rotation of layer 3, in a timeline of
23.976 frames a second, at frames 36 to 43:

| Noise | X Rotation of layer 2 | Y Rotation of layer 3 |
|---|---|---|
| Old (2014) | +0.629239 +0.437110 -0.103944 +0.115804 -0.283781 +0.241251 -0.437059 -0.566815 | +0.134808 -0.297272 +0.397674 +0.709596 +0.097085 -0.119639 -0.921980 -0.216757 |
| New (2026) | -0.878539 -0.403692 -0.018406 -0.124754 -0.014044 -0.403201 +0.182142 +0.357871 | -0.341132 -0.009632 -0.684896 -0.309795 +0.125353 +0.356805 +1.108736 +0.624714 |

These are the first two lines of the file, at the 37th to 44th value. The numbers come from
`python3 tools/ae_wiggle.py` ([`EXPECTED.md`](EXPECTED.md), step 1, has the first column).

1. **CC 12 (12.0 to 12.2.1):** the old numbers, on every line with `wiggle()`. The other lines of the file test what
   goes into the formula: other properties, other layers, a layer that starts later, `seedRandom()`, octaves and
   five frame rates. We expect each of them to agree with the rebuilt 2014 function, with the readings that today's
   After Effects confirmed. One reading is from the 2014 code alone: Anchor Point has the fixed number 2 there.
2. **CS6 and earlier:** the old numbers, but we hold this loosely. An outside replication ran the noise routine of
   CS6 11.0.2 in an emulator and got the old noise; we did not check that run, and we read nothing else of CS6.
3. **CC 2014 (13.0) to 17.6:** the new numbers, and the old numbers with the hidden switch on (below).
4. **17.7 and later:** the new numbers.

**If a result differs.** The file tells us where. If the first two lines differ, the settings that we name for the
video are wrong for that version, and we will say so at the top of the README. If only other lines differ, one
reading of an input is wrong for that version, and we will correct it in [`ALGORITHM.md`](ALGORITHM.md). In each
case the result goes into [`CHANGES.md`](../CHANGES.md) as it is.

**How we read a file.** With a tool of this repository, which anyone can run:

```bash
python3 tools/check_after_effects.py wiggle_values_YOUR_FILE.txt --version both
```

It compares each line with the rebuilt 2014 function and with the rebuilt 2026 function, and says which one the
file follows. For the first two lines it also gives the correlation with the shake that we measured in the video:
0.98 and -0.91 with the old noise, -0.56 and 0.67 with the new.

## A second check: the hidden switch (versions 13.0 to 17.6)

Adobe changed the noise in CC 2014 (13.0, June 2014). Version 13.2 still holds the old noise behind a hidden debug
setting, `UseBuggyWiggleMath`, and settings files of versions up to 17.6 (February 2021) still list that setting
([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 5.5). We think that a user who knew the name could
switch the old noise on. **We have not tested it,** because we have no version with the switch. If you have a
version from 13.0 to 17.6 installed, you can.

1. Run the script as above. Keep the file. We expect "NEW noise".
2. Quit After Effects.
3. Find the file `Debug Database.txt` in the settings folder of that version:
   - Mac: `~/Library/Preferences/Adobe/After Effects/<version>/`
   - Windows: probably `%APPDATA%\Adobe\After Effects\<version>\` (we have not seen a Windows copy)
4. Make a copy of that file, so that you can put it back.
5. Open it in a plain text editor and find the line that starts with `UseBuggyWiggleMath`. The line has the name,
   then the value, then the default value, with a tab between them. Change the first `false` to `true`, and save.
6. Start After Effects and run the script again. If the switch works, the message now says "OLD noise".
7. Quit After Effects and put your copy of `Debug Database.txt` back.

Send us both files, and say which run had the switch on. Tell us also if the line was not there, or if the change
did nothing: that answers the question too. Some versions have a console panel with a "Debug Database View" that
may change the same setting; we have not used it.

## Status

- **4 December 2026:** the request is open. No run of an old version has reached us.
- **4 December 2026, later:** the author ran the Mac update installer of 12.2.1 on an old Mac with no After Effects
  on it. It did not work. The request is now for people who have an old version installed already.
- **The script** was written for this request and was run only against a stand-in for After Effects: it runs to its
  end there, it stops with a message when it cannot write, and the checker reads every line that it writes. It has
  not yet run in After Effects itself. If it fails in your version, the error message is what we need.
- **Related:** the list of all checks, with and without our tools, is in [`VERIFY.md`](VERIFY.md). How we handle
  reports is in [`CONTRIBUTING.md`](../CONTRIBUTING.md).
