"""Compare the registration of the video's chroma grain with its airframe motion.

Usage: python -B audit/GrainMotion.py --grain-repo ../MH370-Noise-Generator --out /tmp/grain_motion.csv
Requires NumPy and OpenCV, and the sibling public grain repository. Writes only --out.
"""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np


def shift_from_peak(observed, reference):
    # Slide a central template over the observed image. Positive means image-right/down.
    pad = 4
    scores = cv2.matchTemplate(np.ascontiguousarray(observed, dtype=np.float32),
                               np.ascontiguousarray(reference[pad:-pad, pad:-pad], dtype=np.float32),
                               cv2.TM_CCOEFF_NORMED)
    iy, ix = np.unravel_index(scores.argmax(), scores.shape)
    peak = float(scores[iy, ix])
    if min(ix, iy, 2 * pad - ix, 2 * pad - iy) == 0:
        return np.nan, np.nan, peak
    patch = scores[iy - 1:iy + 2, ix - 1:ix + 2].astype(float)
    grad = np.array([(patch[1, 2] - patch[1, 0]) / 2, (patch[2, 1] - patch[0, 1]) / 2])
    dxy = (patch[2, 2] + patch[0, 0] - patch[2, 0] - patch[0, 2]) / 4
    hessian = [[patch[1, 0] + patch[1, 2] - 2 * peak, dxy],
               [dxy, patch[0, 1] + patch[2, 1] - 2 * peak]]
    correction = np.linalg.solve(hessian, -grad)
    return ix - pad + correction[0], iy - pad + correction[1], peak


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grain-repo", type=Path, required=True)
    shake = Path(__file__).resolve().parents[1]
    parser.add_argument("--shake-repo", type=Path, default=shake)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.grain_repo.resolve() / "tools"))
    import drone_test

    cv2.setNumThreads(1)
    edges = np.genfromtxt(args.shake_repo / "data/measured_shake.csv", delimiter=",", names=True)
    # Image-plane proxies, in luma pixels. Remove DC only. Edge slant mixes the axes slightly.
    scene = np.column_stack([edges["nose_x_robust"], edges["wing_y"]])
    scene -= scene.mean(axis=0)
    training = [994, 1026]
    residual = drone_test.residuals(str(args.shake_repo / "videos/drone.mp4"), set(range(240)) | set(training))
    y0, y1 = 100, 300
    x0, x1 = 50, 440

    def prediction(frame):
        channels, margin = drone_test.predicted(frame + 36, 0, (y0, y1), sigma=0.8)
        return channels, margin

    # Learn one stationary filter on the two prescribed late exposures, which share one grain phase.
    def design(frame):
        channels, margin = prediction(frame)
        patches = [component[margin + dy:margin + dy + y1 - y0, margin + x0 + dx:margin + x1 + dx]
                   for component in channels for dy in range(-2, 3) for dx in range(-2, 3)]
        return np.stack(patches, axis=-1).reshape(-1, len(patches))

    a = np.concatenate([design(f) for f in training]).astype(float)
    b = np.concatenate([residual[f][y0:y1, x0:x1].ravel() for f in training])
    kernel = np.linalg.lstsq(a - a.mean(axis=0), b - b.mean(), rcond=None)[0].reshape(3, 5, 5)
    fields = ["frame", "quadrant", "scene_x", "scene_y", "grain_x", "grain_y", "peak",
              "injected_x", "injected_y", "injected_peak", "wrong_peak"]
    records = []
    for f, displacement in enumerate(scene):
        if f % 32 == training[0] % 32:
            continue
        channels, m = prediction(f)
        filtered = sum(cv2.filter2D(channel, -1, k) for channel, k in zip(channels, kernel))
        pred = filtered[m:m + y1 - y0, m + x0:m + x1]
        obs = residual[f][y0:y1, x0:x1]
        tx, ty = displacement / 2  # chroma has half the luma sampling rate on each axis
        shifted = cv2.warpAffine(obs, np.float32([[1, 0, tx], [0, 1, ty]]),
                                 (obs.shape[1], obs.shape[0]), flags=cv2.INTER_CUBIC,
                                 borderMode=cv2.BORDER_REFLECT)
        for quad in range(4):
            x = (quad % 2) * 195
            y = (quad // 2) * 100
            region = np.s_[y:y+100, x:x+195]
            gx, gy, peak = shift_from_peak(obs[region], pred[region])
            ix, iy, ip = shift_from_peak(shifted[region], pred[region])
            _, _, wrong = shift_from_peak(obs[region], np.ascontiguousarray(pred[region][::-1, ::-1]))
            records.append([f, quad, *displacement, gx*2, gy*2, peak, ix*2, iy*2, ip, wrong])
    with args.out.open("x", newline="") as outfile:
        writer = csv.writer(outfile)
        writer.writerow(fields)
        writer.writerows(records)
    rows = np.asarray(records)
    for quad in range(4):
        data = rows[rows[:, 1] == quad]
        valid = np.isfinite(data).all(axis=1)
        data = data[valid]
        movement = data[:, 2:4]
        movement = movement - movement.mean(axis=0)
        shifts = data[:, [4, 5, 7, 8]]
        gains = np.linalg.lstsq(movement, shifts - shifts.mean(axis=0), rcond=None)[0]
        print(f"quadrant {quad}, {len(data)}/{len(valid)} valid; median NCC true/wrong "
              f"{np.median(data[:,6]):.3f}/{np.median(data[:,-1]):.3f}; grain SD x/y "
              f"{np.std(shifts[:,0]):.3f}/{np.std(shifts[:,1]):.3f} luma px; "
              f"own-axis gain x/y {gains[0,0]:.3f}/{gains[1,1]:.3f}; "
              f"gain added by scene-shift injection {gains[0,2]-gains[0,0]:.3f}/{gains[1,3]-gains[1,1]:.3f}")


if __name__ == "__main__":
    main()
