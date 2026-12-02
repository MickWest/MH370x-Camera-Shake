# Why a search cannot make this match: the shake and information theory

A question that critics ask: "the results are easy to mimic on most videos once you have the parameters extracted
from any video". This page answers it with a count of information: how much agreement a search can find by chance,
and how much agreement the shake of the drone video has with `wiggle()`. Every number here comes from
[`tools/information.py`](../tools/information.py), from [`data/measured_shake.csv`](../data/measured_shake.csv), the
rebuilt `wiggle()` and the outputs of the repository's searches.

Three words that this page uses often:

- **Candidate:** one guess that a search tries: one setting of `wiggle()` (a property, a seed, a frequency and a
  frame rate) at one start frame. A start frame is a place in the wiggle's noise, not a frame of the video
  (section 1).
- **Bit:** the unit of information. One bit is the answer to one yes-or-no question. Each bit of agreement halves the
  chance that luck gives it.
- **Independent samples:** how many separate measurements the 240 measured values are worth. It is measured from
  chance, and depends on the candidate's rhythm: about 90 to 280. Slow, smooth wiggles count as fewer, because their
  neighboring values are alike (section 2).

**Corrected on 30 November 2026.** The first version of this page gave every candidate the same number of
independent samples: one pooled number (about 180). With it, the match held 414 bits up-down and 230 left-right, 378
and 194 above chance. But the number of independent samples depends on the frequency and frame rate of the
candidate, and it can be as low as about 90. Fewer samples give fewer bits. Counted that way, the match holds about
200 bits in each direction, and 157 and 78 bits more than chance can give to all our searches. These smaller numbers
are the ones to use. The conclusion does not change; the numbers do ([`CHANGES.md`](../CHANGES.md)).

**Corrected on 2 December 2026.** This page said that the chance of the match is "at most about" 2^-157 and 2^-78.
These are figures of a model of chance, not bounds (section 7). It also added the two directions, in figure 3 and in
the later windows; they share the start frame and the clock, so they are now given apart
([`CHANGES.md`](../CHANGES.md)).

## In short

**Luck can give all our searches together at most about 41 bits of agreement. The match holds about 200 bits in
each direction.**

- A search does not make agreement. It only chooses the best of the candidates that it tries.
- Information is counted in bits. One bit is the answer to one yes-or-no question.
- If the shake has nothing to do with the candidates, the best of N candidates reaches about log2(N) bits by
  chance. A much higher value is very unlikely: the chance of I bits is at most about N x 2^-I. In words: each bit
  above log2(N) halves the chance. For example, the best of 8 candidates is expected near log2(8) = 3 bits, and the
  chance that it reaches 10 bits is at most 8 x 2^-10, or 1 in 128.
- Our searches tried at most about 10<sup>11</sup> candidate series in each direction of the shake. With 4 bits
  more for the free sign of the correlation and the choices of the analysis, chance gives them about 41 bits at most.
- **An analogy.** Think of each candidate as a person who throws a coin until it shows tails. One person throws I
  heads in a row with a chance of 2^-I. In a crowd of N people, the longest run is near log2(N) heads. Our searches
  are a crowd of about 10<sup>11</sup> people, with a longest run near 36.5 heads; we allow 41. The match is like a
  run of about 200 heads.
- The agreement between two series of numbers holds bits too. More independent samples and a higher correlation
  give more bits.
- The 240 measured values of each direction are not independent of each other: neighboring values of a smooth motion
  are alike, so they count as fewer separate measurements. How many independent samples they count as depends on
  the candidate's rate (its frequency and frame rate): from about 90 to about 280. The fewest are, up-down, for
  wiggles with the shake's own rhythm (one cycle in about two frames), and left-right for slow wiggles.
- To be generous to chance, we count every candidate with the fewest: about 90. With 90 independent samples, 41
  bits correspond to a correlation of about 0.68 (the formula of section 2). So the most that chance gives to all
  our searches is a correlation of about 0.68. In the rotation search, the settings other than the match and its
  relatives reached 0.47 and 0.50; the other searches reached 0.51 at most.
- The match holds about 200 bits in each direction. Counted with the fewest samples, that is 157 bits up-down and
  78 bits left-right more than chance can give to all our searches. In this model of chance, the chance of that is
  about 2^-157 and 2^-78: figures of the model, not bounds (section 7).
- Later frames of the video add 79 bits more up-down and 52 left-right, after we pay for the choice of those frames,
  if the windows are independent of each other under chance (section 5).
