"""How much a search can explain, and how much the match holds: the information-theory check of the shake
(docs/INFORMATION.md).

  python3 tools/information.py                         # prints the numbers; ends with PASS or FAIL (about 1 minute)
  python3 tools/information.py --figures docs/figures  # also draws the three figures (needs matplotlib)

Everything comes from data/measured_shake.csv and the rebuilt wiggle() (tools/ae_wiggle.py). The measure is the
searches' own (tools/search_wiggle.py): the measured positions of frames 0-239 with a slow parabola taken out,
correlated with the wiggle's values. Frame step against frame step is printed as a second view; it is not used for
the count (step 3 says why).

1. Chance. Random wiggles (a random property, seed and start frame; 2014 noise) are correlated with the measurement
   of each direction. The spread of those chance correlations gives the number of independent samples in the 240
   frames: n = 1 / var(r).
   a. Pooled: 20,000 wiggles at a random frequency from 1 to 30 Hz (23.976 timeline).
   b. By rate: 4,000 wiggles at each frequency and frame rate of the searches' grid (25 x 5 rates). The number
      depends on the rate: slow wiggles have fewer independent samples, and so do wiggles with the same frequency
      per frame as the shake. The fewest of all the rates is the count that is most generous to chance.
2. The budget of a search. Choosing the best of N candidates can explain at most log2(N) bits. N counts every
   search that ran before the settings were chosen (docs/METHOD.md, section 2), generously; 4 bits are added for the
   free sign of r and the choices of the analysis. Each candidate reaches the bits of a correlation r by chance with a
   probability of about 2^-I(r, n), with n of its own rate; with the fewest n for every candidate this is a bound for
   all the searches together: 2^budget x 2^-I(r, n_fewest).
   Three checks: the rotation search (0.474 and 0.496 for unrelated settings), predicted with the pooled n and rate by
   rate; the largest of the pooled random wiggles; and the tail: the largest bits that any of the random wiggles of 1b
   holds at its own rate, against log2 of their number.
3. The match. Each wiggle (2014 noise, start frame 36, the timeline of the other tools), nothing fitted: r, its bits
   at its own rate, -(n/2) log2(1 - r^2), and the margin over all the searches, I(r, n_fewest) - budget. The same
   with the 2026 noise.
4. Bits that no search paid for: the later windows of tools/whole_clip.py (read from out/whole_clip.csv when it is
   there; run that tool first). A first rank among S start frames happens by chance with probability 1 / S, so it is
   worth log2(S) bits. The choice of which windows to count costs one bit for each later window.

The formula of 3 holds for samples that are independent and roughly normal; n from 1 takes care of the first. The
numbers are estimates of size, not exact probabilities. Ends with PASS when the pooled rule predicts the chance best
of the rotation search and of the random wiggles within 0.05, the rate-by-rate rule does not predict less than the
rotation search found, the tail is at most 4 bits heavier than the rule, and the match is at least 50 bits above the
bound, in both directions.
"""
import os
import sys
import csv
import json
import math
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
import search_wiggle as sw  # noqa: E402
from ae_wiggle import wiggle, B, PROPERTY  # noqa: E402

N = np.arange(240)
RAW = {"up-down": "wing_y", "left-right": "nose_x"}
# Every search before the settings were chosen (docs/METHOD.md, section 2): settings, and start frames for each.
# The start frames of one noise cycle are B x fps / frequency: about 8,200 at 12 Hz and at most about 98,000 at 1 Hz;
# the count takes the largest for every setting, and doubles the total for the repeats with the 2014 noise.
SEARCHES = [("Position, seeds 1-1,000", 125000, 98000),
            ("Position at any frequency and start, seeds 1-100", 55100, 32768),
            ("Effect parameters and Anchor Point, seeds 1-40", 205000, 98000),
            ("Orientation, X, Y and Z Rotation, Scale, Zoom, seeds 1-200", 150000, 98000)]
