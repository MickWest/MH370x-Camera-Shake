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
from each of the two expression engines of After Effects 26.5x89 (2026). The author made the file on 29 November
2026 with [`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx). It holds numbers only, no part of the program. 190,803 bytes,
SHA-256 `619846105e3c470df4b18c18c914a0ec61fb4defe37270bfd1dfdc29f698e8ee`. The rig lines of that
file come from the first version of the script, which had the tilt on layer 1; the script now puts it on layer 2.

## The After Effects files that were read (not in this repository)

| Version | File | Size (bytes) | SHA-256 |
|---|---|---|---|
| After Effects CC 12.2.1, Mac | The update installer `AfterEffects_CC_12_2_1_ftr.dmg` (made 29 January 2014) | 415,375,792 | `76c48c74860f853c3400c272f7beb7187ed6b6e92d53ea5ee45cb670d6b69ef9` |
| | In it: `Adobe After Effects CC.app/Contents/Frameworks/BEE.dylib` (built 28 January 2014; the expressions, with `wiggle()`) | 7,978,448 | `994fe3efc304511d348f041a97cb8a8c27fadf7a9563887dfb2a73c0ffe768e0` |
| After Effects 2025 (25.6.6), Mac | `BEE.dylib` | 31,373,056 | `92e77ab5a1409a9c2247bcc19b3900c608749f1487a3441d0a6e99d065e5b49c` |
| After Effects 2026 (26.5.0), Mac | `BEE.dylib` | 23,027,952 | `8c9cdd16b98e4626bbd61b4f0fca825277a7733b9cc9f732f0fe00c32e1cf9a1` |

The files were read with standard tools (a list of the function names, and a disassembly). Nothing of them was
run, and no part of them is in this repository: not the files, not their code, not a disassembly.
[`ALGORITHM.md`](ALGORITHM.md) describes what the code does and where to look in your own copy.

**Where to get version 12.2.1.** The update installer of After Effects CC 12.2.1 for Mac can be downloaded for
scholarly research from MacUpdate's list of old versions of After Effects:
https://adobe-after-effects.macupdate.com/app/mac/3151/adobe-after-effects/old-versions (the entry "12.2.1",
dated 14 February 2014, 415.4 MB). The copy read here is the author's own, with the SHA-256 above; we did not
download the file from that page, so compare the SHA-256 of your download. The installer is an Adobe patch
installer that holds the whole application. It can be read without installing or running anything: a tool such as
7-Zip opens the disk image, and the application's files are in the archive
`payloads/AdobeAfterEffects12AllTrial-290114014417/AdobeAfterEffects12AllTrial-290114014417.zip` inside it.

The same page lists version 13.2 (19 December 2014). The audit read it: it has both noises (ALGORITHM.md,
section 7). Adobe's own server also holds both installers (the links are in [`audit/Audit.md`](../audit/Audit.md)).

**Adobe's notice of the change:** "what's new and changed in the next major update to After Effects CC, coming
soon", Adobe's After Effects blog, 1 April 2014, as the Wayback Machine captured it on 6 April 2014:
https://web.archive.org/web/20140406110749/http://blogs.adobe.com/aftereffects/2014/04/new-changed-after-effects-cc-2014.html.
It says that the implementation of the Perlin noise "has had a long-standing bug", that it "has been fixed", and
that "the wiggle expression method ... will render differently in this version". We read the capture on 29
November 2026.

## The independent audit

[`audit/`](../audit/): the report of an independent audit by Codex (an AI agent) of the first published revision
(`a175630`), with its tools and results. It names the other files it used: a second encode of the video from the
case collection (not in this repository) and the program libraries of After Effects CC 12.2.1 and 13.2 (Mac) and
12.2.1 (Windows), which its emulator tests read from the reader's own copy.

## Other sources

- The repository on the grain of the two videos: https://github.com/MickWest/MH370-Noise-Generator. It found the
  frame offset 36 of the drone video's grain (the grain of video frame f has the generator's frame number f + 36).
- Ken Perlin, "An image synthesizer", Computer Graphics (SIGGRAPH 1985 proceedings) 19 (3), 287-296: the noise
  function. The program's noise function has the structure of Perlin's later reference code `noise3`.
- The form of the call, `wiggle(freq, amp, octaves = 1, amp_mult = 0.5, t = time)`, with these defaults, is as the
  program's code has it. Adobe documents the function in the expression language reference of the After Effects
  User Guide; Adobe's help site refused our automated request, so that page was not checked for this repository.
- The main thread on the videos: https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/
