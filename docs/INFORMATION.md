# Why a search cannot make this match: the shake and information theory

A question that critics ask: "the results are easy to mimic on most videos once you have the parameters extracted
from any video". This page answers it with a count of information: how much agreement a search can find by chance,
and how much agreement the shake of the drone video has with `wiggle()`. Every number here comes from
[`tools/information.py`](../tools/information.py), from [`data/measured_shake.csv`](../data/measured_shake.csv), the
rebuilt `wiggle()` and the outputs of the repository's searches.

**Corrected on 30 November 2026.** The first version of this page counted every candidate with one pooled number of
independent samples (about 180). It gave the match 414 bits up-down and 230 left-right, 378 and 194 above chance.
But the number of independent samples depends on the frequency and frame rate of the candidate, and it can be as
low as about 90. Counted that way, the match holds about 200 bits in each direction, and 157 and 78 bits more than
chance can give to all our searches. The conclusion does not change; the numbers do ([`CHANGES.md`](../CHANGES.md)).

## In short

- A search does not make agreement. It only chooses the best of the candidates that it tries.
- Information is counted in bits. One bit is the answer to one yes-or-no question.
- If the shake has nothing to do with the candidates, the best of N candidates reaches about log2(N) bits by
  chance. A much higher value is very unlikely: the chance of I bits is at most about N x 2^-I.
- Our searches tried at most about 10^11 candidate series in each direction of the shake. With 4 bits more for the
  free sign of the correlation and the choices of the analysis, chance gives them about 41 bits at most.
- The agreement between two series of numbers holds bits too. More independent samples and a higher correlation
  give more bits.
- The 240 measured values of each direction are not independent of each other. How many independent samples they
  count as depends on the candidate's rate (its frequency and frame rate): from about 90 to about 280. The fewest
  are, up-down, for wiggles with the shake's own rhythm (one cycle in about two frames), and left-right for slow
  wiggles.
- To be generous to chance, we count every candidate with the fewest: about 90. Then the most that chance gives to
  all our searches is a correlation of about 0.68. In the rotation search, the settings other than the match and
  its relatives reached 0.47 and 0.50; the other searches reached 0.51 at most.
- The match holds about 200 bits in each direction. Counted with the fewest samples, that is 157 bits up-down and
  78 bits left-right more than chance can give to all our searches. The chance of that is at most about 2^-157 and
  2^-78.
- Later frames of the video add 131 bits more, after we pay for the choice of those frames.
- So the search did not make the agreement. The shake of the video follows this wiggle.
- On other videos, a smaller search with a rougher measure found 0.64 and 0.67 at most. That is the chance level of
  that search, not a match. A slow shake can reach more by chance (section 6).

![Bits against correlation, with the chance level of all the searches](figures/information_curve.png)

*The curve gives the information that a correlation r holds for the fewest independent samples of any candidate
(log scale): 89 up-down, 92 left-right. The dashed red line is what chance gives to all the searches together in
one direction, about 41 bits. Where it meets the curve (red diamond) is the most that chance gives to those
searches, about 0.68. The blue circle is the match with the 2014 noise; the open amber square is the same settings
with the noise of today's After Effects. At their own rate the match holds more (about 200 bits in each direction).*

## In more depth

### 1. What a search can find by chance

A search tries N candidates and keeps the best. Suppose that the shake has nothing to do with any of them. Then
each candidate reaches I bits of agreement (section 2) by chance with a probability of about 2^-I, and the best of N
candidates reaches it with a probability of at most about N x 2^-I. So the best of N candidates is expected near
log2(N) bits, and each bit above that halves the chance. This is the rule of this page. It is a bound on chance,
not on the data: a candidate that really fits can hold far more bits, and the match does.

The count of N, from the table of [`METHOD.md`](METHOD.md), section 2 (every search that ran before the settings
were chosen), counted generously:

| Search | Settings | Start frames for each (at most) |
|---|---|---|
| Position, seeds 1-1,000 | 125,000 | 98,000 |
| Position at any frequency and start, seeds 1-100 | 55,100 | 32,768 |
| Effect parameters and Anchor Point, seeds 1-40 | 205,000 | 98,000 |
| Orientation, X, Y and Z Rotation, Scale, Zoom, seeds 1-200 | 150,000 | 98,000 |

