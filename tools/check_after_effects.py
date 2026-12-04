"""Compare the rebuilt wiggle() with the values that After Effects itself gives.

aftereffects/wiggle_dump.txt holds After Effects' own values: one line for each tested property, with the value of
the property at 48 frames (300 for the "rig" comp). The file in this repository was made on 29 November 2026 with
After Effects 26.5 (2026). To make your own, run aftereffects/dump_wiggle.jsx in After Effects 2025 or 2026
(File > Scripts > Run Script File); it writes the file again.

This program predicts each line with tools/ae_wiggle.py (version "2026") and prints the largest difference. The
readings that the dump of 29 November 2026 settled:
  - the seed is the layer number minus 1 (the top layer of the timeline has seed 0), or the seedRandom() value;
  - the time is the time of the comp, also for a layer that starts later;
  - a frame of a 23.976 comp lasts 1 / 23.976 s exactly (After Effects reports the rate as 23.975998);
  - a 2D layer takes the first two numbers of a property and leaves the third alone;
  - Opacity is kept inside 0 to 100;
  - an effect parameter has the number 639 + 128 x (place of the effect, counted from 0) + (place of the parameter,
    counted from 1);
  - Anchor Point has no fixed number: its number is a sum over its internal names.
A line matches only at these readings. Where a line does not fit, the program also tries other readings (layer
time, other property numbers and seeds) and prints which one fits, as a diagnostic: such a line still counts as
NO MATCH. A 2D layer's third number is left out only for the layers that dump_wiggle.jsx makes as 2D layers; the
layers in THREE_D always keep it.

This tests the 2026 noise and the formula of wiggle(), which the 2014 version shares. It cannot test the 2014
noise: that needs a running After Effects CC 12.2.1.

A file from an old version: aftereffects/verify_wiggle.jsx gives the same values in any version of After Effects
(docs/VERIFY_2014.md asks for such a run). Its text has another form, made to survive a paste into an e-mail or a
web form: every item is in braces, and {line} ... {end} holds one tested property. This program reads both forms,
also a text with the quote marks of an e-mail, with other line ends, or with wrapped lines. It reports a property
with too few values, and a text whose end is missing, as DAMAGED. With --version 2014 this program predicts each line with the
rebuilt 2014 function, and with --version both it compares the file with each version and says which noise the file
has. For 2014 the readings are those of the list above, with one difference that was read in the 2014 code: Anchor
Point has the fixed number 2. A line with the expression "time" holds the time that an expression sees at each frame;
it is compared with frame / frame rate.

  python3 tools/check_after_effects.py                        # reads aftereffects/wiggle_dump.txt
  python3 tools/check_after_effects.py FILE --version both    # a file of verify_wiggle.jsx: which noise does it have?
  python3 tools/check_after_effects.py FILE --version 2014    # compare with the rebuilt 2014 function only
  python3 tools/check_after_effects.py --selftest             # a made dump, to check this program only
"""
import os
import re
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from ae_wiggle import wiggle  # noqa: E402

TAIL = {"ADBE Position": 3, "ADBE Scale": 4, "ADBE Rotate Z": 5, "ADBE Opacity": 6, "ADBE Rotate X": 10,
        "ADBE Rotate Y": 11, "ADBE Orientation": 28}
THREE_D = {"s_3d", "cam", "rig_top", "rig_tilt", "rig_pan", "rig_cam"}      # the 3D layers of dump_wiggle.jsx
LAST = (0, 0)                                        # (lines that match, lines that do not) of the last check
VERSION = "2026"                                     # the version of tools/ae_wiggle.py that predicts (--version)
TOL = 2e-6                                           # the dump has 9 decimals, the amplitude is 1, 30 or 100; a wrong reading is off by about the amplitude


def path_hash(names):
    """The number of a property that has no fixed number: a sum over the letters of its internal names."""
    h = 1
    for nm in names:
        h = (h * 50) & 0xFFFFFFFF
        b = nm.encode() + b"\0"
        h = (h + sum(k * b[k + 1] for k in range(len(b) - 1))) & 0xFFFFFFFF
    return h


NUMBERS = re.compile(r"^-?\d+(\.\d+)?(,-?\d+(\.\d+)?)*$")