- So the search did not make the agreement. The shake of the video follows this wiggle.
- On other videos, a smaller search with a rougher measure found 0.64 and 0.67 at most. That is the chance level of
  that search, not a match. A slow shake can reach more by chance (section 6).

![Bits against correlation, with the chance level of all the searches](figures/information_curve.png)

*How to read it: in each panel the blue circle (the match) is far above the dashed red line (the most that chance
gives to all our searches). The curve gives the information that a correlation r holds for the fewest independent
samples of any candidate (log scale: each grid line is 10 times the one below): 89 up-down, 92 left-right. The
dashed red line is what chance gives to all the searches together in one direction, about 41 bits. Where it meets
the curve (red diamond) is the most that chance gives to those searches, about 0.68. The blue circle is the match
with the 2014 noise; the open amber square is the same settings with the noise of today's After Effects. At their
own rate the match holds more (about 200 bits in each direction).*

## In more depth

### 1. What a search can find by chance

A search tries N candidates and keeps the best. Suppose that the shake has nothing to do with any of them. Then
each candidate reaches I bits of agreement (section 2) by chance with a probability of about 2^-I, and the best of N
candidates reaches it with a probability of at most about N x 2^-I. So the best of N candidates is expected near
log2(N) bits, and each bit above that halves the chance. This is the rule of this page. It is a bound on chance,
not on the data: a candidate that really fits can hold far more bits, and the match does. For example, the 20,000
random wiggles of section 2 are a search of 20,000 candidates, so their best is expected near log2(20,000) = 14.3
bits (section 3 checks this).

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
frequency.

How N is counted:

- **Start frames.** The count takes 98,000 for every setting. That is more than any real setting has: the largest of
  the real grid is 61,440 (2 Hz at 30 frames a second), and at 12 Hz it is about 8,200. The larger number gives
  chance more room.
- **The repeats.** The total is doubled for the repeats with the 2014 noise (the searches of this repository run the
  rotation search and the Position search again with it; METHOD, section 2).
- **The total.** So N is at most 9.8 x 10<sup>10</sup> in each direction, and log2(N) = 36.5 bits.
- **The x and y parts.** Each setting has an x part and a y part, which doubles the number of series. This generous
  count of start frames covers the x and y parts of each setting (a factor of 2) and about 2 bits more.
- **What the count does not cover.** The free sign of the correlation (1 bit) and the choices of the analysis (which
  edges, which frames, which measure: about 1 bit each). We add 4 bits for those: **the budget is 40.5 bits**.

The measure of this page is the searches' own ([`tools/search_wiggle.py`](../tools/search_wiggle.py)): the measured
positions of frames 0-239, with a slow parabola taken out, correlated with the values of one wiggle. It has no
fitted values: a correlation does not change with the size of the wiggle. (The headline fit of the README, 0.99 and
0.94, also fits two sizes and the drift for each direction, and the clock was chosen. Each fitted value costs about
4 bits, about 25 bits for each direction; section 6.)

### 2. How many bits a correlation holds

This section turns a correlation into bits, and finds how many independent samples the 240 values are worth.

For two series whose values are roughly normal (bell-curve shaped), with correlation r, each pair of values shares

    I = -1/2 log2(1 - r^2) bits.

For n independent pairs, the information is n times that: **I = -(n/2) log2(1 - r^2)**. At r = 0.5 that is 0.21 bits
for each pair; at r = 0.98, 2.3 bits. In words: at r = 0 a pair holds no bits, and the bits grow fast as r comes
near 1.

The 240 values are not independent: a wiggle is smooth. A slow, smooth motion changes little from one value to the
next, so neighboring values repeat much of the same information. The number of independent samples is measured from
chance. A random wiggle (a random property, seed and start frame) has nothing to do with the shake, so its
correlation with the measurement is chance. For n independent samples, chance correlations have a spread (standard
deviation) of 1 / sqrt(n): the same square-root rule as for the mean of n independent values, so more samples give
smaller chance correlations. So the measured spread gives n = 1 / spread^2. For example, a spread of 0.073 gives
n = 1 / 0.073^2, about 188. The tool first draws 20,000 random wiggles at random frequencies from 1 to 30 Hz:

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
with a wiggle of that rhythm spread as measured here. Fewer independent samples give the match fewer bits, so these
rates are the hardest case for the match, and the margins of section 4 use the fewest of all. (The first version of
this page said "about 185 at 12-13 Hz" and used the pooled numbers for the match. Up-down at the match's own rate
the number is 90.)

![Chance correlations of random wiggles at the rate where they spread the most, and the match](figures/information_chance.png)