# The generous count of start frames covers the x and y parts of each setting and about 1.8 bits more. It does not
# cover the free sign of r (1 bit) or the choices of the analysis (which edges, which frames, which measure: about
# 1 bit each), so these are added to the budget.
EXTRA_BITS = 4.0
BLUE, RED, AMBER, GRAY, INK = "#2b6cb0", "#c8372d", "#c98a10", "#8a8f98", "#111111"   # marks in color, all text in ink


def score(meas, model, measure):
    """The correlation that a measure uses: "positions" = the searches' own (the measured positions with a slow parabola
    taken out, against the wiggle's values; tools/search_wiggle.py), "steps" = frame step against frame step."""
    if measure == "positions":
        return float(np.corrcoef(common.flat(meas), model)[0, 1])
    return float(np.corrcoef(np.diff(meas), np.diff(model))[0, 1])


def bits(r, n):
    return -0.5 * n * math.log2(max(1.0 - r * r, 1e-300))


def r_for_bits(b, n):
    return math.sqrt(max(0.0, 1.0 - 2.0 ** (-2.0 * b / n)))


OBSERVED = {"up-down": 0.474, "left-right": 0.496}    # the rotation search's largest r of an unrelated candidate (docs/METHOD.md)


def rate_key(f, fps):
    return "%g Hz at %.3f fps" % (f, fps)


def rotation_rows():
    """The candidate series of the rotation search of this repository at each rate, for one direction: each row
    (property, seed, frequency, frame rate, part) slides over every start frame of one noise cycle, floor(4096 x fps /
    frequency); 6 properties x 200 seeds x 2 parts."""
    return {rate_key(f, fps): 6 * 200 * 2 * math.floor(B * fps / f) for f in sw.FREQ for fps in sw.FPS}


def rotation_search_n():
    return sum(rotation_rows().values())


def expected_by_rate(r, n_rate, rows):
    """The expected number of candidates of the rotation search that reach |r| by chance, each at its own rate."""
    return sum(k * 2.0 ** (-bits(r, n_rate[key])) for key, k in rows.items())


def r_expected_one(n_rate, rows):
    """The r that the rotation search is expected to reach once by chance, counted rate by rate."""
    lo, hi = 0.0, 0.9999
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if expected_by_rate(mid, n_rate, rows) > 1.0 else (lo, mid)
    return lo