def to_braces(rows, notes=("made text",)):
    """Tab-separated lines written in the form of aftereffects/verify_wiggle.jsx (for the self-test)."""
    out = ["{note=%s}" % x for x in notes]
    keys = ("engine", "comp", "fps", "layer", "name", "start", "path", "index", "expr", "base")
    for r in rows:
        f = r.split("\t")
        vals = f[10:]
        out += ["{line}"] + ["{%s=%s}" % kv for kv in zip(keys, f[:10])] + ["{count=%d}" % len(vals)]
        per = 1 if vals and "," in vals[0] else 5
        out += [" ".join(vals[k:k + per]) for k in range(0, len(vals), per)] + ["{end}"]
    return "\n".join(out + ["{done=%d lines}" % len(rows)]) + "\n"


def load(path):
    """The lines of a file of values, in the tab-separated form of aftereffects/wiggle_dump.txt.

    A text of aftereffects/verify_wiggle.jsx (items in braces) is turned into that form. A damaged item becomes a
    line that the check counts as not matching."""
    text = open(path, encoding="utf-8", errors="replace").read()
    if "{line}" not in text and "{note=" not in text:
        return text.split("\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = re.sub(r"(?m)^[ \t]*(?:>[ \t]*)+", "", text)             # the quote marks of an e-mail reply
    squeeze = lambda x: " ".join(x.split())
    damaged = lambda what: "\t".join(["?", "?_text", "0", "0", "?", "0", "?", "0", "?", "0", "ERROR DAMAGED: " + what])
    out, blocks, done = [], 0, None
    for m in re.finditer(r"\{note=(.*?)\}|\{line\}(.*?)\{end\}|\{done=(.*?)\}", text, re.S):
        if m.group(1) is not None:
            out.append("# " + squeeze(m.group(1)))
        elif m.group(3) is not None:
            done = squeeze(m.group(3))
        else:
            blocks += 1
            body = m.group(2)
            tok = {k: squeeze(v) for k, v in re.findall(r"\{(\w+)=(.*?)\}", body, re.S)}
            vals = [t for t in re.sub(r"\{.*?\}", " ", body, flags=re.S).split() if NUMBERS.match(t)]
            row = [tok.get(k, d) for k, d in (("engine", "?"), ("comp", "?_?"), ("fps", "0"), ("layer", "0"), ("name", "?"),
                                              ("start", "0"), ("path", "?"), ("index", "0"), ("expr", "?"), ("base", "0"))]
            if "error" in tok:
                row.append("ERROR " + tok["error"])
            elif not tok.get("count", "").isdigit() or len(vals) != int(tok["count"]):
                row.append("ERROR DAMAGED: %d values, and the text says %s" % (len(vals), tok.get("count", "nothing")))
            else:
                row += vals
            out.append("\t".join(row))
    if done is None:
        out.append(damaged("the text has no {done=} item, so its end is missing"))
    elif done.split()[0] != str(blocks):
        out.append(damaged("%d properties found, and the text says %s" % (blocks, done)))
    return out


def parse_expr(e):
    a = [x.strip() for x in re.search(r"wiggle\(([^)]*)\)", e).group(1).split(",")]
    d = dict(freq=float(a[0]), amp=float(a[1]), octaves=float(a[2]) if len(a) > 2 else 1.0, mult=float(a[3]) if len(a) > 3 else 0.5,
             tscale=2.0 if len(a) > 4 else 1.0, seed=None, post=None)
    m = re.search(r"seedRandom\((\d+)", e)
    if m:
        d["seed"] = float(m.group(1))
    m = re.search(r"posterizeTime\((\d+)", e)
    if m:
        d["post"] = float(m.group(1))
    return d


def predict(e, prop, seed, t, ndim):
    return np.stack([wiggle(t, e["freq"], e["amp"], prop, seed, i, e["octaves"], e["mult"], version=VERSION) for i in range(ndim)], 1)


def check(path, made=False):
    ok = bad = 0
    rig = {}
    for ln in load(path):
        if ln.startswith("#") or "\tNOTE" in ln or not ln.strip():
            if ln.startswith("#"):
                print(ln.rstrip())
            continue
        f = ln.rstrip("\n").split("\t")
        eng, comp, fps, lidx, lname, start, mpath, ipath, expr, base = f[:10]
        vals = f[10:]
        tag = "%s %-12s layer %s %-9s %-34s %s" % (eng, comp.split("_", 1)[1], lidx, lname, mpath.split("/", 1)[-1][-34:], expr)
        if vals and vals[0].startswith("ERROR"):
            print("%s  %s | %s" % ("DAMAGED TEXT    " if "DAMAGED" in vals[0] else "EXPRESSION ERROR", tag, vals[0]))
            bad += 1
            continue
        fps, lidx, start = round(float(fps), 3), int(lidx), float(start)     # reported 23.975998 is 23.976: a frame lasts 1 / 23.976 s
        base = np.array([float(x) for x in base.split(",")])
        v = np.array([[float(x) for x in s.split(",")] for s in vals]) - base
        if comp.endswith("_rig"):
            rig[(eng, lidx, lname, mpath.split("/")[-1], expr)] = v[:, 0].copy()
        if "wiggle(" not in expr:                        # a line of verify_wiggle.jsx with the expression "time"
            dt = float(np.abs(v[:, 0] - np.arange(len(v)) / fps).max())
            good = dt <= 1e-6
            ok += good
            bad += not good
            print("%s  largest difference %.2e s from frame / %.3f | %s | the time that an expression sees at each frame" % (
                "MATCH   " if good else "NO MATCH", dt, fps, tag))
            continue
        raw = v + base
        keep = [k for k in range(v.shape[1]) if k < 2 or lname in THREE_D or np.abs(v[:, k]).max() > 0]   # a 2D layer reports a third number that never changes
        v, raw, base = v[:, keep], raw[:, keep], base[keep]
        e = parse_expr(expr)
        t = np.arange(len(v)) / fps
        if e["post"]:
            t = np.floor(t * e["post"] + 1e-9) / e["post"]
        t = t * e["tscale"]
        names = mpath.split("/")
        idx = [int(x) for x in ipath.split("/")]

        def miss(P, seed, tt):
            d = predict(e, P, seed, tt, v.shape[1]) - v
            if names[-1] == "ADBE Orientation":           # angles: compare modulo a full turn
                d = (d + 180.0) % 360.0 - 180.0
            if names[-1] == "ADBE Opacity":               # After Effects keeps opacity inside 0 to 100
                d = np.clip(predict(e, P, seed, tt, v.shape[1]) + base, 0, 100) - raw
            return float(np.abs(d).max())
        if names[-1] in TAIL:
            pname, P = "property number %d" % TAIL[names[-1]], TAIL[names[-1]]
        elif VERSION == "2014" and names[-1] == "ADBE Anchor Point":
            pname, P = "property number 2 (read in the 2014 code)", 2
        elif names[0] == "ADBE Effect Parade":
            pname, P = "effect parameter: effect %d (counted from 0), parameter %d" % (idx[1] - 1, idx[2]), 0x27F + ((idx[1] - 1) << 7) + idx[2]
        else:
            pname, P = "sum over the internal names", path_hash(names)
        sname, sd = ("the seedRandom value", e["seed"]) if e["seed"] is not None else ("layer number minus 1", lidx - 1)
        err = miss(P, sd, t)
        best = (err, "%s, seed = %s" % (pname, sname), "comp time")
        good = err <= TOL
        if not good:                                     # a diagnostic only: which other reading would fit
            note = "no other reading fits either"
            if miss(P, sd, t - start * e["tscale"]) <= TOL:
                note = "it would fit with layer time"
            else:
                for P2 in range(0, 41):
                    hit = next((s2 for s2 in range(-1, 20) if miss(P2, s2, t) <= TOL), None)
                    if hit is not None:
                        note = "it would fit with property number %d and seed %g" % (P2, hit)
                        break
            best = (err, best[1] + " (diagnostic: %s)" % note, best[2])
        ok += good
        bad += not good
        print("%s  largest difference %.2e (amplitude %g) | %s | %s, %s" % ("MATCH   " if good else "NO MATCH", best[0], e["amp"], tag, best[1], best[2]))
    global LAST
    LAST = (ok, bad)
    print("\n%d lines match, %d do not" % (ok, bad))
    if rig and os.path.exists(common.MEASURED):
        m = common.read_measured()
        print("\nAfter Effects' own values of the rig comp (23.976 frames a second) against the measured shake of the drone video")
        print("(video frame 0 = comp frame 36). Today's After Effects has the 2026 noise, so the settings of the video must give about")
        print("-0.56 (wiggle(12) on X Rotation of layer 2, up-down) and +0.67 (wiggle(13) on Y Rotation of layer 3, left-right), and")
        print("other lines about 0. The 2014 noise, which today's After Effects does not have, gives 0.98 and -0.91 (tools/fit_wiggle.py).")
        seen = set()
        for (eng, lidx, lname, tail, expr), v in sorted(rig.items()):
            if len(v) >= 276:
                mark = ""
                if (lidx, tail, expr) == (2, "ADBE Rotate X", "wiggle(12, 1)"):
                    mark = "   <- the up-down setting of the video"
                if (lidx, tail, expr) == (3, "ADBE Rotate Y", "wiggle(13, 1)"):
                    mark = "   <- the left-right setting of the video"
                seen.add(mark.strip())
                print("   %s layer %d %-9s %-16s %-14s up-down %+.3f, left-right %+.3f%s" % (
                    eng, lidx, lname, tail, expr, common.corr(common.flat(m["wing_y"]), v[36:276]), common.corr(common.flat(m["nose_x"]), v[36:276]), mark))
        if "<- the up-down setting of the video" not in seen:
            print("   This dump has no line with the up-down setting: the first version of the script put that wiggle on layer 1 (seed 0).")
            print("   The rebuilt function, which the lines above test, gives -0.558 for it (tools/fit_wiggle.py, section 1, 2026 noise).")
    if not made:
        name = "wiggle()" if VERSION == "2026" else "%s wiggle()" % VERSION
        print("\n%s" % ("PASS: the rebuilt %s gives After Effects' own numbers" % name if bad == 0 and ok else "FAIL or nothing to compare"))
    return bad == 0 and ok > 0


def selftest():
    import tempfile
    n = np.arange(48)
    cases = [(3, "s", "ADBE Transform Group/ADBE Position", "5/2", "wiggle(12, 100)", 3, 2),
             (5, "s", "ADBE Transform Group/ADBE Position", "5/2", "seedRandom(7, true); wiggle(12, 100, 3, 0.5)", 3, 2),
             (2, "s", "ADBE Effect Parade/ADBE Geometry2/ADBE Geometry2-0002", "4/1/2", "wiggle(5, 100)", 0x27F + 2, 2),
             (4, "s_3d", "ADBE Transform Group/ADBE Position", "5/2", "wiggle(12, 100)", 3, 3)]

    def write(lines):
        p = os.path.join(tempfile.mkdtemp(), "made.txt")
        open(p, "w").write("# made dump\n" + "\n".join(lines) + "\n")
        return p

    def line(lidx, lname, mpath, ipath, expr, v):
        base = ",".join("%.9f" % x for x in [640.0, 360.0, 0.0][:v.shape[1]])
        return "\t".join(["ES", "ES_A24", "24.000000", str(lidx), lname, "0.000000", mpath, ipath, expr, base]
                         + [",".join("%.9f" % x for x in r) for r in v])
    good, bad = [], []
    for (lidx, lname, mpath, ipath, expr, P, nd) in cases:
        e = parse_expr(expr)
        v = predict(e, P, e["seed"] if e["seed"] is not None else lidx - 1, n / 24.0, nd) + np.array([640.0, 360.0, 0.0][:nd])
        good.append(line(lidx, lname, mpath, ipath, expr, v))
        if lname == "s" and e["seed"] is None and P == 3:
            bad.append(line(17, lname, mpath, ipath, expr, v))           # a wrong layer number must not match
        if nd == 3:
            w = v.copy()
            w[:, 2] = 0.0                                                # a 3D layer whose third number was zeroed must not match
            bad.append(line(lidx, lname, mpath, ipath, expr, w))
    assert check(write(good), made=True) and LAST == (len(good), 0), LAST
    assert not check(write(bad), made=True) and LAST == (0, len(bad)), LAST
    # a made file of the 2014 function, as aftereffects/verify_wiggle.jsx writes it: it must match the 2014 function
    # and not the 2026 one; its line with the expression "time" matches with each
    global VERSION
    VERSION = "2014"
    old = []
    for (lidx, lname, mpath, ipath, expr, P, nd) in cases:
        e = parse_expr(expr)
        v = predict(e, P, e["seed"] if e["seed"] is not None else lidx - 1, n / 24.0, nd) + np.array([640.0, 360.0, 0.0][:nd])
        old.append(line(lidx, lname, mpath, ipath, expr, v))
    e = parse_expr("wiggle(12, 100)")
    v = predict(e, 2, 5, n / 24.0, 2) + np.array([640.0, 360.0])
    old.append(line(6, "s", "ADBE Transform Group/ADBE Anchor Point", "5/1", "wiggle(12, 100)", v))   # number 2 in 2014
    old.append("\t".join(["ES", "ES_A24", "24.000000", "7", "s_time", "0.000000", "ADBE Transform Group/ADBE Rotate Z", "5/7", "time",
                          "0.000000000"] + ["%.9f" % (k / 24.0) for k in n]))
    made = write(old)
    assert check(made, made=True) and LAST == (len(old), 0), LAST
    VERSION = "2026"
    assert not check(made, made=True) and LAST == (1, len(old) - 1), LAST
    assert check_both(made)
    # the same lines in the form of verify_wiggle.jsx: clean, then as an e-mail reply would leave them (quote marks,
    # other line ends, lines wrapped at 60 characters), then cut before the end
    import textwrap
    VERSION = "2014"
    clean_text = to_braces(old)
    mailed = "\r\n".join("> " + w for ln in clean_text.split("\n") for w in (textwrap.wrap(ln, 60, break_long_words=False) or [""]))
    cut = clean_text[:clean_text.index("{done=")]
    short = clean_text.replace("{count=48}", "{count=47}", 1)
    for name, text, want_ok in (("clean", clean_text, True), ("mailed", mailed, True), ("cut", cut, False), ("short", short, False)):
        pth = os.path.join(tempfile.mkdtemp(), name + ".txt")
        open(pth, "w", newline="").write(text)
        got = check(pth, made=True)
        assert got == want_ok and (LAST == (len(old), 0) if want_ok else LAST[1] >= 1), (name, got, LAST)
    VERSION = "2026"
    print("selftest passed: %d made lines match, %d corrupted lines do not (this checks the reader, not After Effects)" % (len(good), len(bad)))
    print("                 a made file of the 2014 function matches the 2014 function only (%d lines, with one time line)" % len(old))
    print("                 the text form of verify_wiggle.jsx reads the same, also after the damage of an e-mail; a cut text fails")


def check_both(path):
    """Compare one file with each version of the rebuilt function, and say which noise the file has."""
    global VERSION
    res = {}
    for ver in ("2014", "2026"):
        VERSION = ver
        print("\n===== compared with the rebuilt %s function =====" % ver)
        check(path, made=True)
        res[ver] = LAST
    VERSION = "2026"
    print("\n===== which noise does this file have? =====")
    for ver, word in (("2014", "old noise, as before June 2014"), ("2026", "new noise, as in CC 2014 and later")):
        print("the rebuilt %s function (%s): %d lines match, %d do not" % (ver, word, res[ver][0], res[ver][1]))
    full = [ver for ver in res if res[ver][1] == 0 and res[ver][0] > 0]
    if full == ["2014"]:
        print("RESULT: this After Effects gives the numbers of the rebuilt 2014 function, on every line")
    elif full == ["2026"]:
        print("RESULT: this After Effects gives the numbers of the rebuilt 2026 function, on every line")
    else:
        best = max(res, key=lambda ver: res[ver][0])
        print("RESULT: no version matches every line; the %s function matches the most. Read the NO MATCH lines above:" % best)
        print("        they name the readings that differ in this version of After Effects")
    return len(full) == 1


if __name__ == "__main__":
    args = sys.argv[1:]
    ver = "2026"
    for k, a in enumerate(args):
        if a.startswith("--version"):
            ver = a.split("=", 1)[1] if "=" in a else (args[k + 1] if k + 1 < len(args) else "")
            args = args[:k] + args[k + (1 if "=" in a else 2):]
            break
    if "--selftest" in args:
        selftest()
    elif "--help" in args or "-h" in args:
        print(__doc__)
    elif ver not in ("2014", "2026", "both"):
        sys.exit("--version must be 2014, 2026 or both")
    else:
        p = args[0] if args else os.path.join(common.ROOT, "aftereffects", "wiggle_dump.txt")
        if not os.path.exists(p):
            sys.exit("no %s: run aftereffects/dump_wiggle.jsx in After Effects first (see --help)" % p)
        if ver == "both":
            sys.exit(0 if check_both(p) else 1)
        VERSION = ver
        sys.exit(0 if check(p) else 1)
