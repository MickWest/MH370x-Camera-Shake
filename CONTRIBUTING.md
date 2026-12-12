# Challenges, replications and improvements

This repository is meant to change as people test it. If you think a claim here is wrong, weak or overstated, that is
the most useful thing you can tell us, and we want the strongest version of your case, especially if you think the
video is genuine. If you repeated a step and got the same result, that matters too: a replication by someone else is
worth more than anything we can add ourselves.

Everything here is handled in the open, on GitHub: an **issue** to raise a point, a **pull request** to propose a change.
Every challenge gets a written answer, and every change that follows from one is recorded in [`CHANGES.md`](CHANGES.md) with credit.

## Which kind of contribution?

| You want to ... | Open | Template |
|---|---|---|
| Say that a claim is wrong, overstated or untested | an issue | **Challenge** |
| Report that you repeated a step, with the same or a different result | an issue | **Replication report** |
| Send the output of our script from an After Effects of 2014 or earlier ([`docs/VERIFY_2014.md`](docs/VERIFY_2014.md)) | an issue | **Wiggle values from an old After Effects** |
| Propose a clearer text, a better figure, a fix or a new test | an issue first for anything large, then a pull request | **Improvement** |
| Point to new evidence (another copy of a video, an archived page, an earlier description of the method) | an issue | **Challenge** or **Improvement** |
| Ask what something means | an issue | **Improvement** (say it is a question) |

## A good challenge

A challenge does not need code. It needs to be specific enough that it can be tested.

1. **Name the claim.** Use the claim numbers S1-S7 of [`docs/VERIFY.md`](docs/VERIFY.md), or quote the sentence and give the file.
2. **Say what is wrong with it.** For example: a value was fitted but is presented as predicted; a control does not get
   the same freedom as the claim; another process could give the same numbers; a source is misquoted; the text says more
   than the test shows.
3. **Say what would decide it.** Name a test, and the result that would show you are right.
4. **Say, before any test is run, what would change your mind.** Give the result that would make you accept the claim
   as it stands. We do the same: each new test states its expected outcome before it runs. Results then get read from a
   table, not argued.
5. **Add your evidence**, if you have any: commands, output files, pictures, links (with an archived copy where
   possible).

What makes a challenge strong: it names a specific number or step, and the test it proposes could fail either way.
What makes it weak: "this is obviously fake" or "this is obviously real", an argument about the people involved, or a
test that only one side could pass.

## A replication report

Tell us what you ran, on what, and what you got.

- Your system (operating system, processor) and the versions of Python, NumPy and FFmpeg (and of After Effects, if you
  used it).
- Whether you used our tools, your own code, or both. If your own code: which parts, and did you read
  [`docs/EXPECTED.md`](docs/EXPECTED.md) before you ran it? (Code written without our numbers in view is a blind
  check: [`docs/EXPECTED.md`](docs/EXPECTED.md) asks those who want to work blind to read it only after their own
  run.)
- The commands, and the table that `python3 tools/compare_expected.py out/` prints (after `bash tools/run.sh ...`).
  If you used our tools: `bash tools/run.sh quick` runs the main steps (about 2 minutes) and saves their output in
  the folder `out/`. Then `python3 tools/compare_expected.py out/` prints a table that puts each result beside ours,
  with PASS, FAIL or NOT RUN for each check.
- Every difference from [`docs/EXPECTED.md`](docs/EXPECTED.md), however small, and what you think causes it.

A report that finds a different result is as welcome as one that confirms. Independent code from a reading of
[`docs/ALGORITHM.md`](docs/ALGORITHM.md) (or of the program, where the license and the law where you live allow it) is the strongest check
of all: say so in the title. A table of `wiggle()` values from a 2014 version of After Effects would be stronger
still: [`docs/VERIFY_2014.md`](docs/VERIFY_2014.md) is our request for one, with a script that writes it and the
steps.

## Pull requests

