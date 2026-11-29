"""Measure the camera shake in the first 10 seconds of the drone video (frames 0 to 239).

In those frames the drone's own wing and nose are in the picture: bright shapes against a dark sky. The place of an
edge can be read to a small part of a pixel in each frame:

  up-down     the lower edge of the wing. For every 8th column from 200 to 1092: the row where the brightness
              falls through the middle level between wing and sky. A straight line through those 113 rows gives
              the edge height at the middle of the picture (column 640).
  left-right  the edge of the nose. For every 8th row from 300 to 592: the column where the brightness falls
              through the middle level between nose and sky. The mean of those 38 columns is the edge place.
              (A second value, "robust", is the median over the rows of each row's shift from its own usual
              place; it ignores a few rows where something else crosses the edge.)

No model is used here: this is only a measurement. The result is a table of 240 rows.

  python3 tools/measure_shake.py                          # reads videos/drone.mp4, writes out/measured_shake.csv,
                                                          # and compares it with data/measured_shake.csv
  python3 tools/measure_shake.py --video <file> --out <file.csv> --frames 240
"""
import os
import sys
import csv
import argparse
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

COLS = np.arange(200, 1100, 8)     # wing: columns
ROWS = np.arange(300, 600, 8)      # nose: rows


def crossing(profile, level):
    """Place, to a part of a pixel, where a profile first falls through `level` (from the bright side)."""
    p = profile - level
    s = np.nonzero((p[:-1] > 0) & (p[1:] <= 0))[0]
    if len(s) == 0:
        return np.nan
    k = s[0]
    return k + p[k] / (p[k] - p[k + 1])


def blur1(z):
    """Gaussian blur with a standard deviation of 1 px (9 taps), for the nose edge."""
    x = np.arange(-4, 5)
    k = np.exp(-x * x / 2.0)
    k /= k.sum()
    zp = np.pad(z, ((4, 4), (0, 0)), mode="reflect")
    z = sum(k[i] * zp[i:i + z.shape[0]] for i in range(9))
    zp = np.pad(z, ((0, 0), (4, 4)), mode="reflect")
    return sum(k[i] * zp[:, i:i + z.shape[1]] for i in range(9))


def measure(video, frames):
    rows, edges = [], []
    for i, Y in common.decode_luma(video, frames):
        z = Y.astype(np.float64)
        top, sky = float(np.median(z[14:30, 300:1000])), float(np.median(z[180:240, 500:1000]))
        ye = np.array([crossing(z[10:230, c], sky + 0.5 * (top - sky)) + 10 for c in COLS])
        ok = np.isfinite(ye)
        slope, height = np.polyfit(COLS[ok] - 640.0, ye[ok], 1)
        zb = blur1(z)
        topb, skyb = float(np.median(zb[14:30, 300:1000])), float(np.median(zb[180:240, 500:1000]))
        nose = float(np.median(zb[380:480, 170:200]))
        xe = np.array([crossing(zb[r, 165:520], 0.5 * (nose + skyb)) + 165 for r in ROWS])
        rows.append([i, height, slope, float(np.nanmean(xe))])
        edges.append(xe)
        if i % 40 == 0:
            print("frame %3d: wing level %.0f, sky level %.0f, wing edge at row %.2f, nose edge at column %.2f" % (i, top, sky, height, rows[-1][3]), flush=True)
    edges = np.array(edges)
    robust = np.nanmedian(edges - np.nanmedian(edges, 0), 1) + np.nanmean(np.nanmedian(edges, 0))
    return [r + [float(q)] for r, q in zip(rows, robust)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", default=common.VIDEO)
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "measured_shake.csv"))
    ap.add_argument("--frames", type=int, default=240)
    a = ap.parse_args()
    common.check_video(a.video)
    rows = measure(a.video, a.frames)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["frame", "wing_y", "wing_slope", "nose_x", "nose_x_robust"])
        for r in rows:
            w.writerow([r[0]] + ["%.4f" % r[1], "%.6f" % r[2], "%.4f" % r[3], "%.4f" % r[4]])
    A = np.array(rows)
    wy, nx = A[:, 1], A[:, 3]
    print("\n%d frames measured -> %s" % (len(A), a.out))
    print("up-down (wing edge):    SD %.3f px; odd frames minus even frames %+.3f px" % (wy.std(), wy[1::2].mean() - wy[0::2].mean()))
    print("left-right (nose edge): SD %.3f px; odd frames minus even frames %+.3f px" % (nx.std(), nx[1::2].mean() - nx[0::2].mean()))
    if os.path.exists(common.MEASURED) and a.frames == 240:
        ref = common.read_measured()
        d = [float(np.abs(A[:, k] - ref[name]).max()) for k, name in ((1, "wing_y"), (3, "nose_x"), (4, "nose_x_robust"))]
        ok = max(d) <= 0.02
        print("largest difference from data/measured_shake.csv: wing %.4f px, nose %.4f px, nose robust %.4f px" % tuple(d))
        print("measurement %s" % ("PASS (the same as the table in data/ to 0.02 px)" if ok else "DIFFERENT from the table in data/"))
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