A start frame is a place in the wiggle's noise, not a frame of the video: the frame of the wiggle's timeline that
lines up with the video's first frame. The start frames of one cycle of the noise are 4,096 x frame rate /
frequency. The count takes 98,000 for every
setting; the largest of the real grid is 61,440 (2 Hz at 30 frames a second), and at 12 Hz it is about 8,200. The
total is doubled for the repeats with the 2014 noise. So N is at most 9.8 x 10^10 in each direction, and log2(N) =
36.5 bits. This generous count of start frames covers the x and y parts of each setting (a factor of 2) and about
2 bits more. It does not cover the free sign of the correlation (1 bit) or the choices of the analysis (which edges,
which frames, which measure: about 1 bit each). We add 4 bits for those: **the budget is 40.5 bits**.

The measure of this page is the searches' own ([`tools/search_wiggle.py`](../tools/search_wiggle.py)): the measured
positions of frames 0-239, with a slow parabola taken out, correlated with the values of one wiggle. It has no
fitted values: a correlation does not change with the size of the wiggle. (The headline fit of the README, 0.99 and
0.94, also fits two sizes and the drift for each direction, and the clock was chosen. Each fitted value costs about
4 bits, about 25 bits for each direction; section 6.)

### 2. How many bits a correlation holds

For two series whose values are roughly normal, with correlation r, each pair of values shares

    I = -1/2 log2(1 - r^2) bits.

For n independent pairs, the information is n times that: **I = -(n/2) log2(1 - r^2)**. At r = 0.5 that is 0.21 bits
for each pair; at r = 0.98, 2.3 bits.

The 240 values are not independent: a wiggle is smooth. The number of independent samples is measured from chance.
A random wiggle (a random property, seed and start frame) has nothing to do with the shake, so its correlation
with the measurement is chance. For n independent samples, chance correlations have a spread (standard deviation)
of 1 / sqrt(n). The tool first draws 20,000 random wiggles at random frequencies from 1 to 30 Hz:

| Direction | Chance correlations: mean, spread | Largest of 20,000 | Independent samples n = 1 / spread^2, pooled |
|---|---|---|---|
| Up-down | 0.000, 0.073 | 0.33 | 188 |
| Left-right | +0.001, 0.075 | 0.31 | 179 |

These pooled numbers are averages over all rates, and the count of the bits must not use them. The number depends on
the rate of the candidate (its frequency and frame rate), so the tool also draws 4,000 random wiggles at each of the
125 rates of the searches' grid (25 frequencies from 2 to 30 Hz, 5 frame rates):

| Random wiggles | Up-down | Left-right |
|---|---|---|
| 2 to 3 Hz | 113 to 130 | 92 to 115 |
| 16 to 30 Hz | 202 to 259 | 189 to 278 |
| At the match's own rate (12 and 13 Hz at 23.976 frames a second) | 90 | 156 |
| **Fewest of all 125 rates** | **89** (15 Hz at 29.97) | **92** (3 Hz at 30) |

