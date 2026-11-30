# The second AI audit, of the first published revision

[`Audit.md`](Audit.md) is the report of an audit by **Codex** (OpenAI's AI coding agent) of revision `a175630` of
this repository, the first one published (29 November 2026). Codex is a second AI, separate from the agent that did
the work, not a person; the word "independent" in the report's title means that. It had seen the hypothesis and the
results. The scripts and result files beside it are the auditor's own; the report links each one.

The report also says what its emulator tests show: the noise routines of the 2014 builds, run in a CPU emulator,
agree with the rebuilt 2014 noise. That is evidence for the 2014 table, not only a limit. The report's finding on
the clouds of frames 640-959 ("the published phase ranked 4,855th") used the clock of 23.976 frames a second at the
frame time. With the clock of 24 frames a second, another measure finds the wiggle in windows up to frame 1319
([`../tools/whole_clip.py`](../tools/whole_clip.py); [`../CHANGES.md`](../CHANGES.md), 30 November 2026).

The report describes that revision. The errors that it found were checked again with the tools of this repository
and corrected; [`../CHANGES.md`](../CHANGES.md) lists each one. So some sentences of the report (for example on the
permutation formula and on the frame rate) describe text that has since changed.

The files are as the auditor delivered them, with one change: the folder was named `codex/` and is now `audit/`,
and three usage lines that named the old folder (`GrainMotion.py`, `LegacyNoiseCheck.py`, `PlantReplicates.py`)
were changed to match.

Some checks need files that are not in this repository: the program libraries of After Effects CC 12.2.1 (Mac
and Windows) and 13.2 (Mac), read from the reader's own copy (see [`../docs/SOURCES.md`](../docs/SOURCES.md)), a second
encode of the video, and the repository on the grain, https://github.com/MickWest/MH370-Noise-Generator. The
report's "Reproduction" section has the commands.