*Gray: the correlations of 4,000 random wiggles with the measurement, at the rate where they spread the most (15 Hz
at 29.97 frames a second up-down, 3 Hz at 30 left-right; spread about 0.105). The dashed red line is the most that
chance gives to all the searches together when every candidate has this spread (0.68). The red triangle is the best
unrelated setting that the rotation search found. The blue line is the match.*

### 3. Three checks of the rule

**The rule errs on the side of chance.** In these checks it gives chance about as much room as chance really took,
or more. So, as far as these checks reach, it does not understate luck.

What the checks do: the rule must predict the chance level of a search from the size of that same search. Three
searches whose chance level we can see test that prediction:

- **The pooled random wiggles of section 2.** For 20,000 candidates (14.3 bits) the rule with the pooled count
  predicts a largest value of 0.32 in each direction. The largest are 0.33 and 0.31: about what the rule predicts.
- **The rotation search** ([`tools/search_wiggle.py`](../tools/search_wiggle.py) `--seeds 1-200`: 6 properties x
  200 seeds x 25 frequencies x 5 frame rates x 2 parts, each at every start frame of one noise cycle). Its N is
  4.3 x 10<sup>9</sup> series in each direction (32.0 bits). The search found 0.474 and 0.496 for every candidate
  with another frequency per frame (the relatives at the same frequency per frame are left out, as in METHOD,
  section 2).
  - Counted rate by rate (each candidate with the independent samples of its own rate), the rule predicts 0.58 and
    0.59. That is more than the search found: the rule gives chance about 11 bits more than chance took. One reason:
    neighboring start frames give nearly the same series, so the search made fewer independent tries than N.
  - With the pooled count the rule predicts 0.46 and 0.47, close to what was found. But that agreement is an
    accident: two errors cancel. The pooled count gives slow candidates too many samples, which lowers the
    prediction. N counts too many tries, which raises it. This is why the bits of this page do not use the pooled
    count (section 2).
- **The tail.** This check asks whether rare chance values are more common than the rule says. The 500,000 random
  wiggles of the counts by rate are a search too. If the rule is right, the largest of them holds about
  log2(500,000) = 18.9 bits, each counted at its own rate. The largest holds 15.5 bits in each direction. So out to a
  chance of about 2^-19 (about 1 in 500,000), the tail of chance is not heavier than the rule; it is lighter.

So near the chance level, and in the tail as far as these checks reach, the rule errs on the side of chance. Far
beyond that, where the match is, the rule is an estimate (section 7).

### 4. What the match holds

This section counts the bits of the match, and shows how much the version of the noise table matters.

Each direction against its wiggle, at start frame 36, with nothing fitted. The columns: "Bits at its own rate" counts
the independent samples of the match's own rate. "Bits with the fewest samples" counts the fewest of any rate, the
count most generous to chance. The last column is the bits with the fewest samples, minus the 40.5 bits that chance
can give to all the searches.

| Direction | Noise table | r | Bits at its own rate | Bits with the fewest samples | Above what all the searches reach by chance (40.5) |
|---|---|---|---|---|---|
| Up-down, `wiggle(12, ...)` on X Rotation, seed 1 | 2014 | **0.976** | **199** | 198 | **157** |
| | 2026 | 0.558 | 24 | 24 | none |
| Left-right, `wiggle(13, ...)` on Y Rotation, seed 2 | 2014 | **0.912** | **201** | 118 | **78** |
| | 2026 | 0.672 | 68 | 40 | none |

(At its own rate up-down has 90 independent samples and left-right 156; the fewest of any rate are 89 and 92. The
r are the values that the searches report for the two settings.)

So: with the 2014 noise table the match holds about 200 bits in each direction, far above the 40.5 bits that chance
can give. With the 2026 table the same settings hold only 24 and 68 bits.

Why positions and not frame steps? One could also compare the frame-to-frame steps. Frame step against frame step
gives fewer bits, not more. A wiggle with one cycle in two frames alternates from frame to frame, and the measured
up-down steps alternate too (the odd-even step, section 5). So at the match's own rate random wiggles correlate with
the up-down steps by chance with a spread of about 0.24, as if there were only 17 independent samples: the steps' r
of 0.982 holds 41 bits. The count uses positions only. (The first version of this page said that frame steps give
more, 525 and 311 bits. It used the pooled count.)

Two things follow:

- **The match is far outside what chance gives to a search.** If the shake had nothing to do with `wiggle()`, a
  search would need about 2^198, or 10<sup>60</sup>, candidates to reach the match up-down, and about 2^118, or
  10<sup>35</sup>, left-right, even with every candidate counted at the fewest samples. The real searches had about
  10<sup>11</sup>.
