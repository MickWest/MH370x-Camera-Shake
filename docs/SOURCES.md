# Sources

## The video

| File | What it is | SHA-256 |
|---|---|---|
| [`videos/drone.mp4`](../videos/drone.mp4) | The "drone" video: YouTube's 2016 re-encode of the upload of 12 June 2014, as the Wayback Machine captured it on 7 January 2019. 1280 x 720, 24 frames a second, 3,282 frames, 17 MB | `f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251` |

It is the same file, byte for byte, as `videos/drone.mp4` of the repository on the grain of the two videos,
https://github.com/MickWest/MH370-Noise-Generator. That repository documents where the file comes from and how
that was checked against the archive's own digests (its `docs/PROVENANCE.md` and `tools/check_provenance.py`).
[`tools/measure_shake.py`](../tools/measure_shake.py), the one tool that reads the video, prints whether its input has this SHA-256.

## The measured table

[`data/measured_shake.csv`](../data/measured_shake.csv) is the output of [`tools/measure_shake.py`](../tools/measure_shake.py) on that file: the place of the wing edge
and of the nose edge in frames 0 to 239. The tool makes it again in a few seconds and compares.

## The values that After Effects computed

[`aftereffects/wiggle_dump.txt`](../aftereffects/wiggle_dump.txt): the values of 39 properties with a `wiggle()` expression, at 48 or 300 frames,
from each of the two expression engines of After Effects 26.5x89 (version 26.5, build 89; 2026). The two engines are
named "extendscript" and "javascript-1.0", and they give the same values ([`ALGORITHM.md`](ALGORITHM.md), section 6).
The author made the file on 29 November
2026 with an earlier version of [`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx) (the published script has not
been run yet; [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 4). It holds numbers only, no part of the program. 190,803 bytes,
SHA-256 `619846105e3c470df4b18c18c914a0ec61fb4defe37270bfd1dfdc29f698e8ee`. The rig lines of that
file come from the first version of the script, which had the tilt on layer 1; the script now puts it on layer 2.
(The "rig" comp of the script is the one meant to carry the video's two wiggles. So the file has no line for the
video's own up-down setting, `wiggle(12, 1)` on X Rotation of layer 2; it has the left-right setting, on Y Rotation of
layer 3: [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 4.)

## The After Effects files that were read (not in this repository)

You need this section only if you want to check the machine code yourself. It names the program files that were
read, with the SHA-256 of each (a fingerprint of a file: any change to the file changes it), and it says where to get
the 2014 installer.

| Version | File | Size (bytes) | SHA-256 |
|---|---|---|---|
| After Effects CC 12.2.1, Mac | The update installer `AfterEffects_CC_12_2_1_ftr.dmg` (made 29 January 2014) | 415,375,792 | `76c48c74860f853c3400c272f7beb7187ed6b6e92d53ea5ee45cb670d6b69ef9` |
| | In it: `Adobe After Effects CC.app/Contents/Frameworks/BEE.dylib` (signed by Adobe on 29 January 2014 at 05:27 GMT, 28 January in California; the expressions, with `wiggle()`) | 7,978,448 | `994fe3efc304511d348f041a97cb8a8c27fadf7a9563887dfb2a73c0ffe768e0` |
| After Effects 2025 (25.6.6), Mac | `BEE.dylib` | 31,373,056 | `92e77ab5a1409a9c2247bcc19b3900c608749f1487a3441d0a6e99d065e5b49c` |
| After Effects 2026 (26.5.0), Mac | `BEE.dylib` | 23,027,952 | `8c9cdd16b98e4626bbd61b4f0fca825277a7733b9cc9f732f0fe00c32e1cf9a1` |

We read the files with standard tools (a list of the function names, and a disassembly: the machine code written out
as a list of the processor's instructions, which a person can read), and we ran nothing of them. After the first
publication, the second AI audit (Codex) ran the noise routines of the 2014 Mac and Windows builds and of 13.2 in a
CPU emulator, in a Linux container; no Adobe application was run
([`ALGORITHM.md`](ALGORITHM.md), section 6). The files are not in this repository. [`ALGORITHM.md`](ALGORITHM.md)
describes what the code does and where to look in your own copy, and
[`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md) quotes short fragments of the machine code (hex dumps and their
disassembly) to show how the Python was derived; it is not a full disassembly.

**Where to get version 12.2.1.** Adobe's own download server holds the update installer of After Effects CC 12.2.1
for Mac: https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg. The server
gives it 415,375,792 bytes and the date 12 February 2014. The audit compared four samples of 4,096 bytes of that
file with the copy read here, and all four matched
([`audit/results/AdobeDownloadSamples.json`](../audit/results/AdobeDownloadSamples.json)): a spot check that the
server gives the same file. The copy read here was
downloaded by the author on 29 November 2026 from that URL, by the link on MacUpdate's list below (the file's
download record), and has the SHA-256 above; compare the SHA-256 of your download. Its expression library carries
Adobe's code signature ([`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md), section 1). MacUpdate's list of old versions of
After Effects also lists it:
https://adobe-after-effects.macupdate.com/app/mac/3151/adobe-after-effects/old-versions (the entry "12.2.1",
dated 14 February 2014, 415.4 MB). The installer is an Adobe patch installer that holds the whole application. It
can be read without installing or running anything: a tool such as 7-Zip opens the disk image, and the
application's files are in the archive
`payloads/AdobeAfterEffects12AllTrial-290114014417/AdobeAfterEffects12AllTrial-290114014417.zip` inside it.

