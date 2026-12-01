"""Independent edge-gradient tracking of the first 240 video frames.

No upstream motion table or measurement code is imported. Regions were selected
from frame zero before running any fit. Coordinates are full decoded pixels.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WING_COLUMNS = np.arange(280, 1026, 5)
NOSE_ROWS = np.arange(300, 516, 5)


def peak_edges(profiles: np.ndarray, first: int) -> np.ndarray:
    """Locate a falling edge by a parabolic fit to its smoothed gradient peak."""
    gradient = -np.gradient(gaussian_filter1d(profiles.astype(float), 1.2, axis=0), axis=0)
    peaks = gradient[2:-2].argmax(axis=0) + 2
    cols = np.arange(len(peaks))
    left, mid, right = (gradient[peaks + k, cols] for k in (-1, 0, 1))
    denom = left - 2 * mid + right
    delta = np.divide(0.5 * (left - right), denom, out=np.zeros_like(mid), where=denom != 0)
    return first + peaks + np.clip(delta, -0.5, 0.5)


def edge_locations(gray: np.ndarray) -> tuple[float, np.ndarray]:
    wing = peak_edges(gray[25:165, WING_COLUMNS], 25)
    line = np.column_stack([np.ones(len(wing)), WING_COLUMNS - 640])
    use = np.ones(len(wing), dtype=bool)
    for _ in range(3):
        coefficients = np.linalg.lstsq(line[use], wing[use], rcond=None)[0]
        residual = wing - line @ coefficients
        use = np.abs(residual - np.median(residual)) < max(0.75, 4 * np.median(np.abs(residual)))
    if use.sum() < len(wing) // 2:
        raise ValueError("Wing edge lost in more than half the fixed columns")
    # Each row of the curved nose is its own reference; do not flatten the shape.
    nose = peak_edges(gray[NOSE_ROWS, 175:350].T, 175)
    return float(coefficients[0]), nose


def measure(video: Path, count: int = 240) -> tuple[np.ndarray, dict]:
    capture = cv2.VideoCapture(str(video))
    if not capture.isOpened():
        raise RuntimeError(f"Cannot decode {video}")
    rows = []
    reference_nose = None
    first_gray = None
    for frame_number in range(count):
        ok, bgr = capture.read()
        if not ok:
            raise RuntimeError(f"Missing frame {frame_number}")
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        if first_gray is None:
            first_gray = gray
        wing, nose = edge_locations(gray)
        if reference_nose is None:
            reference_nose = nose.copy()
        shifts = nose - reference_nose
        rows.append((frame_number, float(np.median(shifts)), wing, float(np.median(np.abs(shifts - np.median(shifts))))))
    metadata = dict(frame_count=int(capture.get(cv2.CAP_PROP_FRAME_COUNT)),
                    decoder_reported_fps=float(capture.get(cv2.CAP_PROP_FPS)),
                    width=int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    height=int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                    note="Nominal timing is tested as a model; decoder average fps is not an AE timeline measurement.")
    capture.release()
    result = np.array(rows)
    result[:, 2] -= result[0, 2]
    metadata["synthetic_control"] = translation_control(first_gray)
    return result, metadata


def translation_control(gray: np.ndarray) -> dict:
    baseline_y, baseline_x = edge_locations(gray)
    controls = []
    for dx, dy in ((0, 0), (0.3, -0.4), (-0.75, 0.6), (1.25, -1.5)):
        moved = cv2.warpAffine(gray.astype(np.float64), np.array([[1., 0., dx], [0., 1., dy]]),
                               (gray.shape[1], gray.shape[0]), flags=cv2.INTER_CUBIC,
                               borderMode=cv2.BORDER_REFLECT)
        y, x = edge_locations(moved)
        # A slanted wing moves slightly in Y when translated in X, and the curved
        # nose does the reverse. Measure and subtract that geometric coupling.
        only_x = cv2.warpAffine(gray.astype(float), np.array([[1., 0., dx], [0., 1., 0.]]),
                               (gray.shape[1], gray.shape[0]), flags=cv2.INTER_CUBIC,
                               borderMode=cv2.BORDER_REFLECT)
        only_y = cv2.warpAffine(gray.astype(float), np.array([[1., 0., 0.], [0., 1., dy]]),
                               (gray.shape[1], gray.shape[0]), flags=cv2.INTER_CUBIC,
                               borderMode=cv2.BORDER_REFLECT)
        y_coupling, _ = edge_locations(only_x)
        _, x_coupling = edge_locations(only_y)
        controls.append(dict(imposed_x=dx, imposed_y=dy,
                             recovered_x=float(np.median(x - x_coupling)),
                             recovered_y=float(y - y_coupling),
                             raw_x=float(np.median(x - baseline_x)), raw_y=float(y - baseline_y)))
    worst = max(max(abs(c["imposed_x"] - c["recovered_x"]),
                    abs(c["imposed_y"] - c["recovered_y"])) for c in controls)
    return dict(tolerance_pixels=0.15, worst_error_pixels=worst,
                passed=bool(worst <= 0.15), trials=controls,
                limitation="Synthetic interpolation controls numerical tracking, not unknown real-video measurement error.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, default=ROOT / "videos/drone.mp4")
    parser.add_argument("--out", type=Path, default=HERE / "results/motion.tsv")
    args = parser.parse_args()
    rows, meta = measure(args.video)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(["frame", "x", "y", "nose_row_mad"])
        writer.writerows(rows)
    meta.update(video_sha256=hashlib.sha256(args.video.read_bytes()).hexdigest(),
                tracker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                frames=len(rows), columns=list(map(int, WING_COLUMNS)), rows=list(map(int, NOSE_ROWS)),
                method="OpenCV BGR-to-gray; falling-gradient peak; quadratic peak interpolation; robust edge aggregation")
    args.out.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("frames", "video_sha256", "synthetic_control")}, indent=2))
    if not meta["synthetic_control"]["passed"]:
        raise SystemExit("Synthetic translation control failed; report result before further fitting")


if __name__ == "__main__":
    main()
