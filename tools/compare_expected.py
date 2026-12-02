"""Compare the outputs of a run with docs/EXPECTED.md and print a Markdown table: PASS, FAIL or NOT RUN for each check.

  python3 tools/compare_expected.py out/          # a folder that holds the outputs (searched recursively)

  python3 tools/compare_expected.py out/ --all    # also fail when a check did not run (after tools/run.sh all)

The outputs are the files that tools/run.sh writes (and the GitHub workflow, which calls it). A check passes when
the ranking is the same (the best candidate, the rank of the start frame), each search table has its full number
of rows, and each value is within a small tolerance of our value, because other library versions and other
processors can change the last digit. Exit status 1 if any check fails, if no check ran, or (with --all) if any
check did not run.
"""
import os
import re
import sys
import csv
import json

ROWS = []


def find(root, name):
    for d, _, files in os.walk(root):
        if name in files:
            return os.path.join(d, name)
    return None


def text(root, name):
    p = find(root, name)
    return open(p, encoding="utf-8", errors="replace").read() if p else None


ROWS_WANTED = {"search.csv": 15000, "search_half.csv": 15000, "search_plant.csv": 10000, "search_seed0.csv": 2000,
               "search_full.csv": 300000, "search_full_2026.csv": 300000, "search_position.csv": 150000}


def table_rows(root, name):
    p = find(root, name)
    if not p:
        return None
    with open(p, newline="") as f:
        return sum(1 for _ in f) - 1


def best(root, name, col):
    """The row with the largest |r| in a search table, and the largest |r| of the rows that are not its relatives."""
    p = find(root, name)
    if not p:
        return None
    with open(p, newline="") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: -abs(float(r[col])))
    b = rows[0]
    ratio = float(b["freq"]) / float(b["fps"])
    rel = lambda r: abs(float(r["freq"]) / float(r["fps"]) - ratio) < 0.003 * ratio and abs(int(r["seed"]) - int(b["seed"])) <= 1
    others = max((abs(float(r[col])) for r in rows if not rel(r)), default=0.0)
    return b, others


def check(name, expected, got, ok):
    ROWS.append((name, expected, "-" if got is None else got, "NOT RUN" if ok is None else ("PASS" if ok else "FAIL")))


def near(v, ref, tol):
    return abs(v - ref) <= tol


