# How `wiggle()` of After Effects CC 12.2.1 (2014) was rebuilt from its machine code

This document tells, step by step, how the expression function `wiggle()` of Adobe After Effects CC 12.2.1 was
read from the program's machine code, how [`tools/ae_wiggle.py`](../tools/ae_wiggle.py) was written from that
reading, and what shows that the Python gives the numbers that the 2014 program computed, and what does not.

**The idea in plain words.** `wiggle()` takes its numbers from a table that the program builds from a fixed start
number, so every computer gets the same table. One step makes a number from -4096 to 4095. In the 2014 program that
step treats the result as a number that cannot be negative. It works like a car's odometer that rolls back from
0000 past zero to 9999: -1 becomes 4,294,967,295. So every negative number in the table becomes a very large
positive one, and the table, and every `wiggle()` made from it, differs from today's. The figure shows the effect
at the settings found in the video: the 2014 noise follows the shake, today's does not.

![The measured shake against wiggle() of 2014 and of 2026, at the same settings](figures/re_versions.png)

*The camera shake measured in the drone video (blue) against `wiggle()` at the settings found in the video, with the
2014 noise (red, left) and with the 2025-2026 noise (amber, right). Each panel is the repository's fit
(`tools/fit_wiggle.py`): two sizes and a slow drift, fitted for each version on its own. r = 0.99 and 0.94 with the
2014 noise, 0.57 and 0.70 with today's. Drawn by [`tools/make_versions_figure.py`](../tools/make_versions_figure.py).*

**How to read this document.** You do not need sections 1 to 3 to follow the result. They are the record for
experts: which Adobe files were read (section 1), how the machine code was read (section 2), and the code itself
(section 3). The evidence that the reading is right is in sections 4 and 6:

- **Section 4:** After Effects 26.5 computed its own `wiggle()` values. After four corrections of how the inputs were
  read, made from that dump, the Python agrees with all 78 lines. This tests the reading on the 2026 program, not on
  the 2014 one.
- **Section 6.3:** Adobe's own 2014 noise routine, run in an emulator, gave exactly the Python's numbers at all 4,576
  test points.
- **Section 6.6:** the settings were found with the 2026 noise. Then the 2014 noise, as the bytes give it, with
  nothing else changed, raised the fit from 0.57 and 0.70 to 0.99 and 0.94.
- **Section 6.9:** what is not shown, and the tests that are still open.

Section 5 lists the differences between the 2014 and the 2026 code. Only one of them, (a), matters for the video.
Section 5.4 quotes Adobe's own blog post of 1 April 2014: the old noise had a long-standing bug, fixed in the next
major version. Section 5.5 follows the hidden switch that kept the old noise in later versions. A SHA-256, used
below to name each file, is a fingerprint of a file: a code computed from every byte of the file, which changes if
any byte changes.

**Who did what.** Claude (Anthropic's AI model, in Claude Code) read the machine code and wrote the Python on
29 November 2026; Mick West ran a dump script in After Effects 26.5 that day (section 4); Codex (OpenAI's AI coding
agent) did the second AI audit ([`audit/Audit.md`](../audit/Audit.md)). Claude wrote this document on 30 November
2026 from a new reading of the same files and revised it after four AI reviews (Claude as a forensic examiner, a
reverse engineer, a lay reader, and a critic arguing the positions of Ashton Forbes, not the real person). No person
outside the work has checked it.

**About the fragments.** This document quotes short fragments of Adobe's machine code: hex dumps and disassembly,
each about 10 to 30 instructions. They are quoted to show how the public Python was derived, for research and
interoperability. The Adobe files themselves are not in this repository. Every fragment comes from a command that
Claude ran on 30 November 2026, and the command is given with it. In the listings, tabs are shown as spaces, and
**every comment after `;` is Claude's**, not part of the program's output. The annotations that `objdump` adds after
`##` (for example `<__ZTS19BEE_PaintEffectBase+0x18>`) name only the nearest symbol before an address. They do not
name the constant.

**Labels.** Each statement of fact has one of three labels:

- **(read)**: read from the machine code with the command shown. Here "read" means that an AI agent read it.
- **(measured)**: a number that a program gave when it ran (our code, the audit's code, or After Effects 26.5).
- **(inferred)**: a conclusion that the bytes or the runs do not show directly.

**The Python described.** `tools/ae_wiggle.py`, SHA-256 `c49397cea78eb9da0d64aa42faa1cd9b023cee689c0c0cd559b5a973ecb89f30`
at the time of writing (working copy of 30 November 2026). Against the audited revision `a175630`, `git diff a175630
-- tools/ae_wiggle.py` shows two changed docstring lines and the octave check (lines 102-104); the table, noise and
formula code is the same (measured). Later edits of its text change the hash, not the code; line numbers below refer
to this version.

---

## 1. The files

### 1.1 What was read

**What this table is for.** It names each Adobe file that was read, with its size and its SHA-256 fingerprint. With
these, anyone can check that they have the identical file. The file that matters is `BEE.dylib`, the expression
library of After Effects: the part of the program that computes expressions such as `wiggle()`. "Mach-O" is the
format of program files on a Mac, and "PE" the format on Windows. x86-64 and arm64 are two kinds of processor: the
2014 library is built for x86-64, and the 2025 and 2026 libraries for arm64. A "universal" file is a container that
can hold builds for several processors; these two hold only an arm64 build.

| Product and version | File | Architecture | Bytes | SHA-256 |
|---|---|---|---|---|
| After Effects CC 12.2.1 update for Mac (the installer) | `AfterEffects_CC_12_2_1_ftr.dmg` | (disk image) | 415,375,792 | `76c48c74860f853c3400c272f7beb7187ed6b6e92d53ea5ee45cb670d6b69ef9` |
| In it: the application archive | `AfterEffects_CC_12_2_1_ftr/payloads/AdobeAfterEffects12AllTrial-290114014417/AdobeAfterEffects12AllTrial-290114014417.zip` | (zip) | 421,120,384 | `80694b9a140c4043c3efb462df652a2fceb3093c1f453564c5f381bed397a4d0` |
| In the archive: the expression library, version 12.2 | `Assets1/universal/Professional/Adobe After Effects CC.app/Contents/Frameworks/BEE.dylib` | Mach-O x86-64, one architecture, with symbols | 7,978,448 | `994fe3efc304511d348f041a97cb8a8c27fadf7a9563887dfb2a73c0ffe768e0` |
| After Effects 2026, 26.5.0.89, installed | `Adobe After Effects 2026.app/Contents/Frameworks/BEE.dylib` | Mach-O universal file with one arm64 part (at file offset 16,384, 23,011,568 bytes) | 23,027,952 | `8c9cdd16b98e4626bbd61b4f0fca825277a7733b9cc9f732f0fe00c32e1cf9a1` |
| After Effects 2025, 25.6.6.4, installed | `Adobe After Effects 2025.app/Contents/Frameworks/BEE.dylib` | the same form (arm64 part at 16,384, 31,356,672 bytes) | 31,373,056 | `92e77ab5a1409a9c2247bcc19b3900c608749f1487a3441d0a6e99d065e5b49c` |

The audit also read two files that Claude did not read
([`audit/results/VersionEvidence.json`](../audit/results/VersionEvidence.json),
[`audit/results/WindowsEvidence.json`](../audit/results/WindowsEvidence.json)):

| Product and version | File | Bytes | SHA-256 |
|---|---|---|---|
| After Effects CC 12.2.1 for Windows, `Support Files/BEE.dll` | PE, x86-64 | 9,173,928 | `ac77e0ba4f12a0f681d466d17864403b60fe2339e1c3d64b32ecb23dc8ff090b` |
| After Effects CC 2014.2 (13.2) for Mac, `BEE.dylib` (installer `AfterEffects_CC_13_2_ftr.dmg`, 528,691,637 bytes, SHA-256 `c4b9f82f1a4b5b52ac41108620ede1636c3d5a17fd05e77d5736541258536dc7`) | Mach-O x86-64 | 8,144,000 | `f34bac58d0ad58a37aed35f8394118aa04e1cb16f171456c147acf6ad96efa0a` |

Version data of the 2014 library (`plutil -p` of `Info.plist`, `otool -l`; read): `CFBundleVersion` 12.2, "Adobe
Product Build" 5, "12.2, © 1992–2014 Adobe Systems Incorporated"; `LC_UUID` (an identity code that the build tools
write into the file) B1CEB2D6-3EEF-3A3A-96AE-8E6C8D28A8E3;
minimum macOS 10.6, SDK 10.7. The installer names the update "Adobe After Effects CC (12.2.1) update".

**Times in the 2014 files, each with its source (read):**

| Time | Source | Zone |
|---|---|---|
| 2014-01-29 05:27:00 GMT (28 January, 21:27 Pacific) | the signing time inside Adobe's code signature (section 1.3) | GMT, the signer's clock |
| 2014-01-29 01:48:30 | the zip entry of `BEE.dylib` (Python `zipfile`) | none (zip times have no zone) |
| 2014-01-29 09:55:19 UTC | the disk image's entry of the archive (`TZ=UTC 7z l -slt`; without `TZ=UTC`, 7-Zip shows it as 01:55:19 Pacific) | UTC (HFS+) |
| 12 February 2014, 20:23:47 GMT | `Last-Modified` of Adobe's server for the installer (section 1.2) | GMT |

So this document says: **signed by Adobe on 29 January 2014 at 05:27 GMT (28 January in California).**

### 1.2 How the files were obtained

- **2014.** Mick West owned After Effects in 2014. The copy examined here is the 12.2.1 update installer that
  he downloaded on 29 November 2026 from Adobe's own download URL, by the link on MacUpdate's
  list of old versions. The file's download metadata record this (read with `xattr` and `stat`): Chrome began the
  file at 09:47:18 Pacific and finished it at 09:49:39 (17:47:18 and 17:49:39 UTC); `kMDItemWhereFroms` holds
  `https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg?sdid=ZP46FDL2` and the
  referring site `https://adobe-after-effects.macupdate.com/`. Claude read the installer with `7z` and Python's
  `zipfile`; the disk image was not mounted, and nothing was installed or run. The audit took the library again from
  the same installer and got the same SHA-256 ([`audit/results/VersionEvidence.json`](../audit/results/VersionEvidence.json)).
- **Adobe's server today** (`curl -sI`, 30 November 2026): HTTP 200, 415,375,792 bytes, `Last-Modified: Wed, 12 Feb
  2014 20:23:47 GMT` (measured). The audit compared four ranges of 4,096 bytes of the server's file with the
  downloaded copy, and they matched ([`audit/results/AdobeDownloadSamples.json`](../audit/results/AdobeDownloadSamples.json)).
  That is 16,384 of 415,375,792 bytes. **A second full download:** Alex Boge downloaded the installer from the same
  URL on 30 November 2026 for an outside replication (issue 3), and its SHA-256, that of the archive in it and that
  of `BEE.dylib` are those of the table above
  ([his hashes](https://github.com/DrestinBlack/mh370-drone-video-shake-and-edits/blob/2b3e3b00c5dd51989d4e52fa6610e037b90cb400/results/hashes.txt)).
  (Until 3 December 2026 this line said that no one had hashed a second full download.) The code signature (section
  1.3) is the stronger evidence that the bytes are Adobe's.
- **2025 and 2026.** The files of the applications installed on Mick West's Mac.
- **Mac 13.2.** Mick West downloaded it the same way on the same day (09:46:07 to 09:46:33 Pacific, the same kind of
  Adobe URL and referring site). The audit read that download.
- **Windows 12.2.1.** The audit fetched it from Adobe's server
  (https://download.adobe.com/pub/adobe/aftereffects/win/12.x/AfterEffects_CC_12_2_1_ftr.zip). It fetched 45,088,768
  of the package's 305,865,066 bytes, enough to reach the library; the library's CRC and length matched the package's
  index ([`audit/results/WindowsEvidence.json`](../audit/results/WindowsEvidence.json)). So there is no hash of the
  whole package.

### 1.3 Are the bytes Adobe's? The code signature

**In short.** The 2014 library carries Adobe's digital signature: signed by Adobe on 29 January 2014 at 05:27 GMT
(28 January in California), by the signer's own clock. Apple's tool verifies it, and so does an independent check at
the signing time (Adobe's certificate has since expired). A signature of this kind works like a wax seal stamped over
every page of a letter: anyone can see whether each seal is intact, a change to any page breaks its seal, and only
the owner of the stamp (here Adobe's signing key) can make a new one. Here the "pages" are 1,937 blocks of 4,096
bytes, which cover everything before the signature, all the code included. So the bytes that were read are the bytes
that Adobe signed (inferred from the cryptography; "What this shows", at the end of this section). The details below
are for experts.

The 2014 library carries an embedded Apple code signature (read with the commands of section 7, step 3):

- **Signer:** "Developer ID Application: Adobe Systems, Inc." (team JQ525L2MZD), issued by Apple's "Developer ID
  Certification Authority" under the "Apple Root CA". The Adobe certificate was valid from 21 February 2012 to
  21 February 2017.
- **Page hashes:** the code directory holds 1,937 SHA-1 hashes of 4,096-byte pages, which cover bytes 0 to 7,930,032
  of the file, everything before the signature. All 1,937 match the file (measured). The covered bytes include all
  code, the start value of the noise generator at 0x563840 and the constant pool. CDHash
  `e85f1535f8b58c199f62b7e92380e0872055cfd4`.
- **The signature:** the CMS signature over the code directory verifies (`openssl cms -verify`, measured). The
  certificate chain verifies to the Apple Root CA of the macOS root store (SHA-256 fingerprint
  `B0:B1:73:0E:CB:C7:FF:45:05:14:2C:49:F1:29:5E:6E:DA:6B:CA:ED:7E:2C:68:C5:BE:91:B5:A1:10:01:F0:24`) at the signing
  time, with Apple's critical extensions ignored (OpenSSL 3.1.0 does not know them). At today's date the same check
  fails with "certificate has expired" (measured).
- **The signing time** is 2014-01-29 05:27:00 GMT. It is the signer's own clock: there is no countersigned timestamp
  from a timestamp authority (measured: `codesign -dvvv` shows "Signed Time" and no "Timestamp").
- **Apple's own tool** (macOS 27.2.1, run outside the agent's command sandbox): `codesign --verify --verbose=4`
  reports "valid on disk" and "satisfies its Designated Requirement" (measured). Inside the restricted sandbox the
  same command gave `CSSMERR_TP_NOT_TRUSTED`; the sandbox blocks the trust services (inferred).

The 2025 and 2026 libraries are signed by "Developer ID Application: Adobe Inc. (JQ525L2MZD)", with a timestamp
(2026: 27 August 2026), and `codesign --verify` reports them valid (measured).

**What this shows.** A changed library would need Adobe's signing key. So the bytes that were read are the bytes that
Adobe signed in January 2014 (inferred from the cryptography). It does not show where the library was used, or that a
user ran this build.

---

## 2. The method

This section tells how the machine code was read: the tools, how the functions were found by their names, how an
address in the code leads to a place in the file, how the constants were decoded, and what the table set-up, the noise
function and the expression function do. Machine code is the program as the processor reads it: a list of
instructions, each stored as a few bytes at a numbered address. The section is a record for experts who want to
repeat the reading. What was found is in section 3, and the tests of it are in sections 4 and 6.

### 2.1 Tools

These programs print what is inside a program file without running it: `nm` lists the names of the functions,
`otool` and `objdump` print the machine code as instructions (and `otool` also the layout of the file), `xxd` prints
the raw bytes, `codesign` and OpenSSL check the signature, and p7zip opens the installer.

macOS 27.2.1 on Apple silicon. `nm` (llvm-nm), `otool` (cctools-1040), `objdump` (Apple LLVM 21.0.0), `xxd`
(2025-08-24), `codesign`, OpenSSL 3.1.0, p7zip 16.02, Python 3.11.13 with NumPy 2.4.6. Nothing of Adobe was run.
Claude only read the bytes.

### 2.2 Find the functions

**In short.** The 2014 library still holds the names of its functions, so a search by name finds the noise function
and `wiggle()`. In the listing, a name such as `__Z11BEEp_Noise3PdS_` is the form that the compiler stores: it adds
the types of the arguments to the name. "Demangled" means turned back into the readable form, here
`BEEp_Noise3(double*, double*)`. The hexadecimal number in front of each name (base 16; the text writes such numbers
with 0x in front) is its address, the place of the function in the program. You only need to know that these names
exist.

The 2014 library keeps its symbol names. One `nm` call finds every function of `wiggle()`:

```
$ nm "<2014 BEE.dylib>" | grep -E 'Noise3|wiggle|StreamIDPathToSeed|LayerIndex|DowngradeStreamPath|DowngradeFixedStrmType'
                 U _PSLGetLayerIndex
00000000000cf0b0 T __Z11BEEp_Noise3PdS_
0000000000157fa0 T __Z14BEE_LayerIndexPK9BEE_LayerPi
0000000000157de0 T __Z23BEEp_SideViewLayerIndexP9BEE_LayerPi
00000000000cebe0 T __Z23BEEp_StreamIDPathToSeedRK16TDB_StreamIDPathjj
00000000000b98e0 T __Z24BEEp_DowngradeStreamPathRK16TDB_StreamIDPath
0000000000157ec0 T __Z25BEEp_CustomViewLayerIndexP9BEE_LayerPi
00000000000b7f20 T __Z27BEEp_DowngradeFixedStrmTypeRK16TDB_StreamIDPath
00000000000ec080 T __ZN24BEEp_CPropertyDispatcher15temporal_wiggleERN8ScScript9ArgumentsE
00000000000eb050 T __ZN24BEEp_CPropertyDispatcher6wiggleERN8ScScript9ArgumentsE
```

The demangled names say what each function is (read): `BEEp_Noise3(double*, double*)` is the noise function (in
2014 it also makes the tables at its first call); `BEEp_CPropertyDispatcher::wiggle` is the expression function;
`BEEp_StreamIDPathToSeed`, with `BEEp_DowngradeStreamPath` and `BEEp_DowngradeFixedStrmType`, gives the number of the
property; `BEE_LayerIndex(BEE_Layer const*, int*)` gives the seed.

In the 2026 library (`nm -arch arm64`; read): `BEEp_Noise3` (local, `t`) at 0x79aac; `__GLOBAL__sub_I_BEE_Eval.cpp`
(`t`) at 0xa3260, the start-up code of the file `BEE_Eval.cpp`, which makes the tables;
`BEEp_CPropertyDispatcher::wiggle` (`t`) at 0x846a4, which only calls the template below (`bl` at 0x846ec);
`bee::expressions::specialized::wiggle<ESEng, BEEp_CScriptPropertyData>` (`t`) at 0x170ab0 and a second template
for the other expression engine, `wiggle<TorqEng, AEPropertiesPersistentData>`, at 0x1979c8. Both templates build
the same seven constants and use the same fused operations (read). `BEEp_StreamIDPathToSeed` (`t`) is at 0xf2d04
and `BEE_LayerIndex` (global, `T`) at 0x2a6578.

### 2.3 From an address to a place in the file

**What this section shows.** The code names each table, constant and instruction by its address. To read the bytes
there, you need the matching place in the file, its "offset" (how many bytes from the start of the file). This
section gives the rule for each file. It is bookkeeping, and the answer is short:

- **2014:** the file offset is the address.
- **2026:** the file offset is 0x4000 (16,384) plus the address, because the arm64 build starts 16,384 bytes into the
  universal file (section 1.1). For example, the instruction at address 0xa3460 is at file offset 0xa7460 (section
  5.1).

Details (`otool -l` gives the segments, the parts of the file; read):

- 2014: `__TEXT` has address 0 and file offset 0. `__DATA` has address 0x53f000 and file offset 5,500,928
  (= 0x53f000). So in this file **the file offset is the address**. The tables (0x5ead80 and on) lie in
  `__DATA,__bss` (0x5ea8f0 to 0x623b69): they are zero in the file and the code fills them.
- 2026: the file is a universal file. `otool -f` gives the arm64 part at offset 16,384 (0x4000). Inside that part,
  `__TEXT` starts at address 0 and offset 0, and `__DATA` (address 0xb6c000) at part offset 0xb6c000. So
  **the file offset is 0x4000 plus the address**.

**Reading the code.** 2014: `objdump -d --start-address=A --stop-address=B "<2014 BEE.dylib>"` prints the bytes of
each instruction beside it. 2026: `objdump` of Apple LLVM 21.0.0 ignores `--start-address` and `--stop-address` for a
universal file and prints the whole library (measured), so use `otool -arch arm64 -tvj -p <symbol>` and cut the
lines you need. `-j` prints each 32-bit instruction word; the file holds it in little-endian order, the lowest byte
first (word `1e42d109` is stored as `09 d1 42 1e`).

### 2.4 The constants

**What this section shows.** The fixed numbers of the noise and of `wiggle()`, such as 0.5123, are stored in the
program as "doubles": the computer's standard form for a number with a decimal point (IEEE 754), a pattern of 8 bytes.
This section says how each pattern was found and turned into a decimal number. Two examples, both from section 5.3:

- **2014** keeps the patterns in a block of constants. At address 0x374008 the file holds the bytes
  `a2b4 37f8 c264 e03f`. Read lowest byte first, they are the pattern 0x3fe064c2f837b4a2, which is the double 0.5123.
- **2026** builds most patterns inside the code, 16 bits at a time. For 7.3923, four instructions put together the
  parts 0xe219, 0x1758, 0x91b7 and 0x401d, which make the pattern 0x401d91b71758e219, the double 7.3923.

Details:

- 2014: the code loads each double from a constant pool with a RIP-relative `movsd`. The address of the constant
  is the address of the next instruction plus the displacement; `objdump` prints it after `##`. The constants lie
  in `__TEXT,__const` (0x36d4d0 to 0x3894e0). `xxd -s <address> -l 8` gives the bytes, and Python's
  `struct.unpack('<d', ...)` gives the value.
- 2026: the code builds most constants in a register with `mov`/`movk` (16 bits at a time) and moves them to a
  floating-point register with `fmov`, or uses an `fmov` immediate (3.0, -2.0, -1.0, 0.5, 1.0, 10.0). Python's
  `struct.unpack('>d', bytes.fromhex(...))` gives the value of a 64-bit pattern.

### 2.5 The table set-up

**What this section shows.** How the program builds the two tables that the noise uses. The recipe is the same in
2014 and 2026:

1. Start from the fixed number 0x496347cd, which is stored in the file.
2. Make each new number from the one before: state x 1103515245 + 12345, keeping only the last 32 bits (section
   3.1). This is a simple random-number generator. The same start gives the same series on every computer.
3. For each of 4,096 gradients (arrows in 3-D), take three numbers from the generator. Make each one a number from
   -4096 to 4095, divide it by 4096, then scale the arrow to length 1.
4. Shuffle the list 0, 1, 2, ..., 4095 with the same generator. This is the permutation table.
5. Copy both tables once more after their end, so that a lookup can run past the end.

The 2014 bug is in step 3: there, a negative number becomes a very large positive one (section 3.1).

Details (where each step is in the code):

- 2014 (read): `BEEp_Noise3` first tests a byte at 0x5ead70. If it is 0, the function makes the tables and sets the
  byte to 1 (at 0xcf250). The generator state is a 32-bit number at 0x563840 in `__DATA,__data`. Its value in the
  file is 0x496347cd. The gradient loop (0xcf0f0 to 0xcf1ae) makes three draws for each of 4,096 gradients,
  makes each gradient unit length, and also writes p[i] = i. The shuffle (0xcf1d0 to 0xcf1f8) takes k = p[i], makes
  one draw, takes j = state AND 0xfff, then sets p[i] = p[j] and p[j] = k, for i from 4095 down to 1. The copy loop
  (0xcf210 to 0xcf24e) repeats 4,098 (0x1002) entries of both tables 4,096 places further on. Section 3.1 shows the
  gradient loop. Python: `tools/ae_wiggle.py` lines 37-57.
- 2026 (read): the start-up function `__GLOBAL__sub_I_BEE_Eval.cpp` makes the same tables when the library loads.
  Its generator state is a 32-bit number at 0xb6c07c, which also holds 0x496347cd in the file. Each draw is an
  atomic compare-and-swap, a safe way to change the state when two threads (parts of the program that run at the
  same time) might change it at once (`ldar`, `casal`, a retry through `dvacore::threads::Backoff`). The multiplier
  and the increment are set at 0xa3394, 0xa3398 and 0xa33e0; the shuffle is at 0xa3564 to 0xa357c; the copies of the
  gradients and the permutation start at 0xa34e4 (0x1002 entries) and 0xa35b4.

### 2.6 The noise function

**What this section shows.** The noise function has the structure of a well-known kind of noise, Ken Perlin's. It
gives a random-looking value for each point in 3-D space, and points close together get close values. Along a line,
the values rise and fall smoothly, like the height of a path over gently rolling hills. `wiggle()` reads the noise at
a point that moves with time (section 3.3), so its value rises and falls as time goes on. The steps:

1. Find the cell of the grid (one unit between grid lines) that holds the point, and the place of the point inside
   the cell.
2. Take the gradient (an arrow) of each of the cell's 8 corners from the table (section 2.5).
3. For each corner, compare its arrow with the direction from the corner to the point (a dot product).
4. Blend the 8 values smoothly, by the place of the point in the cell.
5. Multiply by a constant: 3.0 in 2014, 2.4 in 2026 (section 3.2).

The main differences between 2014 and 2026 are the table of arrows (section 3.1) and the constant (section 3.2);
section 5.3 lists all of them.

Details:

`BEEp_Noise3` has the structure of Ken Perlin's reference `noise3`, with a table size of 4,096 (the identification
is inferred from the structure; the steps are read). For each coordinate it adds 65536.0 (2014: the constant at
0x36de58; 2026: an immediate at 0x79aac), truncates to a **32-bit** integer (`cvttsd2si`, 2014; `fcvtzs w`, 2026),
keeps the low 12 bits, and keeps the rest as the place in the cell. The corner (i, j, k) uses gradient number
`p[p[i] + j] + k`. The gradient lookup (read; `objdump -d --start-address=0xcf2dd --stop-address=0xcf307`):

