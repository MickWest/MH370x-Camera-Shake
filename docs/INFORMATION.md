# Why a search cannot make this match: the shake and information theory

A question that critics ask: "the results are easy to mimic on most videos once you have the parameters extracted
from any video". This page answers it with a count of information: how much agreement a search can find by chance,
and how much agreement the shake of the drone video has with `wiggle()`. Every number here comes from
[`tools/information.py`](../tools/information.py), from [`data/measured_shake.csv`](../data/measured_shake.csv), the
rebuilt `wiggle()` and the outputs of the repository's searches.

## In short

- A search does not make agreement. It only chooses the best of the candidates that it tries.
- Information is counted in bits. One bit is the answer to one yes-or-no question.
- If the shake has nothing to do with the candidates, the best of N candidates reaches about log2(N) bits by
  chance. A much higher value is very unlikely: the chance of I bits is at most about N x 2^-I.
- Our searches tried at most about 10^11 candidate series in each direction of the shake. So chance gives them
  about 37 bits at most.
- The agreement between two series of numbers holds bits too. More independent samples and a higher correlation
  give more bits.
- The 240 measured values of each direction are not independent of each other. For chance, they count as about 180
  independent samples.
- With that many samples, a correlation of 0.5 holds about 37 bits. So 0.5 is the best that chance gives to our
  searches. The searches found 0.47 and 0.50 for all the wrong settings, as the rule predicts.
- The match holds 414 bits up-down and 230 bits left-right. That is 378 and 194 bits more than chance can give to
  all our searches. The chance of that is at most 2^-378 and 2^-194.
- Later frames of the video add 136 bits more, after we pay for the choice of those frames.
- So the search did not make the agreement. The shake of the video follows this wiggle.
- On other videos, a smaller search with a rougher measure found 0.64 and 0.67 at most. That is the chance level of
  that search, not a match.

![Bits against correlation, with the chance level of all the searches](figures/information_curve.png)

*The curve gives the information that a correlation r holds, for the number of independent samples of each
direction (log scale). The dashed red line is what chance gives to all the searches together in one direction,
about 37 bits. Where it meets the curve (red diamond) is the best correlation that chance gives to those searches,
about 0.5. The blue circle is the match with the 2014 noise; the amber square is the same settings with the noise
of today's After Effects.*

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

The start frames of one cycle of the noise are 4,096 x frame rate / frequency. The count takes 98,000 for every
setting; the largest of the real grid is 61,440 (2 Hz at 30 frames a second), and at 12 Hz it is about 8,200. The
total is doubled for the repeats with the 2014 noise. So N is at most 9.8 x 10^10 in each direction, and
**log2(N) = 36.5 bits**. The generous count also covers what the table does not list: the x and y parts of each
setting (a factor of 2), the free sign of the correlation (2), and the choices of the analysis (which edges, which
frames, which measure), each about a bit.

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
A random wiggle (a random property, seed, frequency from 1 to 30 Hz and start frame) has nothing to do with the
shake, so its correlation with the measurement is chance. For n independent samples, chance correlations have a
spread (standard deviation) of 1 / sqrt(n). The tool draws 20,000 random wiggles:

| Direction | Chance correlations: mean, spread | Largest of 20,000 | Independent samples n = 1 / spread^2 |
|---|---|---|---|
| Up-down | 0.000, 0.073 | 0.33 | 188 |
| Left-right | +0.001, 0.075 | 0.31 | 179 |

The number depends on the frequency: slow wiggles change less from frame to frame, so they have fewer independent
samples (about 100 at 1-2 Hz, about 185 at 12-13 Hz, about 230 at 16-30 Hz). The match is at 12 and 13 Hz, where
the pooled values above apply.

![Chance correlations of 20,000 random wiggles, and the match](figures/information_chance.png)

*Gray: the correlations of 20,000 random wiggles with the measurement. They gather at 0 with a spread of about
0.07. The dashed red line is the best that chance should give to all the searches together (about 0.5); the red
triangle is the best wrong candidate that the rotation search found. The blue line is the match.*

### 3. Two checks, each with its own count

The rule must predict the chance level of a search from the size of that same search.

- **The random wiggles of section 2.** For 20,000 candidates (14.3 bits) the rule predicts a largest value of 0.32
  in each direction. The largest are 0.33 and 0.31.
- **The rotation search** ([`tools/search_wiggle.py`](../tools/search_wiggle.py) `--seeds 1-200`: 6 properties x
  200 seeds x 25 frequencies x 5 frame rates x 2 parts, each at every start frame of one noise cycle). Its N is
  4.3 x 10^9 series in each direction (32.0 bits). The rule predicts a best wrong candidate of 0.46 up-down and 0.47
  left-right. The search found 0.474 and 0.496 for every candidate with another frequency per frame (the relatives
  at the same frequency per frame are left out, as in METHOD, section 2). That is 34.4 and 36.5 bits, 2.4 and 4.5
  bits above the rule. The slow candidates of the grid explain this: they have fewer independent samples, so their
  chance values are higher.

So the rule is right to a few bits. A few bits do not change the conclusion, which rests on margins of about 200 and
400 bits.

### 4. What the match holds

Each direction against its wiggle, at start frame 36, with nothing fitted:

| Direction | Noise table | r | Bits | Bits above what all the searches reach by chance (36.5) |
|---|---|---|---|---|
| Up-down, `wiggle(12, ...)` on X Rotation, seed 1 | 2014 | **0.976** | **414** | **378** |
| | 2026 | 0.558 | 51 | 15 |
| Left-right, `wiggle(13, ...)` on Y Rotation, seed 2 | 2014 | **0.912** | **230** | **194** |
| | 2026 | 0.672 | 78 | 42 |

(These r are the values that the searches report for the two settings. Frame step against frame step, where the
samples are closer to independent, gives more: 525 and 311 bits.)

Two things follow:

- **The match is far outside what chance gives to a search.** If the shake had nothing to do with `wiggle()`, a
  search would need about 2^414, or 10^125, candidates to reach 414 bits up-down, and about 10^69 to reach 230 bits
  left-right. The real searches had about 10^11.
- **The version is a separate test.** The searches used the noise of today's After Effects. With it, the right
  settings hold 51 and 78 bits, a little above the chance level: that is why the searches found them, at 0.56 and
  0.67 (METHOD, section 2). Then one choice was made, the noise table of 2014 or of 2026: one bit. It added 363 and
  152 bits, with nothing else changed.

### 5. Bits that no search paid for

Some agreement comes from data that no search or fit saw:

- **Later frames** ([`tools/whole_clip.py`](../tools/whole_clip.py)). The same settings, with the clock that
  `tools/fit_wiggle.py` fits on frames 0-119 only and nothing refitted, rank first among all start frames of one
  noise cycle in 12 of the 24 later windows of 120 frames (7 of 12 up-down, 5 of 12 left-right, in frames 360 to
  1319). By chance a first rank among S start frames happens with probability 1 / S, so each is worth log2(S) bits,
  about 13: 155 bits together. But these windows were picked out because start frame 36 ranked first there; paying
  for that choice (log2 of the number of ways to pick 7 of 12 and 5 of 12 windows, 19 bits) leaves **136 bits**.
  METHOD calls these windows a map, not a test set chosen in advance; the cost of the choice is what makes their bits
  fair.
- **The odd-even step.** The 2014 wiggles predict that odd frames sit 0.61 px lower than even frames; the
  measurement gives 0.58 px. Today's noise predicts 0.01 px.
- **The start frame.** Start frame 36 is the same start that the grain of the video gave before the shake search
  (README, 'Why "36" again?').

![The bits side by side](figures/information_bits.png)

*Red: what all the searches can reach by chance in both directions together. Blue: the information of the match in
frames 0-239, and of the later windows, where nothing was refitted (after paying for the choice of windows).*

### 6. "Extract the parameters from any video"

Extracting parameters from a video is a search, and a fit:

- **The settings** of `wiggle()` (a frequency, a property, a seed, a start frame) are choices from a grid. All of
  them are in the count N above. More kinds of settings only make N larger, and each ten times more candidates adds
  only 3.3 bits to what chance can reach.
- **Continuous values** (the sizes of the wiggles, a slow drift, a clock) are fitted. Each costs about 4 bits for
  240 samples (half of log2 of the sample count, the usual cost of a fitted value). The headline fit has five values
  for each direction and a clock: about 25 bits for each direction. That is small against margins of 378 and 194
  bits.
- **The chance level of another video** depends on how many independent samples its shake has, not on its length.
  A slow shake with few independent samples reaches high correlations by chance: at 15 independent samples a
  correlation of 0.98 holds only about 35 bits, which a search of 10^11 can reach. So the right question is not "is
  r high?" but "how many bits does the match hold, against what the search can reach?". For the drone video the
  answer is hundreds of bits against 37.
- **The other videos.** The free search on 19 other videos was smaller (7,500 settings, 2014 noise) and used the
  rougher general measure of [`tools/test_other_video.py`](../tools/test_other_video.py). It found 0.64 and 0.67 at
  most, where the drone video gives 0.93 and 0.83 with the same measure ([`RESPONSES.md`](RESPONSES.md)). The exact
  edge measure of this page was not run on other videos: they have no wing and nose to measure.
- **The function itself is not a parameter.** It was read from Adobe's code and checked against After Effects 2026
  in 78 of 78 cases; its 2014 noise routine was run in a CPU emulator by the second AI audit (README, Questions).

### 7. Limits

- The formula of section 2 holds for roughly normal and independent samples. The measured spread of chance
  correlations takes care of the dependence; the two checks of section 3 show that the rule is right to a few bits.
- The count of N is an upper bound, made generous on purpose. A smaller N makes the chance level lower and the
  margin larger.
- These are estimates of size, not exact probabilities. The conclusion rests on margins of 194 and 378 bits, far
  more than the few bits by which the rule can be off.
- The bits show that the shake follows this function. They do not show who made the video or what the picture under
  the shake was (README, "It does not show").

## Repeat it

```bash
python3 tools/whole_clip.py                           # first, for section 5 (about 1 minute)
bash tools/run.sh search-full                         # for check 2 of section 3 (else the tool uses METHOD's values)
python3 tools/information.py                          # the numbers; ends with PASS (a few seconds)
python3 tools/information.py --figures docs/figures   # also the three figures (needs matplotlib)
```

The random wiggles use a fixed random seed (`--seed 20261130`), so a run gives the same numbers. Other seeds give
spreads within 0.001 and the same chance levels.