- **The version is a separate test.** The searches used the noise of today's After Effects. With it, the right
  settings hold 24 and 68 bits at their own rate: up-down that is below the rotation search's own count of 32 bits,
  left-right above it. The searches still found them, at 0.56 and 0.67, because the unrelated settings reached only
  0.48 (METHOD, section 2; the rule is generous, section 3). Then one choice was made, the noise table of 2014 or of
  2026. A choice between two is one yes-or-no question, so it costs one bit. It added 174 and 133 bits, with nothing
  else changed.

### 5. Bits that no search paid for

Some agreement comes from data that no search or fit saw. The later frames give the most: **79 bits up-down and 52
left-right**, after a payment for the way the windows were chosen. Two more details agree too.

- **Later frames** ([`tools/whole_clip.py`](../tools/whole_clip.py)). The same settings, with the clock that
  `tools/fit_wiggle.py` fits on frames 0-119 only and nothing refitted, rank first among all start frames of one
  noise cycle in 12 of the 24 later windows of 120 frames (7 of 12 up-down, 5 of 12 left-right, in frames 360 to
  1319).
  - By chance a first rank among S start frames happens with probability 1 / S, so each is worth log2(S) bits,
    about 13: 91 bits up-down and 64 left-right.
  - But these windows were picked out because start frame 36 ranked first there. To keep only the windows that
    worked, after seeing the results, makes the evidence look stronger than it is. Without a payment, it would be
    like drawing the target around a dart after the throw.
  - The payment: any subset of the 24 windows could have been picked. For each window the choice "keep it or not"
    is one yes-or-no question, so the choice costs one bit for each window, 12 bits in each direction, and leaves
    **79 bits up-down and 52 left-right**.
  - The count multiplies the chances of the windows, so it treats the windows as independent of each other under
    chance. The windows do not overlap and the shake's memory is a few frames, so this is plausible, but it is not
    checked. The two directions are given apart: they share the start frame and the clock (section 7).
  - METHOD calls these windows a map, not a test set chosen in advance (a test set chosen in advance would need no
    payment); the cost of the choice is what makes their bits fair.
- **The odd-even step.** This is a detail that the 2014 table predicts and today's table does not. The 2014 wiggles
  predict that odd frames sit 0.61 px lower than even frames; the measurement gives 0.58 px. Today's noise predicts
  0.01 px.
- **The start frame.** Start frame 36 is the same start that the grain of the video gave before the shake search
  (README, 'Why "36" again?').

![The bits of each direction, side by side](figures/information_bits.png)

*Each direction alone. The two are not added: they share the start frame and the clock. Red: what all the searches
can reach by chance in that direction (40.5 bits); it applies to frames 0-239, where the searches ran. Blue: the
information of the match in frames 0-239, counted with the fewest independent samples of any rate, and of the later
windows, where no search ran and nothing was refitted (after paying for the choice of windows, and with the windows
counted as independent; section 5).*

### 6. "Extract the parameters from any video"

**Extracting parameters from a video is a search, and a fit, and both have a price in bits.** A high r alone says
little: the same r can hold few bits or many. Compare:

- At 15 independent samples, a correlation of 0.98 holds only about 35 bits. A search of 10<sup>11</sup> can reach
  that by chance (about 41 bits).
- At 89 independent samples (the fewest of any rate), the drone's up-down r of 0.976 holds 198 bits (section 4).

Details:

- **The settings** of `wiggle()` (a frequency, a property, a seed, a start frame) are choices from a grid. All of
  them are in the count N above. More kinds of settings only make N larger, and each ten times more candidates adds
  only 3.3 bits to what chance can reach.
- **Continuous values** (the sizes of the wiggles, a slow drift, a clock) are fitted. A fitted value moves the model
  toward the data, so it buys some agreement by itself and must be paid for. Each costs about 4 bits for 240 samples
  (half of log2 of the sample count, the usual cost of a fitted value; log2(240) is about 7.9). The headline fit has
  five values for each direction and a clock: about 25 bits for each direction. The margins of 157 and 78 bits need
  no fitted value.
- **The chance level of another video** depends on how many independent samples its shake has, not on its length.
  A slow shake with few independent samples reaches high correlations by chance (the first example above). A post
  of 30 November 2026 showed this: our search on a slow pan of an aircraft found 0.82 and 0.80, both at 2 Hz
  ([`CHANGES.md`](../CHANGES.md)). So the right question is not "is r high?" but "how many bits does the match
  hold, against what the search can reach?", and "does the match hold on frames that the search did not see?". For
  the drone video the answers are about 200 bits in each direction (at least 118 with the fewest samples) against
  41, and yes (section 5).