```
   cf2dd: 4c 8d 2d ac 3a 52 00            leaq    0x523aac(%rip), %r13    ## 0x5f2d90 <dyld_stub_binder+0x5f2d90>
   cf2e4: 44 01 c8                        addl    %r9d, %eax              ; p[bx1] + by0
   cf2e7: 48 63 c0                        movslq  %eax, %rax
   cf2ea: 45 8b 14 80                     movl    (%r8,%rax,4), %r10d     ; b10 = p[p[bx1] + by0]
   cf2ee: 89 f8                           movl    %edi, %eax
   cf2f0: 25 ff 0f 00 00                  andl    $0xfff, %eax            ; bz0
   cf2f5: 41 8d 0c 02                     leal    (%r10,%rax), %ecx       ; b10 + bz0: no third lookup
   cf2f9: 48 63 c9                        movslq  %ecx, %rcx
   cf2fc: 48 8d 14 49                     leaq    (%rcx,%rcx,2), %rdx     ; 3 doubles for each gradient
   cf300: f2 41 0f 10 6c d5 08            movsd   0x8(%r13,%rdx,8), %xmm5 ; g[b10 + bz0][1]
```

The gradient table starts at 0x5f2d90 and the permutation table at 0x5ead80 (read). Then the function takes the
dot product of each corner's gradient with the vector from that corner to the point, blends the eight values with
s(t) = t²(3 - 2t), multiplies by a constant, and writes the result (section 3.2). Python: `tools/ae_wiggle.py`
lines 60-88.

### 2.7 The expression function

**What this section shows.** What goes into `wiggle()`, and where the code reads each input. The user gives up to
five values: `freq` (how often it wiggles, per second), `amp` (how large), `octaves` (default 1), `amp_mult` (default
0.5) and `t` (default `time`). The program adds three values of its own:

- **P, the number of the property.** For example, X Rotation is 10 and Y Rotation is 11.
- **S, the seed:** the place of the layer in the layer list, counted from 0 (section 3.4), unless `seedRandom()` sets
  another seed.
- **t, the time** in seconds, clamped to ±10,800 s and rounded to the layer's time scale.

From these the program makes a point (a, b, c) and reads the noise there (section 3.3). The table and the list below
give the place of each step in the code, for experts.

Details:

`BEEp_CPropertyDispatcher::wiggle` (0xeb050 to 0xec07b, 2014) reads its arguments in order; before each read it
passes the argument's number in `%r8d` (read, `objdump -d --start-address=0xeb050 --stop-address=0xebae0`):

