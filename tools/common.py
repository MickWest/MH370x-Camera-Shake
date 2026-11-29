"""Shared helpers: the video, the measured shake, and the small statistics that the tools use."""
import os
import csv
import hashlib
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VIDEO = os.path.join(ROOT, "videos", "drone.mp4")
MEASURED = os.path.join(ROOT, "data", "measured_shake.csv")
DRONE_SHA256 = "f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251"

FPS = 24000 / 1001.0           # frame rate of the After Effects timeline that fits ("23.976"). After Effects itself
                               # uses 1 / 23.976 s for a frame; the two differ by 1 part in a million (docs/ALGORITHM.md)
START = 36                     # the first video frame is this frame of the timeline
SETTINGS = {                   # the two expressions that fit
    "up-down": dict(freq=12.0, seed=1, prop=10),         # wiggle(12, ...) on X Rotation, seed 1 = layer 2
    "left-right": dict(freq=13.0, seed=2, prop=11),      # wiggle(13, ...) on Y Rotation, seed 2 = layer 3
}


def check_video(path):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h == DRONE_SHA256:
        print("input %s: SHA-256 matches the archived drone video" % os.path.basename(path))
    else:
        print("input %s: SHA-256 %s is NOT the copy that the results were measured on; the numbers may differ" % (os.path.basename(path), h))
    return h


def decode_luma(path, count):
    """Yield (index, Y) for frames 0..count-1 in order. Y is the brightness plane, 8 bit, as stored in the file."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip().split(",")
    w, h = int(out[0]), int(out[1])
    size = w * h + 2 * (w // 2) * (h // 2)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-fps_mode", "passthrough", "-f", "rawvideo",
                          "-pix_fmt", "yuv420p", "-frames:v", str(count), "-"], stdout=subprocess.PIPE)
    try:
        for i in range(count):
            buf = p.stdout.read(size)
            if len(buf) < size:
                break
            yield i, np.frombuffer(buf, np.uint8, w * h).reshape(h, w)
    finally:
        p.stdout.close()
        p.wait()


def read_measured(path=None):
    """The measured shake: dict of arrays (frame, wing_y, wing_slope, nose_x, nose_x_robust)."""
    with open(path or MEASURED, newline="") as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def flat(v, degree=2):
    """Take a slow drift (a parabola) out of a series. wiggle() makes no drift; the picture has one."""
    k = np.arange(len(v), dtype=float)
    return v - np.polyval(np.polyfit(k, v, degree), k)


def corr(a, b):
    a, b = np.asarray(a, float) - np.mean(a), np.asarray(b, float) - np.mean(b)
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))