def search_check(root, label, table, want_y, want_x, r_y, r_x, others_max):
    exp = "up-down: %s, r %.3f; left-right: %s, r %.3f; all other candidates at most %.2f" % (want_y[0], r_y, want_x[0], r_x, others_max)
    by, bx = best(root, table, "r_updown"), best(root, table, "r_leftright")
    if by is None:
        return check(label, exp, None, None)
    key = lambda b, st: (b["property"], int(b["seed"]), float(b["freq"]), float(b["fps"]), int(b["part"]), int(b[st]))
    gy, gx = key(by[0], "start_updown"), key(bx[0], "start_leftright")
    got = "up-down: %s seed %d %g Hz %g fps start %d, r %.3f; left-right: %s seed %d %g Hz %g fps start %d, r %.3f; others at most %.2f" % (
        gy[0], gy[1], gy[2], gy[3], gy[5], abs(float(by[0]["r_updown"])), gx[0], gx[1], gx[2], gx[3], gx[5], abs(float(bx[0]["r_leftright"])), max(by[1], bx[1]))
    n = table_rows(root, table)
    got += "; %d rows (want %d)" % (n, ROWS_WANTED[table])
    ok = (gy == want_y[1] and gx == want_x[1] and near(abs(float(by[0]["r_updown"])), r_y, 0.01) and near(abs(float(bx[0]["r_leftright"])), r_x, 0.01)
          and max(by[1], bx[1]) <= others_max and n == ROWS_WANTED[table])
    check(label, exp, got, ok)


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    strict = "--all" in sys.argv
    root = args[0] if args else "out"
    if not os.path.isdir(root):
        print("no folder %s: run tools/run.sh first" % root)
        return 1

    t = text(root, "step1_selftest.txt")
    check("1 the rebuilt wiggle(), self-test", "selftest passed", t and ("selftest passed" if "selftest passed" in t else t.strip().splitlines()[-1]), None if t is None else "selftest passed" in t)

    t = text(root, "step1_after_effects.txt")
    exp = "78 of 78 lines of After Effects 26.5's own values match, largest difference 5e-10"
    if t is None:
        check("1 the rebuilt wiggle() against After Effects itself (2026 noise)", exp, None, None)
    else:
        mm = re.search(r"(\d+) lines match, (\d+) do not", t)
        diffs = [float(x) for x in re.findall(r"^MATCH\s+largest difference ([0-9.e+-]+)", t, re.M)]
        ok = bool(mm) and int(mm.group(1)) >= 78 and int(mm.group(2)) == 0 and max(diffs) <= 2e-6 and "PASS: the rebuilt wiggle()" in t
        check("1 the rebuilt wiggle() against After Effects itself (2026 noise)", exp,
              mm and "%s lines match, %s do not, largest difference %.1e" % (mm.group(1), mm.group(2), max(diffs) if diffs else float("nan")), ok)

    t = text(root, "step1_adobe_notice.txt")
    name = "1 Adobe's notice of 1 April 2014: the rebuilt 2014 wiggle() is biased toward negative values"
    exp = "2014: mean -0.049, 65 % of 510 settings negative, SD 0.372; 2026: mean -0.002, SD 0.442; no bias at random points"
    if t is None:
        check(name, exp, None, None)
    else:
        pat = r"^VERSION: (\d+) settings \| mean ([-+0-9.]+) .*?negative mean (\d+) % .*?\| SD ([0-9.]+)"
        a, b = re.search(pat.replace("VERSION", "2014"), t, re.M), re.search(pat.replace("VERSION", "2026"), t, re.M)
        ok = (bool(a and b) and int(a.group(1)) == 510 and near(float(a.group(2)), -0.049, 0.003) and near(int(a.group(3)), 65, 1)
              and near(float(a.group(4)), 0.372, 0.003) and near(float(b.group(2)), -0.002, 0.003) and near(float(b.group(4)), 0.442, 0.003)
              and "PASS: the rebuilt 2014 wiggle()" in t)
        check(name, exp, a and b and "2014: mean %s, %s %% of %s settings negative, SD %s; 2026: mean %s, SD %s; %s" % (
            a.group(2), a.group(3), a.group(1), a.group(4), b.group(2), b.group(4), "PASS line" if "PASS: the rebuilt" in t else "no PASS line"), ok)

    t = text(root, "step2_measure.txt")
    exp = "up-down SD 0.942 px, odd-even +0.583 px; left-right SD 0.664 px; the same as data/ to 0.02 px"
    if t is None:
        check("2 the measured shake", exp, None, None)
    else:
        a = re.search(r"up-down \(wing edge\):\s+SD ([0-9.]+) px; odd frames minus even frames ([-+0-9.]+)", t)
        b = re.search(r"left-right \(nose edge\):\s+SD ([0-9.]+) px", t)
        ok = bool(a and b) and near(float(a.group(1)), 0.942, 0.01) and near(float(a.group(2)), 0.583, 0.01) and near(float(b.group(1)), 0.664, 0.01) and "measurement PASS" in t
        check("2 the measured shake", exp, a and b and "up-down SD %s px, odd-even %s px; left-right SD %s px; %s" % (
            a.group(1), a.group(2), b.group(1), "the same as data/" if "measurement PASS" in t else "DIFFERENT from data/"), ok)

    p = find(root, "fit.json")
    rows = [("3 fit, 2014 noise (r with both wiggles)", "up-down 0.989, left-right 0.940"),
            ("3 start frame 36 among the start frames of one noise cycle", "rank 1 of 8183 and 1 of 7554; largest other 0.331 and 0.289"),
            ("3 both halves of the clip", "rank 1 in each half, both directions"),
            ("3 odd-even step, up-down", "measured +0.58 px, the 2014 wiggles +0.61 px, the 2026 wiggles +0.01 px"),
            ("3 fit, 2026 noise", "up-down 0.569, left-right 0.702"),
            ("3 left-right without the bad rows", "0.974 without frames 34-38; 0.973 with the robust measure"),
            ("3 a start outside the scanned cycle", "start frame 98,242: r 0.974 and 0.907 (nearly as good as 36)"),
            ("3 the clock: 24 against 23.976, free sampling time, held-out steps",
             "24.000: +0.25 frame, 0.072 and 0.106 px; 23.976: +0.16 frame, 0.218 and 0.221 px")]
    if p is None:
        for n, e in rows:
            check(n, e, None, None)
    else:
        d = json.load(open(p))
        u, l, u26, l26 = d["up-down 2014"], d["left-right 2014"], d["up-down 2026"], d["left-right 2026"]
        check(*rows[0], "up-down %.3f, left-right %.3f" % (u["r_fit"], l["r_fit"]), near(u["r_fit"], 0.989, 0.004) and near(l["r_fit"], 0.940, 0.006))
        su, sl = d["up-down frames 0-239"], d["left-right frames 0-239"]
        check(*rows[1], "rank %d of %d and %d of %d; largest other %.3f and %.3f" % (su["rank"], su["starts"], sl["rank"], sl["starts"], su["largest_other"], sl["largest_other"]),
              su["rank"] == 1 and sl["rank"] == 1 and su["largest_other"] <= 0.36 and sl["largest_other"] <= 0.32)
        halves = [d["%s frames %s" % (a, h)]["rank"] for a in ("up-down", "left-right") for h in ("0-119", "120-239")]
        check(*rows[2], "ranks %s" % ", ".join(str(x) for x in halves), halves == [1, 1, 1, 1])
        check(*rows[3], "measured %+.2f px, the 2014 wiggles %+.2f px, the 2026 wiggles %+.2f px" % (u["odd_even_measured"], u["odd_even_model"], u26["odd_even_model"]),
              near(u["odd_even_measured"], 0.58, 0.02) and near(u["odd_even_model"], 0.61, 0.02) and abs(u26["odd_even_model"]) <= 0.05)
        check(*rows[4], "up-down %.3f, left-right %.3f" % (u26["r_fit"], l26["r_fit"]), near(u26["r_fit"], 0.569, 0.01) and near(l26["r_fit"], 0.702, 0.01))
        check(*rows[5], "%.3f without frames 34-38; %.3f with the robust measure" % (d["left-right without frames 34-38"], d["left-right robust"]),
              near(d["left-right without frames 34-38"], 0.974, 0.006) and near(d["left-right robust"], 0.973, 0.006))
        fs = d.get("far start")
        check(*rows[6], fs and "start frame %d: r %.3f and %.3f" % (fs["start"], abs(fs["r_updown"]), abs(fs["r_leftright"])),
              None if fs is None else (near(abs(fs["r_updown"]), 0.974, 0.004) and near(abs(fs["r_leftright"]), 0.907, 0.006)))
        a24, a23 = d.get("clock 24"), d.get("clock 23.976")
        check(*rows[7], a24 and "24.000: %+.2f frame, %.3f and %.3f px; 23.976: %+.2f frame, %.3f and %.3f px" % (
            a24["phase"], a24["rms_updown"], a24["rms_leftright"], a23["phase"], a23["rms_updown"], a23["rms_leftright"]),
              None if a24 is None else (near(a24["phase"], 0.25, 0.02) and near(a24["rms_updown"], 0.072, 0.01) and near(a24["rms_leftright"], 0.106, 0.01)
                                        and near(a23["rms_updown"], 0.218, 0.01) and near(a23["rms_leftright"], 0.221, 0.01)))

    p, t = find(root, "whole_clip.csv"), text(root, "step3_whole_clip.txt")
    name = "3 the whole clip, 24 fps clock: start frame 36 first up-down in later windows"
    want = {0: 0.91, 120: 0.98, 600: 0.77, 720: 0.83, 1080: 0.78, 1200: 0.71}
    exp = "rank 1 of 8,192 up-down in windows 0-119, 120-239, 600-719, 720-839, 1080-1199, 1200-1319 (r 0.91, 0.98, 0.77, 0.83, 0.78, 0.71)"
    if p is None or t is None:
        check(name, exp, None, None)
    else:
        with open(p, newline="") as f:
            up = {int(r["window_start"]): r for r in csv.DictReader(f) if r["axis"] == "up-down"}
        got = [(k, int(up[k]["rank_of_36"]), float(up[k]["r_at_36"])) for k in want if k in up]
        # The first rank is the check. r may differ by 0.12: in a fast window the frame steps change a little with the
        # computer, and one large step can fall on either side of the rule that leaves out large steps. In window
        # 1080-1199 two of GitHub's machines gave 0.68 and 0.80, where our run gives 0.78 (CHANGES.md, 2026-11-30).
        ok = (len(got) == len(want) and all(rk == 1 and near(r, want[k], 0.12) for k, rk, r in got) and int(up[0]["starts"]) == 8192
              and "PASS: start frame 36 ranks first" in t)
        check(name, exp, "%s; %s" % (", ".join("%d-%d: rank %d, r %.2f" % (k, k + 119, rk, r) for k, rk, r in got),
                                     "PASS line" if "PASS: start frame 36" in t else "no PASS line"), ok)

    p, t = find(root, "information.json"), text(root, "step3_information.txt")
    name = "3 information: the bits a search can buy against the bits of the match"
    exp = ("rotation search: chance best 0.46 and 0.47 predicted (pooled); the match 199 and 201 bits at its own rate, "
           "157 and 78 above 40.5 with the fewest samples (89 and 92)")
    if p is None or t is None:
        check(name, exp, None, None)
    else:
        j = json.load(open(p))
        pu, pl = j["up-down"]["positions"], j["left-right"]["positions"]
        ok = (near(pu["r_chance_rotation"], 0.46, 0.03) and near(pl["r_chance_rotation"], 0.47, 0.03) and near(pu["bits_2014"], 199, 20)
              and near(pl["bits_2014"], 201, 20) and near(pu["margin_bits"], 157, 20) and near(pl["margin_bits"], 78, 15)
              and near(j["budget_bits"], 40.5, 0.1) and "PASS:" in t)
        check(name, exp, "rotation search: chance best %.2f and %.2f predicted (pooled); the match %.0f and %.0f bits at its own rate, "
              "%.0f and %.0f above %.1f with the fewest samples (%.0f and %.0f)" % (
                  pu["r_chance_rotation"], pl["r_chance_rotation"], pu["bits_2014"], pl["bits_2014"], pu["margin_bits"], pl["margin_bits"],
                  j["budget_bits"], pu["n_fewest"], pl["n_fewest"]), ok)

    xr = ("x-rotation seed 1 12 Hz 23.976 fps start 36", ("x-rotation", 1, 12.0, 23.976, 0, 36))
    yr = ("y-rotation seed 2 13 Hz 23.976 fps start 36", ("y-rotation", 2, 13.0, 23.976, 0, 36))
    search_check(root, "4 quick search (7,500 candidates), 2014 noise", "search.csv", xr, yr, 0.976, 0.912, 0.48)
    search_check(root, "4 hold-out: the search on frames 0-119 only", "search_half.csv", xr, yr, 0.981, 0.846, 0.68)
    t = text(root, "step4_holdout_blocks.txt")
    name = "4 hold-out block test: frames 120-239 with the settings fixed by frames 0-119, no model of chance"
    exp = ("r 0.961 and 0.947; in both directions the real order is the only one of 15! (8 frames) and of 10! (12 frames); "
           "calibration: P(p <= 0.01) 0.009 and 0.014")
    if t is None:
        check(name, exp, None, None)
    else:
        got = {(ax, int(L)): (int(n), float(r)) for ax, L, n, r in re.findall(
            r"^HOLDOUT (up-down|left-right) L (\d+): \d+ pieces, (\d+) order\(s\) of [0-9.e+]+ reach r ([0-9.]+)", t, re.M)}
        cal = {int(L): (float(a), float(b)) for L, a, b in re.findall(
            r"^CALIBRATION L (\d+): .*?P\(p <= 0\.05\) = ([0-9.]+), P\(p <= 0\.01\) = ([0-9.]+)", t, re.M)}
        need = [(ax, L) for ax in ("up-down", "left-right") for L in (8, 12)]
        ud, lr = got.get(("up-down", 8), (0, 0.0)), got.get(("left-right", 8), (0, 0.0))
        ok = (all(got.get(k, (0, 0.0))[0] == 1 for k in need) and near(ud[1], 0.961, 0.01) and near(lr[1], 0.947, 0.01)
              and set(cal) == {8, 12} and all(v[0] <= 0.08 and v[1] <= 0.025 for v in cal.values()) and "PASS:" in t)
        check(name, exp, "r %.3f and %.3f; orders that reach it: %s; calibration: P(p <= 0.01) %s" % (
            ud[1], lr[1], ", ".join("%s %d frames %s" % (ax, L, got[(ax, L)][0] if (ax, L) in got else "-") for ax, L in need),
            " and ".join("%.4f" % cal[L][1] for L in sorted(cal)) or "-"), ok)
    by, bx = best(root, "search_plant.csv", "r_updown"), best(root, "search_plant.csv", "r_leftright")
    exp = "the planted wiggle (Position, seed 7, 12 Hz, 24 fps, start frame 4153) is the best candidate in both directions"
    if by is None:
        check("4 planted control (half of the power unrelated)", exp, None, None)
    else:
        key = lambda b, st: (b["property"], int(b["seed"]), float(b["freq"]), float(b["fps"]), int(b[st]))
        gy, gx = key(by[0], "start_updown"), key(bx[0], "start_leftright")
        n = table_rows(root, "search_plant.csv")
        check("4 planted control (half of the power unrelated)", exp, "up-down: %s seed %d %g Hz %g fps start %d; left-right: %s seed %d %g Hz %g fps start %d" % (gy + gx)
              + "; %d rows (want %d)" % (n, ROWS_WANTED["search_plant.csv"]),
              gy == ("position", 7, 12.0, 24.0, 4153) and gx == ("position", 7, 12.0, 24.0, 4153) and n == ROWS_WANTED["search_plant.csv"])
    t = text(root, "step4_other_video_check.txt")
    exp = "the general measure on the drone video: 0.931 and 0.829 at start frame 36, the best of all start frames and of the search"
    if t is None:
        check("4 the test for other videos, run on the drone video", exp, None, None)
    else:
        mm = re.search(r"best of all starts: ([0-9.]+) / ([0-9.]+) \(at 36: ([0-9.]+) / ([0-9.]+)\) \| quick search, best: ([0-9.]+) / ([0-9.]+)", t)
        v = [float(g) for g in mm.groups()] if mm else None
        check("4 the test for other videos, run on the drone video", exp,
              v and "best of all starts %.3f and %.3f (at 36: %.3f and %.3f); search best %.3f and %.3f" % tuple(v),
              bool(v) and near(v[2], 0.931, 0.02) and near(v[3], 0.829, 0.02) and v[0] == v[2] and v[1] == v[3] and v[4] == v[2] and v[5] == v[3])
    by, bx = best(root, "search_seed0.csv", "r_updown"), best(root, "search_seed0.csv", "r_leftright")
    exp = "seed 0 (the top layer) gives only a relative of the up-down setting, r 0.719 (below 0.976), and at most 0.435 left-right"
    if by is None:
        check("4 seed 0, all 8 properties, 2014 noise", exp, None, None)
    else:
        gy, gx = abs(float(by[0]["r_updown"])), abs(float(bx[0]["r_leftright"]))
        check("4 seed 0, all 8 properties, 2014 noise", exp, "largest r %.3f (up-down: %s, %g Hz, start frame %s) and %.3f (left-right)" % (
            gy, by[0]["property"], float(by[0]["freq"]), by[0]["start_updown"], gx), near(gy, 0.719, 0.02) and gx <= 0.50
              and table_rows(root, "search_seed0.csv") == ROWS_WANTED["search_seed0.csv"])
    search_check(root, "5 full search (150,000 candidates), 2014 noise", "search_full.csv", xr, yr, 0.976, 0.912, 0.51)
    search_check(root, "5 full search, 2026 noise", "search_full_2026.csv", xr, yr, 0.558, 0.672, 0.51)
    b = best(root, "search_position.csv", "r_updown")
    exp = "nothing fits: largest r 0.547 (up-down) and 0.472 (left-right)"
    if b is None:
        check("5 Position and Anchor Point, seeds 1-300, 2014 noise", exp, None, None)
    else:
        bx = best(root, "search_position.csv", "r_leftright")
        gy, gx = abs(float(b[0]["r_updown"])), abs(float(bx[0]["r_leftright"]))
        n = table_rows(root, "search_position.csv")
        check("5 Position and Anchor Point, seeds 1-300, 2014 noise", exp, "largest r %.3f (up-down) and %.3f (left-right); %d rows (want %d)" % (
            gy, gx, n, ROWS_WANTED["search_position.csv"]), gy <= 0.56 and gx <= 0.49 and n == ROWS_WANTED["search_position.csv"])

    print("| Check | Expected | This run | Result |")
    print("|---|---|---|---|")
    for r in ROWS:
        print("| %s | %s | %s | **%s** |" % r)
    n = {k: sum(1 for r in ROWS if r[3] == k) for k in ("PASS", "FAIL", "NOT RUN")}
    print("\n%d pass, %d fail, %d not run" % (n["PASS"], n["FAIL"], n["NOT RUN"]))
    if n["PASS"] + n["FAIL"] == 0:
        print("FAIL: no check ran (no outputs in %s)" % root)
        return 1
    if strict and n["NOT RUN"]:
        print("FAIL: --all was given and %d checks did not run" % n["NOT RUN"])
        return 1
    return 1 if n["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