Version 13.2 (December 2014) is on the same server:
https://download.adobe.com/pub/adobe/aftereffects/mac/13.x/AfterEffects_CC_13_2_ftr.dmg. The audit read it: it has
both noises ([`ALGORITHM.md`](ALGORITHM.md), section 7).

The Windows update installers of 12.2.1 and 13.2, and those of 12.2 for both systems, are on the same server.
[`VERIFY_2014.md`](VERIFY_2014.md) lists all six addresses with the sizes and dates that the server gave on
4 December 2026. They are updates, and they need the program to be installed already: the author ran the Mac file
of 12.2.1 on an old Mac with no After Effects on it, and it did not work.

**Adobe's notice of the change:** "what's new and changed in the next major update to After Effects CC, coming
soon", a post by Todd Kopriva on Adobe's After Effects blog, 1 April 2014, as the Wayback Machine captured it on 6
April 2014:
https://web.archive.org/web/20140406110749/http://blogs.adobe.com/aftereffects/2014/04/new-changed-after-effects-cc-2014.html.
It says: "The implementation of the Perlin noise algorithm used by After Effects has had a long-standing bug that
caused results to be biased toward negative results, as well as causing excessive flat regions in the function's
graph. This bug has been fixed." And: "The result is that the wiggle expression method, the Wiggle Transforms shape
layer operator, and various other features that use this form of noise will render differently in this version of
After Effects." We read the capture on 29 November 2026. The rebuilt 2014 function shows the negative bias
([`ALGORITHM.md`](ALGORITHM.md), section 3; [`tools/check_adobe_notice.py`](../tools/check_adobe_notice.py)).

## Motion blur

[`CONTRAILS.md`](CONTRAILS.md) measures a motion blur on the airliner and gives it in After Effects' terms. What it
says about those terms comes from three published pages. A program read them for us on 4 December 2026; the
statements below are in our words. Adobe's own help site refused our automated request, so the current help pages
were not checked. Nothing here was tested in After Effects.

- Adobe After Effects CS4 User Manual (last updated 21 December 2009), the section on motion blur, in a copy at
  https://www.manualsdir.com/manuals/753846/adobe-after-effects-cs4.html?page=234 . It says that the shutter angle
  is in degrees and stands for the exposure of a rotating shutter, that the shutter phase is the offset of the
  shutter's opening against the start of a frame, and that a phase of -90 with an angle of 180 gives a blur centered
  on the object. Our program gave us this page as a summary, so we did not compare its wording.
- Chris and Trish Meyer, "Motion Blur Musings", ProVideo Coalition, 6 February 2008:
  https://www.provideocoalition.com/motion_blur/ . It says that After Effects CS3 changed the default shutter phase:
  before, it was 0 degrees, and the blur started at the frame and ran forward in time; since CS3 it is minus half
  the shutter angle, so that half of the blur is before the frame time and half after it.
- Mark Christiansen, "Tip: Create Cinematic Motion Blur in After Effects (and in life)", ProVideo Coalition, 3 April
  2009: https://www.provideocoalition.com/tip_create_cinematic_motion_blur_in_after_effects_and_in_life/ . It says
  that with a phase of -90 and an angle of 180 the shutter opens 90 degrees before the frame time and stays open 90
  degrees after it.

## The second AI audit (Codex)

[`audit/`](../audit/): the report of an audit by Codex (OpenAI's AI coding agent; a second AI, not a person) of the
first published revision (`a175630`, the name that git gives to that saved state of this repository), with its tools
and results. It names the other files it used: a second encode of the video (another copy of the same video,
compressed separately) from the case collection (not in this repository) and the program libraries of After Effects CC
12.2.1 and 13.2 (Mac) and 12.2.1 (Windows), which its emulator tests read from the reader's own copy.

## The other videos

[`data/other_videos_shake.tsv`](../data/other_videos_shake.tsv) gives the source of each of the 19 videos of the
test on other videos, with the SHA-256 of the copy used. Two of them are two different videos of one claimed
sighting in Jerusalem in January 2011, posted by two accounts (47 s and 104 s long), not two copies of one file.
The videos are not in this repository. For three of them our records have no link to an official file: the video
shown at the US Senate hearing of 19 April 2023, the Gimbal copy, and a dashcam video from the author's case files.

## Other sources

- The repository on the grain of the two videos: https://github.com/MickWest/MH370-Noise-Generator. It found the
  frame offset 36 of the drone video's grain (the grain of video frame f has the generator's frame number f + 36).
- Ken Perlin, "An image synthesizer", Computer Graphics (SIGGRAPH 1985 proceedings) 19 (3), 287-296: the noise
  function. The program's noise function has the structure of Perlin's later reference code `noise3`.
- The form of the call, `wiggle(freq, amp, octaves = 1, amp_mult = 0.5, t = time)`, with these defaults, is as the
  program's code has it. Adobe documents the function in the expression language reference of the After Effects
  User Guide; Adobe's help site refused our automated request, so that page was not checked for this repository.
- The main thread on the videos: https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/