Before a large change, open an issue so that we can agree on it first. Then:

- **One change for each pull request.** A new test, a fix, a text change: separately.
- **Keep every result reproducible.** If your change moves any number, update [`docs/EXPECTED.md`](docs/EXPECTED.md) in the same pull request
  and say why the number moved. The GitHub check (`verify`: GitHub's machines run the quick steps again at every
  push) must still pass; run `bash tools/run.sh quick` and `python3 tools/compare_expected.py out/` before you push.
- **A new test needs controls.** A control is a run whose right answer you know in advance: a run with wrong settings
  must lose the match, and a run with a planted wiggle must find it. Score wrong settings (another seed, another
  frequency) on the same frames with the same freedom as the claim: let them be fitted as freely as the claimed
  setting. If they score as well, the test shows nothing. Do not fit on the frames that you then test: for example,
  fit on frames 0-119 and test on frames 120-239, as the hold-out of the [`README.md`](README.md) does. Say which values
  are fitted and where they come from (add them to the table in [`docs/METHOD.md`](docs/METHOD.md)). Write the expected
  result in the pull request before you report the actual one.
- **Report numbers the way the documents do:** correlations (r) with two or three decimals; counts as "n of m"; no
  probability unless it is computed and its assumptions are stated.
- **Figures** come from a script in [`tools/`](tools/) (see [`tools/make_figures.py`](tools/make_figures.py)), not from hand-edited images.
- **Sources** are linked, with an archived copy where possible, and quotes are exact.
- **Plain words.** Explain each new term where it first appears, or add it to the Glossary in [`README.md`](README.md).

What we cannot accept:

- Files of Adobe's or any other company's software, or long code or disassembly listings of it. Describe what the code
  does instead; a short fragment that shows one point, as in `docs/REVERSE_ENGINEERING.md`, is fine.
- New video files, unless they come from an archived source with a SHA-256 and the reason to include them is stated
  (open an issue first).
- Personal data, accusations against named private people, or material that the author asked to keep private.
- Changes that remove a weak point, a control or an open question without answering it.

## How we handle a challenge

1. We label it (`challenge`, `replication`, `improvement`, `question`) and answer in the issue.
2. If it can be tested, we write down the test and its expected outcome before we run it, then report the result in the
   issue, with the files.
3. The outcome is one of:
   - **accepted**: the documents or tools change, [`CHANGES.md`](CHANGES.md) records it, and you are credited;
   - **answered**: the test was run and the claim stands; the answer and its numbers stay in the issue, and the point is
     added to the Questions of [`README.md`](README.md) if others are likely to ask it;
   - **open**: it cannot be decided yet; it is added to the open questions in [`README.md`](README.md) or [`docs/METHOD.md`](docs/METHOD.md), with what
     would decide it.
4. A claim that a challenge shows to be wrong is corrected or withdrawn, not quietly removed: [`CHANGES.md`](CHANGES.md) keeps the
   record.

## Safety

This project never asks anyone to download or run a file from an issue or a comment; its tools are only the files in
this repository. If a comment links an archive or a program and asks you to run it, do not. A known campaign posts such
fake "fixes" on GitHub issues, with text written to fit the issue, and they install password-stealing software. Report
the comment (its "..." menu, then Report).

Comments from accounts younger than 60 days that link a download (a file-sharing site, a link shortener, or an archive or
program file) are hidden automatically, with a warning, until a maintainer checks them
([`.github/workflows/hide-download-links.yml`](.github/workflows/hide-download-links.yml)). To share result files, paste the tables as text, or link a fork or a gist.

## Ground rules

- Argue about the evidence, not about the people. No personal attacks, in either direction.
- 239 people were lost on MH370. This repository is about one video, not about the flight; please keep that in mind.
- AI tools may help you, but say that you used them, and check every number they give you yourself. You are responsible
  for what you submit.
- By contributing you agree that your contribution is published under the license of this repository.
