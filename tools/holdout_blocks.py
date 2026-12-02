"""The hold-out block test: frames 120-239 against the two wiggles, with no model of chance.

The question. The searches on frames 0-119 alone choose the same two settings as on all 240 frames (the hold-out,
tools/search_wiggle.py --frames 0-119; docs/EXPECTED.md, step 4). So frames 120-239 had no part in the choice of the
settings, and they can test them. This tool fixes both settings, and the sign of each correlation, with frames
0-119. Then it tests frames 120-239 with no model of chance and no bell curve.

The test. Cut the 120 frames of one direction into pieces of L frames (15 pieces of 8 frames, or 10 pieces of 12).
If the shake had nothing to do with the wiggle, the pieces of that unrelated motion could come in any order: apart
from the odd-even step of the up-down shake, the measured shake has a memory of only a few frames (the tool prints
its autocorrelation with the step taken out; on frames 120-239 it is below 0.1 from 5 frames on), which is shorter
than a piece. The calibration below tests this assumption on made shakes with the same rhythm. The lengths must be
even, so that each piece keeps the odd-even step in its place; then the step adds the same to every order. Each
order of the pieces gives a correlation with the fixed wiggle. The chance that luck puts the real order as high as
it is, is the number of orders that reach its correlation, divided by the number of all orders (15! = 1.3 x 10^12
for 15 pieces). This tool counts those orders exactly. The correlation of an order is a sum of terms, one for each
piece in its place, so the best order is an assignment problem (solved here by the Hungarian method), and Murty's
method gives the next best orders one by one; the count stops at the first order below the real one. The slow
parabola is taken out of frames 120-239 in their real order, as the searches do, and not again for each order.

The calibration (--calibrate N) runs the same test, with the fixed up-down wiggle of frames 120-239, on N unrelated
made shakes: 2014 wiggles at the same rate with other seeds and start frames, plus noise, as close to their own
wiggle as the real shake is to its wiggle. Each gets a p from random orders. An honest test gives p of 0.05 or less
for about 5 % of them, and 0.01 or less for about 1 %.

The two directions are separate tests. Do not multiply their chances: they share the start frame and the clock.

  python3 tools/holdout_blocks.py                  # pieces of 8 and 12 frames, and the calibration on 2,000 shakes
  python3 tools/holdout_blocks.py --lengths 6      # 20 pieces of 6 frames
  python3 tools/holdout_blocks.py --selftest       # the assignment and the count, against a full count of small cases

It ends with PASS when, in both directions and at every length, the real order is the only order that reaches its
correlation, and the calibration gives p of 0.05 or less for at most 8 % of the made shakes and 0.01 or less for at
most 2.5 %. It needs only NumPy. About 20 seconds.
"""
import os
import sys
import csv
import math
import heapq
import argparse
import itertools
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from ae_wiggle import wiggle  # noqa: E402

HOLD = 120                                       # frames 0-119 fix the settings; frames 120-239 are the test
COLUMNS = {"up-down": "wing_y", "left-right": "nose_x"}
NAMES = {"up-down": "x-rotation", "left-right": "y-rotation"}
BIG = 1e6                                        # a weight that no allowed order can use


def template(s, start, n):
    """The wiggle of one setting at n frames from the timeline frame start (2014 noise, 23.976 frames a second)."""
    return wiggle((np.arange(n) + start) / common.FPS, s["freq"], 1.0, s["prop"], s["seed"], 0, version="2014")