| Argument | `%r8d` set at | Stored in | Default |
|---|---|---|---|
| `freq` | 0xeb352 (1) | `-0x3d8(%rbp)` (0xeb3b6) | none |
| `amp` | 0xeb4b4 (2) | `-0x3e0(%rbp)` (0xeb518) | none |
| `octaves` | 0xeb642 (3) | `-0x3c0(%rbp)` (0xeb6d1) | 1.0, the constant at 0x36d4d8 (0xeb5f0) |
| `amp_mult` | 0xeb825 (4) | `-0x3c8(%rbp)` (0xeb891) | 0.5, the constant at 0x36d500 (0xeb7cb) |
| `t` | 0xeb99a (5) | `-0x3b8(%rbp)` (0xeb9f8) | `time` (Adobe's documentation; not read here) |

Then, for each dimension i of the property, it builds a point (a, b, c) and calls `BEEp_Noise3` (section 3.3). Its
inputs:

- **P, the number of the property.** `BEEp_StreamIDPathToSeed(path, 1, 50)` (call at 0xebe71, with `esi` = 1 and
  `edx` = 0x32). That function first asks `BEEp_DowngradeStreamPath`; a result of 0 or more is the number (read,
  0xcec0c to 0xcec17). Otherwise it makes a number from the path: start with 1; for each element multiply by 50, and
  add the element's index, or, for an element with no index, the sum over k of k x (the signed byte k + 1 of its
  match name), up to its final zero byte (`movsbl 0x1(%rcx,%rax), %edx` at 0xced60; read). So byte 0 has no weight.
  The multiplications by `%r14d` at 0xced74 and 0xced78 do nothing, because `%r14d` is the second argument, 1
  (read). `BEEp_DowngradeFixedStrmType` builds the fixed numbers in a map. The numbers and the stream names next to
  them (read with `otool -tV -p __Z27BEEp_DowngradeFixedStrmTypeRK16TDB_StreamIDPath` and a short Python filter that
  pairs each `movl $N, 0x30(%rax)` with the last `_BEE_StreamName_` before it): ANCHOR_POINT 2, POSITION 3, SCALE 4,
  ROTATE_Z 5, OPACITY 6, AUDIO_LEVELS 7, MARKER 8, TIME_REMAP 9, ROTATE_X 10, ROTATE_Y 11, ORIENTATION 28, ZOOM 12,
  then the camera, light and material properties from 13 to 32.
- **S, the seed.** `BEE_LayerIndex(layer, &index)` (call at 0xebb0c). It writes the place of the layer in a list of
  layer pointers, counted from 0 (section 3.4). The code converts it (`cvtsi2sd %ebx`, 0xebb58) and keeps it as S.
  Then it looks up the name `__random_seed__` (a string at 0x44f9f9, loaded at 0xebb2c). If that value exists and
  is a number, it takes the place of S (0xebc2f to 0xebc44). `seedRandom(n)` sets it (inferred from the name;
  measured in 2026, section 4).
- **t, the time.** The code clamps the time in seconds to -10,800 ... 10,800 (constants at 0x36df38 and 0x36df40,
  read at 0xeba5e to 0xeba7c), multiplies it by the layer's time scale (`BEE_GetLayerTimeScale`, 0xeba56), rounds
  it (`M_RoundDouble`, 0xeba92), and keeps the integer value and the scale as a time record. The noise point uses
  value / scale. The scale is read as **unsigned** (the upper half of the record, `shrq $0x20, %rdx`, then
  `cvtsi2sd %rdx` with REX.W, 0xebee2 and 0xebefc) and the value as signed (`cvtsi2sd %ecx`, 0xebf04) (read). The
  2026 code does the same in `BEE_FpLongToTime` (0xf9410), called with the clamp flag set (`mov w2, #0x1` at
  0x170da4): `BEE_GetLayerTimeScale` at 0xf9440, the clamp to ±10,800 (pattern 0x40c5180000000000 at 0xf9448 and
  0xc0c5180000000000 at 0xf945c), `ucvtf` of the scale at 0xf947c and `M_RoundDouble` at 0xf9484 (read).
- **The octaves.** If `octaves` is above 10, the code uses 10 (constant 10.0 at 0x36d4e8; read at 0xeb725 to
  0xeb737). If `octaves` is 0 or less, the code adds no noise (constant 0.0 at 0x36d558; read at 0xebeee and
  0xebf48).

### 2.8 Who else uses the generator state and the tables?

**In short.** The search found no other code that uses the generator or writes the tables. So the tables are the same
every time: they depend only on the start value 0x496347cd and the code (inferred from the search). The search also
found that five other functions (six calls) use the same noise, so it does not show that the video used `wiggle()`.
What points to `wiggle()` is section 6.5: the video fits best where `wiggle()`'s constants put the noise point.

If other code used the generator state before the first noise call, or wrote the tables, the tables would depend
on what ran first. Claude searched both libraries (30 November 2026; measured):

- **Direct references, 2014.** In the whole disassembly (`objdump -d --no-show-raw-insn`), 11 instructions refer to
  the state (0x563840), the flag (0x5ead70) or the two tables (0x5ead80 to 0x622dc0), and all 11 are in
  `BEEp_Noise3`.
- **Stored pointers, 2014.** (A pointer is a stored address, which other code could use to reach the state or the
  tables.) None of the addresses 0x563840, 0x5ead70, 0x5ead80, 0x5f2d90 occurs as an 8-byte value anywhere in the
  file; no aligned 8-byte word of `__DATA` points at the state or into the flag and the tables; and none of the
  library's 53,616 rebase fixups (`dyld_info -fixups`) points there.
- **2026.** Every `adrp` of page 0xb6c000 followed within three instructions by an operand of exactly `#0x7c` (the
  state): one hit, in `__GLOBAL__sub_I_BEE_Eval.cpp` at 0xa33e8/0xa33ec. An AI reviewer's search found only the
  start-up code and `BEEp_Noise3` referring to the 2026 state or tables (not repeated by Claude).
- **The callers of `BEEp_Noise3`, 2014:** seven calls in six functions: `BEEp_CLayerDispatcher::noise` (0xde199, the
  expression `noise()`), `BEEp_CPropertyDispatcher::wiggle` (0xebf86), `temporal_wiggle` (0xecb6a), two shape-layer
  wigglers (`BEE_VectorArt::Wiggle::GetWiggleSize`, 0x2b908f; `WigglerOperator::FilterObject`, 0x2ceba3 and 0x2cebf0),
  and one call at 0x226770 that `objdump` places in `std::vector<double>::_M_fill_insert`, the nearest symbol; that
  function has no symbol of its own (inferred).