Slow wiggles change little from frame to frame, so they have fewer independent samples. Up-down, the wiggles with
one cycle in about two frames (12 Hz at 23.976 or 24 frames a second, 12.5 Hz at 25, 15 Hz at 29.97 or 30) have
fewer still: the measured shake has that rhythm, and a random wiggle with the same rhythm follows it more often by
chance. So the count includes the case of a real vibration with the shake's own rhythm: its chance correlations
with a wiggle of that rhythm spread as measured here. (The first version of this page said "about 185 at 12-13 Hz"
and used the pooled numbers for the match. Up-down at the match's own rate the number is 90.)

![Chance correlations of random wiggles at the rate where they spread the most, and the match](figures/information_chance.png)

*Gray: the correlations of 4,000 random wiggles with the measurement, at the rate where they spread the most (15 Hz
at 29.97 frames a second up-down, 3 Hz at 30 left-right; spread about 0.105). The dashed red line is the most that
chance gives to all the searches together when every candidate has this spread (0.68). The red triangle is the best
unrelated setting that the rotation search found. The blue line is the match.*

### 3. Three checks of the rule

The rule must predict the chance level of a search from the size of that same search.

- **The pooled random wiggles of section 2.** For 20,000 candidates (14.3 bits) the rule with the pooled count
  predicts a largest value of 0.32 in each direction. The largest are 0.33 and 0.31.
- **The rotation search** ([`tools/search_wiggle.py`](../tools/search_wiggle.py) `--seeds 1-200`: 6 properties x
  200 seeds x 25 frequencies x 5 frame rates x 2 parts, each at every start frame of one noise cycle). Its N is
  4.3 x 10^9 series in each direction (32.0 bits). The search found 0.474 and 0.496 for every candidate with another
  frequency per frame (the relatives at the same frequency per frame are left out, as in METHOD, section 2).
  - Counted rate by rate (each candidate with the independent samples of its own rate), the rule predicts 0.58 and
    0.59. That is more than the search found: the rule gives chance about 11 bits more than chance took. One reason:
    neighboring start frames give nearly the same series, so the search made fewer independent tries than N.
  - With the pooled count the rule predicts 0.46 and 0.47, close to what was found. But that agreement comes from two
    errors that cancel: the pooled count gives slow candidates too many samples, and N counts too many tries.
- **The tail.** The 500,000 random wiggles of the counts by rate are a search too. If the rule is right, the largest
  of them holds about log2(500,000) = 18.9 bits, each counted at its own rate. The largest holds 15.5 bits in each
  direction. So out to a chance of about 2^-19, the tail of chance is not heavier than the rule; it is lighter.

So near the chance level, and in the tail as far as these checks reach, the rule errs on the side of chance. Far
beyond that, where the match is, the rule is an estimate (section 7).

### 4. What the match holds

Each direction against its wiggle, at start frame 36, with nothing fitted:

| Direction | Noise table | r | Bits at its own rate | Bits with the fewest samples | Above what all the searches reach by chance (40.5) |
|---|---|---|---|---|---|
| Up-down, `wiggle(12, ...)` on X Rotation, seed 1 | 2014 | **0.976** | **199** | 198 | **157** |
| | 2026 | 0.558 | 24 | 24 | none |
| Left-right, `wiggle(13, ...)` on Y Rotation, seed 2 | 2014 | **0.912** | **201** | 118 | **78** |
| | 2026 | 0.672 | 68 | 40 | none |

(At its own rate up-down has 90 independent samples and left-right 156; the fewest of any rate are 89 and 92. The
r are the values that the searches report for the two settings.)

Frame step against frame step gives fewer bits, not more. A wiggle with one cycle in two frames alternates from frame
to frame, and the measured up-down steps alternate too (the odd-even step, section 5). So at the match's own rate
random wiggles correlate with the up-down steps by chance with a spread of about 0.24, as if there were only 17
independent samples: the steps' r of 0.982 holds 41 bits. The count uses positions only. (The first version of this
page said that frame steps give more, 525 and 311 bits. It used the pooled count.)

Two things follow:

- **The match is far outside what chance gives to a search.** If the shake had nothing to do with `wiggle()`, a
  search would need about 2^198, or 10^60, candidates to reach the match up-down, and about 2^118, or 10^35,
  left-right, even with every candidate counted at the fewest samples. The real searches had about 10^11.
- **The version is a separate test.** The searches used the noise of today's After Effects. With it, the right
  settings hold 24 and 68 bits at their own rate: up-down that is below the rotation search's own count of 32 bits,
  left-right above it. The searches still found them, at 0.56 and 0.67, because the unrelated settings reached only
  0.48 (METHOD, section 2; the rule is generous, section 3). Then one choice was made, the noise table of 2014 or of
  2026: one bit. It added 174 and 133 bits, with nothing else changed.

### 5. Bits that no search paid for

Some agreement comes from data that no search or fit saw:

- **Later frames** ([`tools/whole_clip.py`](../tools/whole_clip.py)). The same settings, with the clock that
  `tools/fit_wiggle.py` fits on frames 0-119 only and nothing refitted, rank first among all start frames of one
  noise cycle in 12 of the 24 later windows of 120 frames (7 of 12 up-down, 5 of 12 left-right, in frames 360 to
  1319). By chance a first rank among S start frames happens with probability 1 / S, so each is worth log2(S) bits,
  about 13: 155 bits together. But these windows were picked out because start frame 36 ranked first there. Any
  subset of the 24 windows could have been picked, so the choice costs one bit for each window, 24 bits, and leaves
  **131 bits**. METHOD calls these windows a map, not a test set chosen in advance; the cost of the choice is what
  makes their bits fair.
