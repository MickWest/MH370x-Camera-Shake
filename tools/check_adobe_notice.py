"""Adobe's notice of 1 April 2014 against the rebuilt 2014 wiggle().

On 1 April 2014, a post by Todd Kopriva on Adobe's After Effects blog said of the next major version of After
Effects: "The implementation of the Perlin noise algorithm used by After Effects has had a long-standing bug that
caused results to be biased toward negative results, as well as causing excessive flat regions in the function's
graph. This bug has been fixed." (docs/SOURCES.md links the archived copy.) We rebuilt the 2014 function from the
machine code before we knew of this notice, so the notice is a test that the function was not made to pass.

This tool computes both rebuilt versions (tools/ae_wiggle.py) over 510 common settings: the 9 property numbers of
ae_wiggle.PROPERTY (each part of the 4 that have three parts), seeds 0 to 9, and 2, 5 and 12 Hz, each for 2 minutes
at 24 frames a second, with amplitude 1. For each setting: the mean, the share of the time below 0, the standard
deviation, and the share of "flat" frame steps (a step smaller than 2 % of one unit for each cycle of the wiggle,
that is 0.02 x freq / 24 units). It also computes the plain noise function at 200,000 random points.

It ends with PASS when the 2014 wiggle has a negative mean (below -0.03, with more than 60 % of the settings
negative), the 2026 wiggle does not (mean within 0.01 of 0), and neither noise is biased at random points (means
within 0.005 of 0). These limits were set after our run: the line checks that your run gives our result. The
flat steps are printed, not tested.

  python3 tools/check_adobe_notice.py          # a few seconds
"""
import os
import sys
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ae_wiggle import wiggle, noise3, PROPERTY, VERSIONS  # noqa: E402

THREE_PARTS = {2, 3, 4, 28}       # anchor point, position, scale, orientation


def survey(version, seconds=120, fps=24.0):
    t = np.arange(0, seconds, 1 / fps)
    means, below, flats, sds = [], [], [], []
    for prop in sorted(set(PROPERTY.values())):
        for seed in range(10):
            for dim in (range(3) if prop in THREE_PARTS else (0,)):
                for freq in (2.0, 5.0, 12.0):
                    w = wiggle(t, freq, 1.0, prop=prop, seed=seed, dim=dim, version=version)
                    means.append(w.mean())
                    below.append((w < 0).mean())
                    sds.append(w.std())
                    flats.append((np.abs(np.diff(w)) < 0.02 * freq / fps).mean())
    return {k: np.array(v) for k, v in (("mean", means), ("below", below), ("flat", flats), ("sd", sds))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args()
    res = {}
    for v in VERSIONS:
        print("%s noise: computing 510 settings ..." % v, flush=True)
        res[v] = survey(v)
    print()
    for v in VERSIONS:
        s = res[v]
        print("%s: %d settings | mean %+.3f (median %+.3f), settings with a negative mean %.0f %% | time below 0 %.0f %% | "
              "SD %.3f | flat steps %.1f %% (median setting %.1f %%)" % (
                  v, len(s["mean"]), s["mean"].mean(), np.median(s["mean"]), 100 * (s["mean"] < 0).mean(), 100 * s["below"].mean(),
                  s["sd"].mean(), 100 * s["flat"].mean(), 100 * np.median(s["flat"])))
    rnd = {}
    P = np.random.default_rng(1).uniform(-50, 50, (3, 200000))
    for v in VERSIONS:
        z = noise3(*P, version=v)
        rnd[v] = float(z.mean())
        print("%s at random points: mean %+.4f, below 0 %.1f %%, SD %.3f" % (v, z.mean(), 100 * (z < 0).mean(), z.std()))
    a, b = res["2014"], res["2026"]
    print("\nThe 2014 wiggle: mean %+.3f against %+.3f (2026); its spread (SD) is %.0f %% smaller; flat steps %.1f %% against %.1f %%."
          % (a["mean"].mean(), b["mean"].mean(), 100 * (1 - a["sd"].mean() / b["sd"].mean()), 100 * a["flat"].mean(), 100 * b["flat"].mean()))
    print("At random points neither noise is biased, so the bias comes with the points that wiggle() uses.")
    ok = (a["mean"].mean() < -0.03 and (a["mean"] < 0).mean() > 0.60 and abs(b["mean"].mean()) < 0.01
          and abs(rnd["2014"]) < 0.005 and abs(rnd["2026"]) < 0.005)
    print("%s: the rebuilt 2014 wiggle() is biased toward negative values (mean %+.3f, %.0f %% of the settings negative), the 2026 one"
          " is not (%+.3f), and neither noise is biased at random points" % (
              "PASS" if ok else "FAIL", a["mean"].mean(), 100 * (a["mean"] < 0).mean(), b["mean"].mean()))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