**What this shows.** In 2014 only `BEEp_Noise3` refers to the state and the tables, and no stored pointer to them
exists; in 2026 only the start-up code refers to the state. So the tables depend only on the start value 0x496347cd
and the code (inferred from the search; the emulator runs of section 6.3 start from the file's start value). The
search names the noise. It does not name `wiggle()`: five other functions (six calls) use the same noise. What points
to `wiggle()` is the scan of section 6.5: the video puts its fixed noise coordinates where `wiggle()`'s constants put
them.

---

## 3. Worked examples

This section shows the 2014 machine code at the four places that decide the numbers: the table set-up, where the
2014 bug is (3.1); the last multiplication of the noise (3.2); the constants of `wiggle()` (3.3); and the seed (3.4).
Each part gives the bytes, the instructions, an equivalent in C++ and the matching lines of the Python. A reader who
does not read machine code can read the plain lead of each part and skip the listings.

### 3.1 The 2014 table set-up: three draws for one gradient

**What this section shows: the 2014 bug.** Each gradient number starts as a number from -4096 to 4095 (section
2.5). The 2014 code converts that number to a double as if it could not be negative, so -1 becomes 4,294,967,295
(the odometer of the start of this document). Such a huge number swamps the others when the arrow is scaled to
length 1. The result, at the end of this section: only 530 of the 4,096 gradients are the same as in 2026; every
other one points close to an axis or a diagonal, and no gradient has a negative part. The key is one byte, the prefix
`48` in the instruction `f2 48 0f 2a d1`: it makes the conversion read 64 bits, whose upper half is zero. The listings
below show it.

Hex dump (command `xxd -s 0xcf0f0 -l 0x3c "<2014 BEE.dylib>"`):

```
000cf0f0: 69c8 6d4e c641 81c1 3930 0000 69d9 6d4e  i.mN.A..90..i.mN
000cf100: c641 81e1 ff1f 0000 81c1 00f0 ffff 81c3  .A..............
000cf110: 3930 0000 69c3 6d4e c641 81e3 ff1f 0000  90..i.mN.A......
000cf120: 0f57 d2f2 480f 2ad1 f20f 59d0            .W..H.*...Y.
```

The same bytes, disassembled (command `objdump -d --start-address=0xcf0f0 --stop-address=0xcf12c "<2014 BEE.dylib>"`):

```
   cf0f0: 69 c8 6d 4e c6 41               imull   $0x41c64e6d, %eax, %ecx ## imm = 0x41C64E6D
   cf0f6: 81 c1 39 30 00 00               addl    $0x3039, %ecx           ## imm = 0x3039
   cf0fc: 69 d9 6d 4e c6 41               imull   $0x41c64e6d, %ecx, %ebx ## imm = 0x41C64E6D
   cf102: 81 e1 ff 1f 00 00               andl    $0x1fff, %ecx           ## imm = 0x1FFF
   cf108: 81 c1 00 f0 ff ff               addl    $0xfffff000, %ecx       ## imm = 0xFFFFF000
   cf10e: 81 c3 39 30 00 00               addl    $0x3039, %ebx           ## imm = 0x3039
   cf114: 69 c3 6d 4e c6 41               imull   $0x41c64e6d, %ebx, %eax ## imm = 0x41C64E6D
   cf11a: 81 e3 ff 1f 00 00               andl    $0x1fff, %ebx           ## imm = 0x1FFF
   cf120: 0f 57 d2                        xorps   %xmm2, %xmm2
   cf123: f2 48 0f 2a d1                  cvtsi2sd        %rcx, %xmm2
   cf128: f2 0f 59 d0                     mulsd   %xmm0, %xmm2
```

And from the same loop, the other two conversions and the unit length (command
`objdump -d --start-address=0xcf0b0 --stop-address=0xcf1b4 "<2014 BEE.dylib>"`, lines cut):

```
   cf0e2: f2 0f 10 05 be 4e 2a 00         movsd   0x2a4ebe(%rip), %xmm0   ## 0x373fa8 <__ZTS19BEE_PaintEffectBase+0x18>
   ...
   cf161: f2 48 0f 2a e3                  cvtsi2sd        %rbx, %xmm4
   ...
   cf178: f2 48 0f 2a d9                  cvtsi2sd        %rcx, %xmm3
   ...
   cf18c: f2 0f 51 ee                     sqrtsd  %xmm6, %xmm5
   cf190: f2 0f 5e dd                     divsd   %xmm5, %xmm3
   cf194: f2 0f 5e e5                     divsd   %xmm5, %xmm4
   cf198: f2 0f 5e d5                     divsd   %xmm5, %xmm2
```

The constant at 0x373fa8 (command `xxd -s 0x373fa8 -l 8 "<2014 BEE.dylib>"`):

```
00373fa8: 0000 0000 0000 303f                      ......0?
```

That is the double 0.000244140625 = 1/4096 (measured with `struct.unpack('<d', ...)`). The start value of the
state (command `xxd -s 0x563840 -l 16 "<2014 BEE.dylib>"`):

```
00563840: cd47 6349 0000 0000 0000 0000 0000 0000  .GcI............
```

That is 0x496347cd as a little-endian 32-bit number (read).

**What the fragment shows (read).** `imull $0x41c64e6d` and `addl $0x3039` are the generator
state = state x 1103515245 + 12345 (mod 2^32). `andl $0x1fff` keeps the low 13 bits. `addl $0xfffff000` adds
-4096 as a 32-bit number. An instruction that writes a 32-bit register (`%ecx`) sets the upper 32 bits of the
64-bit register (`%rcx`) to zero; this is a rule of x86-64. Then `cvtsi2sd %rcx` converts the **64-bit** register,
because of the REX.W prefix `48` in `f2 48 0f 2a d1`. So a result of -1 (0xffffffff in `%ecx`) is read as
4,294,967,295, not as -1. This is how a compiler converts an **unsigned** 32-bit number to a double on x86-64
(SSE2 has no unsigned conversion). A signed 32-bit source would need `movslq` first, or a conversion without REX.W,
such as `cvtsi2sd %ecx, %xmm1` (bytes `f2 0f 2a c9`) at 0xcf295 in the noise function (read). Then `mulsd %xmm0`
multiplies by 1/4096. The length is ((0 + v0²) + v1²) + v2² (0xcf12f to 0xcf188), and each of the three numbers is
divided by its square root.

**An equivalent in C++** (inferred: written by Claude to have the same operations; it is not Adobe's source):

```cpp
static uint32_t s_state = 0x496347cd;          // 0x563840, __DATA,__data
static bool     s_ready;                       // 0x5ead70, __DATA,__bss
static int32_t  p[4096 + 4096 + 2];            // 0x5ead80
static double   g[4096 + 4096 + 2][3];         // 0x5f2d90

for (int i = 0; i < 4096; ++i) {
    p[i] = i;                                  // 0xcf146
    double v[3];
    for (int k = 0; k < 3; ++k) {
        s_state = s_state * 1103515245u + 12345u;
        uint32_t d = (s_state & 0x1fff) - 4096u;   // unsigned: -1 is 4294967295
        v[k] = (double)d * (1.0 / 4096);           // cvtsi2sd of the zero-extended register, mulsd
    }
    double n = sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
    g[i][0] = v[0] / n;  g[i][1] = v[1] / n;  g[i][2] = v[2] / n;
}
```

**The Python** (`tools/ae_wiggle.py` lines 37-48):

```python
    state = START
    g = np.zeros((2 * B + 2, 3))
    for i in range(B):
        v = []
        for _ in range(3):
            state = (state * 1103515245 + 12345) & 0xFFFFFFFF
            d = (state & 0x1FFF) - 4096                 # -4096 .. 4095
            if version == "2014" and d < 0:             # the 2014 code reads this number as unsigned 32-bit
                d += 1 << 32
            v.append(d / 4096.0)
        n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
        g[i] = (v[0] / n, v[1] / n, v[2] / n)
```

`START` is 0x496347CD (line 24). `d / 4096.0` equals `d * (1/4096)` exactly, because 4096 is a power of 2
(inferred from IEEE 754 arithmetic).

**What this does to the table (measured with the Python).** A negative draw becomes a number from 1,048,575.0 to
1,048,576.0 after the division by 4096. In a gradient, such a number becomes about 1 after the division by the
length, and the small numbers become about 0. Of the 4,096 gradients, 530 have no negative draw (and are the same as
in 2026), 1,514 have one, 1,560 have two and 492 have three. So 1,514 gradients are close to an axis (1, 0, 0),
1,560 close to (0.707, 0.707, 0) and 492 close to (0.577, 0.577, 0.577), in some order of the axes. No component is
negative, and the mean gradient is (0.429, 0.451, 0.436).

### 3.2 The 2014 noise function: the last multiplication

**What this section shows.** At its end, the 2014 noise function multiplies its result by 3.0; the 2026 function
multiplies by 2.4 (section 5.2). The factor alone makes the 2026 values 0.8 times as large (2.4 / 3.0 = 0.8). It
changes the size of the noise, not its shape, so it has no effect on the video: the fit gives each wiggle a free size
(section 5.2). A detail for experts: the 2014 code keeps the 3.0 in one register and uses it twice, as the final
factor and as the "3" of the smoothing curve s(t) = t²(3 - 2t) (the compiler's choice, inferred).

Disassembly (command `objdump -d --start-address=0xcf54e --stop-address=0xcf57d "<2014 BEE.dylib>"`; the six
`popq` before the `retq` are cut):

```
   cf54e: f2 0f 5c ca                     subsd   %xmm2, %xmm1
   cf552: f2 0f 59 ce                     mulsd   %xmm6, %xmm1
   cf556: f2 0f 58 ca                     addsd   %xmm2, %xmm1
   cf55a: f2 0f 5c c8                     subsd   %xmm0, %xmm1
   cf55e: f2 41 0f 59 c9                  mulsd   %xmm9, %xmm1
   cf563: f2 0f 58 c8                     addsd   %xmm0, %xmm1
   cf567: f2 41 0f 59 c8                  mulsd   %xmm8, %xmm1
   cf56c: f2 0f 11 0e                     movsd   %xmm1, (%rsi)
   cf570: 31 c0                           xorl    %eax, %eax
   ...
   cf57c: c3                              retq
```

Hex dump of the last four arithmetic instructions and the store (command `xxd -s 0xcf55a -l 0x16 "<2014 BEE.dylib>"`):

```
000cf55a: f20f 5cc8 f241 0f59 c9f2 0f58 c8f2 410f  ..\..A.Y...X..A.
000cf56a: 59c8 f20f 110e                           Y.....
```

Where `%xmm8` comes from (command `objdump -d --start-address=0xcf31f --stop-address=0xcf338 "<2014 BEE.dylib>"`):

```
   cf31f: f2 0f 5c c3                     subsd   %xmm3, %xmm0
   cf323: f2 0f 10 1d 85 4c 2a 00         movsd   0x2a4c85(%rip), %xmm3   ## 0x373fb0 <__ZTS19BEE_PaintEffectBase+0x20>
   cf32b: f2 0f 59 de                     mulsd   %xmm6, %xmm3
   cf32f: f2 44 0f 10 05 90 eb 29 00      movsd   0x29eb90(%rip), %xmm8   ## 0x36dec8 <__ZTS24BEE_RasterizeAVLayerNode+0xb8>
```

The two constants (commands `xxd -s 0x36dec8 -l 8` and `xxd -s 0x373fb0 -l 8`):

```
0036dec8: 0000 0000 0000 0840                      .......@
00373fb0: 0000 0000 0000 00c0                      ........
```

These are 3.0 and -2.0 (measured with `struct.unpack('<d', ...)`).

**What the fragment shows (read).** The last three arithmetic steps before the multiplication are
c + sz x (d - c): the blend along z of the two planes. `mulsd %xmm8, %xmm1` multiplies the result by `%xmm8`, and
`movsd %xmm1, (%rsi)` writes it to the second argument. `%xmm8` holds 3.0 from 0x36dec8, and no instruction writes
`%xmm8` between 0xcf32f and 0xcf567. The same register is the "3" of s(t) = t²(3 - 2t): at 0xcf323 to 0xcf32b the
code makes -2.0 x rx, and it adds `%xmm8`; at 0xcf426 and 0xcf440 it copies `%xmm8` and subtracts 2 x ry and 2 x rz
(command `objdump -d --start-address=0xcf41f --stop-address=0xcf435`):

```
   cf41f: 0f 28 f4                        movaps  %xmm4, %xmm6
   cf422: f2 0f 58 f6                     addsd   %xmm6, %xmm6
   cf426: 41 0f 28 d0                     movaps  %xmm8, %xmm2
   cf42a: f2 0f 5c d6                     subsd   %xmm6, %xmm2
   cf42e: 0f 28 f4                        movaps  %xmm4, %xmm6
   cf431: f2 0f 59 f6                     mulsd   %xmm6, %xmm6
```

The compiler kept one register for the two equal constants (inferred). So the factor of 2014 is 3.0. The function
returns 0 in `%eax` (read).

**An equivalent in C++** (inferred):

```cpp
static inline double s_curve(double t) { return t * t * (3.0 - 2.0 * t); }
// ... the eight dot products, the blends along x and y, then:
double c = a0 + sy * (b0 - a0);        // plane z0
double d = a1 + sy * (b1 - a1);        // plane z1
*out = 3.0 * (c + sz * (d - c));       // 0xcf55a .. 0xcf56c
return 0;
```

**The Python** (`tools/ae_wiggle.py` lines 63, 76 and 87-88):

```python
    scale = 3.0 if version == "2014" else 2.4
    ...
    sx, sy, sz = rx0 * rx0 * (3 - 2 * rx0), ry0 * ry0 * (3 - 2 * ry0), rz0 * rz0 * (3 - 2 * rz0)
    ...
    c, d = plane(bz0, rz0), plane(bz1, rz1)
    return scale * (c + sz * (d - c))
```

### 3.3 The constants of `wiggle()` (2014)

**What this section shows.** Seven fixed numbers decide where in the noise each `wiggle()` reads. From the property
number P, the seed S, the dimension i (0 for the first number of a property, 1 for the second, 2 for the third) and
the time t in seconds, the program makes three numbers:

- a = P / 7.3923 + 0.17312
- b = i / 2.5271 + S x 0.3373 + 0.47512
- c = freq x (t + 0.761234) + S x 0.5123

a and b stay fixed for each dimension of a property of a layer; only c changes with time, by `freq` units each
second. So with one octave, as in the video, `wiggle()` reads the noise along a straight line. The program then puts
the three numbers in an order that depends on i (the swap in the listing below) and reads the noise at that point.

**Worked example: the video's up-down shake**, `wiggle(12)` on X Rotation (P = 10) of the layer with seed S = 1, and
i = 0:

- a = 10 / 7.3923 + 0.17312 = 1.52588
- b = 0 / 2.5271 + 1 x 0.3373 + 0.47512 = 0.81242
- c = 12 x (t + 0.761234) + 0.5123, which grows by 12 units each second, about half a unit each frame at 23.976
  frames a second.

(1.52588, 0.81242) is the "read point" of section 6.5, and the video's best fit lies close to it.

The details, for experts. The seven constants in the constant pool (command
`xxd -s 0x374008 -l 0x38 "<2014 BEE.dylib>"`):

```
00374008: a2b4 37f8 c264 e03f 1136 3cbd 5296 d53f  ..7..d.?.6<.R..?
00374018: 19e2 5817 b791 1d40 d6c5 6d34 8037 0440  ..X....@..m4.7.@
00374028: 624a 24d1 cb28 c63f b83b 6bb7 5d68 de3f  bJ$..(.?.;k.]h.?
00374038: f04d d367 075c e83f                      .M.g.\.?
```

Their values (measured, `struct.unpack('<d', ...)` of each 8 bytes): 0x374008 = 0.5123, 0x374010 = 0.3373,
0x374018 = 7.3923, 0x374020 = 2.5271, 0x374028 = 0.17312, 0x374030 = 0.47512, 0x374038 = 0.761234.

Where the code uses them (command `objdump -d --start-address=0xebe23 --stop-address=0xebf8b "<2014 BEE.dylib>"`,
lines cut; the stack slots are those of the table in section 2.7):

```
   ebe23: f2 0f 10 0d dd 81 28 00         movsd   0x2881dd(%rip), %xmm1   ## 0x374008      ; 0.5123
   ebe2b: f2 0f 10 85 30 fc ff ff         movsd   -0x3d0(%rbp), %xmm0                     ; S
   ebe33: f2 0f 59 c8                     mulsd   %xmm0, %xmm1                            ; S * 0.5123
   ebe3f: f2 0f 59 05 c9 81 28 00         mulsd   0x2881c9(%rip), %xmm0   ## 0x374010      ; S * 0.3373
   ...
   ebe71: e8 6a 2d fe ff                  callq   0xcebe0 <__Z23BEEp_StreamIDPathToSeedRK16TDB_StreamIDPathjj>
   ebe76: 89 c0                           movl    %eax, %eax                              ; P, zero-extended
   ebe78: 0f 57 c0                        xorps   %xmm0, %xmm0
   ebe7b: f2 48 0f 2a c0                  cvtsi2sd        %rax, %xmm0
   ebe80: f2 0f 5e 05 90 81 28 00         divsd   0x288190(%rip), %xmm0   ## 0x374018      ; P / 7.3923
   ...
   ebe9f: f2 0f 2a c8                     cvtsi2sd        %eax, %xmm1                     ; i
   ebea3: f2 0f 5e 0d 75 81 28 00         divsd   0x288175(%rip), %xmm1   ## 0x374020      ; i / 2.5271
   ebeae: f2 0f 58 05 72 81 28 00         addsd   0x288172(%rip), %xmm0   ## 0x374028      ; a = ... + 0.17312
   ebeb6: f2 0f 11 85 60 fc ff ff         movsd   %xmm0, -0x3a0(%rbp)                     ; pt[0] = a
   ebec0: f2 0f 58 8d 30 fc ff ff         addsd   -0x3d0(%rbp), %xmm1                     ; + S * 0.3373
   ebec8: f2 0f 58 0d 60 81 28 00         addsd   0x288160(%rip), %xmm1   ## 0x374030      ; b = ... + 0.47512
   ebed0: f2 0f 11 8d 68 fc ff ff         movsd   %xmm1, -0x398(%rbp)                     ; pt[1] = b
   ...
   ebf04: f2 0f 2a c1                     cvtsi2sd        %ecx, %xmm0                     ; time value
   ebf08: f2 0f 5e c1                     divsd   %xmm1, %xmm0                            ; / time scale
   ebf0c: f2 0f 58 05 24 81 28 00         addsd   0x288124(%rip), %xmm0   ## 0x374038      ; + 0.761234
   ebf14: f2 0f 59 85 28 fc ff ff         mulsd   -0x3d8(%rbp), %xmm0                     ; * freq
   ebf1c: f2 0f 58 85 00 fc ff ff         addsd   -0x400(%rbp), %xmm0                     ; + S * 0.5123
   ebf24: f2 0f 11 85 70 fc ff ff         movsd   %xmm0, -0x390(%rbp)                     ; pt[2] = c
   ebf2c: f2 42 0f 10 8c fd 60 fc ff ff   movsd   -0x3a0(%rbp,%r15,8), %xmm1              ; swap pt[i % 3]
   ebf36: f2 42 0f 11 84 fd 60 fc ff ff   movsd   %xmm0, -0x3a0(%rbp,%r15,8)              ;   and pt[2]
   ebf40: f2 0f 11 8d 70 fc ff ff         movsd   %xmm1, -0x390(%rbp)
   ...
   ebf86: e8 25 31 fe ff                  callq   0xcf0b0 <__Z11BEEp_Noise3PdS_>
```

(The `##` annotations are cut to the address.) `%r15` is i mod 3: the code computes it as a signed division by 3,
with the multiplier 0x55555556, at 0xebe8b to 0xebebe (read). The swap gives the point (c, b, a) for i mod 3 = 0,
(a, c, b) for 1, and (a, b, c) for 2.

The octave loop follows (same command, lines cut): it keeps the amplitude in `-0x3b8(%rbp)`, adds amplitude x noise
to a sum that starts from the property's own value (0xebf4e, 0xebfa7, 0xebfca), multiplies the amplitude by
`amp_mult` (0xebfa3), doubles only the c coordinate (`addsd %xmm1, %xmm1` at 0xebfbc), counts k from 1, and goes on
while `octaves` > k (`ucomisd` and `ja` at 0xebfe1 and 0xebfe5) (read).

**An equivalent in C++** (inferred):

```cpp
// S: layer index or __random_seed__; tm: the time as value / scale; base: the value without the expression
double sC = S * 0.5123, sB = S * 0.3373;
for (int i = 0; i < ndim; ++i) {
    uint32_t P = BEEp_StreamIDPathToSeed(path, 1, 50);
    double pt[3];
    pt[0] = (double)P / 7.3923 + 0.17312;                                   // a
    pt[1] = (double)i / 2.5271 + sB + 0.47512;                               // b
    pt[2] = ((double)tm.value / (double)tm.scale + 0.761234) * freq + sC;    // c
    std::swap(pt[i % 3], pt[2]);
    if (octaves > 0.0) {                                                     // octaves is at most 10
        double sum = base[i], a = amp;
        for (int k = 1; ; ++k) {
            double n;  BEEp_Noise3(pt, &n);
            sum += a * n;  a *= amp_mult;  pt[i % 3] *= 2.0;
            if (!(octaves > k)) break;
        }
        base[i] = sum;
    }
}
```

**The Python** (`tools/ae_wiggle.py` lines 99-101 and 105-114):

```python
    a = np.full(t.shape, prop / 7.3923 + 0.17312)
    b = np.full(t.shape, dim / 2.5271 + seed * 0.3373 + 0.47512)
    c = freq * (t + 0.761234) + seed * 0.5123
    ...
        point = [(c, b, a), (a, c, b), (a, b, c)][dim % 3]
        out = out + amp * noise3(*point, version=version)
        amp = amp * amp_mult
        c = c * 2.0
```

The Python returns what the expression adds, starting from 0; the program adds it to the property's value (read).
The Python takes t in seconds and does not round it to a time scale (section 6.9).

### 3.4 The seed: the place of the layer, counted from 0

**What this section shows.** The seed of a layer is its place in the layer list, counted from 0: layer 1 of the
timeline has seed 0, layer 2 has seed 1, and so on (that index 0 is the top layer is measured in 2026 only). This
matters because the seed moves the noise point (b and c of section 3.3), so a wrong seed reads the noise at another
place. The first reading of this code was off by one; After Effects 26.5 corrected it (section 4).

The end of `BEE_LayerIndex` (command `objdump -d --start-address=0x158061 --stop-address=0x15807a "<2014 BEE.dylib>"`):

```
  158061: b8 00 00 00 80                  movl    $0x80000000, %eax       ## imm = 0x80000000
  158066: 4c 39 c1                        cmpq    %r8, %rcx
  158069: 74 09                           je      0x158074 <__Z14BEE_LayerIndexPK9BEE_LayerPi+0xd4>
  15806b: 4c 29 c9                        subq    %r9, %rcx
  15806e: 48 c1 e9 03                     shrq    $0x3, %rcx
  158072: 89 c8                           movl    %ecx, %eax
  158074: 89 06                           movl    %eax, (%rsi)
  158076: 31 c0                           xorl    %eax, %eax
  158078: 5d                              popq    %rbp
  158079: c3                              retq
```

Before this, the function searches a list of 8-byte layer pointers (start `%r9`, end `%r8`) for the layer. It
writes (found - start) / 8 to the second argument, with no + 1, or 0x80000000 if it finds nothing (read). The 2026
function does the same (`otool -arch arm64 -tvj -p __Z14BEE_LayerIndexPK9BEE_LayerPi`):

```
00000000002a65e4	cb090148	sub	x8, x10, x9
00000000002a65e8	d343fd08	lsr	x8, x8, #3
00000000002a65ec	b9000268	str	w8, [x19]
```

The first reading of this code took the result as the layer number of the timeline. After Effects 26.5 showed that
it is the layer number minus 1 (section 4). That index 0 is the top layer is measured in 2026 only.

---

## 4. The check against After Effects 26.5

**In short.** This section tests the reading against After Effects itself, but against the 2026 program (version
26.5), not the 2014 one. A script in After Effects 26.5 wrote the program's own `wiggle()` values for 39 expressions.
The first comparison matched only 2 of 78 lines: the program's values showed four wrong readings of the inputs, which
were then corrected from the dump (the list below). After that, the Python, in its 2026 version, agrees with all 78
lines to within 5.0e-10, the rounding of the 9 decimals in the file (inferred). The 2014 noise cannot be tested this
way, because After Effects 26.5 does not have it.

On 29 November 2026 at 11:24:51 (GMT-0800, the time in the file's header), Mick West ran a dump script in After
Effects 26.5x89. The script makes a new project, sets one `wiggle()` expression on each tested property, and writes
`property.valueAtTime(t, false)` at t = n x `comp.frameDuration`: 48 frames, or 300 frames in the "rig" comp. It
renders nothing. It does this once for each of the two expression engines ("extendscript" and "javascript-1.0"),
the two parts of After Effects that can compute an expression. The result is
[`aftereffects/wiggle_dump.txt`](../aftereffects/wiggle_dump.txt): 78 lines (39 expressions x 2 engines), 190,803
bytes, SHA-256 `619846105e3c470df4b18c18c914a0ec61fb4defe37270bfd1dfdc29f698e8ee`, values with 9 decimals.

[`tools/check_after_effects.py`](../tools/check_after_effects.py) predicts each line with the 2026 version of
`tools/ae_wiggle.py`. **Result (measured): 78 of 78 lines agree; the largest difference of each line is 4.7e-10
to 5.0e-10.** That is the rounding of 9 decimals (half of 1e-9) (inferred). The amplitudes are 1, 30 and 100, so a
wrong reading is off by about the amplitude. The audit checked the same file with its own code: 13,752 numbers,
largest error 4.998e-10, and the two engines gave equal numbers for all 39 expressions
([`audit/results/GeneratorResults.json`](../audit/results/GeneratorResults.json); measured again by Claude on
30 November 2026).

**The first comparison matched 2 of 78 lines.** The noise function and the formula of section 3.3 were right. Four
readings of what goes into the formula were wrong, and the program's values corrected them:

1. **The seed is the layer number minus 1.** `BEE_LayerIndex` counts from 0 (section 3.4). The first reading had
   taken it as the layer number.
2. **A 2D layer leaves the third number of a property alone.**
3. **Opacity is kept inside 0 to 100,** and Orientation inside one turn.
4. **A frame of a 23.976 comp lasts 1 / 23.976 s.** The program reports the rate as 23.975998 (a 32-bit number).
   With 24000/1001 the difference is 3.5e-3 at amplitude 100.

**What the check covers (measured in 26.5).** The 2026 noise and the factor 2.4; the seven constants; the point
order for i = 0, 1, 2; the octave loop (`wiggle(12, 100, 3, 0.5)`); `time * 2`; `posterizeTime(12)`;
`seedRandom(7, true/false)`; seeds 0 to 11 from the layer place; property numbers 3, 4, 5, 6, 10, 11, 28; Anchor
Point (a sum over its names); three effect parameters (639 + 128 x effect from 0 + parameter from 1); a camera; 23.976,
24, 25, 29.97, 30 and 60 frames a second; a layer that starts at 2 s (t is the comp time); both engines.

**Which script made the file.** Not the published [`aftereffects/dump_wiggle.jsx`](../aftereffects/dump_wiggle.jsx)
(10,706 bytes, SHA-256 `1569341e6be9c23aee3660ebfc6a94c05db9b9aa92a15b0fd7facff1be6f3ede`, unchanged since the first
public commit `a175630` of 29 November 2026, 12:01 Pacific). Its "rig" comp has four layers (`rig_top`, `rig_tilt`,
`rig_pan`, `rig_cam`); the file has three (`rig_tilt` as layer 1, `rig_pan` 2, `rig_cam` 3) (measured). **The
published script has never been run.** The file came from an earlier version of the script, `ae_wiggle_dump.jsx`
(10,291 bytes, SHA-256 `a060ca78d0b2b13831c19a5ebaecef919e2d350b92baa0bf2c8c04475eaec5f3`, last changed 29 November
2026, 10:21:47 Pacific; stored with our analysis records, not in this repository). Its rig and its header line match the
file (measured); that the run used exactly these bytes is not recorded (inferred).

**What it does not cover.**

- The 2014 noise. After Effects 26.5 does not have it (section 5).
- The 2014 expression code. The 2014 `wiggle` is other machine code, built for another processor. Section 3 shows that it has the same constants, point order, octave loop and seed routine (read).
- **The video's own up-down setting** (`wiggle(12, 1)` on X Rotation of layer 2): the file has no such line, because
  the script that made it had the tilt on layer 1. The left-right setting is in the file: After Effects' own values
  of `wiggle(13, 1)` on Y Rotation of layer 3 give r +0.672 against the measured left-right shake, the value that the
  rebuilt function gives (measured).

**Open tests:** run the published `dump_wiggle.jsx` in After Effects 26.5, which gives the up-down line, and in After
Effects CC 12.2.1, which would test the 2014 noise and the 2014 expression code together.

The 2026 version was also written a second time, from the 2026 disassembly, by a second Claude agent that did not
see the first agent's code. It got the same numbers to six decimals (README; measured).

---

## 5. The differences between 2014 and 2026

Nine differences were found between the 2014 and the 2026 code (the table of section 5.3). Only one of them changes
the shape of the video's noise, and so the fit: (a), the conversion of the gradient numbers (5.1). (b), the last
factor, changes only the size (5.2). The table gives, for each of the others, why it does not matter for the
video. Section 5.4 is Adobe's own notice of 1 April 2014 about a bug in the old noise.

### 5.1 (a) The conversion of the gradient numbers

**In short.** 2014 converts each gradient number as unsigned, a number that cannot be negative, so no gradient number
is negative (section 3.1). 2026 converts it as signed, so the numbers lie from -1 to 1, as Perlin's noise intends.
The instructions below show this for experts.

2014, x86-64 (lines of section 3.1):

```
   cf108: 81 c1 00 f0 ff ff               addl    $0xfffff000, %ecx       ; 32-bit result, upper half of %rcx = 0
   cf123: f2 48 0f 2a d1                  cvtsi2sd        %rcx, %xmm2     ; 64-bit convert: 0 .. 4294967295
```

2026, arm64 (command `otool -arch arm64 -tvj -p __GLOBAL__sub_I_BEE_Eval.cpp "<2026 BEE.dylib>"`, lines
0xa3460 to 0xa3490):

```
00000000000a3460	9b185ebb	madd	x27, x21, x24, x23
00000000000a3464	12003108	and	w8, w8, #0x1fff
00000000000a3468	51400508	sub	w8, w8, #0x1, lsl #12
00000000000a346c	1e42d109	scvtf	d9, w8, #0xc
00000000000a3470	fd000369	str	d9, [x27]
00000000000a3474	b9000bf9	str	w25, [sp, #0x8]
00000000000a3478	88dffe89	ldar	w9, [x20]
00000000000a347c	88dffe88	ldar	w8, [x20]
00000000000a3480	1b166908	madd	w8, w8, w22, w26
00000000000a3484	aa0903ea	mov	x10, x9
00000000000a3488	88eafe88	casal	w10, w8, [x20]
00000000000a348c	6b09015f	cmp	w10, w9
00000000000a3490	54000080	b.eq	0xa34a0
```

The same bytes (command `xxd -s $((0x4000 + 0xa3460)) -l 0x14 "<2026 BEE.dylib>"`; file offset 0xa7460):

```
000a7460: bb5e 189b 0831 0012 0805 4051 09d1 421e  .^...1....@Q..B.
000a7470: 6903 00fd                                i...
```

`scvtf d9, w8, #0xc` converts the 32-bit register `w8` as a **signed** number and divides by 2^12 in the same
instruction (a fixed-point conversion) (read). In the word 0x1e42d109, the opcode field 010 is `scvtf`; the unsigned
`ucvtf` would be 0x1e43d109; the scale field 52 gives 64 - 52 = 12 fraction bits (read from the arm64 encoding; an
independent reviewer decoded it the same way). The other two numbers of each gradient use the same instruction at
0xa3400 and 0xa34a8 (read). The audit found the same signed conversion at 0xae714, 0xae784 and 0xae7c8 of the 2025
library; Claude confirmed with `otool` that the 2025 code uses `scvtf` there (without the fixed-point part) (read).

**What it changes (measured with the Python).** In 2026 the gradient numbers lie from -1 to 1, as Perlin's noise
intends. In 2014 no number is negative (section 3.1), and 530 of 4,096 gradients are the same as in 2026. The
permutation table is the same in both (the shuffle uses only the generator).

### 5.2 (b) The last multiplication of the noise function

**In short.** 2014 multiplies the noise by 3.0 at the end, 2026 by 2.4. The 2026 code builds 2.4 from a bit pattern,
and the listings below show how that pattern was decoded. What it changes is at the end of this section: the size
of the values, not their shape.

2014 (section 3.2): `cf567: f2 41 0f 59 c8  mulsd %xmm8, %xmm1` with `%xmm8` = 3.0.

2026 (command `otool -arch arm64 -tvj -p __Z11BEEp_Noise3PdS_ "<2026 BEE.dylib>"`, lines 0x79c88 to 0x79ca8):

```
0000000000079c88	1e603a01	fsub	d1, d16, d0
0000000000079c8c	1f410080	fmadd	d0, d4, d1, d0
0000000000079c90	b200e7e8	mov	x8, #0x3333333333333333
0000000000079c94	f2e80068	movk	x8, #0x4003, lsl #48
0000000000079c98	9e670101	fmov	d1, x8
0000000000079c9c	1e610800	fmul	d0, d0, d1
0000000000079ca0	fd000020	str	d0, [x1]
0000000000079ca4	52800000	mov	w0, #0x0
0000000000079ca8	d65f03c0	ret
```

The same bytes from 0x79c90 (command `xxd -s $((0x4000 + 0x79c90)) -l 0x18 "<2026 BEE.dylib>"`):

```
0007dc90: e8e7 00b2 6800 e8f2 0101 679e 0008 611e  ....h.....g...a.
0007dca0: 2000 00fd 0000 8052                       ......R
```

The bit pattern 0x4003333333333333 is the double 2.4 (measured with `struct.unpack('>d', ...)`). The 2026 code
makes the "3" of s(t) with its own instruction, `fmov d16, #3.00000000` at 0x79b54 (word 1e611010), and -2.0 with
`fmov d18, #-2.00000000` at 0x79b58 (read). The 2025 library has the same pattern (`mov x8, #0x3333333333333333`,
`movk x8, #0x4003, lsl #48` at 0x84d10, 0x84d14) (read).

**What it changes.** Every noise value of 2026 is 0.8 times what the same blend gives in 2014 (inferred from the
code). For the video this has no effect: each fitted series has a free size, so the factor is absorbed (the audit
says the same, [`audit/Audit.md`](../audit/Audit.md)). The version shows in the shape of the series, which comes
from the gradients (section 5.1).

### 5.3 All differences found

**What this section shows.** Every difference found between the 2014 and the 2026 code, and whether it matters for
the video. Only (a) does. In short:

| # | The difference | Does it matter for the video? |
|---|---|---|
| a | The three gradient numbers: unsigned in 2014, signed in 2026 | **Yes.** Another gradient table, so another noise. |
| b | The last factor: 3.0 in 2014, 2.4 in 2026 | No: it changes only the size, and the fit's free size absorbs it (inferred). |
| c | Where the division by 4096 is done | No: both ways are exact (inferred). |
| d | When the tables are made | No, unless two threads made the first 2014 call at the same time (inferred). |
| e | Separate multiply and add (2014) or fused multiply-add, the two in one step (2026) | No: the length of a gradient is exact either way (inferred), and a model of the 2026 order differs from the Python by at most 5.6e-16. |
| f | The number of Anchor Point | Only for a wiggle on Anchor Point. The video's wiggles are on X and Y Rotation. |
| g | How the dimension i is converted | No, for i = 0, 1, 2 (inferred). |
| h | How i mod 3 is computed | No, for i of 0 or more (inferred). |
| i | Coordinates beyond the 32-bit range | No: the video's points (c from 27 to 161 in frames 0-239, below 1,810 even at the last frame) do not reach that range. |

The full table, with the instructions and their addresses, for experts:

| # | What | 2014 (12.2.1, x86-64) | 2026 (26.5, arm64) | Effect on the numbers |
|---|---|---|---|---|
| a | Conversion of the three gradient numbers | `cvtsi2sd %rcx` of a zero-extended 32-bit value: unsigned (0xcf123, 0xcf161, 0xcf178) | `scvtf ..., #0xc`: signed (0xa3400, 0xa346c, 0xa34a8) | The main difference: another gradient table, another noise (measured) |
| b | Last factor of the noise | 3.0 (0x36dec8, shared with the "3" of s(t)) | 2.4 (immediate 0x4003333333333333) | All values x 0.8; absorbed by a free size (inferred) |
| c | Scaling by 1/4096 | `mulsd` by 1/4096 after the conversion | inside the conversion (`#0xc`) | None: both are exact (inferred from IEEE 754) |
| d | When the tables are made | At the first call of `BEEp_Noise3`, behind a byte flag (0x5ead70) that is not atomic | When the library loads (`__GLOBAL__sub_I_BEE_Eval.cpp`), each draw by an atomic compare-and-swap | None, if the first call of 2014 is not made by two threads at once (inferred): a second thread could shuffle a table that is already shuffled. Only this code refers to the state directly, and no stored pointer to it exists (section 2.8, measured) |
| e | Arithmetic | Separate multiply and add (SSE2) | Fused multiply-add: the length of a gradient (`fmadd` 0xa33f4, 0xa3404, 0xa3408); s(t) (0x79b5c, 0x79b68, 0x79b74); the eight dot products (`fmla.2d` 0x79bf8, 0x79c08, 0x79c1c, 0x79c28, 0x79c44, 0x79c50, 0x79c64, 0x79c70); the blends (0x79c30, 0x79c78, 0x79c80, 0x79c8c); b and c of `wiggle` (0x170eec, 0x170f20); the octave sum (0x170f64; TorqEng: 0x197ce0, 0x197d14, 0x197d58) | The length is exact either way: each square is k²/2^24 with \|k\| ≤ 4096, so every square and sum is exact (inferred from IEEE 754; an independent reviewer's table with exact fused operations equals the Python's bit for bit, measured). The noise: a reviewer's model of the 2026 machine order, with exact fused operations, differs from the Python by at most 5.6e-16, in 2,582 of 3,800 points (measured; Claude repeated the run) |
| f | Number of Anchor Point | 2, in the fixed map (section 2.7) | Not in the fixed map: the numbers in `MakeDowngradeMap` run 3, 4, 5, ..., in the same order as 2014 after Anchor Point (read with `otool -tV -p __ZN12_GLOBAL__N_116MakeDowngradeMapEv`); Anchor Point gets a sum over its names (measured, section 4) | Only for a wiggle on Anchor Point |
| g | Conversion of i (dimension) | `cvtsi2sd %eax` (signed) | `ucvtf d1, w21` (unsigned) | None for i = 0, 1, 2 (inferred) |
| h | i mod 3 | signed division (multiplier 0x55555556, 0xebe8b) | unsigned division (multiplier 0xaaaaaaab, 0x170e70 and 0x170e74) | None for i ≥ 0 (inferred) |
| i | A coordinate + 65536 beyond the 32-bit range | `cvttsd2si` gives 0x80000000 | `fcvtzs` saturates | The two programs differ from each other and from the Python, which uses 64-bit integers. At x = 3e9 a reviewer's machine-order models give 1.5e39 (2014) and 1.1e36 (2026), the Python 0.207 and -0.064 (measured). A large `seedRandom()` value or freq x t can reach this range; the video's points (c from 27 to 161 in frames 0-239, below 1,810 even at the last frame) do not |

Equal in both (read): the start value 0x496347cd; the generator 1103515245, 12345; the masks 0x1fff and 0xfff; the
shuffle; 65536.0; the table size 4,096; the gradient lookup `p[p[i] + j] + k`; s(t); the seven constants of
`wiggle()` (the same bit patterns: 2026 builds them from `mov`/`movk` immediates at 0x170e2c to 0x170f20, and the
TorqEng template builds the same seven); the point order; the call `BEEp_StreamIDPathToSeed(path, 1, 50)`; the
property numbers other than Anchor Point; the seed from `BEE_LayerIndex` counted from 0; the time clamp to ±10,800 s
and the rounding to the time scale; the octave limit 10 and the test for 0 (2026: `fmov d0, #10.0`, `fcmp d10, d0`
at 0x170cb8, 0x170cbc; `fcmp d10, #0.0` at 0x170e24); the defaults 1.0 and 0.5 (2026: `fmov` at 0x170c68 and
0x170ce0).

The 2026 code of P and a (command `otool -arch arm64 -tvj -p __ZN3bee11expressions11specialized6wiggleINS1_5ESEngE24BEEp_CScriptPropertyDataEEvRNT_4ArgsE "<2026 BEE.dylib>"`,
lines 0x170e90 to 0x170eac; the 0.17312 at 0x170eb0 to 0x170ec0 and the b part to 0x170ef4 cut), beside section 3.3:

```
0000000000170e90	97fe079d	bl	__Z23BEEp_StreamIDPathToSeedRK16TDB_StreamIDPathjj
0000000000170e94	1e630000	ucvtf	d0, w0
0000000000170e98	d29c4328	mov	x8, #0xe219
0000000000170e9c	f2a2eb08	movk	x8, #0x1758, lsl #16
0000000000170ea0	f2d236e8	movk	x8, #0x91b7, lsl #32
0000000000170ea4	f2e803a8	movk	x8, #0x401d, lsl #48
0000000000170ea8	9e670101	fmov	d1, x8
0000000000170eac	1e611800	fdiv	d0, d0, d1
...
0000000000170ec4	1e612800	fadd	d0, d0, d1
...
0000000000170eec	1f430441	fmadd	d1, d2, d3, d1
```

The patterns are 0x401d91b71758e219 = 7.3923, 0x3fc628cbd1244a62 = 0.17312, 0x40043780346dc5d6 = 2.5271, and in
`x25` and `x26` (set at 0x170e30 to 0x170e4c) 0x3fd59652bd3c3611 = 0.3373 and 0x3fde685db76b3bb8 = 0.47512 (measured
with `struct.unpack('>d', ...)`). They are the same 64-bit patterns as the 2014 constant pool (for example
`a2b4 37f8 c264 e03f` at 0x374008 is 0x3fe064c2f837b4a2 = 0.5123, which 2026 puts in `x28`) (measured).

### 5.4 Adobe's notice of 1 April 2014

A post by Todd Kopriva on Adobe's After Effects blog, 1 April 2014, says of the next major version: "The
implementation of the Perlin noise algorithm used by After Effects has had a long-standing bug that caused results
to be biased toward negative results, as well as causing excessive flat regions in the function's graph. This bug
has been fixed." It also says that the wiggle expression "will render differently" (`docs/SOURCES.md` links the
archived copy). That version, CC 2014 (13.0), came out on 18 June 2014 (Adobe's feature history, cited in
[`audit/Audit.md`](../audit/Audit.md)).

How this relates to the bytes:

- The notice does not name the cause. Difference (a) is a bug of the kind it describes (inferred). The audit read
  the Mac 13.2 library of December 2014: at the first call, its noise function reads a debug setting
  `UseBuggyWiggleMath` (default false). If it is true, the code takes the unsigned conversions and the factor 3.0;
  otherwise the signed conversions and 2.4 (read by the audit, [`audit/Audit.md`](../audit/Audit.md),
  [`audit/results/VersionEvidence.json`](../audit/results/VersionEvidence.json)). So (a) and (b) are one change, made
  between January and December 2014, and the old form stayed in 13.2 behind that setting. Claude did not read 13.2.
- **Which versions have the old noise.** Only 12.2.1 (Mac: Claude and the audit; Windows: the audit) and 13.2 (the
  audit) were read.
  "Before CC 2014" rests on Adobe's words "long-standing" and "has been fixed"; no earlier build was read. Section
  5.5 follows the switch through later versions.
- "Biased toward negative results" (section 6.8 gives the numbers): along the paths of `wiggle()` on the transform
  properties, the rebuilt 2014 function has a negative mean; on other targets it does not. This is a consistency
  check, not a test of any number.
- "Excessive flat regions": most 2014 gradients lie close to an axis or a diagonal (section 3.1), so many have no
  part along the axis on which a wiggle moves, which can make flatter stretches (inferred, not tested). Flat frame
  steps: 1.7 % (2014) against 1.5 % (2026) (`docs/ALGORITHM.md`), which shows this only weakly.

### 5.5 The switch for the old noise in later versions

**In short.** The switch `UseBuggyWiggleMath` stayed in the program for years after 13.2. Settings files of After
Effects 15.1 to 17.6 list it by name, switched off, and the last of them was changed in February 2021. A user can
open and change such a file. The two versions installed on the author's Mac, 25.6.6 and 26.5.0, do not have the
switch, and their noise code has no choice in it. That the switch gives the old noise in the versions between was
not tested: none of them was run.

Claude read the installed versions and the settings files on 1 December 2026. Nothing was run.

**The installed versions, 25.6.6 and 26.5.0.**

- **The name is not there.** A search of every file of the two applications, for the name as plain text and as
  UTF-16 text, finds nothing; the same search finds `BEEp_Noise3`. The name is also not in the expression library of
  Media Encoder 25.6.6 and 26.5.2, or of Premiere Pro 24.6.8 and 25.6.6 (measured). The audit had recorded that the
  name is not in the two After Effects libraries
  ([`audit/results/VersionEvidence.json`](../audit/results/VersionEvidence.json)).
- **The noise function has no choice in it.** In 26.5.0, `BEEp_Noise3` (0x79aac to 0x79ca8) is 128 instructions
  with no call and no branch. It refers to two places in the data, which are its two tables, and it builds the last
  factor, 2.4, from numbers in the code (0x79c90 to 0x79c9c). The function of 25.6.6 also has no call and no branch,
  and the factor 2.4 (read).
- **The table set-up converts signed numbers only.** In both versions the start-up code that fills the tables has
  three conversions of the gradient numbers, all signed (the audit recorded the same), and no call to the debug
  settings. The whole 26.5.0 library has no unsigned conversion of that form (`ucvtf` with 12 fraction bits) (read).
- **Other debug settings are still read.** The 26.5.0 library asks for other debug settings by name (for example
  `AE.ThreadedMotionBlurB` and `CacheTimeInvariantExpressionValues`). So the mechanism is still in use, and only
  this switch is gone (read).

**The settings files.** After Effects keeps its debug settings in a text file, `Debug Database.txt`, in the user's
settings folder (`~/Library/Preferences/Adobe/After Effects/<version>/`). Each line has a name, a value and a
default value. The author's settings folders hold 39 such files of After Effects and Media Encoder. Eight of them
have a line for `UseBuggyWiggleMath`, with the value false and the default false (measured):

| Settings folder | File last changed | Lists the switch |
|---|---|---|
| After Effects 15.1 | 5 April 2019 | yes |
| After Effects 16.1 | 20 October 2019 | yes |
| Media Encoder 13.0 | 20 October 2019 | yes |
| After Effects 17.0 | 21 May 2020 | yes |
| After Effects 17.1 | 19 October 2020 | yes |
| After Effects 17.5 (two folders) | 26 October 2020 and 8 January 2021 | yes |
| After Effects 17.6 | 1 February 2021 | yes |
| After Effects 17.7 | 4 March 2021 | no |
| After Effects 18.0 to 26.0, and the beta versions 22.2 to 22.5 (30 files) | April 2021 to November 2026 | no |

Each After Effects folder also holds that version's own settings file (for example `Adobe After Effects 17.6 MC
Prefs`, changed on the same day as the debug file beside it). So the version in a folder's name used that folder at
that time (inferred).

**What this shows.**

- **The switch outlived 2014 by years.** Version 17.6 still listed it on 1 February 2021, more than six years after
  13.2. So the old noise was probably still inside every version from 13.2 to 17.6, behind the switch (inferred: of
  those versions, only the library of 13.2 was read).
- **A user could probably reach it (inferred).** The switch is not in the normal menus. But its name and its value
  are in a plain text file in the user's own folder. The 2026 program also names a "Debug Database View" of its
  console panel, and a script command that "sets a value for a given key in Debug Database" (text in its
  `dvaworkspace` and `dvascripting` libraries). So a user who knew the name could probably set it.
- **It is gone from today's versions.** The files point to 17.7 as the first version without it. A file with no such
  line is weaker evidence than a library with no such name, because a file may list only the settings that the
  program asked for (inferred). The libraries of 24.6.8, 25.6.6 and 26.5 are without the name (measured).

**What it does not show.** That the value true gives the old noise in a version after 13.2, and that a change of the
file takes effect. *Test:* in a version from 13.2 to 17.6, set the value to true and write the values of `wiggle()`
with `aftereffects/verify_wiggle.jsx`. The rebuilt 2014 function should give them.
[`VERIFY_2014.md`](VERIFY_2014.md) has the steps, and asks anyone with such a version to do it.

---

## 6. What shows that the Python gives the 2014 numbers

**In short.** Why trust a reading of machine code by AI agents? Three tests check the reading against something
outside it:

- **The noise routine was run (6.3).** Adobe's own 2014 noise routine, run in an emulator, gave exactly the Python's
  numbers at all 4,576 test points.
- **The video fits where the code says (6.5).** With the two fixed coordinates of the noise point set free, the
  video's best fit lies close to the values that the read constants give. The peak is wide, so this checks those
  constants only to about its width.
- **The fit rose with nothing else changed (6.6).** The settings were found with the 2026 noise. The 2014 noise, with
  only the table and the factor changed as the bytes give them, raised the fit from 0.57 and 0.70 to 0.99 and 0.94.

The limits: the part around the noise routine was only read, not run (6.1), and every reader was an AI agent that had
seen the claim (6.2). Section 6.9 lists what is not shown.

Each line of evidence is given apart, with its source and its limit.

### 6.1 What was executed and what was read

**In short.** Of CC 12.2.1, only the noise routine was run. The part around it, which turns a property, a layer and
a time into a noise point (here called the "wrapper"), was only read. The same kind of reading got four inputs wrong
in the 2026 code until After Effects 26.5 corrected them (section 4). On 5 December 2026 two older versions with the
old noise, CS6 11.0.4 and CS5.5 10.5, ran the whole function: all 33 lines of
[`aftereffects/verify_wiggle.jsx`](../aftereffects/verify_wiggle.jsx) in each gave the numbers of the rebuilt 2014
function ([`VERIFY_2014.md`](VERIFY_2014.md), "Status").

- **Executed: only the noise routine** (`BEEp_Noise3`, with its table set-up), in a CPU emulator (a program that
  imitates a processor, so that the machine code can run without After Effects), called directly with points that
  Python computed (section 6.3). The AI audit made one run of each library. The result files record the library's
  SHA-256 but no environment and no hash of the Python they compared with; `audit/Audit.md` names Unicorn 2.1.4 under
  Linux.
- **Read, not executed: the wrapper**, that is the step from a property, a layer and a time to the noise point (the
  property number, the seed, the time rounding, the seven constants, the point order, the octave loop). The same
  reading method, applied to 2026, got four inputs wrong until After Effects 26.5 corrected them (section 4). For
  2014: the seed routine was read again (section 3.4); the 2D-layer rule and the Opacity clamp were not read in 2014
  and do not apply to the video's X and Y Rotation; the time scale that a 2014 comp used is not known (section 6.9).
- **The video itself** tests the wrapper's fixed coordinates (section 6.5), not its time constants.

### 6.2 The reading of the 2014 code

**In short.** Claude read the 2014 code twice, and the audit read it once on its own; all three readings found the
same, on the points that each reports. An independent AI reviewer rebuilt the tables and the noise from its own
reading and got exactly the Python's table, and the Python's noise at 3,800 points (largest difference 0.0). But
every one of them had seen the claim first, so these are repeats, not blind tests. No person outside the work has
repeated the reading (section 6.9).

Claude read the 2014 library on 29 November 2026 and wrote `tools/ae_wiggle.py`. For this document Claude read it
again (30 November 2026) and found the same: the unsigned conversions, 3.0, the start value, the generator, the
seven constants, the point order, the octave loop and the seed routine (sections 2 and 3; read). The audit read the
same file on its own and reported the same addresses for the conversions (0xcf123, 0xcf161, 0xcf178), the factor
3.0, the seven constants, the call of the layer index routine (0xebb0c) and of the noise routine (0xebf86), the
octave limit 10.0 at 0x36d4e8 and the 0.0 at 0x36d558
([`audit/results/VersionEvidence.json`](../audit/results/VersionEvidence.json); read by the audit). On 30 November an
independent reviewer rebuilt the tables and the noise from its own reading of the code, in the machine's order: its
2014 table equals the Python's, and its 2014 noise equals the Python's at 3,800 points (3,000 random, 800 on the
shake paths), largest difference 0.0 (measured; Claude repeated the run). All had seen our claim, so these are
replications, not blind tests.

### 6.3 The noise routines, run in an emulator

**In short.** Adobe's own 2014 noise routine was run in an emulator, and at all 4,576 test points it gave exactly the
numbers of the Python (largest difference 0.0). The "Control" column of the table shows that the test can fail: the
noise of the other version, put through the same test, misses by an RMS of about 0.74 (RMS, root-mean-square: a
typical size of the differences). So at these points the routine in the 2014 file computes the Python's 2014 noise,
not its 2026 noise.

The audit ran Adobe's own noise routine in the CPU emulator Unicorn 2.1.4, in a Linux container (the native macOS
arm64 build of Unicorn crashed). No Adobe application was run. Each run loaded the library into a fresh memory
image, so the routine made its own tables with Adobe's instructions.

| Library | Compared with | Points | Largest difference | Control | Source |
|---|---|---|---|---|---|
| Mac 12.2.1 `BEE.dylib` (`994fe3ef...`), `BEEp_Noise3` at 0xcf0b0 | `noise3` of `tools/ae_wiggle.py` (version "2014") | 4,096 random points in -16,000 ... 16,000; 240 points of each shake series | **0.0** at all 4,576 points | 2026 table: RMS 0.742 on the random points | [`audit/LegacyNoiseCheck.py`](../audit/LegacyNoiseCheck.py), [`audit/results/legacy_linux.json`](../audit/results/legacy_linux.json) |
| Windows 12.2.1 `BEE.dll` (`ac77e0ba...`), routine at 0x4dd660 | the audit's own rebuild ([`audit/generator/CheckGenerator.py`](../audit/generator/CheckGenerator.py), unsigned) | the same kind: 4,096 + 480 | 6.1e-16 (random), 5.4e-16 (shake) | other mode: RMS 0.745 | [`audit/generator/CompareExecutableNoise.py`](../audit/generator/CompareExecutableNoise.py), [`audit/results/EmulatedVariants.json`](../audit/results/EmulatedVariants.json) |
| Mac 13.2 `BEE.dylib` (`f34bac58...`), both settings of `UseBuggyWiggleMath` | the audit's rebuild, unsigned and signed | 4,096 + 480 each | 6.1e-16 and 5.6e-16 | other mode: RMS 0.745 | the same |

(All measured by the audit.) The 480 shake points are the points of `wiggle(12)` on X Rotation, seed 1, and
`wiggle(13)` on Y Rotation, seed 2, at comp frames 36 to 275 of a 23.976 comp. With the noise values from the
emulated Mac routine, the fit of the video gives r 0.98856 (up-down) and 0.93952 (left-right), the published values
(measured by the audit).

Notes. In the Windows run Python supplied the square root (the C library's `sqrt`, 4,096 calls); the Mac routines use
the `sqrtsd` instruction (measured by the audit). The Windows and 13.2 runs compare with the audit's rebuild, not with
`tools/ae_wiggle.py`; at 100,000 random points the two rebuilds differ by at most 7.8e-16 (2014) and 6.7e-16 (2026)
(measured by Claude, 30 November 2026). The noise code of `tools/ae_wiggle.py` is that of the audited revision.

### 6.4 Bit for bit, and where not

**In short.** For the 2014 noise, the Python and Adobe's routine give exactly the same numbers, down to the last
binary digit ("bit for bit"), at all 4,576 test points. The Python writes some steps in another form, but in the
computer's number format (IEEE 754) each form gives exactly the same result (inferred; consistent with the 0.0).
Three limits remain:

- **More than one octave.** The Python starts its octave sum from 0, the program from the property's value, so the
  last bit of a result can differ (inferred). The video uses one octave.
- **The 2026 program** does some multiplications and additions as one step (fused multiply-add, row (e) of section
  5.3), so the Python is not bit for bit equal to it. The 26.5 dump cannot show differences below 5e-10.
- **Coordinates beyond the 32-bit range** (row (i) of section 5.3). There the Python differs from both programs. The
  video's points do not reach that range.

Details: "Bit for bit" means: `noise3` of the Python and the emulated Mac 12.2.1 routine gave equal numbers at all 4,576
points (measured). The Python's operations are equal in effect to the machine's, not equal in form. It writes
`r0 - 1.0` where the machine adds -1.0, `3 - 2r` where the machine computes -2r + 3, and the length without the
machine's `0 +`. Each of these is an exact identity of IEEE 754 arithmetic, so the results are the same (inferred
from IEEE 754; consistent with the 0.0). One form can change a result: the Python's octave sum starts from 0 and
the program's from the property's value, so for more than one octave, base plus the sum can differ in the last bit
(inferred). The video uses one octave. The 2026 program uses fused multiply-add, so the Python is not bit for bit
equal to it (row (e) of section 5.3), and the 26.5 dump cannot show differences below 5e-10. Outside the 32-bit
range of row (i) the Python differs from both programs.

### 6.5 The video confirms the wrapper's fixed coordinates

**What this section shows.** The video itself checks constants read from the code. They fix a and b, the two
coordinates of the noise point that do not change with time (section 3.3). Here a and b were set free and moved in
small steps, to find where the video fits best. The best point lies within 0.02 of the "read point" that the code
gives, in a and in b, for frames 0-239 and for each half of them. But the peak is wide: the fit stays nearly as good
up to about 0.1 to 0.2 away. A neighbor property number moves a by only 0.135, so the video confirms the constants
only to about the width of the peak, and neighbor property numbers fit nearly as well. This points to `wiggle()`:
another user of the same noise would need the same constants. It does not test the time constants of c.

How to read the table: "Read point" is (a, b) from the code (section 3.3 works it out for the up-down shake). "Best
free point" is how far the best (a, b) lies from the read point. |r| is the size of the correlation, where 1 would be
a perfect match, at the read point and at the best point.

With the 2014 noise, the clock as fitted (23.976 frames a second, start frame 36), and a and b scanned as free real
numbers in steps of 0.005 over ±0.30 around the values that the read constants give, the best point of the video
is (measured, 30 November 2026, with the public tools; an AI reviewer's scan first):

| Axis, frames | Read point (a, b) | Best free point: offset from the read point | \|r\| at the read point and at the best point |
|---|---|---|---|
| up-down, 0-239 | (1.52588, 0.81242) | a -0.010, b -0.010 | 0.9764, 0.9769 |
| up-down, 0-119 / 120-239 | | a -0.020, b -0.010 / a +0.010, b +0.010 | 0.981, 0.982 / 0.961, 0.961 |
| left-right, 0-239 | (1.66115, 1.14972) | a -0.010, b +0.010 | 0.9119, 0.9122 |
| left-right, 0-119 / 120-239 | | a +0.005, b -0.005 / a -0.015, b +0.015 | 0.846, 0.846 / 0.947, 0.948 |

The peak is wide: up-down, |r| stays at 0.95 or more for a from -0.145 to +0.105 and b from -0.115 to +0.100 around
the read point; left-right, |r| stays within 0.05 of its peak for a from -0.200 to +0.145 and b from -0.150 to
+0.170. The neighbors on the lattice of the read constants are 0.135 apart in a (one property number, 1/7.3923) and
0.337 in b (one seed). So the video confirms the constants of a and b to about the width of the peak, which agrees
with "neighbor property numbers fit nearly as well" (README). It points to `wiggle()`: another caller of the noise
would need the same constants. It does not test the constants of c (0.761234 and the seed's 0.5123): a shift of c
moves the best start frame. That the best start frame (36) equals the grain's offset, which was found the day before
and without the shake, is consistent with them (inferred).

### 6.6 The prediction: the fit rose with nothing changed

**In short.** The settings of the video were found first, with the 2026 noise, where the fit was only 0.57 and 0.70.
Then the 2014 code was read. Only the noise table and the last factor changed, as the bytes fix them: the reading had
no free value that could be fitted to the video. With the same settings, the fit rose to 0.99 and 0.94. The order of
the work rests on file times and on the authors' account, which are not independent proof. The stronger point is that
anyone can repeat the 2026 search and get the same settings.

The settings of the video came from a search with the **2026** noise: 150,000 candidates, each at every start frame;
two hits at start frame 36 of a 23.976 comp: `wiggle(12)` on X Rotation with seed 1 (r -0.558 against the up-down
shake) and `wiggle(13)` on Y Rotation with seed 2 (r +0.672 against the left-right shake) (measured; README). The
search is deterministic: `bash tools/run.sh search-2026` repeats it and gives the same two candidates first
(`docs/EXPECTED.md`). With both wiggles in one fit, the 2026 noise gives 0.569 and 0.702 (measured).

Then the 2014 library was read. The only change was the noise table and the factor, as the bytes give them. With
the same settings, the 2014 noise gives r +0.976 and -0.912 for each wiggle alone, and 0.989 and 0.940 with both
(measured; [`audit/results/GeneratorResults.json`](../audit/results/GeneratorResults.json) repeats 0.98856 and
0.93952 with the audit's code). Start frame 36 is first, that is the best fit, of the first 8,183 start frames
up-down and of the first 7,554 left-right (measured). The search again with the 2014 noise finds the same two hits
first (measured). The reading had no free value that could be fitted to the video: the bytes fix the conversion and
the factor, and the emulator confirms both.

**The order of work.** Our search logs of 29 November (not in this repository) hold the 2026-table searches. Their
file times (macOS birth and last change, that is when each file was made and when it was last changed; Pacific time;
measured with `stat`):

| Log | Bytes | SHA-256 | Made | Last changed |
|---|---|---|---|---|
| `wiggle_search_position_tables2026.log` | 3,211 | `6f891a67e929eb502ad5fb6173111c7d6cee631e88b049f27cd336caa35f1ed4` | 09:42:42 | 09:42:44 |
| `wiggle_search_effects_tables2026.log` | 3,126 | `4a50c607863207d367866a868343cd6655d0d127913b69147e6afa9eda6b2b41` | 09:42:44 | 09:42:46 |
| `wiggle_search_plant_tables2026.log` | 9,872 | `af91cade6b65792e70fffa115e3db8a3a9a8a2c71f37a3ca8935509c2ec14be6` | 09:42:46 | 09:42:47 |
| `wiggle_search_rotation_tables2026.log` (the two hits) | 3,129 | `fffe5fc4fc580364368825279d81bd1c45363db27394478de97280a83a24dc90` | 09:47:35 | 09:47:36 |

The download of the 12.2.1 installer began at 09:47:18 and finished at 09:49:39 (section 1.2). The first commit of
our private record of the shake work (10:54:42 Pacific) holds the four logs with the same SHA-256 (measured). So the
2026 search results were on disk before the 2014 library could be read. **This rests on file times and on the
authors' account, which are not independent proof**: file times can be set, and the commit came after the reading.
The determinism of the search is the stronger point: anyone can repeat it with the 2026 noise alone, and it picks the
same settings whatever order the work was done in.

### 6.7 Why r is negative, and why its sign changes between the versions

**In short.** Only the size of r counts here, not its sign. A correlation of -0.98 is as strong a match as +0.98: it
only means that one series goes down where the other goes up. The sign depends on how the camera rig is set up, so
the fit takes the sign of each wiggle as free. The r = 0.99 and 0.94 at the start of this document are for the fit
with both wiggles; the values with a sign are for one wiggle alone:

| Noise | Up-down shake, `wiggle(12)` alone | Left-right shake, `wiggle(13)` alone | Both wiggles in one fit: up-down, left-right |
|---|---|---|---|
| 2026 | -0.558 | +0.672 | 0.569, 0.702 |
| 2014 | +0.976 | -0.912 | 0.989, 0.940 |

The signs swap between the versions because the two noises are negatively correlated with each other on these paths:
where the 2014 noise goes up, the 2026 noise tends to go down.

Details: r is the correlation of the measured shift with the wiggle. Its sign says only which way the picture moves
for a positive value of the property, and that depends on the rig (which layer carries the rotation, and the
property's own direction). The fit takes the size and the sign of each wiggle as free, so |r| is what counts. The
sign changes between the versions because the two noises are negatively correlated with each other: -0.632 at
100,000 random points, -0.568 on the up-down path and -0.722 on the left-right path of the video (measured with
`tools/ae_wiggle.py`). That is also why the 2026 noise found the settings at all: on these paths it is in part a
mirror image of the 2014 noise (inferred).

### 6.8 Two consistency checks, not proof

**In short.** Two more things agree with the reading of the 2014 code. Neither is a separate test: the first comes
from the same wiggles as the fit of section 6.6, and the limits of the second were chosen after its result was known.

- **The odd-even step.** In the video, odd frames sit 0.58 px lower than even frames (up-down; measured). At 12 Hz
  in a 23.976 comp, one frame is about half of one unit of the noise grid (c grows by 12 / 23.976 = 0.5005 units
  each frame; section 3.3). Odd and even frames then sit at two fixed places of a grid cell, and the 2014 gradients
  do not average to zero (section 3.1), so the two places have different means (inferred). The 2014 wiggles of the
  fit give a step of 0.61 px, the 2026 wiggles 0.01 px (measured; README). With the 2014 sizes held fixed, the audit
  found +0.607 px (2014 noise) and -0.026 px (2026 noise) at start frame 36. Over the first 8,183 start frames, the
  2026 noise never gives more than 0.115 px, and the 2014 noise gives 0.583 px or more at 748 of them (measured by
  the audit; Claude repeated the run). The step comes with the fit of section 6.6, so it is not a separate test.
- **Adobe's negative bias.** Mean of the rebuilt `wiggle()` over 2 minutes at 24 frames a second, seeds 0 to 9, at
  2, 5 and 12 Hz (measured with `tools/ae_wiggle.py`; an AI reviewer's table first):

  | Targets | 2014 | 2026 |
  |---|---|---|
  | The 9 transform properties of `tools/check_adobe_notice.py`, all parts (510 settings) | -0.049 (65 % of settings negative) | -0.002 |
  | 20 effect parameters (639 + 128 x effect + parameter) | +0.001 | -0.003 |
  | Anchor Point alone (first part) | +0.048 | -0.008 |

  The scale is one unit of noise for `wiggle(f, 1)`; the noise's standard deviation along these paths is 0.372 (2014)
  and 0.442 (2026) (`docs/ALGORITHM.md`). The sign of the 2014 mean depends on where a target's fixed coordinate
  falls in its noise cell, because the 2014 gradients have no negative part (inferred); the first part of Anchor
  Point is a target with a positive mean (+0.048). The PASS limits of `tools/check_adobe_notice.py` were set after
  its run, that is after its result was known (its docstring says so). So the notice and the rebuilt function
  agree on the transform properties; that is consistent with the reading, not a test of it.

### 6.9 What is not shown, and the open tests

- **No run of After Effects CC 12.2.1.** Nobody ran the 2014 application or its expression engine. Only its noise
  routine ran (section 6.1). Two older versions with the old noise did run the whole function, CS6 11.0.4 and CS5.5
  10.5, and matched on all 33 lines ([`VERIFY_2014.md`](VERIFY_2014.md), "Status"). *Test:* run
  `aftereffects/verify_wiggle.jsx` in CC 12.2.1
  ([`VERIFY_2014.md`](VERIFY_2014.md) is the request for that run, with the steps), or emulate the 2014 block
  0xebe23 to 0xebfe5 with stubbed inputs.
- **The 2014 wrapper** is read from the 2014 code (section 3.3). It was measured in the 2026 program (section 4), and
  in CS6 and CS5.5 (above), not in CC 12.2.1. That index 0 of the layer list is the top layer is measured in 2026 and
  inferred for 2014. *Worst case:* the 2014
  wrapper differs from the reading. The match stays: the emulated routine gave the noise at the 480 points of the
  shake, and those values give the published fit (section 6.3). What can change is what rests on the wrapper: the
  names of the settings (property, layer, start frame), the choice of `wiggle()` among the six functions that call
  the noise (section 2.8), and the tie of start frame 36 to the grain (section 6.5).
- **The time in 2014** is clamped to ±10,800 s and rounded to the layer's time scale (section 2.7, read). The time
  scale that a 23.976 comp had in CC 12.2.1 is not known. The Python uses the exact time. In 26.5, CS6 and CS5.5 a
  frame of such a comp lasts 1 / 23.976 s (measured); the fit tools use 24000/1001, which differs by one part in a
  million (`tools/ae_wiggle.py` uses 1 / 23.976 s since 5 December 2026).
- **The published dump script has never been run** (section 4). *Test:* run it in After Effects 26.5.
- **The emulator runs were all made by AI agents.** The audit ran each test once. Two outside replications ran the
  2014 noise in an emulator again with their own code: pull request 4, and ChatGPT in issue 3, on the Windows builds
  of CC 12.2.1 and of CS6 11.0.2 (2012), which give the same noise. We did not check the run of issue 3. *Test:* a
  person repeats `audit/LegacyNoiseCheck.py` and records the container image digest, the Unicorn version, the date
  and the SHA-256 of `tools/ae_wiggle.py`.
- **A second full download** of the 12.2.1 installer was hashed on 30 November 2026 by an outside replication
  (issue 3): the same SHA-256 (section 1.2). (Until 3 December 2026 this item said that no one had done it.)
- **One build per platform.** The Mac 12.2.1 library was read and emulated; the Windows 12.2.1 noise routine was
  emulated and its expression code was read by the audit only. Earlier versions were not read. Version 13.2 has both
  noises, so the 2014 noise names a variant of the noise, not a date or a program version (audit). Settings files
  of versions up to 17.6 (February 2021) still list `UseBuggyWiggleMath`, and the installed 25.6.6 and 26.5.0 do not
  have it (section 5.5). That a user could set it is probable and was not tested. *Test:* set it to true in a
  version from 13.2 to 17.6 and compare `wiggle()` with the rebuilt 2014 function. *Worst case:* a user could. This
  document already takes that case: the noise names a variant, not a date.
- **The host program.** The noise is that of the expression library `BEE`. The audit found byte-equal arm64 code
  in the 2025 libraries of After Effects, Premiere Pro and Media Encoder, so the library alone does not name the
  program that rendered the video (README).
- **Octaves outside 1 to 10** (the program adds nothing for 0 or fewer and uses at most 10; the Python refuses them)
  **and coordinates beyond the 32-bit range** (row (i) of section 5.3). The video uses one octave and small
  coordinates. **The video match is a fit:** sizes, a slow drift and the clock are fitted; the noise values are not.
- **No person outside the work** has repeated the reading or the emulator runs by hand. AI agents did the reading,
  the audit and the reviews, and all had seen the claim. The two outside replications (pull request 4 and issue 3)
  were also made by AI agents, directed by their authors; issue 3 reports that the addresses of section 3 (the
  unsigned conversions at 0xcf123, 0xcf161 and 0xcf178, the factor 3.0, the start value, the seven constants and the
  layer index from 0) are where this document says. **Nothing here shows who made the video.**

---

## 7. Check it yourself

**The easy path is step 6:** four commands in this repository, with Python and the packages of `requirements.txt`.
They need no Adobe file and no After Effects. Steps 1 to 5 get Adobe's files and read them, and need a terminal and
the tools of section 2.1 (step 5 reads the library of an installed After Effects 2026). Step 7 runs the 2014 noise
routine in an emulator. Step 8 looks for the hidden switch of section 5.5 in your own After Effects 2026 and in your
own settings files. The comments in the commands say what each step checks.

Replace `<...>` with your own paths. Claude ran these steps on 30 November 2026, with three differences. Step 1: the
installer was Mick West's download of 29 November from the same URL (its SHA-256 is the one shown; `curl -sI` gave
the size and the date; the full `curl -O` was not run). Step 2: the archive was streamed into Python's `zipfile` in
memory and the library was hashed there, not written to a file (`unzip -p` was not run). Step 6: `search-2026` was
not run again for this document (it writes to `out/`; `docs/EXPECTED.md` has its result); the other three commands
were run. Step 7 was not run by Claude (the audit ran it). Step 8 was run on 1 December 2026. Step 3's `codesign`
lines need macOS, run outside any sandbox.

```bash
# 1. Get the 12.2.1 update from Adobe and check it (415,375,792 bytes; Last-Modified 12 Feb 2014 20:23:47 GMT)
curl -sI https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg
curl -O https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg
shasum -a 256 AfterEffects_CC_12_2_1_ftr.dmg          # 76c48c74860f853c...

# 2. Take out the expression library; nothing is mounted, installed or run (p7zip 16.02)
7z x -so AfterEffects_CC_12_2_1_ftr.dmg \
  "AfterEffects_CC_12_2_1_ftr/payloads/AdobeAfterEffects12AllTrial-290114014417/AdobeAfterEffects12AllTrial-290114014417.zip" > payload.zip
shasum -a 256 payload.zip                              # 80694b9a140c4043...
unzip -p payload.zip "Assets1/universal/Professional/Adobe After Effects CC.app/Contents/Frameworks/BEE.dylib" > BEE_2014.dylib
shasum -a 256 BEE_2014.dylib                           # 994fe3efc304511d...

# 3. Adobe's code signature: Apple's tool, then an independent check of the page hashes, the CMS signature and the chain
codesign -dvvv BEE_2014.dylib 2>&1 | grep -E 'Authority|Signed Time|Timestamp|CDHash='
codesign --verify --verbose=4 BEE_2014.dylib           # "valid on disk", "satisfies its Designated Requirement"
python3 - BEE_2014.dylib <<'PY'
import struct, hashlib, sys
d = open(sys.argv[1], 'rb').read()
ncmds = struct.unpack('<I', d[16:20])[0]; p = 32
for _ in range(ncmds):
    cmd, size = struct.unpack('<2I', d[p:p + 8])
    if cmd == 0x1d: off, length = struct.unpack('<2I', d[p + 8:p + 16])      # LC_CODE_SIGNATURE
    p += size
sb = d[off:off + length]
for i in range(struct.unpack('>I', sb[8:12])[0]):
    slot, o = struct.unpack('>2I', sb[12 + 8 * i:20 + 8 * i]); magic, n = struct.unpack('>2I', sb[o:o + 8])
    if magic == 0xfade0c02 and slot == 0: cd = sb[o:o + n]                      # the code directory
    if magic == 0xfade0b01: open('cms.der', 'wb').write(sb[o + 8:o + n])        # the CMS signature
open('cd.bin', 'wb').write(cd)
ho, nc, lim, hs, ps = (struct.unpack('>I', cd[16:20])[0], struct.unpack('>I', cd[28:32])[0],
                       struct.unpack('>I', cd[32:36])[0], cd[36], 1 << cd[39])
bad = sum(hashlib.sha1(d[i * ps:min((i + 1) * ps, lim)]).digest() != cd[ho + i * hs:ho + (i + 1) * hs] for i in range(nc))
print('pages', nc, 'that differ', bad, '| bytes covered 0 ..', lim, '| CDHash', hashlib.sha1(cd).hexdigest())
PY
openssl cms -verify -binary -inform DER -in cms.der -content cd.bin -noverify -out /dev/null
openssl cms -cmsout -print -inform DER -in cms.der -noout | grep -A2 signingTime | grep UTCTIME
openssl pkcs7 -inform DER -in cms.der -print_certs -noout | grep subject=
security find-certificate -a -c "Apple Root CA" -p /System/Library/Keychains/SystemRootCertificates.keychain > roots.pem
openssl cms -verify -binary -inform DER -in cms.der -content cd.bin -CAfile roots.pem -purpose any \
  -attime 1390973220 -ignore_critical -out /dev/null    # at 2014-01-29 05:27:00 GMT: "Verification successful"

# 4. The functions and the 2014 code and bytes of sections 3.1 to 3.4 (in this file, offset = address)
nm BEE_2014.dylib | grep -E 'Noise3|6wiggle|StreamIDPathToSeed|BEE_LayerIndex'
objdump -d --start-address=0xcf0f0 --stop-address=0xcf1b4 BEE_2014.dylib     # table set-up
xxd -s 0xcf0f0 -l 0x3c BEE_2014.dylib
objdump -d --start-address=0xcf54e --stop-address=0xcf57d BEE_2014.dylib     # last multiplication
objdump -d --start-address=0xebe23 --stop-address=0xebf8b BEE_2014.dylib     # the noise point
objdump -d --start-address=0x158061 --stop-address=0x15807a BEE_2014.dylib   # end of BEE_LayerIndex
python3 -c "
import struct, sys
d = open(sys.argv[1], 'rb').read()
for a in (0x36dec8, 0x373fa8, 0x373fb0, 0x36de58, 0x36d4e8, 0x36d558, 0x36d4d8, 0x36d500, *range(0x374008, 0x374040, 8)):
    print(hex(a), struct.unpack('<d', d[a:a + 8])[0])
print(hex(struct.unpack('<I', d[0x563840:0x563844])[0]))" BEE_2014.dylib

# 5. The 2026 code (a universal file: use otool; the file offset is 0x4000 + the address)
B26="<After Effects 2026 folder>/Adobe After Effects 2026.app/Contents/Frameworks/BEE.dylib"
shasum -a 256 "$B26"                                   # 8c9cdd16b98e4626... for 26.5.0.89
otool -f "$B26"                                        # arm64 part at offset 16384
otool -arch arm64 -tvj -p __GLOBAL__sub_I_BEE_Eval.cpp "$B26" | sed -n '/^00000000000a3460/,/^00000000000a3490/p'
otool -arch arm64 -tvj -p __Z11BEEp_Noise3PdS_ "$B26" | sed -n '/^0000000000079c88/,/^0000000000079ca8/p'
xxd -s $((0x4000 + 0xb6c07c)) -l 4 "$B26"             # cd47 6349: the start value 0x496347cd

# 6. This repository
python3 tools/ae_wiggle.py --selftest                  # fixed values of both versions
python3 tools/check_after_effects.py                   # 78 of 78 lines of After Effects 26.5
python3 tools/check_adobe_notice.py                    # the bias of the 2014 version on the transform properties
bash tools/run.sh search-2026                          # the search with the 2026 noise alone (section 6.6)

# 7. Optional, on Linux: run the 2014 noise routine in an emulator (needs NumPy and Unicorn 2.1.4).
#    This executes Adobe's machine code in an emulator; it runs no Adobe application.
python3 -B audit/LegacyNoiseCheck.py BEE_2014.dylib    # expect max_abs_error 0.0

# 8. The hidden switch of section 5.5 (macOS): in the 2026 library, and in your own settings files
grep -a -c UseBuggyWiggleMath "$B26"                   # 0: the name is not in the library
N3=$(otool -arch arm64 -tv -p __Z11BEEp_Noise3PdS_ "$B26" | sed -n '/^0000000000079aac/,/^0000000000079ca8/p')
echo "$N3" | grep -c -E '^[0-9a-f]{16}'                # 128: the instructions of the noise function
echo "$N3" | grep -c -E '[[:space:]](bl|blr|b|b\.[a-z]+|cbz|cbnz|tbz|tbnz)[[:space:]]'   # 0: no call, no branch
grep -l UseBuggyWiggleMath ~/Library/Preferences/Adobe/*/*/"Debug Database.txt"       # your files that list it
```

---

## 8. Points that this reading corrects or could not confirm

This list names each point where this document corrects an earlier text (its own first draft or other texts of the
repository), and each point that it could not confirm. The last point says what was checked and found to
agree.

- **Where the 2014 installer came from.** The first draft of this document misstated it. It was downloaded from
  Adobe on 29 November 2026 (section 1.2).
- **The date.** The repository's other texts first said "built 28 January 2014", then "built 29 January 2014". No
  file gives a build date. The dates in the files are the signing time, 2014-01-29 05:27:00 GMT, which is 28 January,
  21:27 Pacific (the likely source of "28 January", inferred), the zip time 2014-01-29 01:48:30 with no zone, and
  the disk image's 2014-01-29 09:55:19 UTC (section 1.1). The wording is now "signed by Adobe on 29 January 2014 at
  05:27 GMT (28 January in California)".
- **The emulator runs.** "Both agree with the rebuilt 2014 noise" (README) is true, with two details (section 6.3):
  only the Mac run compared with `tools/ae_wiggle.py`, and in the Windows run Python supplied the square root.
- **The time argument.** `docs/ALGORITHM.md` section 4 gives c = freq x (t + 0.761234) + S x 0.5123 with t in
  seconds. In both versions the program first clamps t to ±10,800 s and rounds it to the layer's time scale (section
  2.7, read in both). For whole frames of usual frame rates this does not change the result (inferred).
- **The dump script.** `aftereffects/dump_wiggle.jsx` did not make `aftereffects/wiggle_dump.txt` (section 4).
- **The effect-parameter number.** 639 + 128 x effect + parameter was measured in 26.5 (section 4). Claude did not
  read it in the 2014 code.
- **Nothing found that disagrees with the bytes** in `docs/ALGORITHM.md` sections 1 to 5, `tools/ae_wiggle.py` or the
  audit's results, apart from the points above.

**None of these points changes the result.** They concern where files came from, how a date is worded and how
checks were run. The video's wiggles (on X and Y Rotation) do not use the effect-parameter rule, and the time clamp
leaves whole frames of usual frame rates unchanged (inferred, above).