def assign_max(W):
    """The order (a column for each row) with the largest sum of W, a square matrix: the Hungarian method."""
    n = len(W)
    a = (-np.asarray(W, float)).tolist()
    inf = float("inf")
    u, v, p, way = [0.0] * (n + 1), [0.0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        minv, used = [inf] * (n + 1), [False] * (n + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], inf, 0
            row = a[i0 - 1]
            for j in range(1, n + 1):
                if not used[j]:
                    cur = row[j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    cols = [0] * n
    for j in range(1, n + 1):
        cols[p[j] - 1] = j - 1
    return np.array(cols)


def solve(M, forced, forbidden):
    """The best order with some places forced and some forbidden; None if no order is allowed."""
    W = M.copy()
    for i, j in forbidden:
        W[i, j] = -BIG
    for i, j in forced.items():
        keep = M[i, j]
        W[i, :] = -BIG
        W[:, j] = -BIG
        W[i, j] = keep
    cols = assign_max(W)
    rows = np.arange(len(M))
    if W[rows, cols].min() <= -BIG / 2:
        return None
    return float(M[rows, cols].sum()), cols


def count_at_least(M, T, cap=1000):
    """How many orders reach a sum of at least T (Murty's method, best order first), and the best sum below T."""
    first = solve(M, {}, set())
    heap, tick, n = [(-first[0], 0, first[1], {}, frozenset())], 1, 0
    while heap and n < cap:
        nv, _, order, forced, forbidden = heapq.heappop(heap)
        if -nv < T - 1e-12:
            return n, -nv
        n += 1
        fixed = dict(forced)
        for i in [i for i in range(len(order)) if i not in forced]:
            fb = set(forbidden) | {(i, int(order[i]))}
            res = solve(M, fixed, fb)
            if res is not None:
                heapq.heappush(heap, (-res[0], tick, res[1], dict(fixed), frozenset(fb)))
                tick += 1
            fixed[i] = int(order[i])
    return n, (-heap[0][0] if heap else float("nan"))


def block_matrix(x, w, L):
    """M[a, b]: piece a of the measured series (mean 0) against piece b of the wiggle. The correlation of the order
    that puts piece a of the measurement in place b is the sum of M[a, b] over the pieces."""
    wc = w - w.mean()
    B = len(x) // L
    return x[:B * L].reshape(B, L) @ wc[:B * L].reshape(B, L).T / (np.linalg.norm(x) * np.linalg.norm(wc))


def selftest():
    rng = np.random.default_rng(7)
    for trial in range(20):
        n = 6
        M = rng.normal(size=(n, n))
        sums = sorted((sum(M[i, q[i]] for i in range(n)) for q in itertools.permutations(range(n))), reverse=True)
        best = solve(M, {}, set())[0]
        assert abs(best - sums[0]) < 1e-9, "the assignment is not the best order"
        for k in (1, 2, 7, 40, 200):
            got, below = count_at_least(M, sums[k - 1])
            assert got == k and abs(below - sums[k]) < 1e-9, "the count of orders is wrong (%d against %d)" % (got, k)
        assert count_at_least(M, sums[0] + 1.0)[0] == 0
    print("selftest passed: on 20 random 6 x 6 cases the assignment gives the best of the 720 orders, and the count of "
          "orders at or above a level agrees with a full count")


def holdout_search_check():
    """Did the hold-out search (frames 0-119 only) choose these settings? Read from its table, when it was run."""
    p = os.path.join(common.ROOT, "out", "search_half.csv")
    if not os.path.exists(p):
        print("out/search_half.csv not found: run tools/run.sh quick (step4_holdout) to check that the search on frames "
              "0-119 alone chooses these settings")
        return None
    with open(p, newline="") as f:
        rows = list(csv.DictReader(f))
    ok = True
    for axis, col, start in (("up-down", "r_updown", "start_updown"), ("left-right", "r_leftright", "start_leftright")):
        b = max(rows, key=lambda r: abs(float(r[col])))
        s = common.SETTINGS[axis]
        same = (b["property"] == NAMES[axis] and int(b["seed"]) == s["seed"] and float(b["freq"]) == s["freq"]
                and abs(float(b["fps"]) - 23.976) < 1e-3 and int(b["part"]) == 0 and int(b[start]) == common.START)
        print("the hold-out search (out/search_half.csv), %s: best %s seed %s %s Hz %s fps start %s, r %+.3f: %s" % (
            axis, b["property"], b["seed"], b["freq"], b["fps"], b[start], float(b[col]),
            "the same setting" if same else "NOT the setting of this tool"))
        ok = ok and same
    return ok


def calibrate(n_shakes, n_orders, lengths, rng):
    s = common.SETTINGS["up-down"]
    w = template(s, common.START + HOLD, HOLD)
    out = {}
    for L in lengths:
        B = HOLD // L
        ps = np.empty(n_shakes)
        for k in range(n_shakes):
            other = dict(s, seed=int(rng.integers(300, 1000)))
            u = template(other, int(rng.integers(0, 8000)), HOLD)
            u = (u - u.mean()) / u.std() + rng.normal(0, 0.223, HOLD)    # noise 0.223: r about 0.976 with its own wiggle
            M = block_matrix(common.flat(u), w, L)
            own = float(np.trace(M))
            orders = np.argsort(rng.random((n_orders, B)), axis=1)
            vals = M[np.arange(B)[None, :], orders].sum(axis=1)
            ps[k] = (1 + np.count_nonzero(vals >= own - 1e-12)) / (n_orders + 1)   # one-sided, as the test
        out[L] = [float(np.mean(ps <= a)) for a in (0.05, 0.01, 0.001)]
        print("CALIBRATION L %d: %d made shakes, %d random orders each: P(p <= 0.05) = %.3f, P(p <= 0.01) = %.4f, "
              "P(p <= 0.001) = %.4f (an honest test: 0.05, 0.01, 0.001)" % (L, n_shakes, n_orders, *out[L]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lengths", default="8,12", help="frames in each piece, even numbers that divide 120 (default 8,12)")
    ap.add_argument("--calibrate", type=int, default=2000, help="made shakes for the calibration (default 2000; 0: none)")
    ap.add_argument("--orders", type=int, default=20000, help="random orders for each made shake (default 20000)")
    ap.add_argument("--seed", type=int, default=20261202, help="random seed of the calibration")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    lengths = [int(x) for x in a.lengths.split(",")]
    for L in lengths:
        if L % 2 or HOLD % L:
            ap.error("each length must be even and divide 120: %d" % L)

    m = common.read_measured()
    print("The hold-out block test: the settings and the sign of r fixed by frames 0-119; the test on frames 120-239.")
    search_ok = holdout_search_check()
    ok = search_ok is not False
    for axis in ("up-down", "left-right"):
        s = common.SETTINGS[axis]
        raw = m[COLUMNS[axis]]
        sign = 1.0 if common.corr(common.flat(raw[:HOLD]), template(s, common.START, HOLD)) > 0 else -1.0
        x = common.flat(raw[HOLD:2 * HOLD])
        w = sign * template(s, common.START + HOLD, HOLD)
        r_obs = common.corr(x, w)
        step = np.where(np.arange(HOLD) % 2, x[1::2].mean(), x[0::2].mean())     # the odd-even step
        acf = [common.corr(x[:-k], x[k:]) for k in range(1, 7)]
        acf_rest = [common.corr((x - step)[:-k], (x - step)[k:]) for k in range(1, 7)]
        print("\n%s, wiggle(%g) on %s, seed %d: the sign of r on frames 0-119 is %s; r on frames 120-239 with the fixed "
              "wiggle %+.4f" % (axis, s["freq"], NAMES[axis], s["seed"], "+" if sign > 0 else "-", r_obs))
        print("  autocorrelation of frames 120-239 at lags 1 to 6: %s; with the odd-even step (%+.2f px) taken out: %s" % (
            " ".join("%+.2f" % c for c in acf), x[1::2].mean() - x[0::2].mean(), " ".join("%+.2f" % c for c in acf_rest)))
        ok = ok and r_obs >= 0.9
        for L in lengths:
            B = HOLD // L
            M = block_matrix(x, w, L)
            n, below = count_at_least(M, float(np.trace(M)))
            total = math.factorial(B)
            print("HOLDOUT %s L %d: %d pieces, %d order(s) of %.4g reach r %.4f (the next best order: %.4f): p = 1 in %.3g "
                  "(%.1f bits)" % (axis, L, B, n, total, r_obs, below, total / n, math.log2(total / n)))
            ok = ok and n == 1
    if a.calibrate > 0:
        print()
        cal = calibrate(a.calibrate, a.orders, lengths, np.random.default_rng(a.seed))
        ok = ok and all(v[0] <= 0.08 and v[1] <= 0.025 for v in cal.values())
    if ok:
        print("\nPASS: in both directions the real order is the only order of the pieces that reaches its correlation, "
              "with %s frames in each piece%s" % (" and ".join(str(L) for L in lengths),
                                                  "; the calibration gives small p no more often than an honest test"
                                                  if a.calibrate > 0 else " (no calibration run)"))
    else:
        print("\nFAIL: see the lines above. The check needs, in both directions and at every length, the real order as the "
              "only order that reaches its correlation, r of 0.9 or more on frames 120-239, the settings of the hold-out "
              "search (when out/search_half.csv exists), and a calibration that does not give small p too often.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
