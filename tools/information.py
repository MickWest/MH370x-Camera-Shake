"""How much a search can explain, and how much the match holds: the information-theory check of the shake
(docs/INFORMATION.md).

  python3 tools/information.py                         # prints the numbers; ends with PASS or FAIL (about 1 minute)
  python3 tools/information.py --figures docs/figures  # also draws the three figures (needs matplotlib)

Everything comes from data/measured_shake.csv and the rebuilt wiggle() (tools/ae_wiggle.py). The main measure is
the searches' own (tools/search_wiggle.py): the measured positions of frames 0-239 with a slow parabola taken out,
correlated with the wiggle's values. Frame step against frame step is a second view.

1. Chance. 20,000 random wiggles (a random property, seed, frequency from 1 to 30 Hz and start frame; 2014 noise)
   are correlated with the measurement of each direction. The spread of those chance correlations gives the number
   of independent samples in the 240 frames: n_eff = 1 / var(r).
2. The budget of a search. Choosing the best of N candidates can explain at most log2(N) bits. N counts every
   search that ran before the settings were chosen (docs/METHOD.md, section 2), generously. The largest chance
   correlation that such a search should reach is the r whose information equals log2(N); the check compares it
   with the largest r that the real searches found for unrelated settings (0.47 and 0.50).
3. The match. Each wiggle (2014 noise, start frame 36, the timeline of the other tools), nothing fitted: r, and its
   information -(n_eff / 2) log2(1 - r^2) bits. The same with the 2026 noise.
4. Bits that no search paid for: the later windows of tools/whole_clip.py (read from out/whole_clip.csv when it is
   there; run that tool first). A first rank among S start frames happens by chance with probability 1 / S, so it is
   worth log2(S) bits.

The formula of 3 holds for samples that are independent and roughly normal; n_eff from 1 takes care of the first.
The numbers are estimates of size, not exact probabilities. Ends with PASS when the predicted chance level is within
0.06 of the observed one and the match holds at least 5 times the budget, in both directions.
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
    return math.sqrt(1.0 - 2.0 ** (-2.0 * b / n))


OBSERVED = {"up-down": 0.474, "left-right": 0.496}    # the rotation search's largest r of an unrelated candidate (docs/METHOD.md)


def rotation_search_n():
    """The candidate series of the rotation search of this repository, for one direction: each row (property, seed,
    frequency, frame rate, part) slides over every start frame of one noise cycle, floor(4096 x fps / frequency)."""
    import search_wiggle as sw
    return 6 * 200 * 2 * sum(math.floor(B * fps / f) for f in sw.FREQ for fps in sw.FPS)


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
    ap.add_argument("--draws", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=20261130)
    ap.add_argument("--figures", default="", help="a folder for the three figures (needs matplotlib)")
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "information.json"))
    a = ap.parse_args()
    m = common.read_measured()
    rng = np.random.default_rng(a.seed)
    props = sorted(set(PROPERTY.values()))
    total = 2 * sum(s * k for _, s, k in SEARCHES)
    budget = math.log2(total)
    res = {ax: {} for ax in ("up-down", "left-right")}
    null = {}

    print("1. Chance: %d random wiggles (a random property, seed, frequency 1-30 Hz and start; 2014 noise) against frames 0-239" % a.draws,
          flush=True)
    for axis in ("up-down", "left-right"):
        raw = np.asarray(m[RAW[axis]], float)
        rs = {"positions": np.empty(a.draws), "steps": np.empty(a.draws)}
        for i in range(a.draws):
            f = rng.uniform(1.0, 30.0)
            start = rng.integers(0, int(B * common.FPS / f))
            w = wiggle((N + start) / common.FPS, f, 1.0, int(rng.choice(props)), int(rng.integers(0, 201)), int(rng.integers(0, 3)),
                       version="2014")
            for k in rs:
                rs[k][i] = score(raw, w, k)
        null[axis] = rs["positions"]
        for k in rs:
            res[axis][k] = dict(null_mean=float(rs[k].mean()), null_sd=float(rs[k].std()), null_max=float(np.abs(rs[k]).max()),
                                n_eff=float(1.0 / rs[k].var()))
            print("   %-10s %-9s chance r: mean %+.3f, SD %.3f, largest |r| %.2f -> %.0f independent samples" % (
                axis, k, rs[k].mean(), rs[k].std(), np.abs(rs[k]).max(), 1.0 / rs[k].var()), flush=True)

    print("\n2. The rule: if the shake has nothing to do with any candidate, the best of N candidates reaches I bits with a chance")
    print("   of at most about N x 2^-I. So a search of N candidates is expected to reach about log2(N) bits by chance.")
    print("   All the searches together: at most %.1e candidate series in each direction (%s; doubled for the 2014 repeats),"
          % (total, "; ".join("%s: %d x %d" % (n_, s, k) for n_, s, k in SEARCHES)))
    print("   log2(N) = %.1f bits. The count is generous: it takes 98,000 start frames for every setting (the grid's largest is"
          % budget)
    print("   61,440), which also covers the x and y parts of each setting, the free sign of r and the choices of the analysis.")
    rot = rotation_search_n()
    obs = observed_rotation_best()
    print("\n   Check 1, the rotation search alone (tools/search_wiggle.py --seeds 1-200; 6 properties x 200 seeds x 25 frequencies"
          " x 5 frame rates x 2 parts): N = %.2e series, log2(N) = %.1f bits" % (rot, math.log2(rot)))
    for axis in ("up-down", "left-right"):
        for k in ("positions", "steps"):
            d = res[axis][k]
            d.update(budget_bits=budget, r_chance_best=r_for_bits(budget, d["n_eff"]), r_chance_rotation=r_for_bits(math.log2(rot), d["n_eff"]),
                     r_chance_draws=r_for_bits(math.log2(a.draws), d["n_eff"]))
        d = res[axis]["positions"]
        d["observed_rotation"] = obs[axis]
        d["observed_rotation_bits"] = bits(obs[axis], d["n_eff"])
        print("   %-10s predicted best by chance %.2f; found %.3f (%s), that is %.1f bits against %.1f predicted" % (
            axis, d["r_chance_rotation"], obs[axis], "out/search_full.csv, other frequencies per frame" if obs["from_file"] else "docs/METHOD.md",
            d["observed_rotation_bits"], math.log2(rot)))
    print("   Check 2, the random wiggles of step 1: the largest of %d should be about %.2f and %.2f; it is %.2f and %.2f" % (
        a.draws, res["up-down"]["positions"]["r_chance_draws"], res["left-right"]["positions"]["r_chance_draws"],
        res["up-down"]["positions"]["null_max"], res["left-right"]["positions"]["null_max"]))

    print("\n3. The match: each wiggle at start frame 36 (23.976 timeline), nothing fitted")
    for axis in ("up-down", "left-right"):
        raw = np.asarray(m[RAW[axis]], float)
        s = common.SETTINGS[axis]
        for version in ("2014", "2026"):
            w = wiggle((N + common.START) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version=version)
            for k in ("positions", "steps"):
                d = res[axis][k]
                r = abs(score(raw, w, k))
                d["r_%s" % version], d["bits_%s" % version] = r, bits(r, d["n_eff"])
            dp, ds = res[axis]["positions"], res[axis]["steps"]
            print("   %-10s %s noise: positions r %.3f -> %.0f bits%s | steps r %.3f -> %.0f bits" % (
                axis, version, dp["r_%s" % version], dp["bits_%s" % version],
                " (%.0f bits more than all the searches can reach by chance: a chance of at most 2^-%.0f)" % (
                    dp["bits_2014"] - budget, dp["bits_2014"] - budget) if version == "2014" else "", ds["r_%s" % version], ds["bits_%s" % version]))
        res[axis]["positions"]["margin_bits"] = res[axis]["positions"]["bits_2014"] - budget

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
        pay = sum(math.log2(math.comb(nwin[ax], sum(1 for x_ in later if x_[0] == ax))) for ax in nwin)
        lb = raw_bits - pay
        res["later"] = dict(windows=[[ax, w] for ax, w, _ in later], windows_tested=nwin, bits_before_choice=raw_bits, choice_bits=pay, bits=lb)
        print("   start frame 36 first in %d of %d later windows (%s)" % (
            len(later), sum(nwin.values()), ", ".join("%s %d-%d" % (ax, w, w + 119) for ax, w, _ in later)))
        print("   each first rank among S start frames: log2(S) bits; together %.0f bits; minus %.0f bits for the choice of which"
              " windows (log2 of the number of ways): %.0f bits. Only the clock was fitted, on frames 0-119." % (raw_bits, pay, lb))
    else:
        print("   run python3 tools/whole_clip.py first")

    ok = all(abs(res[ax]["positions"]["r_chance_rotation"] - obs[ax]) <= 0.05 and abs(res[ax]["positions"]["r_chance_draws"] - res[ax]["positions"]["null_max"]) <= 0.05
             and res[ax]["positions"]["margin_bits"] >= 150 for ax in ("up-down", "left-right"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(dict(draws=a.draws, seed=a.seed, candidates=total, budget_bits=budget, **res), open(a.out, "w"), indent=1)
    if a.figures:
        figures(a.figures, res, null, budget, total)
    pu, pl = res["up-down"]["positions"], res["left-right"]["positions"]
    print("\n%s: the rule predicts the chance best of the rotation search (%.2f and %.2f; found %.3f and %.3f) and of the random "
          "wiggles; the match holds %.0f and %.0f bits, %.0f and %.0f bits more than all the searches (%.1e candidates) can reach by chance" % (
              "PASS" if ok else "FAIL", pu["r_chance_rotation"], pl["r_chance_rotation"], obs["up-down"], obs["left-right"],
              pu["bits_2014"], pl["bits_2014"], pu["margin_bits"], pl["margin_bits"], total))
    return 0 if ok else 1


def figures(folder, res, null, budget, total):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(folder, exist_ok=True)
    plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
    e = round(math.log10(total))

    # Figure 1: the information of a correlation, with what all the searches can reach by chance (log axis: 37 against 414)
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.2), sharey=True)
    for ax, axis in zip(axs, ("up-down", "left-right")):
        d = res[axis]["positions"]
        n = d["n_eff"]
        r = np.linspace(0.02, 0.995, 400)
        ax.plot(r, [bits(x, n) for x in r], color=INK, lw=1.6)
        ax.axhline(budget, color=RED, lw=1.6, ls="--")
        ax.text(0.99, budget * 0.80, "all the searches, by chance: %.0f bits" % budget, color=INK, fontsize=11.5, ha="right", va="top")
        ax.plot([d["r_chance_best"]], [budget], marker="D", color=RED, ms=8, ls="none", zorder=3)
        ax.annotate("the best that chance gives to all the\nsearches ($10^{%d}$ candidates): r = %.2f" % (e, d["r_chance_best"]),
                    (d["r_chance_best"], budget), (0.04, budget / 7.0), color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="->", color=RED))
        rv, bv = d["r_2026"], d["bits_2026"]
        ax.plot([rv], [bv], marker="s", color=AMBER, ms=9, ls="none", zorder=3)
        ax.annotate("the same settings with the\n2026 noise: r = %.2f, %.0f bits" % (rv, bv), (rv, bv), (0.04, bv * 2.3), color=INK,
                    fontsize=11.5, arrowprops=dict(arrowstyle="->", color=AMBER))
        rv, bv = d["r_2014"], d["bits_2014"]
        ax.plot([rv], [bv], marker="o", color=BLUE, ms=10, ls="none", zorder=3)
        ax.annotate("the match (2014 noise):\nr = %.2f, %.0f bits" % (rv, bv), (rv, bv), (0.40, bv * 3.2), color=INK, fontsize=11.5,
                    arrowprops=dict(arrowstyle="->", color=BLUE))
        ax.set_title("%s (%.0f independent samples)" % (axis.capitalize(), n), loc="left", fontsize=14)
        ax.set_xlabel("correlation r (the searches' measure: positions, drift removed)")
        ax.set_xlim(0, 1)
        ax.set_yscale("log")
        ax.set_ylim(1, 5000)
        ax.grid(axis="y", color="#e5e5e5", lw=0.8)
        ax.set_axisbelow(True)
    axs[0].set_ylabel("information shared with the wiggle (bits, log scale)")
    fig.suptitle("A correlation holds bits. By chance, a search of N candidates reaches only about log2(N) bits.", x=0.01, ha="left",
                 fontsize=16)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "information_curve.png"), dpi=110)
    plt.close(fig)

    # Figure 2: chance correlations of random wiggles, the predicted best of all the searches, what one search found, and the match
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.4), sharey=True)
    for ax, axis in zip(axs, ("up-down", "left-right")):
        d = res[axis]["positions"]
        rs = null[axis]
        ax.hist(rs, bins=np.linspace(-1, 1, 161), color=GRAY, alpha=0.75)
        top = ax.get_ylim()[1]
        ax.axvline(d["r_chance_best"], color=RED, lw=1.6, ls="--")
        ax.plot([d["observed_rotation"]], [top * 0.04], marker="v", color=RED, ms=11, ls="none")
        ax.text(d["r_chance_best"] + 0.02, top * 0.97, "dashed: the best\nthat chance gives\nall the searches\n($10^{%d}$): %.2f" % (
            e, d["r_chance_best"]), color=INK, fontsize=11, va="top", ha="left")
        ax.text(d["observed_rotation"] + 0.04, top * 0.04, "found by the\nrotation\nsearch: %.2f" % d["observed_rotation"], color=INK,
                fontsize=11, va="bottom", ha="left")
        ax.axvline(d["r_2014"], color=BLUE, lw=2.6)
        ax.text(d["r_2014"] - 0.02, top * 0.52, "the match\nr = %.2f" % d["r_2014"], color=INK, fontsize=12, ha="right")
        ax.set_title("%s: %d random wiggles, chance spread %.3f" % (axis.capitalize(), len(rs), d["null_sd"]), loc="left", fontsize=14)
        ax.set_xlabel("correlation r (the searches' measure)")
        ax.set_xlim(-0.6, 1)
    axs[0].set_ylabel("random wiggles")
    fig.suptitle("Random wiggles correlate with the shake at about 0, with a spread of about 0.07. The match is far outside.",
                 x=0.01, ha="left", fontsize=16)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "information_chance.png"), dpi=110)
    plt.close(fig)

    # Figure 3: the bits, side by side
    fig, ax = plt.subplots(figsize=(14, 4.6))
    rows = [("What all the searches reach by chance (both directions)", 2 * budget, RED),
            ("The match, frames 0-239 (both directions)", res["up-down"]["positions"]["bits_2014"] + res["left-right"]["positions"]["bits_2014"], BLUE)]
    if "later" in res:
        rows.append(("Later windows, nothing refitted (%d first ranks, after paying for the choice)" % len(res["later"]["windows"]),
                     res["later"]["bits"], BLUE))
    for i, (lab, v, col) in enumerate(rows[::-1]):
        ax.barh(i, v, color=col, height=0.55)
        ax.text(v + 6, i, "%.0f bits" % v, va="center", fontsize=13, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=13)
    ax.set_xlabel("bits")
    ax.set_xlim(0, max(v for _, v, _ in rows) * 1.18)
    ax.grid(axis="x", color="#e5e5e5", lw=0.8)
    ax.set_axisbelow(True)
    fig.suptitle("The match holds many times what these searches can reach by chance.", x=0.01, ha="left", fontsize=16)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "information_bits.png"), dpi=110)
    plt.close(fig)
    print("figures written to %s" % folder)


if __name__ == "__main__":
    sys.exit(main())