- **The other videos.** This comparison is rougher than the rest of this page. The exact edge measure of this page
  was not run on other videos: they have no wing and nose to measure. The free search on 19 other videos was smaller
  (7,500 settings, 2014 noise) and used the rougher general measure of
  [`tools/test_other_video.py`](../tools/test_other_video.py). It found 0.64 and 0.67 at most, where the drone video
  gives 0.93 and 0.83 with the same measure ([`RESPONSES.md`](RESPONSES.md)).
- **The function itself is not a parameter.** It was read from Adobe's code and checked against After Effects 2026
  in 78 of 78 cases; its 2014 noise routine was run in a CPU emulator by the second AI audit (README, Questions).

### 7. Limits

**The bits give the size of the margin, not exact probabilities.**

- The formula of section 2 holds for roughly normal (bell-curve shaped) and independent samples. The measured spread
  of chance correlations at each rate takes care of the dependence.
- The checks of section 3 reach a chance of about 2^-19. There the rule gives chance more than it takes. The
  margins of 157 and 78 bits lie far beyond that, where the normal (bell-curve) form is assumed, not tested. So the
  bits are a measure of size, not exact probabilities. The tests of section 5 and the hold-out of the README ("How
  strong is this?") do not use this formula.
- **The odds are figures of this model, not bounds.** "Unrelated motion" can be modeled in more than one way, and
  the far tail depends on the model. An outside replication (pull request 4,
  [`audit/replication_20261201/`](../audit/replication_20261201/README.md)) modeled chance as the measured shake with
  the timing (phase) of each of its frequencies made random, and none of its 999 random copies was as good as the
  match. Five statistics reviewers (Claude agents, 2 December 2026) then calculated the far tail exactly, with no
  bell curve, under that model and under others. For one setting, before any search is paid for, the match holds:

  | Model of chance | Up-down | Left-right |
  |---|---|---|
  | This page: bell curve, fewest samples | 198 bits | 118 bits |
  | The shake's own frequencies, random timing | about 300 | about 190 |
  | The wiggle's own frequencies, random timing | about 245 | about 145 |
  | Random noise with the shake's own spectrum | about 460 to 550 | about 220 to 300 |

  So in each of these models the rule of this page gives luck more room than the exact tail does. After paying for
  every try of the searches, with each try counted as the easiest template possible, the first model leaves at least
  191 bits up-down and 81.5 left-right (about 160 and 73 if the slow trend is fitted again in each random copy, an
  estimate); this page gives 157 and 78.
- **What moves these figures.** (1) The match is close to the highest correlation that these models allow, and there
  the exponent measures how clean the fit is: in the exact calculations the clock that fits best adds about 100 bits
  up-down, and the replication's tracker takes about 60 bits away left-right. (2) Every figure rests on about 90 to
  100 independent pieces of the shake, which no data can test that far out. If only the 40 strongest of the shake's
  frequencies were random and the rest could line up for free, the first model would leave 57 bits up-down and 20
  left-right after paying for the searches (with the 80 strongest: 155 and 70). So the match is beyond chance in
  every model tried, and the size of the margin depends on the model: read it as "far beyond chance", not as an exact
  value.
- **The two directions are not independent tests.** They share the start frame and the clock. Under the
  replication's joint model (one random timing for each frequency, shared by both directions) the two together hold
  325 bits, not the 490 of their sum. So this page gives each direction alone and does not multiply their odds.
- **A test with no model of chance** ([`tools/holdout_blocks.py`](../tools/holdout_blocks.py)). With the settings and
  their sign fixed by frames 0-119, cut frames 120-239 of each direction into pieces, and count the orders of the
  pieces that match the fixed wiggle as well as the real order. With 15 pieces of 8 frames only the real order does,
  of 1.3 x 10<sup>12</sup>; with 10 half-second pieces, of 3.6 x 10<sup>6</sup>. The one assumption: the pieces of an
  unrelated motion could come in any order (apart from its odd-even step, the shake's memory is a few frames, shorter
  than a piece). On 2,000 unrelated made shakes with the same rhythm, the test gave p of 0.01 or less for 0.9 % of
  them with 8-frame pieces and 1.4 % with half-second pieces, close to the 1 % of an honest test.
- The count of N is an upper bound, made generous on purpose, and each candidate is counted with the fewest
  independent samples of any rate. If the true N is smaller, the chance level is lower and the margins are larger.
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