def observed_rotation_best():
    """The largest |r| of the rotation search for candidates with another frequency per frame than the match (its
    relatives at the same frequency per frame are left out, as docs/METHOD.md does), from out/search_full.csv if it is
    there (bash tools/run.sh search-full), else the values of docs/METHOD.md."""
    p = os.path.join(common.ROOT, "out", "search_full.csv")
    if not os.path.exists(p):
        return dict(OBSERVED, from_file=False)
    best = {"up-down": 0.0, "left-right": 0.0}
    right = {"up-down": 12 / common.FPS, "left-right": 13 / common.FPS}
    with open(p, newline="") as f:
        for r in csv.DictReader(f):
            ratio = float(r["freq"]) / float(r["fps"])
            for axis, col in (("up-down", "r_updown"), ("left-right", "r_leftright")):
                if abs(ratio / right[axis] - 1) >= 0.02:
                    best[axis] = max(best[axis], abs(float(r[col])))
    return dict(best, from_file=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--draws", type=int, default=20000, help="random wiggles for the pooled count (step 1a)")
    ap.add_argument("--draws-rate", type=int, default=4000, help="random wiggles at each frequency and frame rate (step 1b)")
    ap.add_argument("--seed", type=int, default=20261130)
    ap.add_argument("--figures", default="", help="a folder for the three figures (needs matplotlib)")
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "information.json"))
    a = ap.parse_args()
    m = common.read_measured()
    rng = np.random.default_rng(a.seed)
    props = sorted(set(PROPERTY.values()))
    total = 2 * sum(s * k for _, s, k in SEARCHES)
    budget = math.log2(total) + EXTRA_BITS
    res = {ax: {} for ax in ("up-down", "left-right")}
    raws = {axis: np.asarray(m[RAW[axis]], float) for axis in RAW}

    print("1a. Chance, pooled: %d random wiggles (a random property, seed, frequency 1-30 Hz and start; 2014 noise) against"
          " frames 0-239" % a.draws, flush=True)
    for axis in ("up-down", "left-right"):
        raw = raws[axis]
        rs = {"positions": np.empty(a.draws), "steps": np.empty(a.draws)}
        for i in range(a.draws):
            f = rng.uniform(1.0, 30.0)
            start = rng.integers(0, int(B * common.FPS / f))
            w = wiggle((N + start) / common.FPS, f, 1.0, int(rng.choice(props)), int(rng.integers(0, 201)), int(rng.integers(0, 3)),
                       version="2014")
            for k in rs:
                rs[k][i] = score(raw, w, k)
        for k in rs:
            res[axis][k] = dict(null_mean=float(rs[k].mean()), null_sd=float(rs[k].std()), null_max=float(np.abs(rs[k]).max()),
                                n_eff=float(1.0 / rs[k].var()))
            print("   %-10s %-9s chance r: mean %+.3f, SD %.3f, largest |r| %.2f -> %.0f independent samples" % (
                axis, k, rs[k].mean(), rs[k].std(), np.abs(rs[k]).max(), 1.0 / rs[k].var()), flush=True)

    print("\n1b. Chance, by rate: %d random wiggles at each of the %d frequencies and %d frame rates of the searches' grid"
          % (a.draws_rate, len(sw.FREQ), len(sw.FPS)), flush=True)
    rng_rate = np.random.default_rng(a.seed + 1)
    by_rate, null_rate = {}, {}
    tail = {axis: (0.0, "") for axis in RAW}
    flat = {axis: common.flat(raws[axis]) for axis in RAW}
    steps = {axis: np.diff(raws[axis]) for axis in RAW}
    for f in sw.FREQ:
        for fps in sw.FPS:
            rp = {axis: np.empty(a.draws_rate) for axis in RAW}
            rq = {axis: np.empty(a.draws_rate) for axis in RAW}
            for i in range(a.draws_rate):
                start = rng_rate.integers(0, int(B * fps / f))
                w = wiggle((N + start) / fps, f, 1.0, int(rng_rate.choice(props)), int(rng_rate.integers(0, 201)),
                           int(rng_rate.integers(0, 3)), version="2014")
                dw = np.diff(w)
                for axis in RAW:
                    rp[axis][i] = np.corrcoef(flat[axis], w)[0, 1]
                    rq[axis][i] = np.corrcoef(steps[axis], dw)[0, 1]
            key = rate_key(f, fps)
            by_rate[key] = {"%s %s" % (axis, k): float(1.0 / v[axis].var()) for k, v in (("positions", rp), ("steps", rq)) for axis in RAW}
            null_rate[key] = rp
            for axis in RAW:      # check 3, the tail: the largest bits that any of these chance draws holds at its own rate
                b = max(bits(abs(x), by_rate[key]["%s positions" % axis]) for x in rp[axis])
                if b > tail[axis][0]:
                    tail[axis] = (b, key)
        print("   %5g Hz: positions %s | steps %s (fewest of the 5 frame rates, up-down / left-right)" % (
            f, " / ".join("%3.0f" % min(by_rate[rate_key(f, fps)]["%s positions" % axis] for fps in sw.FPS) for axis in RAW),
            " / ".join("%3.0f" % min(by_rate[rate_key(f, fps)]["%s steps" % axis] for fps in sw.FPS) for axis in RAW)), flush=True)
    own = {axis: rate_key(common.SETTINGS[axis]["freq"], common.FPS) for axis in RAW}
    for axis in ("up-down", "left-right"):
        for k in ("positions", "steps"):
            nr = {key: v["%s %s" % (axis, k)] for key, v in by_rate.items()}
            fewest = min(nr, key=nr.get)
            res[axis][k].update(n_own=nr[own[axis]], own_rate=own[axis], n_fewest=nr[fewest], fewest_rate=fewest)
            print("   %-10s %-9s at the match's own rate (%s): %.0f independent samples; fewest of all rates: %.0f (%s)" % (
                axis, k, own[axis], nr[own[axis]], nr[fewest], fewest))

    print("\n2. The rule: if the shake has nothing to do with any candidate, the best of N candidates reaches I bits with a chance")
    print("   of at most about N x 2^-I. So a search of N candidates is expected to reach about log2(N) bits by chance.")
    print("   All the searches together: at most %.1e candidate series in each direction (%s; doubled for the 2014 repeats),"
          % (total, "; ".join("%s: %d x %d" % (n_, s, k) for n_, s, k in SEARCHES)))
    print("   log2(N) = %.1f bits. The count is generous: it takes 98,000 start frames for every setting (the grid's largest is"
          % math.log2(total))
    print("   61,440), which covers the x and y parts of each setting. Add %.0f bits for the free sign of r and the choices of the"
          % EXTRA_BITS)
    print("   analysis (which edges, which frames, which measure): the budget is %.1f bits." % budget)
    print("   Each candidate is counted with the fewest independent samples of any rate, which is generous to chance again.")
    rows = rotation_rows()
    rot = sum(rows.values())
    obs = observed_rotation_best()
    print("\n   Check, the rotation search alone (tools/search_wiggle.py --seeds 1-200; 6 properties x 200 seeds x 25 frequencies"
          " x 5 frame rates x 2 parts): N = %.2e series, log2(N) = %.1f bits" % (rot, math.log2(rot)))
    for axis in ("up-down", "left-right"):
        nr = {key: v["%s positions" % axis] for key, v in by_rate.items()}
        for k in ("positions", "steps"):
            d = res[axis][k]
            d.update(budget_bits=budget, r_chance_rotation=r_for_bits(math.log2(rot), d["n_eff"]),
                     r_chance_draws=r_for_bits(math.log2(a.draws), d["n_eff"]), r_chance_all=r_for_bits(budget, d["n_fewest"]))
        d = res[axis]["positions"]
        d["observed_rotation"] = obs[axis]
        d["observed_rotation_bits"] = bits(obs[axis], d["n_eff"])
        d["r_chance_rotation_by_rate"] = r_expected_one(nr, rows)
        d["rotation_generous_bits"] = math.log2(expected_by_rate(obs[axis], nr, rows))
        print("   %-10s found %.3f (%s). Predicted with the pooled n: %.2f. Predicted rate by rate: %.2f; so the rule, counted rate"
              " by rate, gives chance %.1f bits more than it took" % (
                  axis, obs[axis], "out/search_full.csv, other frequencies per frame" if obs["from_file"] else "docs/METHOD.md",
                  d["r_chance_rotation"], d["r_chance_rotation_by_rate"], d["rotation_generous_bits"]))
    print("   Check, the pooled random wiggles of step 1a: the largest of %d should be about %.2f and %.2f; it is %.2f and %.2f" % (
        a.draws, res["up-down"]["positions"]["r_chance_draws"], res["left-right"]["positions"]["r_chance_draws"],
        res["up-down"]["positions"]["null_max"], res["left-right"]["positions"]["null_max"]))
    n_tail = a.draws_rate * len(by_rate)
    for axis in ("up-down", "left-right"):
        res[axis]["positions"].update(tail_draws=n_tail, tail_bits_predicted=math.log2(n_tail), tail_bits_largest=tail[axis][0],
                                      tail_rate=tail[axis][1])
    print("   Check, the tail: of the %d random wiggles of step 1b, each counted at its own rate, the largest should hold about"
          " %.1f bits; it holds %.1f up-down (%s) and %.1f left-right (%s)" % (
              n_tail, math.log2(n_tail), tail["up-down"][0], tail["up-down"][1], tail["left-right"][0], tail["left-right"][1]))
    print("   The limit for all the searches under this model, with the fewest n of any rate: chance reaches about r %.2f up-down"
          " and %.2f left-right" % (res["up-down"]["positions"]["r_chance_all"], res["left-right"]["positions"]["r_chance_all"]))

    print("\n3. The match: each wiggle at start frame 36 (23.976 timeline), nothing fitted")
    for axis in ("up-down", "left-right"):
        raw = raws[axis]
        s = common.SETTINGS[axis]
        for version in ("2014", "2026"):
            w = wiggle((N + common.START) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version=version)
            for k in ("positions", "steps"):
                d = res[axis][k]
                r = abs(score(raw, w, k))
                d["r_%s" % version], d["bits_%s" % version] = r, bits(r, d["n_own"])
                d["bits_%s_fewest" % version] = bits(r, d["n_fewest"])
            dp, ds = res[axis]["positions"], res[axis]["steps"]
            print("   %-10s %s noise: r %.3f -> %.0f bits at its own rate (n %.0f), %.0f bits with the fewest n (%.0f)%s" % (
                axis, version, dp["r_%s" % version], dp["bits_%s" % version], dp["n_own"], dp["bits_%s_fewest" % version], dp["n_fewest"],
                ": %.0f bits more than all the searches can reach by chance, a chance of about 2^-%.0f under this model" % (
                    dp["bits_2014_fewest"] - budget, dp["bits_2014_fewest"] - budget) if version == "2014" else ""))
            print("   %-10s %s noise, frame steps: r %.3f, but at this rate only %.0f independent samples: %.0f bits" % (
                axis, version, ds["r_%s" % version], ds["n_own"], ds["bits_%s" % version]))
        res[axis]["positions"]["margin_bits"] = res[axis]["positions"]["bits_2014_fewest"] - budget
    print("   Frame steps are not used for the count: a wiggle at half the frame rate (12 Hz at 24 frames a second) alternates")
    print("   from frame to frame, as the measured up-down steps do, so chance correlations of steps spread widely there.")

    later = []
    wc = os.path.join(common.ROOT, "out", "whole_clip.csv")
    print("\n4. Later windows, nothing refitted (tools/whole_clip.py, %s)" % ("out/whole_clip.csv" if os.path.exists(wc) else "not run"))
    if os.path.exists(wc):
        with open(wc, newline="") as f:
            for row in csv.DictReader(f):
                if int(row["window_start"]) >= 240 and int(row["rank_of_36"]) == 1:
                    later.append((row["axis"], int(row["window_start"]), int(row["starts"])))
        with open(wc, newline="") as f:
            nwin = {ax: sum(1 for row in csv.DictReader(open(wc, newline="")) if row["axis"] == ax and int(row["window_start"]) >= 240)
                    for ax in ("up-down", "left-right")}
        raw_bits = sum(math.log2(st) for _, _, st in later)
        pay = float(sum(nwin.values()))       # any subset of the later windows could have been picked: 2^(windows) ways
        lb = raw_bits - pay
        # The two directions are not added in the texts: they share the start frame and the clock (INFORMATION.md, section 7)
        by_axis = {ax: sum(math.log2(st) for a_, _, st in later if a_ == ax) - nwin[ax] for ax in ("up-down", "left-right")}
        res["later"] = dict(windows=[[ax, w] for ax, w, _ in later], windows_tested=nwin, bits_before_choice=raw_bits, choice_bits=pay, bits=lb,
                            bits_by_axis=by_axis)
        print("   start frame 36 first in %d of %d later windows (%s)" % (
            len(later), sum(nwin.values()), ", ".join("%s %d-%d" % (ax, w, w + 119) for ax, w, _ in later)))
        print("   each first rank among S start frames: log2(S) bits; together %.0f bits; minus %.0f bits for the choice of which"
              " windows (any subset of the %d: one bit for each): %.0f bits. Only the clock was fitted, on frames 0-119." % (
                  raw_bits, pay, sum(nwin.values()), lb))
        print("   by direction (not added: the directions share the start frame and the clock): up-down %.0f bits, left-right "
              "%.0f bits; this counts the windows as independent of each other, which is not checked" % (
                  by_axis["up-down"], by_axis["left-right"]))
    else:
        print("   run python3 tools/whole_clip.py first")

    ok = all(abs(res[ax]["positions"]["r_chance_rotation"] - obs[ax]) <= 0.05
             and abs(res[ax]["positions"]["r_chance_draws"] - res[ax]["positions"]["null_max"]) <= 0.05
             and res[ax]["positions"]["r_chance_rotation_by_rate"] >= obs[ax] - 0.01
             and res[ax]["positions"]["tail_bits_largest"] <= res[ax]["positions"]["tail_bits_predicted"] + 4
             and res[ax]["positions"]["margin_bits"] >= 50 for ax in ("up-down", "left-right"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(dict(draws=a.draws, draws_rate=a.draws_rate, seed=a.seed, candidates=total, budget_bits=budget, by_rate=by_rate, **res),
              open(a.out, "w"), indent=1)
    if a.figures:
        figures(a.figures, res, null_rate, budget, total, a.draws_rate)
    pu, pl = res["up-down"]["positions"], res["left-right"]["positions"]
    print("\n%s: the pooled rule predicts the chance best of the rotation search (%.2f and %.2f; found %.3f and %.3f) and of the random "
          "wiggles, the rule rate by rate gives chance more (%.2f and %.2f), and the tail of %d random wiggles is not heavier than the "
          "rule (%.1f and %.1f bits, %.1f predicted); the match holds %.0f and %.0f bits at its own rate, and %.0f and %.0f bits more "
          "than all the searches (%.1e candidates, %.1f bits) can reach by chance, counted with the fewest independent samples of any "
          "rate (%.0f and %.0f)" % (
              "PASS" if ok else "FAIL", pu["r_chance_rotation"], pl["r_chance_rotation"], obs["up-down"], obs["left-right"],
              pu["r_chance_rotation_by_rate"], pl["r_chance_rotation_by_rate"], pu["tail_draws"], pu["tail_bits_largest"],
              pl["tail_bits_largest"], pu["tail_bits_predicted"], pu["bits_2014"], pl["bits_2014"],
              pu["margin_bits"], pl["margin_bits"], total, budget, pu["n_fewest"], pl["n_fewest"]))
    return 0 if ok else 1


def figures(folder, res, null_rate, budget, total, draws_rate):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(folder, exist_ok=True)
    plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
    e = round(math.log10(total))

    # Figure 1: the information of a correlation at the fewest independent samples, with what all the searches can reach
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.2), sharey=True)
    for ax, axis in zip(axs, ("up-down", "left-right")):
        d = res[axis]["positions"]
        n = d["n_fewest"]
        r = np.linspace(0.02, 0.995, 400)
        ax.plot(r, [bits(x, n) for x in r], color=INK, lw=1.6)
        ax.axhline(budget, color=RED, lw=1.6, ls="--")
        ax.text(0.99, budget * 0.78, "all the searches,\nby chance: %.0f bits" % budget, color=INK, fontsize=11.5, ha="right", va="top")
        ax.plot([d["r_chance_all"]], [budget], marker="D", color=RED, ms=8, ls="none", zorder=3, mec="white", mew=1.5)
        ax.annotate("the most that chance gives to all the\nsearches ($10^{%d}$ candidates): r = %.2f" % (e, d["r_chance_all"]),
                    (d["r_chance_all"], budget), (0.50, budget / 12.0), color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="->", color=RED))
        rv, bv = d["r_2026"], d["bits_2026_fewest"]
        ax.plot([rv], [bv], marker="s", mfc="none", mec=AMBER, ms=14, mew=2.2, ls="none", zorder=4)
        ax.annotate("the same settings with the\n2026 noise: r = %.2f, %.0f bits" % (rv, bv), (rv, bv), (0.04, bv * 2.6), color=INK,
                    fontsize=11.5, arrowprops=dict(arrowstyle="->", color=AMBER))
        rv, bv = d["r_2014"], d["bits_2014_fewest"]
        ax.plot([rv], [bv], marker="o", color=BLUE, ms=10, ls="none", zorder=3, mec="white", mew=1.5)
        ax.annotate("the match (2014 noise):\nr = %.2f, %.0f bits" % (rv, bv), (rv, bv), (0.40, bv * 3.0), color=INK, fontsize=11.5,
                    arrowprops=dict(arrowstyle="->", color=BLUE))
        ax.set_title("%s: %.0f independent samples, the fewest of any rate" % (axis.capitalize(), n), loc="left", fontsize=14)
        ax.set_xlabel("correlation r (the searches' measure: positions, drift removed)")
        ax.set_xlim(0, 1)
        ax.set_yscale("log")
        ax.set_ylim(1, 3000)
        ax.grid(axis="y", color="#e5e5e5", lw=0.8)
        ax.set_axisbelow(True)
    axs[0].set_ylabel("information shared with the wiggle (bits, log scale)")
    fig.suptitle("A correlation holds bits. By chance, a search of N candidates reaches only about log2(N) bits.", x=0.01, ha="left",
                 fontsize=16)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "information_curve.png"), dpi=110)
    plt.close(fig)

    # Figure 2: chance correlations of random wiggles at the rate with the widest spread, the bound for all the searches,
    # what the rotation search found, and the match
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.4), sharey=True)
    for ax, axis in zip(axs, ("up-down", "left-right")):
        d = res[axis]["positions"]
        rs = null_rate[d["fewest_rate"]][axis]
        ax.hist(rs, bins=np.linspace(-1, 1, 161), color=GRAY, alpha=0.75)
        top = ax.get_ylim()[1]
        ax.axvline(d["r_chance_all"], color=RED, lw=1.6, ls="--")
        ax.plot([d["observed_rotation"]], [top * 0.04], marker="v", color=RED, ms=11, ls="none")
        ax.text(d["r_chance_all"] - 0.02, top * 0.97, "dashed: the most\nthat chance gives\nall the searches\n($10^{%d}$): %.2f" % (
            e, d["r_chance_all"]), color=INK, fontsize=11, va="top", ha="right")
        ax.text(d["observed_rotation"], top * 0.10, "best unrelated\nsetting of the\nrotation search:\n%.2f" % d["observed_rotation"],
                color=INK, fontsize=11, va="bottom", ha="center")
        ax.axvline(d["r_2014"], color=BLUE, lw=2.6)
        ax.text(d["r_2014"] - 0.02, top * 0.52, "the match\nr = %.2f" % d["r_2014"], color=INK, fontsize=12, ha="right")
        ax.set_title("%s: %s random wiggles at %s,\nthe rate with the widest chance spread (%.3f)" % (
            axis.capitalize(), "{:,}".format(draws_rate), d["fewest_rate"].replace(".000 fps", " fps").replace(" fps", " frames a second"), rs.std()),
            loc="left", fontsize=13.5)
        ax.set_xlabel("correlation r (the searches' measure)")
        ax.set_xlim(-0.6, 1)
    axs[0].set_ylabel("random wiggles")
    fig.suptitle("Even where chance correlations spread the most, the match is far outside them.", x=0.01, ha="left", fontsize=16)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "information_chance.png"), dpi=110)
    plt.close(fig)

    # Figure 3: the bits of each direction, side by side. The directions are not added: they share the start frame and
    # the clock, so their chances are not independent (section 7 of INFORMATION.md).
    later = res.get("later", {}).get("bits_by_axis", {})
    rows = []
    for axis, name in (("up-down", "Up-down"), ("left-right", "Left-right")):
        rows.append(("%s: what all the searches reach by chance" % name, budget, RED))
        rows.append(("%s: the match, frames 0-239, fewest samples" % name, res[axis]["positions"]["bits_2014_fewest"], BLUE))
        if axis in later:
            rows.append(("%s: later windows, nothing refitted" % name, later[axis], BLUE))
    fig, ax = plt.subplots(figsize=(14, 5.8))
    for i, (lab, v, col) in enumerate(rows[::-1]):
        ax.barh(i, v, color=col, height=0.55)
        ax.text(v + 4, i, "%.0f bits" % v, va="center", fontsize=13, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=13)
    ax.set_xlabel("bits")
    ax.set_xlim(0, max(v for _, v, _ in rows) * 1.18)
    ax.grid(axis="x", color="#e5e5e5", lw=0.8)
    ax.set_axisbelow(True)
    fig.suptitle("In each direction, the match holds far more than these searches can reach by chance.", x=0.01, ha="left",
                 fontsize=16)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "information_bits.png"), dpi=110)
    plt.close(fig)
    print("figures written to %s" % folder)


if __name__ == "__main__":
    sys.exit(main())