- **The odd-even step.** The 2014 wiggles predict that odd frames sit 0.61 px lower than even frames; the
  measurement gives 0.58 px. Today's noise predicts 0.01 px.
- **The start frame.** Start frame 36 is the same start that the grain of the video gave before the shake search
  (README, 'Why "36" again?').

![The bits side by side](figures/information_bits.png)

*Red: what all the searches can reach by chance in both directions together. Blue: the information of the match in
frames 0-239, counted with the fewest independent samples of any rate, and of the later windows, where nothing was
refitted (after paying for the choice of windows).*

### 6. "Extract the parameters from any video"

Extracting parameters from a video is a search, and a fit:

- **The settings** of `wiggle()` (a frequency, a property, a seed, a start frame) are choices from a grid. All of
  them are in the count N above. More kinds of settings only make N larger, and each ten times more candidates adds
  only 3.3 bits to what chance can reach.
- **Continuous values** (the sizes of the wiggles, a slow drift, a clock) are fitted. Each costs about 4 bits for
  240 samples (half of log2 of the sample count, the usual cost of a fitted value). The headline fit has five values
  for each direction and a clock: about 25 bits for each direction. The margins of 157 and 78 bits need no fitted
  value.
- **The chance level of another video** depends on how many independent samples its shake has, not on its length.
  A slow shake with few independent samples reaches high correlations by chance: at 15 independent samples a
  correlation of 0.98 holds only about 35 bits, which a search of 10^11 can reach. A post of 30 November 2026 showed
  this: our search on a slow pan of an aircraft found 0.82 and 0.80, both at 2 Hz ([`CHANGES.md`](../CHANGES.md)).
  So the right question is not "is r high?" but "how many bits does the match hold, against what the search can
  reach?", and "does the match hold on frames that the search did not see?". For the drone video the answers are
  about 200 bits in each direction (at least 118 with the fewest samples) against 41, and yes (section 5).
- **The other videos.** The free search on 19 other videos was smaller (7,500 settings, 2014 noise) and used the
  rougher general measure of [`tools/test_other_video.py`](../tools/test_other_video.py). It found 0.64 and 0.67 at
  most, where the drone video gives 0.93 and 0.83 with the same measure ([`RESPONSES.md`](RESPONSES.md)). The exact
  edge measure of this page was not run on other videos: they have no wing and nose to measure.
- **The function itself is not a parameter.** It was read from Adobe's code and checked against After Effects 2026
  in 78 of 78 cases; its 2014 noise routine was run in a CPU emulator by the second AI audit (README, Questions).

### 7. Limits

- The formula of section 2 holds for roughly normal and independent samples. The measured spread of chance
  correlations at each rate takes care of the dependence.
- The checks of section 3 reach a chance of about 2^-19. There the rule gives chance more than it takes. The
  margins of 157 and 78 bits lie far beyond that, where the normal form is assumed, not tested. So the bits are a
  measure of size, not exact probabilities. The tests of section 5 and the hold-out of the README do not use this
  formula.
- The count of N is an upper bound, made generous on purpose, and each candidate is counted with the fewest
  independent samples of any rate. Smaller counts make the chance level lower and the margins larger.
- The bits show that the shake follows this function. They do not show who made the video or what the picture under
  the shake was (README, "It does not show").

## Repeat it

```bash
python3 tools/whole_clip.py                           # first, for section 5 (about 1 minute)
bash tools/run.sh search-full                         # for the rotation-search check (else the tool uses METHOD's values)
python3 tools/information.py                          # the numbers; ends with PASS (about 1 to 2 minutes)
python3 tools/information.py --figures docs/figures   # also the three figures (needs matplotlib)
```

The random wiggles use a fixed random seed (`--seed 20261130`), so a run gives the same numbers. Another seed
(`--seed 7`) gave pooled spreads within 0.001, counts by rate within 8 %, the same chance levels, and margins within
1 bit. The rate with the fewest samples can change to another rate of the same kind (12.5 Hz at 25 in place of 15 Hz
at 29.97 up-down, 2.5 Hz at 25 in place of 3 Hz at 30 left-right).
