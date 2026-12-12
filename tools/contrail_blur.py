"""The contrails and the airliner of the drone video show ONE camera shake, read at two times in each frame.

docs/CONTRAILS.md explains the method and shows the results. In short: from about frame 480 to frame 920 the
airliner trails two contrails, and the contrails jump up and down against the airliner, by up to 15 px from one
frame to the next. This tool measures that motion and tests one explanation. Both follow the two wiggle()
expressions of this repository. The contrails are drawn where the wiggle is AT each frame time. The airliner is
smeared by motion blur over about the first half of each frame, so it sits where the wiggle is on average in that
half frame: about a quarter of a frame later. The difference of the two readings is the motion of the contrails
against the airliner.

Steps (each writes into --out, default out/contrails):
  track    frames 470-930. The airliner: the largest bright blob (luma), and its step from each frame to the next
           (its picture in one frame is moved until it fits the next; the orbs are masked). The orbs: the small
           bright blobs. The two contrails: in strips of 24 columns behind the airliner, the center of each
           contrail, by a fit of two bell curves to the blue color plane (Cb), where the contrails stand out from
           the sky. As controls, each is also measured in the other plane: the airliner's step in the blue plane,
           the contrails' centers in brightness. -> track.json
  tests    A  each element's own up-down steps against the wiggle read at a free time in the frame; the same with
              each element measured in the other plane, by stretch of the video and by place in the picture
           B  the contrails' steps against the airliner, and the steps computed from the two readings; the size
              taken from one stretch of the video and used on the other
           C  other explanations, and the chance level
           D  the airliner: one late reading, or an average over an exposure? Its start and its length
           E  the orbs: do they move with the airliner or with the contrails?
           F  the width of the contrails against the smear that a blur would give them
           -> results.json (needs track)
  blur     the airliner's picture. Its upper edge: is it wider where the wiggle moves the picture more? And two
           neighboring frames, each blurred with the other's path, must give the same picture. The contrails'
           width, with a known smear planted. -> blur.json (needs tests)
  held     the offsets of tools/stabilize.py, with the wiggle read at other times: a quarter of a frame after the
           frame time (as published; it holds the airliner), at the frame time (it holds the contrails) and halfway.
           Each frame is moved in memory and both elements are tracked again; the same by subtraction with no frame
           moved; a scan of the reading time; the slow drift taken out in other ways; one zoom for all frames; wrong
           offsets. -> held.json (needs track and tests)
  figures  the figures of docs/CONTRAILS.md. -> contrail_*.png (needs tests, blur and held; --figures-out for the
           folder)
  all      track, tests, blur, held, figures

  python3 tools/contrail_blur.py all                 # about 2 minutes on a recent laptop
  python3 tools/contrail_blur.py tests               # seconds, after track
  python3 tools/contrail_blur.py all --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --out out/contrails_cleaned
                                                     # the same on the grain-free copy (docs/CLEAN.md there)

All positions and steps are in px of the 1280 x 720 video. A "frame step" is the change from one frame to the next.
"""
import os
import sys
import csv
import json
import argparse
import subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from ae_wiggle import wiggle  # noqa: E402

F0, F1 = 470, 930                    # the frames that are tracked
X0, X1, Y0, Y1 = 84, 556, 8, 352     # the picture area, in px of the color planes (640 x 360)
BRIGHT = 63.0                        # luma (mean of 2 x 2 px) above this: the airliner or an orb
HOT = 45.0                           # luma above this: too warm to be sky or contrail; masked for the contrails
STRIP = 12                           # width of a strip in px of the color planes (24 px of the video)
CLOCK = 24.0                         # frames a second of the expressions' clock (README, "Which frame rate?")
MAIN = (590, 920)                    # the frames of the main tests
SEGMENTS = (("590-680", 590, 680), ("710-920", 710, 920), ("481-553", 481, 553))
ZOOM_DATA = os.path.join(common.ROOT, "data", "zoom_curve.csv")
HALF = 0.5                           # the exposure of the prediction: the first half of each frame


# ------------------------------------------------------------------------------------------- the wiggles
def w_ud(frames, tau=0.0, shift=0, seed=None, freq=None, version="2014", prop=None):
    """The up-down wiggle (units of the amplitude) at the video frames, read tau frames after each frame time."""
    s = common.SETTINGS["up-down"]
    t = (np.asarray(frames, float) + common.START + shift + tau) / CLOCK
    return wiggle(t, freq or s["freq"], 1.0, prop or s["prop"], s["seed"] if seed is None else seed, 0, version=version)


def w_lr(frames, tau=0.0, shift=0, version="2014"):
    s = common.SETTINGS["left-right"]
    t = (np.asarray(frames, float) + common.START + shift + tau) / CLOCK
    return wiggle(t, s["freq"], 1.0, s["prop"], s["seed"], 0, version=version)


def box(fn, frames, start, length, n=16):
    """The wiggle averaged over an exposure that opens `start` frames after the frame time and lasts `length`."""
    if length <= 0:
        return fn(frames, start)
    return np.mean([fn(frames, start + length * (k + 0.5) / n) for k in range(n)], axis=0)


def zoom_curve():
    with open(ZOOM_DATA, newline="") as f:
        return {int(r["frame"]): float(r["zoom"]) for r in csv.DictReader(f)}


def wide_sizes():
    """px for one unit of each wiggle in the wide shot (zoom 1): 2.426 up-down and -1.630 left-right."""
    import stabilize
    return stabilize.base_sizes()


# ------------------------------------------------------------------------------------------- video
def read_frames(path, f0, f1):
    """Yield (frame, Y, U): luma (720 x 1280) and the blue color plane Cb (360 x 640), as stored in the file."""
    size = 1280 * 720 * 3 // 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf", "select=gte(n\\,%d)" % f0,
                          "-fps_mode", "passthrough", "-frames:v", str(f1 - f0 + 1), "-pix_fmt", "yuv420p",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    try:
        for f in range(f0, f1 + 1):
            b = p.stdout.read(size)
            if len(b) < size:
                return
            a = np.frombuffer(b, np.uint8)
            yield f, a[:1280 * 720].reshape(720, 1280), a[1280 * 720:1280 * 720 + 640 * 360].reshape(360, 640)
    finally:
        p.stdout.close()
        p.wait()


def shift_img(img, dx, dy):
    """img read at (x + dx, y + dy)."""
    import cv2
    m = np.float32([[1, 0, -dx], [0, 1, -dy]])
    return cv2.warpAffine(img, m, (img.shape[1], img.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def dilate(mask, n):
    import cv2
    return cv2.dilate(mask.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3)), iterations=n) > 0


def smooth1(p, sigma):
    k = np.arange(-int(4 * sigma), int(4 * sigma) + 1)
    g = np.exp(-0.5 * (k / sigma) ** 2)
    return np.convolve(np.pad(p, len(k) // 2, mode="edge"), g / g.sum(), mode="valid")


# ------------------------------------------------------------------------------------------- track
def blobs(yb):
    """Bright blobs in the picture area, the largest first. Places in px of the color planes."""
    import cv2
    m = (yb > BRIGHT).astype(np.uint8)
    m[:, :X0] = 0
    m[:, X1:] = 0
    m[:Y0] = 0
    m[Y1:] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for k in range(1, n):
        x, y, w, h, a = (int(v) for v in st[k])
        if a < 12:
            continue
        sel = lab[y:y + h, x:x + w] == k
        wgt = (np.clip(yb[y:y + h, x:x + w], BRIGHT, 255) - BRIGHT + 1.0) * sel
        yy, xx = np.mgrid[y:y + h, x:x + w]
        out.append(dict(k=k, x=x, y=y, w=w, h=h, area=a, cx=float((wgt * xx).sum() / wgt.sum()),
                        cy=float((wgt * yy).sum() / wgt.sum()),
                        edge=bool(x <= X0 + 1 or x + w >= X1 - 1 or y <= Y0 + 1 or y + h >= Y1 - 1)))
    out.sort(key=lambda b: -b["area"])
    return out, lab


def register(a_img, b_img, wgt, init, iters=40):
    """(dx, dy) with b_img(x + dx, y + dy) = a_img(x, y) where wgt is set. Least squares that gives little weight to
    pixels that do not fit (Tukey), so that an orb or the grain does not pull the result. Returns dx, dy, rms."""
    dx, dy = init
    ys, xs = np.nonzero(wgt > 0)
    sl = (slice(max(ys.min() - 2, 0), ys.max() + 3), slice(max(xs.min() - 2, 0), xs.max() + 3))
    a_c, w_c = a_img[sl], wgt[sl]
    rw, r = w_c, np.zeros_like(a_c)
    for _ in range(iters):
        bs = shift_img(b_img, dx, dy)[sl]
        r = bs - a_c
        s = 1.4826 * np.median(np.abs(r[w_c > 0])) + 1.0
        c = 4.685 * s
        rw = np.where(np.abs(r) < c, (1 - (r / c) ** 2) ** 2, 0.0) * w_c
        gy, gx = np.gradient(bs)
        a11, a12, a22 = (rw * gx * gx).sum(), (rw * gx * gy).sum(), (rw * gy * gy).sum()
        b1, b2 = -(rw * gx * r).sum(), -(rw * gy * r).sum()
        det = a11 * a22 - a12 * a12
        if det <= 0:
            break
        ddx, ddy = (a22 * b1 - a12 * b2) / det, (a11 * b2 - a12 * b1) / det
        dx += float(np.clip(ddx, -2, 2))
        dy += float(np.clip(ddy, -2, 2))
        if abs(ddx) < 1e-3 and abs(ddy) < 1e-3:
            break
    return dx, dy, float(np.sqrt((rw * r * r).sum() / max(rw.sum(), 1e-9)))


LO = np.array([0.0, -1.0, 2.0, 0.0, 1.5, 2.0, 0.0, 1.5])
HI = np.array([255.0, 1.0, 120.0, 0.0, 12.0, 120.0, 0.0, 12.0])


def two_bells(y, p, y1, y2, scale=3.0, full=False):
    """Fit two bell curves (Gaussians) and a sloping background to the profile p(y) across the two contrails.
    Least squares with a soft limit on large errors (soft L1, scale 3 levels), by Levenberg-Marquardt.
    Returns (center 1, center 2, height 1, height 2, width 1, width 2, rms) or None. full: also the fitted curve."""
    ok = np.isfinite(p)
    if ok.sum() < 0.8 * len(p):
        return None
    ym = y.mean()
    y, p = y[ok], p[ok]
    lo, hi = LO.copy(), HI.copy()
    lo[3], hi[3], lo[6], hi[6] = y1 - 8, y1 + 8, y2 - 8, y2 + 8
    q = np.array([np.median(p), 0.0, 20.0, y1, 4.0, 20.0, y2, 4.0])

    def res_jac(q):
        d1, d2 = y - q[3], y - q[6]
        e1, e2 = np.exp(-0.5 * (d1 / q[4]) ** 2), np.exp(-0.5 * (d2 / q[7]) ** 2)
        r = q[0] + q[1] * (y - ym) + q[2] * e1 + q[5] * e2 - p
        j = np.stack([np.ones_like(y), y - ym, e1, q[2] * e1 * d1 / q[4] ** 2, q[2] * e1 * d1 ** 2 / q[4] ** 3,
                      e2, q[5] * e2 * d2 / q[7] ** 2, q[5] * e2 * d2 ** 2 / q[7] ** 3], 1)
        return r, j

    def cost(r):
        return float((np.sqrt(1 + (r / scale) ** 2) - 1).sum())

    r, j = res_jac(q)
    c, lam = cost(r), 1e-2
    for _ in range(80):
        w = 1 / np.sqrt(1 + (r / scale) ** 2)
        a = j.T @ (j * w[:, None])
        g = j.T @ (w * r)
        try:
            step = np.linalg.solve(a + lam * (np.diag(np.diag(a)) + 1e-9 * np.eye(8)), -g)
        except np.linalg.LinAlgError:
            lam *= 10
            continue
        qn = np.clip(q + step, lo, hi)
        rn, jn = res_jac(qn)
        cn = cost(rn)
        if cn < c:
            small = c - cn < 1e-10 * max(c, 1.0) or np.abs(qn - q).max() < 1e-5
            q, r, j, c, lam = qn, rn, jn, cn, max(lam / 4, 1e-9)
            if small:
                break
        else:
            lam *= 5
            if lam > 1e9:
                break
    fit = (q[3], q[6], q[2], q[5], q[4], q[7], float(np.sqrt(np.mean(r * r))))
    return fit + ((y, r + p),) if full else fit


def contrail_strips(u, hot, xr, yb):
    """The centers of the two contrails in strips of STRIP columns, from the right edge of the picture to the
    airliner's right edge xr. Places in px of the color planes. yb: the luma at the size of the color planes; it is
    used only to report how faint the contrails are in brightness."""
    tt = np.where(hot, np.nan, u)
    lum = np.where(hot, np.nan, yb)
    y = np.arange(Y0, Y1, dtype=float)
    out, guess = [], None
    for xs in range(X1 - STRIP, xr + 4, -STRIP):
        if 312 <= xs + 6 <= 328:                    # the cross at the center of the screen
            continue
        cols = tt[Y0:Y1, xs:xs + STRIP]
        cnt = np.isfinite(cols).sum(1)
        p = np.where(cnt > 0, np.nansum(cols, 1) / np.maximum(cnt, 1), np.nan)
        if guess is None:
            ps = smooth1(np.where(np.isfinite(p), p, np.nanmedian(p)), 2.0)
            ps = ps - np.median(ps)
            k1 = int(np.argmax(ps))
            ps2 = ps.copy()
            ps2[max(0, k1 - 12):k1 + 13] = -1e9
            k2 = int(np.argmax(ps2))
            if ps[k1] < 8 or ps[k2] < 8 or abs(k1 - k2) > 45:
                continue
            guess = sorted((y[k1], y[k2]))
        lo, hi = max(int(guess[0] - 22), Y0), min(int(guess[1] + 22), Y1)
        fit = two_bells(y[lo - Y0:hi - Y0], p[lo - Y0:hi - Y0], guess[0], guess[1])
        if fit is None:
            continue
        c1, c2, a1, a2, s1, s2, rms = fit
        # the levels on the contrails and beside them (more than 3 widths from both centers), blue plane and luma
        on = (np.abs(y - c1) < 1.5) | (np.abs(y - c2) < 1.5)
        off = (np.abs(y - c1) > 3 * s1) & (np.abs(y - c2) > 3 * s2) & (y >= lo) & (y < hi)
        lcols = lum[Y0:Y1, xs:xs + STRIP]
        lrow = np.where(cnt > 0, np.nansum(lcols, 1) / np.maximum(cnt, 1), np.nan)
        lev = [float(np.nanmean(v[m])) if np.isfinite(v[m]).any() else float("nan") for v in (p, lrow) for m in (on, off)]
        q = dict(x=2 * (xs + 5.5), yu=2 * c1, yl=2 * c2, au=a1, al=a2, su=2 * s1, sl=2 * s2, rms=rms,
                 u_on=lev[0], u_off=lev[1], y_on=lev[2], y_off=lev[3])
        # a control: the same two contrails in brightness, where they are faint. The fit starts at the centers of
        # the blue plane and is free to move 16 px from them
        fy = two_bells(y[lo - Y0:hi - Y0], lrow[lo - Y0:hi - Y0], c1, c2, scale=1.0)
        if fy is not None:
            q.update(yu_y=2 * fy[0], yl_y=2 * fy[1], au_y=fy[2], al_y=fy[3], rms_y=fy[6])
        out.append(q)
        guess = [c1, c2]
    return out


def track_frames(frames, quiet=False):
    """The airliner, the orbs and the contrails in each frame of `frames`, which yields (frame, Y, U)."""
    import cv2
    cv2.setNumThreads(2)
    rec, prev = [], None
    yy, xx = np.mgrid[0:360, 0:640]
    for f, y_full, u in frames:
        yb = cv2.resize(y_full.astype(np.float32), (640, 360), interpolation=cv2.INTER_AREA)
        bl, lab = blobs(yb)
        r = dict(frame=f, plane=None, orbs=[], strips=[])
        if not bl or bl[0]["area"] < 250:
            rec.append(r)
            prev = None
            continue
        pl = bl[0]
        orbs = [b for b in bl[1:] if 20 <= b["area"] <= 400 and 0.5 < b["w"] / b["h"] < 2.0]
        # the airliner's step from the frame before: its picture there, moved until it fits this frame
        img = cv2.GaussianBlur(np.clip(yb, 32.0, 105.0), (0, 0), 0.7)
        imu = cv2.GaussianBlur(u.astype(np.float32), (0, 0), 0.7)
        cur = dict(img=img, imu=imu, mask=lab == pl["k"], pl=pl, orbs=orbs)
        if prev is not None:
            wgt = dilate(prev["mask"], 5).astype(np.float32)
            init = (pl["cx"] - prev["pl"]["cx"], pl["cy"] - prev["pl"]["cy"])
            for o in prev["orbs"]:
                wgt[(xx - o["cx"]) ** 2 + (yy - o["cy"]) ** 2 < 14 ** 2] = 0
            for o in orbs:
                wgt[(xx - (o["cx"] - init[0])) ** 2 + (yy - (o["cy"] - init[1])) ** 2 < 14 ** 2] = 0
            if wgt.sum() > 50:
                dx, dy, rms = register(prev["img"], img, wgt, init)
                r["reg"] = dict(dx=2 * dx, dy=2 * dy, rms=rms)
                # a control: the same step in the blue color plane, where the airliner is dark with a light rim.
                # The rear fifth of the airliner is left out, because the contrails begin there
                wu = wgt.copy()
                wu[:, int(prev["pl"]["x"] + 0.8 * prev["pl"]["w"]):] = 0
                if wu.sum() > 50:
                    dx, dy, rms = register(prev["imu"], imu, wu, init)
                    r["reg_u"] = dict(dx=2 * dx, dy=2 * dy, rms=rms)
        prev = cur
        r["strips"] = contrail_strips(u.astype(np.float32), dilate(yb > HOT, 4), pl["x"] + pl["w"], yb)
        scale = lambda b: dict(x=2 * b["x"], y=2 * b["y"], w=2 * b["w"], h=2 * b["h"], area=4 * b["area"],
                               cx=2 * b["cx"], cy=2 * b["cy"], edge=b["edge"])
        r["plane"], r["orbs"] = scale(pl), [scale(o) for o in orbs]
        rec.append(r)
        if f % 50 == 0 and not quiet:
            print("track: frame %d: airliner at (%.0f, %.0f), %d orbs, %d strips of the contrails" % (
                f, r["plane"]["cx"], r["plane"]["cy"], len(orbs), len(r["strips"])), flush=True)

    def rnd(o):
        if isinstance(o, float):
            return round(o, 3)
        if isinstance(o, dict):
            return {k: rnd(v) for k, v in o.items()}
        if isinstance(o, list):
            return [rnd(v) for v in o]
        return o
    return rnd(rec)


def step_track(out, video):
    rec = track_frames(read_frames(video, F0, F1))
    json.dump(dict(video=os.path.basename(video), frames=rec), open(os.path.join(out, "track.json"), "w"))
    n_p = sum(1 for r in rec if r["plane"])
    n_s = sum(1 for r in rec if len(r["strips"]) >= 4)
    print("track: frames %d-%d: airliner found in %d, contrails (4 strips or more) in %d" % (F0, F1, n_p, n_s))
    st = [q for r in rec for q in good_strips(r).values()]
    med = lambda k: float(np.nanmedian([q[k] for q in st]))
    print("track: how the contrails stand out, median of %d strips, levels of 0-255: in the blue color plane %.0f on "
          "a contrail against %.0f beside it; in brightness %.1f against %.1f" % (
              len(st), med("u_on"), med("u_off"), med("y_on"), med("y_off")))


# ------------------------------------------------------------------------------------------- series
def rmean(v, k=4.0):
    """A mean that leaves out values far from the median."""
    v = np.asarray(v, float)
    for _ in range(4):
        med = np.median(v)
        mad = 1.4826 * np.median(np.abs(v - med)) + 1e-6
        keep = np.abs(v - med) < k * mad
        if keep.sum() < 3 or keep.all():
            break
        v = v[keep]
    return float(v.mean())


def good_strips(r):
    return {s["x"]: s for s in r["strips"] if s["au"] > 6 and s["al"] > 6 and s["rms"] < 3.0}


def good_strips_y(r):
    """The strips whose two contrails were also found in brightness."""
    return {x: s for x, s in good_strips(r).items()
            if s.get("au_y", 0) > 2.2 and s.get("al_y", 0) > 2.2 and s.get("rms_y", 9) < 1.5}


def orb_near(r, d=44):
    """Is an orb within d px of the airliner's box?"""
    pl = r and r["plane"]
    return bool(pl) and any(pl["x"] - d < o["cx"] < pl["x"] + pl["w"] + d and pl["y"] - d < o["cy"] < pl["y"] + pl["h"] + d
                            for o in r["orbs"])


def orb_merged(byf):
    """The frames in which an orb crosses the airliner. Its blob then joins the airliner's blob, so the orb is not
    in the list of orbs and cannot be masked. Rule: an orb is near the airliner in a frame before and in a frame
    after, at most 12 frames apart, and this frame between them has fewer orbs than both."""
    near = [f for f in sorted(byf) if orb_near(byf[f])]
    out = set()
    for a, b in zip(near[:-1], near[1:]):
        if 1 < b - a <= 12:
            out |= {f for f in range(a + 1, b) if f in byf and len(byf[f]["orbs"]) < min(len(byf[a]["orbs"]), len(byf[b]["orbs"]))}
    return out


class Series:
    """Frame by frame: the airliner's step (pdx, pdy), the contrails' step at fixed columns (tr: the mean of the
    upper and the lower contrail; tdu, tdl), the contrails' slope and width, and the models of the wiggle."""

    def __init__(self, out, d=None):
        d = d or json.load(open(os.path.join(out, "track.json")))
        self.video = d["video"]
        self.rec = rec = d["frames"]
        self.byf = {r["frame"]: r for r in rec}
        n = len(rec)
        self.F = np.array([r["frame"] for r in rec])
        nan = lambda: np.full(n, np.nan)
        self.pdx, self.pdy, self.tdu, self.tdl, self.width = nan(), nan(), nan(), nan(), nan()
        self.pdy_u, self.tr_y, self.tr_near, self.tr_far, self.x_near, self.x_far = nan(), nan(), nan(), nan(), nan(), nan()
        self.merged = orb_merged(self.byf)
        slopes, edge = [], np.zeros(n, bool)
        for i, r in enumerate(rec):
            if r["plane"]:
                edge[i] = r["plane"]["edge"] or r["frame"] in self.merged
            if "reg" in r:
                self.pdx[i], self.pdy[i] = r["reg"]["dx"], r["reg"]["dy"]
            if "reg_u" in r:
                self.pdy_u[i] = r["reg_u"]["dy"]
            st = good_strips(r)
            if len(st) >= 4:
                xs = np.array(sorted(st))
                slopes += [np.polyfit(xs, [st[x]["yu"] for x in xs], 1)[0], np.polyfit(xs, [st[x]["yl"] for x in xs], 1)[0]]
                self.width[i] = np.median([0.5 * (st[x]["su"] + st[x]["sl"]) for x in xs])
            if i > 0:
                sp = good_strips(rec[i - 1])
                com = sorted(set(st) & set(sp))
                if len(com) >= 4:
                    self.tdu[i] = rmean([st[x]["yu"] - sp[x]["yu"] for x in com])
                    self.tdl[i] = rmean([st[x]["yl"] - sp[x]["yl"] for x in com])
                if len(com) >= 9:                  # the third of the strips nearest the airliner, and the farthest
                    k = len(com) // 3
                    both = lambda xs: 0.5 * (rmean([st[x]["yu"] - sp[x]["yu"] for x in xs]) + rmean([st[x]["yl"] - sp[x]["yl"] for x in xs]))
                    self.tr_near[i], self.tr_far[i] = both(com[:k]), both(com[-k:])
                    self.x_near[i], self.x_far[i] = np.mean(com[:k]), np.mean(com[-k:])
                sy, spy = good_strips_y(r), good_strips_y(rec[i - 1])
                com = sorted(set(sy) & set(spy))
                if len(com) >= 4:                  # the contrails in brightness
                    self.tr_y[i] = 0.5 * (rmean([sy[x]["yu_y"] - spy[x]["yu_y"] for x in com])
                                          + rmean([sy[x]["yl_y"] - spy[x]["yl_y"] for x in com]))
        # a step is left out if, in the frame before or in this frame, the airliner is cut by the picture's edge
        # or an orb crosses the airliner
        self.good = ~edge & ~np.roll(edge, 1)
        self.slope = float(np.median(slopes))
        self.tr = 0.5 * (self.tdu + self.tdl)
        # The contrails slope, so a sideways step dx of a contrail changes its height at a fixed column by
        # -slope x dx. If the contrails moved with the airliner, their step at fixed columns would be
        # pdy - slope x pdx. rel is what they do beyond that.
        self.rel = self.tr - (self.pdy - self.slope * self.pdx)
        z = zoom_curve()
        self.z = np.array([z.get(int(f), np.nan) for f in self.F])
        self.zp = np.array([z.get(int(f) - 1, np.nan) for f in self.F])
        self.ay, self.ax = wide_sizes()

    def step(self, fn, start=0.0, length=0.0):
        """The step of zoom x wiggle from the frame before to each frame, in units of the wide shot's wiggle."""
        return self.z * box(fn, self.F, start, length) - self.zp * box(fn, self.F - 1, start, length)

    def mask(self, a, b, *ys):
        m = (self.F >= a) & (self.F <= b) & self.good
        for y in ys:
            m &= np.isfinite(y)
        for y in ys:
            med = np.median(y[m])
            mad = 1.4826 * np.median(np.abs(y[m] - med))
            m &= np.abs(y - med) < 6 * max(mad, 0.5)
        return m


def blocks(idx, rng, n=12):
    """A bootstrap sample of frame steps, drawn in blocks of n neighbors."""
    st = rng.integers(0, len(idx) - n + 1, len(idx) // n)
    return np.concatenate([idx[s:s + n] for s in st])


def explained(y, p):
    """The share of the mean square of y that the prediction p removes. Nothing is fitted: no size, no offset."""
    return 1 - float(((y - p) ** 2).mean() / (y ** 2).mean())


class Averages:
    """The frame steps of a wiggle that is averaged over an exposure, for any start and length that are multiples
    of H frames. A table of the wiggle at steps of H is summed, so that a fine grid of exposures costs little."""
    H = 0.005

    def __init__(self, s, fn, t0=-0.30, t1=1.30):
        assert np.all(np.diff(s.F) == 1), "the tracked frames must follow each other"
        self.s, self.fn, self.t0 = s, fn, t0
        fr = np.concatenate([[s.F[0] - 1], s.F]).astype(float)
        w = np.stack([fn(fr, t0 + self.H * (k + 0.5)) for k in range(int(round((t1 - t0) / self.H)))], 1)
        self.c = np.concatenate([np.zeros((len(fr), 1)), np.cumsum(w, 1)], 1)

    def step(self, start, length):
        if length <= 0:
            return self.s.step(self.fn, start)
        i0, i1 = int(round((start - self.t0) / self.H)), int(round((start + length - self.t0) / self.H))
        m = (self.c[:, i1] - self.c[:, i0]) / (i1 - i0)
        return self.s.z * m[1:] - self.s.zp * m[:-1]


# ------------------------------------------------------------------------------------------- tests
def step_tests(out, boot=300):
    s = Series(out)
    F, res = s.F, dict(video=s.video)
    m = s.mask(MAIN[0], MAIN[1], s.rel, s.pdy, s.pdx, s.tr)
    idx = np.nonzero(m)[0]
    rng = np.random.default_rng(7)
    print("tests: %s; sizes of the wide shot %.3f px (up-down) and %.3f px (left-right) for one unit of each wiggle" % (
        s.video, s.ay, s.ax))
    print("tests: frames %d-%d: %d frame steps with the airliner whole and both contrails measured; the contrails "
          "slope by %+.4f px a px" % (MAIN[0], MAIN[1], len(idx), s.slope))

    def runs(mm):
        """The frames of the steps in mm, as ranges: "590-675, 711-790"."""
        fr, out_ = F[mm], []
        for f in fr:
            if out_ and f == out_[-1][1] + 1:
                out_[-1][1] = int(f)
            else:
                out_.append([int(f), int(f)])
        return ", ".join("%d-%d" % (a_, b_) if b_ > a_ else "%d" % a_ for a_, b_ in out_)
    early = s.mask(SEGMENTS[2][1], SEGMENTS[2][2], s.rel, s.tr)
    res["frames"] = dict(main=runs(m), early=runs(early), zoom_low=float(s.z[idx].min()), zoom_high=float(s.z[idx].max()),
                         zoom_median=float(np.median(s.z[idx])))
    print("tests: these steps end in frames %s; the %d steps of frames %s end in frames %s" % (
        res["frames"]["main"], early.sum(), SEGMENTS[2][0], res["frames"]["early"]))

    # ---- A. each element's own up-down steps, against the wiggle read tau frames after the frame time
    taus = np.round(np.arange(-0.6, 0.8001, 0.01), 3)
    my = {t: s.step(w_ud, t) for t in taus}
    mx = {t: s.step(w_lr, t) for t in taus}
    ones = np.ones(len(F))

    def fit_tau(y, ii, lr, my=my, mx=mx):
        """The reading time that fits y best. Fitted at each time: a size, a constant and (lr) a share of the
        left-right wiggle. The times are a grid of 0.01 frame; then a parabola through the lowest point and its two
        neighbors gives the time between grid points. Returns (error, grid time, fitted values, time)."""
        sse, cs = [], []
        for t in taus:
            a = np.column_stack(([my[t][ii], mx[t][ii]] if lr else [my[t][ii]]) + [ones[ii]])
            c = np.linalg.lstsq(a, y[ii], rcond=None)[0]
            sse.append(float(((y[ii] - a @ c) ** 2).sum()))
            cs.append(c)
        k = int(np.argmin(sse))
        t = float(taus[k])
        if 0 < k < len(taus) - 1 and sse[k - 1] - 2 * sse[k] + sse[k + 1] > 0:
            t += 0.5 * 0.01 * (sse[k - 1] - sse[k + 1]) / (sse[k - 1] - 2 * sse[k] + sse[k + 1])
        return sse[k], taus[k], cs[k], t

    def r2_at(y, t, lr):
        a = np.column_stack(([my[t][idx], mx[t][idx]] if lr else [my[t][idx]]) + [ones[idx]])
        c = np.linalg.lstsq(a, y[idx], rcond=None)[0]
        return 1 - float((y[idx] - a @ c).var() / y[idx].var())

    fa, ft = fit_tau(s.pdy, idx, False), fit_tau(s.tr, idx, True)
    bs = []
    for _ in range(boot):
        ii = blocks(idx, rng)
        b1, b2 = fit_tau(s.pdy, ii, False), fit_tau(s.tr, ii, True)
        bs.append((b1[3], b1[2][0], b2[3], b2[2][0], b2[2][1], b1[2][0] / b2[2][0], b1[3] - b2[3]))
    bs = np.array(bs).std(0)
    a0 = float(ft[2][0])                 # the size of the shake that the contrails show, px for one unit, zoom 1
    a0x = s.ax * a0 / s.ay
    zf = res["frames"]
    print("tests: the zoom in these steps is %.1f to %.1f times the wide shot (median %.1f), so one unit of the up-down "
          "wiggle moves the picture by %.0f to %.0f px (median %.0f px)" % (
              zf["zoom_low"], zf["zoom_high"], zf["zoom_median"], a0 * zf["zoom_low"], a0 * zf["zoom_high"], a0 * zf["zoom_median"]))
    noise = float((s.tdu - s.tdl)[idx].std())
    res["A"] = dict(steps=len(idx), slope=s.slope, grid=0.01, noise=dict(upper_minus_lower_sd=noise, mean_sd=noise / 2),
                    difference=float(fa[3] - ft[3]), difference_sd=float(bs[6]),
                    airliner=dict(tau=float(fa[3]), tau_grid=float(fa[1]), tau_sd=float(bs[0]), size=float(fa[2][0]), size_sd=float(bs[1]),
                                  r2=r2_at(s.pdy, fa[1], False), r2_at_0=r2_at(s.pdy, 0.0, False)),
                    contrails=dict(tau=float(ft[3]), tau_grid=float(ft[1]), tau_sd=float(bs[2]), size=a0, size_sd=float(bs[3]),
                                   leftright=float(ft[2][1]), leftright_sd=float(bs[4]), leftright_expected=-s.slope * a0x,
                                   r2=r2_at(s.tr, ft[1], True), r2_at_quarter=r2_at(s.tr, 0.25, True)),
                    ratio=float(fa[2][0] / a0), ratio_sd=float(bs[5]),
                    curve=dict(tau=[float(t) for t in taus], airliner=[r2_at(s.pdy, t, False) for t in taus],
                               contrails=[r2_at(s.tr, t, True) for t in taus]))
    ra = res["A"]
    print("\nA. Each element's own up-down steps against the up-down wiggle, read at a free time in the frame. Fitted for "
          "each: the time (grid of 0.01 frame, then a parabola through the lowest point), a size and a constant; for "
          "the contrails also a share of the left-right wiggle. +-: the steps drawn again %d times, in blocks of 12" % boot)
    print("   airliner:  read %+.3f +- %.3f frame after the frame time; size %.3f +- %.3f px; explains %.1f %% of its "
          "steps (read at the frame time: %.1f %%)" % (ra["airliner"]["tau"], ra["airliner"]["tau_sd"], ra["airliner"]["size"],
                                                        ra["airliner"]["size_sd"], 100 * ra["airliner"]["r2"], 100 * ra["airliner"]["r2_at_0"]))
    print("   contrails: read %+.3f +- %.3f frame after the frame time; size %.3f +- %.3f px; explains %.1f %% of their "
          "steps (read a quarter frame late: %.1f %%)" % (ra["contrails"]["tau"], ra["contrails"]["tau_sd"], a0, ra["contrails"]["size_sd"],
                                                          100 * ra["contrails"]["r2"], 100 * ra["contrails"]["r2_at_quarter"]))
    print("   contrails: share of the left-right wiggle in their up-down steps %+.3f +- %.3f px (expected from their "
          "slope: %+.3f)" % (ra["contrails"]["leftright"], ra["contrails"]["leftright_sd"], ra["contrails"]["leftright_expected"]))
    print("   the airliner's reading time minus the contrails': %+.3f +- %.3f frame" % (ra["difference"], ra["difference_sd"]))
    print("   size of the airliner's shake against the contrails': %.3f +- %.3f" % (ra["ratio"], ra["ratio_sd"]))
    print("   the contrail measure's own noise: the upper contrail's step minus the lower one's has an SD of %.2f px, so "
          "their mean is uncertain by about %.2f px" % (noise, noise / 2))
    res["A"]["ratio_of_exposure"] = {}
    for length in (0.25, 0.375, 0.5, 0.625, 0.75, 1.0):
        b, p = s.step(w_ud, 0.25 - length / 2, length)[idx], s.step(w_ud, 0.25)[idx]
        res["A"]["ratio_of_exposure"]["%.3f" % length] = float((b * p).sum() / (p * p).sum())
    print("   an average over an exposure centered a quarter frame late gives steps of this size against one reading: "
          + ", ".join("%s frame %.3f" % (k, v) for k, v in res["A"]["ratio_of_exposure"].items()))

    # ---- A, controls: is a reading time a property of the element, or of how and where it was measured?
    def timed(y, ii, lr, n=100, **kw):
        f_ = fit_tau(y, ii, lr, **kw)
        b = np.array([(g[3], g[2][0]) for g in (fit_tau(y, blocks(ii, rng), lr, **kw) for _ in range(n))])
        return dict(steps=len(ii), tau=float(f_[3]), tau_sd=float(b[:, 0].std()), size=float(f_[2][0]), size_sd=float(b[:, 1].std()))

    def agree(y, ref):
        """The steps of idx where y is measured and is not far from the main measure ref."""
        ii = idx[np.isfinite(y[idx])]
        d = y[ii] - ref[ii]
        return ii[np.abs(d - np.median(d)) < 6 * max(1.4826 * np.median(np.abs(d - np.median(d))), 0.5)]

    ctl = res["A"]["controls"] = {}
    iu, iy = agree(s.pdy_u, s.pdy), agree(s.tr_y, s.tr)
    ctl["airliner, blue plane"] = timed(s.pdy_u, iu, False)
    ctl["contrails, brightness"] = timed(s.tr_y, iy, True)
    ctl["contrails, blue plane, the same steps"] = timed(s.tr, iy, True)
    ctl["airliner, the same steps"] = timed(s.pdy, iy, False)
    bb = []
    for _ in range(boot):
        ii = blocks(iy, rng)
        sy_, sb_, sa_ = (fit_tau(v, ii, lr)[2][0] for v, lr in ((s.tr_y, True), (s.tr, True), (s.pdy, False)))
        bb.append((sy_ / sb_, sa_ / sy_))
    bb = np.array(bb)
    cy, cb_, ca = ctl["contrails, brightness"], ctl["contrails, blue plane, the same steps"], ctl["airliner, the same steps"]
    ctl["planes"] = dict(brightness_over_blue=cy["size"] / cb_["size"], brightness_over_blue_sd=float(bb[:, 0].std()),
                         ratio_brightness=ca["size"] / cy["size"], ratio_brightness_sd=float(bb[:, 1].std()),
                         step_difference_sd=float((s.tr_y - s.tr)[iy].std()))
    for name, a_, b_ in (("590-680", 590, 680), ("710-800", 710, 800), ("840-920", 840, 920)):
        ii = idx[(F[idx] >= a_) & (F[idx] <= b_)]
        ctl["airliner, frames " + name] = timed(s.pdy, ii, False)
        ctl["contrails, frames " + name] = timed(s.tr, ii, True)
    for name, y_, x_ in (("nearest the airliner", s.tr_near, s.x_near), ("farthest from it", s.tr_far, s.x_far)):
        ii = agree(y_, s.tr)
        ctl["contrails, the third of the strips " + name] = dict(timed(y_, ii, True), x=float(np.mean(x_[ii])))
    zc = float(np.round(np.median(s.z[idx])))
    flat = lambda fn: {t: zc * (fn(F, t) - fn(F - 1, t)) for t in taus}
    fy_, fx_ = flat(w_ud), flat(w_lr)
    ctl["airliner, one zoom for all frames"] = dict(timed(s.pdy, idx, False, my=fy_, mx=fx_), zoom=zc)
    ctl["contrails, one zoom for all frames"] = dict(timed(s.tr, idx, True, my=fy_, mx=fx_), zoom=zc)
    row = lambda k: "%+.3f +- %.3f frame, size %.3f +- %.3f px (%d steps)" % (ctl[k]["tau"], ctl[k]["tau_sd"], ctl[k]["size"], ctl[k]["size_sd"], ctl[k]["steps"])
    print("   Controls. Each element measured in the other plane:")
    print("      the airliner's step measured in the blue color plane: read %s" % row("airliner, blue plane"))
    print("      the contrails measured in brightness:                 read %s" % row("contrails, brightness"))
    print("      on those steps, the contrails in the blue plane:      read %s" % row("contrails, blue plane, the same steps"))
    print("      on those steps, the airliner (brightness):            read %s" % row("airliner, the same steps"))
    pl_ = ctl["planes"]
    print("      the contrails' size in brightness against their size in the blue plane: %.3f +- %.3f. With the "
          "brightness size, the airliner's shake is %.3f +- %.3f of the contrails'. The two measures of one step "
          "differ by %.2f px (SD)" % (pl_["brightness_over_blue"], pl_["brightness_over_blue_sd"], pl_["ratio_brightness"],
                                      pl_["ratio_brightness_sd"], pl_["step_difference_sd"]))
    print("   Controls. By stretch of the video:")
    for name in ("590-680", "710-800", "840-920"):
        print("      frames %s: airliner %+.3f +- %.3f frame (%d steps); contrails %+.3f +- %.3f frame" % (
            name, ctl["airliner, frames " + name]["tau"], ctl["airliner, frames " + name]["tau_sd"], ctl["airliner, frames " + name]["steps"],
            ctl["contrails, frames " + name]["tau"], ctl["contrails, frames " + name]["tau_sd"]))
    print("   Controls. By place in the picture: the contrails in the third of the strips nearest the airliner (x about "
          "%.0f px) read %+.3f +- %.3f frame, size %.3f +- %.3f px; in the farthest third (x about %.0f px) %+.3f +- %.3f "
          "frame, size %.3f +- %.3f px. The airliner is at x %.0f to %.0f px in these frames" % tuple(
              [ctl["contrails, the third of the strips nearest the airliner"][k] for k in ("x", "tau", "tau_sd", "size", "size_sd")]
              + [ctl["contrails, the third of the strips farthest from it"][k] for k in ("x", "tau", "tau_sd", "size", "size_sd")]
              + [min(s.byf[int(f)]["plane"]["cx"] for f in F[idx]), max(s.byf[int(f)]["plane"]["cx"] for f in F[idx])]))
    print("   Controls. With one zoom for all frames (%.0f) in place of the zoom of each frame: airliner %+.3f, "
          "contrails %+.3f frame" % (zc, ctl["airliner, one zoom for all frames"]["tau"], ctl["contrails, one zoom for all frames"]["tau"]))

    # ---- B. the contrails against the airliner, and the prediction
    ty, tx = s.step(w_ud), s.step(w_lr)

    def predict(t_start=0.0, a_start=0.0, a_len=HALF, fy=w_ud, fx=w_lr):
        """The contrails read t_start after the frame time, minus the airliner averaged over its exposure."""
        return (a0 * (s.step(fy, t_start) - s.step(fy, a_start, a_len))
                - s.slope * a0x * (s.step(fx, t_start) - s.step(fx, a_start, a_len)))

    pred = predict()
    res["B"] = {}
    print("\nB. The contrails' up-down steps against the airliner. Computed: the wiggle at the frame time minus the "
          "wiggle averaged over the first half of the frame, x the zoom x the contrails' size (A). No size, no time "
          "and no constant is fitted on these steps. Slope: measured against computed, a line through zero")
    slope_of = lambda ii: float((s.rel[ii] * pred[ii]).sum() / (pred[ii] ** 2).sum())
    slope_sd = lambda ii: float(np.std([slope_of(blocks(ii, rng)) for _ in range(boot)]))
    for name, a, b in SEGMENTS:
        mm = s.mask(a, b, s.rel, s.tr)
        if mm.sum() < 10:
            print("   frames %s: %d steps, too few" % (name, mm.sum()))
            continue
        jj = np.nonzero(mm)[0]
        res["B"][name] = dict(steps=int(mm.sum()), sd_measured=float(s.rel[mm].std()), sd_computed=float(pred[mm].std()),
                              slope=slope_of(jj), slope_sd=slope_sd(jj) if len(jj) >= 36 else None,
                              r=common.corr(s.rel[mm], pred[mm]), explained=explained(s.rel[mm], pred[mm]),
                              residual_sd=float(np.sqrt(((s.rel[mm] - pred[mm]) ** 2).mean())),
                              r_upper=common.corr((s.tdu - (s.pdy - s.slope * s.pdx))[mm], pred[mm]),
                              r_lower=common.corr((s.tdl - (s.pdy - s.slope * s.pdx))[mm], pred[mm]))
        v = res["B"][name]
        print("   frames %s: %3d steps; measured SD %.2f px, computed SD %.2f px; r %.3f; %.1f %% explained; what is "
              "left: %.2f px; slope %.3f%s; upper contrail alone r %.3f, lower r %.3f" % (
                  name, v["steps"], v["sd_measured"], v["sd_computed"], v["r"], 100 * v["explained"], v["residual_sd"],
                  v["slope"], " +- %.3f" % v["slope_sd"] if v["slope_sd"] else "", v["r_upper"], v["r_lower"]))
    res["B"]["series"] = dict(frame=[int(f) for f in F], measured=[None if not np.isfinite(v) or not g else float(v) for v, g in zip(s.rel, s.good)],
                              computed=[None if not np.isfinite(v) else float(v) for v in pred])

    big = np.abs(s.rel[idx])
    res["B"]["all"] = dict(steps=len(idx), largest=float(big.max()), rms=float(np.sqrt((big ** 2).mean())),
                           share_above_5=float((big > 5).mean()), slope=slope_of(idx), slope_sd=slope_sd(idx))
    print("   frames %d-%d, all %d steps: %.2f px RMS; the largest is %.1f px; %.0f %% are larger than 5 px; slope "
          "%.3f +- %.3f" % (MAIN[0], MAIN[1], len(idx), res["B"]["all"]["rms"], big.max(), 100 * (big > 5).mean(),
                            res["B"]["all"]["slope"], res["B"]["all"]["slope_sd"]))
    # the contrails' size from one stretch of the video only, used on the other stretch
    seg = {n_: np.nonzero(s.mask(a_, b_, s.rel, s.pdy, s.pdx, s.tr))[0] for n_, a_, b_ in SEGMENTS[:2]}
    res["B"]["holdout"] = {}
    for src, dst in ((SEGMENTS[0][0], SEGMENTS[1][0]), (SEGMENTS[1][0], SEGMENTS[0][0])):
        ii, jj = seg[src], seg[dst]
        size = float(np.linalg.lstsq(np.column_stack([ty[ii], tx[ii], ones[ii]]), s.tr[ii], rcond=None)[0][0])
        p = pred * size / a0
        v = dict(size=size, steps=len(jj), r=common.corr(s.rel[jj], p[jj]), explained=explained(s.rel[jj], p[jj]),
                 residual_sd=float(np.sqrt(((s.rel[jj] - p[jj]) ** 2).mean())))
        res["B"]["holdout"]["%s to %s" % (src, dst)] = v
        print("   the contrails' size from frames %s only (%.3f px), used on frames %s: r %.3f; %.1f %% explained; what "
              "is left: %.2f px" % (src, size, dst, v["r"], 100 * v["explained"], v["residual_sd"]))

    # ---- C. other explanations of the same relative steps
    rel = s.rel
    rows = []

    def show(label, p, fitted=False, key=None):
        """r with the relative steps, and the motion that is left (px). fitted: the candidate has no size of its
        own, so its best size is fitted first, which favors it."""
        r = common.corr(rel[idx], p[idx])
        q = p[idx] * (rel[idx] * p[idx]).sum() / (p[idx] ** 2).sum() if fitted else p[idx]
        left = float(np.sqrt(((rel[idx] - q) ** 2).mean()))
        rows.append(dict(key=key or label, label=label, r=r, left=left, fitted=fitted))
        print("   %-106s r %+.3f   left %5.2f px%s" % (label, r, left, " (its size fitted)" if fitted else ""))

    print("\nC. Other explanations of the relative steps, frames %d-%d (%d steps; their size is %.2f px RMS)" % (
        MAIN[0], MAIN[1], len(idx), np.sqrt((rel[idx] ** 2).mean())))
    show("one shake: contrails at the frame time, airliner averaged over the first half frame", pred, key="two readings")
    show("one shake: contrails at the frame time, airliner read once, a quarter frame late (D gives it its own size)", predict(0.0, 0.25, 0.0), key="quarter")
    show("one shake: contrails at the frame time, airliner averaged over half a frame centered on it", predict(0.0, -0.25, 0.5), key="centered")
    show("one shake: contrails half a frame late, airliner averaged over the first half frame", predict(0.5), key="contrails late")
    show("one shake: contrails one frame early, airliner averaged over the first half frame", predict(-1.0), key="contrails early")
    show("the contrails do not shake at all", -(a0 * s.step(w_ud, 0, HALF) - s.slope * a0x * s.step(w_lr, 0, HALF)), key="no shake")
    show("the same reading for both, the contrails' shake larger or smaller", 0.03 * a0 * s.step(w_ud, 0, HALF), fitted=True, key="size only")
    # second wiggles: the up-down expression (X Rotation, 12 Hz, seed 1, the same start frame) with one thing changed
    for seed in (0, 2, 3, 4, 5):
        show("a second wiggle(12) added to the contrails, seed %d" % seed,
             s.step(lambda fr, tau, seed=seed: w_ud(fr, tau, seed=seed)), fitted=True, key="seed %d" % seed)
    for fq in (10.0, 11.0, 13.0, 14.0, 24.0):
        show("a second wiggle(%g) added to the contrails, seed 1" % fq,
             s.step(lambda fr, tau, fq=fq: w_ud(fr, tau, freq=fq)), fitted=True, key="freq %g" % fq)
    for name, prop in (("Position", 3), ("Scale", 4), ("Rotation", 5), ("Opacity", 6), ("Orientation", 28)):
        show("a second wiggle(12) added to the contrails, seed 1, on the property %s" % name,
             s.step(lambda fr, tau, prop=prop: w_ud(fr, tau, prop=prop)), fitted=True, key="prop %s" % name)
    # the airliner's own measured steps, late or mixed: no wiggle is used
    ac = s.pdy - s.slope * s.pdx
    lag = np.column_stack([np.roll(ac, 1), ac, np.roll(ac, -1)])
    jj = idx[np.isfinite(lag[idx]).all(1)]

    def show_mix(label, cols, key):
        c = np.linalg.lstsq(cols[jj], rel[jj], rcond=None)[0]
        q = cols[jj] @ c
        rows.append(dict(key=key, label=label, r=common.corr(rel[jj], q), left=float(np.sqrt(((rel[jj] - q) ** 2).mean())), fitted=True))
        print("   %-106s r %+.3f   left %5.2f px (%d fitted, %d steps)" % (label, rows[-1]["r"], rows[-1]["left"], cols.shape[1], len(jj)))
    show_mix("no wiggle: the airliner's measured step minus its step of the frame before, x a fitted size", (lag[:, 1] - lag[:, 0])[:, None], "airliner lag")
    show_mix("no wiggle: the best mix of the airliner's measured steps of this frame, the one before and the one after", lag, "airliner mix")
    show("the two readings with the noise table of 2026", predict(fy=lambda fr, tau: w_ud(fr, tau, version="2026"),
                                                                 fx=lambda fr, tau: w_lr(fr, tau, version="2026")), key="2026")
    shifts = list(range(-200, -2)) + list(range(3, 201))
    rs = np.array([common.corr(rel[idx], predict(fy=lambda fr, tau, k=k: w_ud(fr, tau, shift=k),
                                                 fx=lambda fr, tau, k=k: w_lr(fr, tau, shift=k))[idx]) for k in shifts])
    print("   chance level: the two readings at %d other start frames (3 to 200 frames early or late): r from %+.3f to "
          "%+.3f, SD %.3f" % (len(shifts), rs.min(), rs.max(), rs.std()))
    res["C"] = dict(rms=float(np.sqrt((rel[idx] ** 2).mean())), rows=rows, chance=dict(starts=len(shifts), r_min=float(rs.min()), r_max=float(rs.max()), r_sd=float(rs.std())))
    # three of these rows are far from the chance level, because their wiggles are relatives of the shake's own
    fr, sh = np.arange(MAIN[0], MAIN[1] + 1), np.round(np.arange(-3, 3.001, 0.05), 2)
    own = w_ud(fr)
    res["C"]["relatives"] = {}
    for seed in (0, 2, 3):
        rr = [common.corr(own, w_ud(fr + k, seed=seed)) for k in sh]
        k = int(np.argmax(np.abs(rr)))
        res["C"]["relatives"]["seed %d" % seed] = dict(r=float(rr[k]), shift=float(sh[k]))
    r26 = common.corr(own, w_ud(fr, version="2026"))
    res["C"]["relatives"]["2026"] = dict(r=r26)
    rl = res["C"]["relatives"]
    print("   why three rows are far from the chance level: wiggle(12) with seed 0 is close to the shake's own wiggle "
          "(seed 1) when it is moved by %+.2f frames (r %+.2f), and with seed 2 when it is moved by %+.2f frames (r %+.2f); "
          "for seed 3 the best such r is %+.2f. The wiggle with the noise table of 2026 is partly the shake's own "
          "wiggle upside down (r %+.2f at the same time)" % (rl["seed 0"]["shift"], rl["seed 0"]["r"], rl["seed 2"]["shift"],
                                                             rl["seed 2"]["r"], rl["seed 3"]["r"], r26))

    # ---- D. the airliner: one late reading, or an average over an exposure?
    kx = s.slope * a0x / a0                              # the left-right wiggle's share, from the contrails' slope
    av_y, av_x = Averages(s, w_ud), Averages(s, w_lr)
    unit = lambda start, length: av_y.step(start, length) - kx * av_x.step(start, length)
    need = a0 * (ty - kx * tx) - rel                     # what the airliner's part of the relative steps must be
    rms = lambda e: float(np.sqrt((e ** 2).mean()))

    def free(u, ii=idx):
        """The airliner's part u with its own size: (size against the contrails', what is left)."""
        c = float((need[ii] * u[ii]).sum() / (u[ii] ** 2).sum())
        return c / a0, rms(need[ii] - c * u[ii])

    late_t = np.round(np.arange(0.10, 0.4001, 0.01), 3)
    half_t = np.round(np.arange(-0.15, 0.1501, 0.01), 3)
    u_half = unit(0.0, HALF)
    u_late = {t: unit(t, 0.0) for t in late_t}
    u_avg = {t: unit(t, HALF) for t in half_t}
    t_same = min(late_t, key=lambda t: rms(need[idx] - a0 * u_late[t][idx]))
    best = lambda us, ii: min((free(u, ii)[1], t) for t, u in us.items())
    (l_late, t_free), (l_avg, t_avg) = best(u_late, idx), best(u_avg, idx)
    dd = []
    for _ in range(boot):
        ii = blocks(idx, rng)
        dd.append((free(u_late[t_free], ii)[1] - free(u_half, ii)[1], best(u_late, ii)[0] - best(u_avg, ii)[0]))
    dd = np.array(dd)
    res["D"] = dict(half=dict(left=rms(need[idx] - a0 * u_half[idx]), free_size=free(u_half)[0], free_left=free(u_half)[1]),
                    late=dict(time=float(t_same), left=rms(need[idx] - a0 * u_late[t_same][idx]), free_time=float(t_free),
                              free_size=free(u_late[t_free])[0], free_left=l_late),
                    half_free_start=dict(start=float(t_avg), free_size=free(u_avg[t_avg])[0], free_left=l_avg),
                    late_minus_half=l_late - free(u_half)[1], late_minus_half_sd=float(dd[:, 0].std()),
                    late_minus_half_equal=l_late - l_avg, late_minus_half_equal_sd=float(dd[:, 1].std()))
    v = res["D"]
    print("\nD. The airliner: one late reading, or an average over an exposure? Relative steps, frames %d-%d. The "
          "contrails are read at the frame time, with their own size (A)" % MAIN)
    print("   an average over the first half of the frame, the contrails' size:          left %.3f px" % v["half"]["left"])
    print("   the same, with the airliner's size free:              size x %.3f;          left %.3f px" % (v["half"]["free_size"], v["half"]["free_left"]))
    print("   an average over half a frame, its start and the airliner's size free: start %+.2f, size x %.3f; left %.3f px" % (
        v["half_free_start"]["start"], v["half_free_start"]["free_size"], v["half_free_start"]["free_left"]))
    print("   one late reading, the contrails' size:   best at %+.2f frame;               left %.3f px" % (v["late"]["time"], v["late"]["left"]))
    print("   one late reading, its time and the airliner's size free: at %+.2f frame, size x %.3f; left %.3f px" % (
        v["late"]["free_time"], v["late"]["free_size"], v["late"]["free_left"]))
    print("   what the late reading (time and size free) leaves more than the average over the first half frame (size "
          "free): %+.3f +- %.3f px" % (v["late_minus_half"], v["late_minus_half_sd"]))
    print("   with the same freedom for both (a time and a size each, fitted again in each draw): %+.3f +- %.3f px "
          "(+-: steps drawn again %d times, in blocks of 12)" % (v["late_minus_half_equal"], v["late_minus_half_equal_sd"], boot))

    starts = np.round(np.arange(-0.30, 0.3001, 0.01), 3)
    lengths = np.round(np.arange(0.0, 1.0001, 0.02), 3)
    cells = [(a, ln) for a in starts for ln in lengths]
    uy = np.array([av_y.step(a, ln)[idx] for a, ln in cells])
    ux = np.array([av_x.step(a, ln)[idx] for a, ln in cells])
    uu = uy - kx * ux
    e_rel = need[idx][None, :] - a0 * uu                         # the contrails' size for the airliner too
    e_own = s.pdy[idx][None, :] - a0 * uy                        # the airliner's own steps; a constant stays free
    nd = need[idx]

    def free_cost(pos):
        """The mean square left in each cell when the airliner's size is fitted too."""
        num, den = uu[:, pos] @ nd[pos], (uu[:, pos] ** 2).sum(1)
        return ((nd[pos] ** 2).sum() - num ** 2 / np.maximum(den, 1e-12)) / len(pos)
    cost = dict(relative=lambda pos: (e_rel[:, pos] ** 2).mean(1), own=lambda pos: e_own[:, pos].var(1), free=free_cost)
    every = np.arange(len(idx))
    print("   The exposure that fits best (grid: start every 0.01 frame, length every 0.02 frame; +-: steps drawn again "
          "%d times, in blocks of 12). With the contrails' size for the airliner, the length follows the size "
          "ratio of A, so it is not a second measure of it:" % boot)
    for name, label in (("relative", "from the relative steps, the contrails' size"), ("own", "from the airliner's own steps, the contrails' size"),
                        ("free", "from the relative steps, the airliner's size free")):
        c = cost[name](every)
        k = int(np.argmin(c))
        bb = np.array([cells[int(np.argmin(cost[name](blocks(every, rng))))] for _ in range(boot)])
        grid = np.sqrt(np.maximum(c, 0)).reshape(len(starts), len(lengths))
        at = lambda a, ln: float(grid[int(np.argmin(np.abs(starts - a))), int(np.argmin(np.abs(lengths - ln)))])
        res["D"][name] = dict(start=float(cells[k][0]), start_sd=float(bb[:, 0].std()), length=float(cells[k][1]),
                              length_sd=float(bb[:, 1].std()), length_low=float(np.percentile(bb[:, 1], 5)),
                              length_high=float(np.percentile(bb[:, 1], 95)), center=float(cells[k][0] + cells[k][1] / 2),
                              center_sd=float((bb[:, 0] + bb[:, 1] / 2).std()), left=float(np.sqrt(c[k])),
                              left_half=at(0.0, HALF), left_centered=at(-0.25, HALF), left_none=at(0.0, 0.0),
                              left_picture=at(0.12, 0.38), left_picture_length=at(0.05, 0.38),
                              starts=[float(x) for x in starts], lengths=[float(x) for x in lengths], grid=grid.tolist())
        v = res["D"][name]
        if name == "free":
            v["size"] = float((uu[k] @ nd) / (uu[k] ** 2).sum() / a0)
            ss = []
            for _ in range(boot):
                pos = blocks(every, rng)
                k2 = int(np.argmin(free_cost(pos)))
                ss.append((uu[k2, pos] @ nd[pos]) / (uu[k2, pos] ** 2).sum() / a0)
            v["size_sd"] = float(np.std(ss))
        print("   %s: start %+.2f +- %.2f, length %.2f +- %.2f frame (5th to 95th percentile %.2f to %.2f; middle %+.3f +- "
              "%.3f)%s; left %.3f px" % (label, v["start"], v["start_sd"], v["length"], v["length_sd"], v["length_low"], v["length_high"],
                                         v["center"], v["center_sd"], "; size x %.3f +- %.3f" % (v["size"], v["size_sd"]) if name == "free" else "", v["left"]))
        print("      the first half of the frame (start 0, length 0.5): %.3f px; start +0.05, length 0.38 (close to the "
              "picture test's best exposure between its grid points): %.3f px; start +0.12, length 0.38 (the picture test's best "
              "grid point): "
              "%.3f px; half a frame centered on the frame time: %.2f px; read at the frame time: %.2f px" % (
                  v["left_half"], v["left_picture_length"], v["left_picture"], v["left_centered"], v["left_none"]))
    # how much the length depends on the two measures having the same gain, and on the plane of the contrails
    res["D"]["gain"] = {}
    for g in (0.97, 0.98, 0.99, 1.0, 1.01, 1.02, 1.03):
        need_g = a0 * (ty - kx * tx) - (s.tr - g * (s.pdy - s.slope * s.pdx))
        k = int(np.argmin(((need_g[idx][None, :] - a0 * uu) ** 2).mean(1)))
        res["D"]["gain"]["%.2f" % g] = dict(start=float(cells[k][0]), length=float(cells[k][1]))
    print("   with the contrails' size, the best length if the airliner's measured steps are multiplied by "
          + ", ".join("%s: %.2f" % (k, v["length"]) for k, v in res["D"]["gain"].items()))
    iy2 = iy[np.isfinite(s.pdx[iy])]
    a0y = ctl["contrails, brightness"]["size"]
    need_y = a0y * (ty - kx * tx) - (s.tr_y - (s.pdy - s.slope * s.pdx))
    pos_y = np.nonzero(np.isin(idx, iy2))[0]

    def bright_cost(pos):
        return ((need_y[idx[pos]][None, :] - a0y * uu[:, pos]) ** 2).mean(1)
    c = bright_cost(pos_y)
    k = int(np.argmin(c))
    bb = np.array([cells[int(np.argmin(bright_cost(blocks(pos_y, rng))))] for _ in range(boot)])
    res["D"]["brightness"] = dict(steps=len(pos_y), size=a0y, start=float(cells[k][0]), start_sd=float(bb[:, 0].std()),
                                  length=float(cells[k][1]), length_sd=float(bb[:, 1].std()), center=float(cells[k][0] + cells[k][1] / 2),
                                  center_sd=float((bb[:, 0] + bb[:, 1] / 2).std()), left=float(np.sqrt(c[k])))
    v = res["D"]["brightness"]
    print("   with the contrails measured in brightness (their steps, and their size %.3f px for the airliner; %d steps): "
          "start %+.2f +- %.2f, length %.2f +- %.2f frame (middle %+.3f +- %.3f); left %.3f px" % (
              a0y, v["steps"], v["start"], v["start_sd"], v["length"], v["length_sd"], v["center"], v["center_sd"], v["left"]))

    def own_free(u):
        a = np.column_stack([u[idx], ones[idx]])
        c = np.linalg.lstsq(a, s.pdy[idx], rcond=None)[0]
        return float(c[0]), rms(s.pdy[idx] - a @ c)
    res["D"]["own_free_size"] = {}
    print("   the airliner's own steps, with its size free:")
    for label, u in (("one reading at %+.2f" % ra["airliner"]["tau_grid"], s.step(w_ud, ra["airliner"]["tau_grid"])),
                     ("an average over the first half of the frame", av_y.step(0.0, HALF)),
                     ("an average from +0.12 to +0.50", av_y.step(0.12, 0.38))):
        size, left = own_free(u)
        res["D"]["own_free_size"][label] = dict(size=size, left=left)
        print("      %-44s size %.3f px; left %.2f px" % (label + ":", size, left))

    # ---- E. the orbs
    res["E"] = orbs_test(s, a0, a0x)

    # ---- F. are the contrails smeared too?
    def spread_c(start, length, n=24):
        """The spread (variance, px^2) of a contrail's height at a fixed column during an exposure of each frame."""
        return np.array([s.z * a0 * (w_ud(F, t) - kx * w_lr(F, t)) for t in start + length * (np.arange(n) + 0.5) / n]).var(0)
    wd = s.width
    okf = (F >= MAIN[0]) & (F <= MAIN[1]) & np.isfinite(wd) & np.isfinite(s.z)
    pr = np.nonzero(okf & np.roll(okf, 1))[0]
    pr = pr[pr > 0]
    dv = wd[pr] ** 2 - wd[pr - 1] ** 2
    every = np.arange(len(pr))
    res["F"] = dict(frames=int(okf.sum()), pairs=len(pr), width=float(np.median(wd[okf])), exposures={})
    print("\nF. The contrails' width (the bell curve's sigma; median %.1f px in %d frames). A smear along the picture's "
          "path during an exposure adds the spread of that path to the width squared. %d pairs of neighboring frames: "
          "the change of the width squared against the change of that spread. Gain 1 = smeared over that exposure, 0 = "
          "not smeared (if the fit records a smear in full; the blur step plants one to see). +-: pairs drawn again %d "
          "times, in blocks of 12" % (res["F"]["width"], okf.sum(), len(pr), boot))
    for label, st_, ln in (("half a frame, centered on the frame time", -0.25, 0.5), ("a quarter frame, centered on the frame time", -0.125, 0.25),
                           ("the first half of the frame, like the airliner", 0.0, HALF)):
        sp = spread_c(st_, ln)
        dp = sp[pr] - sp[pr - 1]
        gain_of = lambda ii: float((dv[ii] * dp[ii]).sum() / (dp[ii] ** 2).sum())
        v = dict(start=st_, length=ln, gain=gain_of(every), gain_sd=float(np.std([gain_of(blocks(every, rng)) for _ in range(boot)])),
                 r=common.corr(dp, dv), travel_median=float(np.median(np.sqrt(12 * sp[okf]))), travel_high=float(np.percentile(np.sqrt(12 * sp[okf]), 90)))
        res["F"]["exposures"][label] = v
        print("   %-48s gain %+.3f +- %.3f (r %+.3f); the travel in that exposure is %.1f px (median), %.1f px (90th "
              "percentile)" % (label + ":", v["gain"], v["gain_sd"], v["r"], v["travel_median"], v["travel_high"]))

    # the contrails' own steps cannot tell no blur from a blur that is centered on the frame time
    res["F"]["centered"] = {}
    ls = np.round(np.arange(0.0, 1.0001, 0.01), 3)
    one = s.step(w_ud, 0.25)[idx]
    ratio_of = np.array([float((av_y.step(0.25 - ln / 2, ln)[idx] * one).sum() / (one * one).sum()) for ln in ls])
    for length in (0.0, 0.25, 0.5, 0.75, 1.0):
        a = np.column_stack([s.step(w_ud, -length / 2, length)[idx], s.step(w_lr, -length / 2, length)[idx], ones[idx]])
        c = np.linalg.lstsq(a, s.tr[idx], rcond=None)[0]
        ratio = ra["airliner"]["size"] / float(c[0])
        res["F"]["centered"]["%.2f" % length] = dict(size=float(c[0]), left=rms(s.tr[idx] - a @ c), ratio=ratio,
                                                     airliner_length=float(ls[int(np.argmin(np.abs(ratio_of - ratio)))]))
    print("   the contrails' own steps, if the contrails had an exposure centered on the frame time (size fitted): "
          + "; ".join("%s frame: size %.3f px, %.2f px left" % (k, v["size"], v["left"]) for k, v in res["F"]["centered"].items()))
    print("   the size ratio ties the two exposures together. If the contrails had a centered exposure of this length, "
          "the airliner's shake would be this share of theirs, which is the share of an airliner's exposure of this "
          "length: " + "; ".join("%s frame: %.3f, %.2f frame" % (k, v["ratio"], v["airliner_length"]) for k, v in res["F"]["centered"].items() if float(k) <= 0.5))

    ok = (abs(ra["airliner"]["tau"] - 0.25) <= 0.05 and abs(ra["contrails"]["tau"]) <= 0.05
          and all(res["B"].get(n, dict(r=0))["r"] >= 0.9 for n, _, _ in SEGMENTS)
          and all(v["r"] >= 0.9 for v in res["B"]["holdout"].values())
          and rows[0]["r"] >= max(r_["r"] for r_ in rows[2:] if not r_["key"].startswith("airliner")) + 0.3
          and rows[0]["left"] < 0.6 * min(r_["left"] for r_ in rows if r_["key"].startswith("airliner"))
          and res["C"]["chance"]["r_max"] <= 0.45
          and abs(ctl["airliner, blue plane"]["tau"] - 0.25) <= 0.05 and abs(ctl["contrails, brightness"]["tau"]) <= 0.05)
    res["pass"] = bool(ok)
    json.dump(res, open(os.path.join(out, "results.json"), "w"), indent=1)
    print("\n%s: one shake, read at two times: the contrails at the frame time (%+.2f), the airliner about a quarter "
          "frame late (%+.2f); their difference gives the relative steps at r %s" % (
              "PASS" if ok else "FAIL", ra["contrails"]["tau"], ra["airliner"]["tau"],
              ", ".join("%.2f" % res["B"][n]["r"] for n, _, _ in SEGMENTS if n in res["B"])))
    return 0 if ok else 1


def rank_corr(a, b):
    ra, rb = np.argsort(np.argsort(a)).astype(float), np.argsort(np.argsort(b)).astype(float)
    return common.corr(ra, rb)


def orbs_test(s, a0, a0x):
    """Follow each orb over three frames. Take the airliner's step away from the orb's step, and take the second
    difference, which removes the orb's own steady motion. If the orbs were read like the contrails, what is left
    would be the second difference of (wiggle at the frame time - wiggle averaged over the first half frame)."""
    z = zoom_curve()
    rows = []
    for f in range(MAIN[0], MAIN[1] + 1):
        r0, r1, r2 = s.byf.get(f - 1), s.byf.get(f), s.byf.get(f + 1)
        if not all(r and r["plane"] and not r["plane"]["edge"] for r in (r0, r1, r2)) or "reg" not in r1 or "reg" not in r2:
            continue
        pl = r1["plane"]
        for o in r1["orbs"]:
            def link(rr, sx, sy):
                c = [q for q in rr["orbs"] if np.hypot(q["cx"] - o["cx"] - sx, q["cy"] - o["cy"] - sy) < 30]
                return c[0] if len(c) == 1 else None
            a, b = link(r0, -r1["reg"]["dx"], -r1["reg"]["dy"]), link(r2, r2["reg"]["dx"], r2["reg"]["dy"])
            if a is None or b is None:
                continue
            if pl["x"] - 16 < o["cx"] < pl["x"] + pl["w"] + 16 and pl["y"] - 16 < o["cy"] < pl["y"] + pl["h"] + 16:
                continue                                           # too near the airliner: the blobs can merge
            if any(q["edge"] for q in (a, o, b)) or not (0.6 < a["area"] / o["area"] < 1.6 and 0.6 < b["area"] / o["area"] < 1.6):
                continue
            s1 = (o["cx"] - a["cx"] - r1["reg"]["dx"], o["cy"] - a["cy"] - r1["reg"]["dy"])
            s2 = (b["cx"] - o["cx"] - r2["reg"]["dx"], b["cy"] - o["cy"] - r2["reg"]["dy"])

            def as_contrail(fn, size):
                v = [z[g] * size * float(fn([g], 0.0)[0] - box(fn, [g], 0.0, HALF)[0]) for g in (f - 1, f, f + 1)]
                return v[2] - 2 * v[1] + v[0]
            rows.append((s2[0] - s1[0], s2[1] - s1[1], as_contrail(w_lr, a0x), as_contrail(w_ud, a0), f))
    r = np.array(rows)
    out = dict(triples=len(r))
    print("\nE. The orbs: %d times an orb is followed over three frames, clear of the airliner and of the edge" % len(r))
    rng = np.random.default_rng(2)
    for label, k in (("up-down", 1), ("left-right", 0)):
        y, p, fr = r[:, k], r[:, k + 2], r[:, 4]
        keep = np.abs(y - np.median(y)) < 6 * 1.4826 * np.median(np.abs(y - np.median(y)))
        y, p, fr = y[keep], p[keep], fr[keep]
        share = float((y * p).sum() / (p * p).sum())
        uf = np.unique(fr)
        groups = [np.nonzero(fr == g)[0] for g in uf]           # one frame can hold two or three orbs
        bs = []
        for _ in range(500):
            ii = np.concatenate([groups[g] for g in blocks(np.arange(len(uf)), rng)])
            bs.append((y[ii] * p[ii]).sum() / (p[ii] ** 2).sum())
        out[label] = dict(sd=float(y.std()), sd_if_contrail=float(p.std()), share=share, share_sd=float(np.std(bs)))
        print("   %-10s the orb against the airliner, second difference: SD %.2f px; if the orbs were read like the "
              "contrails: %.2f px; share of that motion present: %+.3f +- %.3f (0 = with the airliner, 1 = with the "
              "contrails; +-: the frames drawn again 500 times, in blocks of 12)" % (label, y.std(), p.std(), share, np.std(bs)))
    return out


# ------------------------------------------------------------------------------------------- blur
def blur_path(f, start, length, zf, gain, sizes, n=24, axes="xy"):
    """The picture's path (px) during an exposure of frame f, about its mean. axes "turned": the path turned by a
    quarter turn, which has the same length and the wrong direction."""
    taus = start + length * (np.arange(n) + 0.5) / n if length > 0 else np.array([start])
    fr = np.full(len(taus), float(f))
    px = zf * sizes[1] * gain * w_lr(fr, taus) if axes != "y" else np.zeros(len(taus))
    py = zf * sizes[0] * gain * w_ud(fr, taus) if axes != "x" else np.zeros(len(taus))
    px, py = px - px.mean(), py - py.mean()
    return (-py, px) if axes == "turned" else (px, py)


def round_kernel(px, py):
    """A blur with the same spread as the path (px, py), equal in all directions (a Gaussian)."""
    sig = float(np.sqrt(max((np.var(px) + np.var(py)) / 2, 1e-4)))
    r = int(np.ceil(4 * sig)) + 1
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    k = np.exp(-0.5 * (xx ** 2 + yy ** 2) / sig ** 2).astype(np.float32)
    return k / k.sum()


def blur_kernel(px, py):
    r = int(np.ceil(max(np.abs(px).max(), np.abs(py).max(), 0.5))) + 2
    k = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
    for x, y in zip(px, py):
        x0, y0 = int(np.floor(x)), int(np.floor(y))
        fx, fy = x - x0, y - y0
        k[r + y0, r + x0] += (1 - fx) * (1 - fy)
        k[r + y0, r + x0 + 1] += fx * (1 - fy)
        k[r + y0 + 1, r + x0] += (1 - fx) * fy
        k[r + y0 + 1, r + x0 + 1] += fx * fy
    return k / k.sum()


def smear_with(im, k):
    import cv2
    return cv2.filter2D(im, -1, cv2.flip(k, -1), borderType=cv2.BORDER_REPLICATE)


def align_cost(a, b, w, iters=8):
    """Move b until it fits a best (least squares on the weights w); return the mean squared difference left."""
    dx = dy = 0.0
    for _ in range(iters):
        bs = shift_img(b, dx, dy)
        gy, gx = np.gradient(bs)
        r = bs - a
        a11, a12, a22 = (w * gx * gx).sum(), (w * gx * gy).sum(), (w * gy * gy).sum()
        b1, b2 = -(w * gx * r).sum(), -(w * gy * r).sum()
        det = a11 * a22 - a12 * a12
        if det <= 0:
            break
        ddx, ddy = (a22 * b1 - a12 * b2) / det, (a11 * b2 - a12 * b1) / det
        dx += float(np.clip(ddx, -1.5, 1.5))
        dy += float(np.clip(ddy, -1.5, 1.5))
        if abs(ddx) < 2e-3 and abs(ddy) < 2e-3:
            break
    return float((w * (shift_img(b, dx, dy) - a) ** 2).sum() / w.sum())


def edge_width(img, pl):
    """The airliner's upper edge, in the columns from 12 % to 55 % of the airliner's width (pl: its box in img).
    In each column the brightness rises across the edge. The spread of that rise (the variance of its profile,
    px^2) is the square of the edge's width. Returns (the median over the columns, the edge's slope in px a px),
    or None where no straight edge is found."""
    x0, x1 = int(pl["x"] + 0.12 * pl["w"]), int(pl["x"] + 0.55 * pl["w"])
    ya, yb = max(int(pl["y"]) - 30, 0), int(pl["y"] + pl["h"])
    g = np.diff(img[ya:yb, x0:x1].astype(float), axis=0)           # above 0: darker above, brighter below
    k = np.ones(5) / 5
    gs = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 0, g)
    ys, xs = np.argmax(gs, axis=0).astype(float), np.arange(g.shape[1], dtype=float)
    ok = np.ones(len(xs), bool)
    for _ in range(3):                                             # a straight line; columns far from it are left out
        c = np.polyfit(xs[ok], ys[ok], 1)
        d = ys - np.polyval(c, xs)
        ok = np.abs(d - np.median(d[ok])) < 4
        if ok.sum() < 20:
            return None
    v = []
    for x in np.nonzero(ok)[0]:
        yc = int(round(np.polyval(c, x)))
        lo, hi = yc - 16, yc + 17
        if lo < 0 or hi > g.shape[0]:
            continue
        q = np.clip(g[lo:hi, x], 0, None)
        q = np.clip(q - 0.08 * q.max(), 0, None)
        if q.sum() <= 0:
            continue
        yy = np.arange(lo, hi)
        mu = (q * yy).sum() / q.sum()
        v.append((q * (yy - mu) ** 2).sum() / q.sum())
    if len(v) < 15:
        return None
    return float(np.median(v)), float(c[0])


def between_grid(g, starts, lengths):
    """The lowest point of a grid of (start, length), between its grid points: a surface of the second degree
    through the lowest grid point and its 8 neighbors (least squares), and the lowest point of that surface, kept
    within one grid step. At the grid's border, or where the surface has no lowest point: the grid point itself."""
    i, j = np.unravel_index(np.argmin(g), g.shape)
    a, ln = float(starts[i]), float(lengths[j])
    if not (0 < i < g.shape[0] - 1 and 0 < j < g.shape[1] - 1):
        return a, ln
    xs, ys = [], []
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            xs.append([1.0, u, v, u * u, u * v, v * v])
            ys.append(g[i + u, j + v])
    c = np.linalg.lstsq(np.array(xs), np.array(ys), rcond=None)[0]
    h = np.array([[2 * c[3], c[4]], [c[4], 2 * c[5]]])
    if np.linalg.eigvalsh(h).min() <= 0:
        return a, ln
    u, v = np.clip(np.linalg.solve(h, -c[1:3]), -1, 1)
    return a + float(u) * float(starts[1] - starts[0]), ln + float(v) * float(lengths[1] - lengths[0])


def step_blur(out, video, boot=500):
    import cv2
    cv2.setNumThreads(2)
    s = Series(out)
    res = json.load(open(os.path.join(out, "results.json")))
    gain = res["A"]["contrails"]["size"] / s.ay          # the zoom curve times this is the true size of the shake
    sizes = (s.ay, s.ax)
    z = zoom_curve()

    def usable(r):
        pl = r and r["plane"]
        return bool(pl) and not pl["edge"] and pl["area"] >= 6000 and not orb_near(r) and r["frame"] not in s.merged

    pairs = [(f, f + 1) for a, b in ((590, 680), (710, 920)) for f in range(a, b)
             if usable(s.byf.get(f)) and usable(s.byf.get(f + 1)) and "reg" in s.byf[f + 1]]
    want = set(pairs)
    prep, prev, margin = {}, None, 44
    crops, boxes, edges, calm_c = {}, {}, {}, {}

    def spread_c(f, start=-0.25, length=HALF):
        """The spread (px^2) of a contrail's height at a fixed column during an exposure of frame f."""
        px, py = blur_path(f, start, length, z[f], gain, sizes)
        return float(np.var(py - s.slope * px))

    for f, y_full, u_plane in read_frames(video, MAIN[0], MAIN[1]):
        cur = y_full.astype(np.float32)
        r_ = s.byf.get(f)
        if r_ and r_["plane"] and len(good_strips(r_)) >= 4 and f in z and np.sqrt(12 * spread_c(f)) < 4:
            calm_c[f] = (u_plane.astype(np.float32), cv2.resize(cur, (640, 360), interpolation=cv2.INTER_AREA),
                         int(round((r_["plane"]["x"] + r_["plane"]["w"]) / 2)))
        if usable(s.byf.get(f)):
            pl = s.byf[f]["plane"]
            cx0, cy0 = max(int(pl["x"]) - 60, 0), max(int(pl["y"]) - 60, 12)
            crop = cur[cy0:int(pl["y"] + pl["h"]) + 60, cx0:int(pl["x"] + pl["w"]) + 60].copy()
            box_ = dict(x=pl["x"] - cx0, y=pl["y"] - cy0, w=pl["w"], h=pl["h"])
            e = edge_width(crop, box_)
            if e is not None:
                crops[f], boxes[f], edges[f] = crop, box_, e
        if prev is not None and (f - 1, f) in want:
            pl, q = s.byf[f - 1]["plane"], s.byf[f]
            x0, y0 = max(int(pl["x"]) - margin, 170), max(int(pl["y"]) - margin, 12)
            x1, y1 = min(int(pl["x"] + pl["w"]) + margin, 1108), min(int(pl["y"] + pl["h"]) + margin, 706)
            a = prev[y0:y1, x0:x1]
            b = shift_img(cur, q["reg"]["dx"], q["reg"]["dy"])[y0:y1, x0:x1]
            w = np.zeros(a.shape, np.float32)
            w[margin - 14:a.shape[0] - margin + 14, margin - 14:a.shape[1] - margin + 14] = 1.0
            prep[(f - 1, f)] = (a.copy(), b, w)
        prev = cur
    pairs = [p for p in pairs if p in prep]

    # ---- the airliner's upper edge: is it wider where the wiggle moves the picture more during the exposure?
    def spread(f, slope, lag=0, start=0.0, length=HALF):
        """The variance (px^2) of the edge's place during an exposure: the picture's path, taken across the edge."""
        px, py = blur_path(f + lag, start, length, z[f], gain, sizes)
        return float(np.var(py - slope * px))

    rng = np.random.default_rng(4)
    ef = np.array(sorted(edges))
    ev, em = np.array([edges[f][0] for f in ef]), np.array([edges[f][1] for f in ef])
    pv = np.array([spread(f, m) for f, m in zip(ef, em)])
    travel = np.sqrt(12 * pv)                       # a straight, steady travel of this length has the same spread
    calm = travel < 4
    # The airliner turns and the zoom changes, so its edge changes slowly during the clip. From one frame to the
    # next it hardly changes, but the travel does. So the test compares neighboring frames only.
    nb = np.nonzero(np.diff(ef) == 1)[0]
    dv, dp = ev[nb + 1] - ev[nb], pv[nb + 1] - pv[nb]
    dw, dt = np.sqrt(ev[nb + 1]) - np.sqrt(ev[nb]), travel[nb + 1] - travel[nb]
    later = lambda lag: np.array([spread(f, m, lag=lag) for f, m in zip(ef, em)])
    p7, p24 = later(7), later(24)
    gain_of = lambda ii: float((dv[ii] * dp[ii]).sum() / (dp[ii] ** 2).sum())
    every = np.arange(len(nb))
    gs = [gain_of(blocks(every, rng)) for _ in range(2000)]
    big = np.abs(dt) >= 8
    more_all = np.sign(dt) * dw                     # the frame with more travel minus the frame with less
    more = more_all[big]
    of = lambda start, length=HALF: (lambda q: q[nb + 1] - q[nb])(np.array([spread(f, m, start=start, length=length) for f, m in zip(ef, em)]))
    # the length: exposures of several lengths with one middle, a quarter frame after the frame time
    by_length = {ln: common.corr(of(0.25 - ln / 2, ln), dv) for ln in (0.02, 0.25, 0.5, 1.0, 2.0)}
    # the first half of the frame against half a frame that starts earlier
    d_cen, d_8th = of(-0.25), of(-0.125)
    rd = np.array([(common.corr(dp[ii], dv[ii]) - common.corr(d_cen[ii], dv[ii]), common.corr(dp[ii], dv[ii]) - common.corr(d_8th[ii], dv[ii]))
                   for ii in (blocks(every, rng) for _ in range(1000))])
    # the direction: a smear along the path widens this edge by the path's spread ACROSS the edge only; a round blur
    # of the same amount widens it by half of the whole spread, so by the spread along the edge as much as across it
    def spread_along(f, slope):
        px, py = blur_path(f, 0.0, HALF, z[f], gain, sizes)
        return float(np.var(px + slope * py) / (1 + slope ** 2))
    pa = np.array([spread_along(f, m) for f, m in zip(ef, em)])
    da = pa[nb + 1] - pa[nb]
    two = lambda ii: np.linalg.lstsq(np.column_stack([dp[ii], da[ii]]), dv[ii], rcond=None)[0]
    g2 = two(every)
    g2s = np.array([two(blocks(every, rng)) for _ in range(1000)]).std(0)
    # a control with no wiggle: is the edge softer when the airliner's MEASURED step into or out of the frame is large?
    fi = {int(f): i for i, f in enumerate(s.F)}
    msq = lambda k: np.array([(s.pdy[fi[f] + k] - m * s.pdx[fi[f] + k]) ** 2 if 0 <= fi[f] + k < len(s.F) else np.nan for f, m in zip(ef, em)])
    r_meas = {}
    for name, k in (("into the frame", 0), ("out of the frame", 1)):
        q = msq(k)
        d = q[nb + 1] - q[nb]
        r_meas[name] = common.corr(d[np.isfinite(d)], dv[np.isfinite(d)])
    planted = []                                    # each calm frame, smeared along the path of a frame with more travel
    for f in ef[calm]:
        g = int(rng.choice(ef[travel >= 8]))
        px, py = blur_path(g, 0.0, HALF, z[g], gain, sizes)
        e = edge_width(smear_with(crops[f], blur_kernel(px, py)), boxes[f])
        if e is not None:
            planted.append((float(np.var(py - edges[f][1] * px)), e[0] - edges[f][0]))
    planted = np.array(planted)
    rec = float((planted[:, 0] * planted[:, 1]).sum() / (planted[:, 0] ** 2).sum())
    cw = np.sqrt(ev[calm])
    edge = dict(frames=len(ef), slope_median=float(np.median(em)), frames_calm=int(calm.sum()),
                width_calm_low=float(np.percentile(cw, 10)), width_calm_high=float(np.percentile(cw, 90)),
                pairs=len(nb), r=common.corr(dp, dv), r_px=common.corr(dt, dw), r_7_later=common.corr(p7[nb + 1] - p7[nb], dv),
                r_24_later=common.corr(p24[nb + 1] - p24[nb], dv), by_length={"%.2f" % k: v for k, v in by_length.items()},
                r_minus_centered=common.corr(dp, dv) - common.corr(d_cen, dv), r_minus_centered_sd=float(rd[:, 0].std()),
                r_minus_eighth=common.corr(dp, dv) - common.corr(d_8th, dv), r_minus_eighth_sd=float(rd[:, 1].std()),
                r_measured_step=r_meas, wider_all=int((more_all > 0).sum()),
                gain_across=float(g2[0]), gain_across_sd=float(g2s[0]), gain_along=float(g2[1]), gain_along_sd=float(g2s[1]),
                r_across_along=common.corr(dp, da),
                slices=[[lo_, hi_, int(((np.abs(dt) >= lo_) & (np.abs(dt) < hi_)).sum()),
                         int((more_all[(np.abs(dt) >= lo_) & (np.abs(dt) < hi_)] > 0).sum())] for lo_, hi_ in ((0, 5), (5, 8), (8, 99))],
                big_pairs=int(big.sum()), big_wider=int((more > 0).sum()),
                big_wider_median=float(np.median(more)), big_travel_median=float(np.median(np.abs(dt[big]))),
                gain=gain_of(np.arange(len(nb))), gain_sd=float(np.std(gs)), planted=len(planted), recorded=rec,
                planted_r=common.corr(planted[:, 0], planted[:, 1]),
                series=[[int(f), float(a_), float(b_)] for f, a_, b_ in zip(ef, ev, pv)])
    edge["length"] = float(HALF * np.sqrt(max(edge["gain"], 0) / rec))
    print("edge: %s: the airliner's upper edge in %d frames (airliner whole, no orb within 44 px of it or crossing it). Its width (the "
          "spread of the brightness rise, as a sigma) in the %d frames where the picture travels under 4 px across the "
          "edge in the first half of the frame: from %.1f to %.1f px (10th to 90th percentile; the airliner's look "
          "changes during the clip)" % (s.video, len(ef), calm.sum(), edge["width_calm_low"], edge["width_calm_high"]))
    print("edge: %d pairs of neighboring frames. The change of the width squared against the change of the spread of "
          "the picture's path in the first half of the frame: r %+.3f; with the paths of 7 frames later r %+.3f, of "
          "24 frames later r %+.3f. The change of the width (px) against the change of the travel (px), as the figure "
          "shows them: r %+.3f" % (len(nb), edge["r"], edge["r_7_later"], edge["r_24_later"], edge["r_px"]))
    print("edge: the frame with more travel has the wider edge in %d of the %d pairs: " % (edge["wider_all"], len(nb)) + "; ".join(
        "travel differs by %s: %d of %d" % ("%d px or more" % lo_ if hi_ > 50 else "%d to %d px" % (lo_, hi_), w_, n_) for lo_, hi_, n_, w_ in edge["slices"]))
    print("edge: control with no wiggle: the same r with the airliner's measured step (squared, across the edge) in "
          "place of the path's spread: the step into the frame r %+.3f, the step out of the frame r %+.3f" % (
              r_meas["into the frame"], r_meas["out of the frame"]))
    print("edge: the direction. The change of the width squared against the change of the path's spread across the "
          "edge and of its spread along the edge, both fitted: gain %+.3f +- %.3f across, %+.3f +- %.3f along (pairs "
          "drawn again 1000 times, in blocks of 12; r of the two spreads %+.2f). A smear along the path gives a gain "
          "across only; a round blur of the same amount gives the same gain for both" % (
              edge["gain_across"], edge["gain_across_sd"], edge["gain_along"], edge["gain_along_sd"], edge["r_across_along"]))
    print("edge: this r does not show the length of the exposure. For exposures with their middle a quarter frame "
          "after the frame time, of length " + ", ".join("%s frame: r %+.3f" % (k, v) for k, v in edge["by_length"].items()))
    print("edge: the first half of the frame against half a frame centered on the frame time: r higher by %+.3f +- %.3f; "
          "against half a frame that starts an eighth of a frame before the frame time: by %+.3f +- %.3f (pairs drawn "
          "again 1000 times, in blocks of 12)" % (edge["r_minus_centered"], edge["r_minus_centered_sd"], edge["r_minus_eighth"], edge["r_minus_eighth_sd"]))
    # where in the frame is the smear? The same r for exposures that start earlier or later
    scan = {}
    for ln in (0.25, HALF):
        for st in np.round(np.arange(-0.5, 0.501, 0.125), 3):
            q = np.array([spread(f, m, start=st, length=ln) for f, m in zip(ef, em)])
            scan[(float(st), ln)] = common.corr(q[nb + 1] - q[nb], dv)
    edge["scan"] = [[st, ln, r_] for (st, ln), r_ in scan.items()]
    for ln in (0.25, HALF):
        print("edge: the same r for an exposure of %.2f frame that starts at " % ln + ", ".join(
            "%+.3f: %+.2f" % (st, r_) for (st, l2), r_ in scan.items() if l2 == ln))
    print("edge: in the %d pairs where the travel differs by 8 px or more (median %.1f px), the frame with more "
          "travel has the wider edge in %d; by %.2f px (median)" % (big.sum(), edge["big_travel_median"], edge["big_wider"], edge["big_wider_median"]))
    print("edge: a known smear planted in the %d calm frames (the path of another frame's first half): the measure "
          "records %.2f of the planted spread (r %.3f)" % (len(planted), rec, edge["planted_r"]))
    print("edge: the video's edge gains %.2f +- %.2f of the path's spread (pairs drawn again 2000 times, in blocks of "
          "12). The spread of a steady smear grows with the square of its length, so that is the gain of a smear over "
          "about 0.5 x sqrt(%.2f / %.2f) = %.2f frame, if brightness records the smear as it records a planted one" % (
              edge["gain"], edge["gain_sd"], edge["gain"], rec, edge["length"]))

    # ---- the contrails' width: what does the fit record of a known smear?
    pl_f = [f for f in sorted(z) if MAIN[0] <= f <= MAIN[1] and np.sqrt(12 * spread_c(f)) >= 8]
    got = []
    for f in sorted(calm_c)[:80]:
        u0, yb0, xr = calm_c[f]
        hot = dilate(yb0 > HOT, 4)
        g = int(rng.choice(pl_f))
        px, py = blur_path(g, -0.25, HALF, z[g], gain, sizes)
        width = lambda st: np.median([0.5 * (q["su"] + q["sl"]) for q in st]) if len(st) >= 4 else np.nan
        w0 = width(list(good_strips(dict(strips=contrail_strips(u0, hot, xr, yb0))).values()))
        w1 = width(list(good_strips(dict(strips=contrail_strips(smear_with(u0, blur_kernel(px / 2, py / 2)), hot, xr, yb0))).values()))
        if np.isfinite(w0) and np.isfinite(w1):
            got.append((float(np.var(py - s.slope * px)), w1 ** 2 - w0 ** 2))
    got = np.array(got)
    cw_ = dict(frames=len(got), recorded=float((got[:, 0] * got[:, 1]).sum() / (got[:, 0] ** 2).sum()), r=common.corr(got[:, 0], got[:, 1]))
    print("contrails: a known smear planted in %d frames where the picture travels under 4 px in half a frame centered "
          "on the frame time (the blue plane smeared along another frame's centered path, then fitted again): the "
          "contrails' width squared records %.2f of the planted spread (r %.3f)" % (cw_["frames"], cw_["recorded"], cw_["r"]))
    ft = res.get("F", {}).get("exposures", {})
    for k, v in ft.items():
        v2 = dict(gain=v["gain"] / cw_["recorded"], gain_sd=v["gain_sd"] / cw_["recorded"])
        cw_[k] = v2
        print("contrails: test F with that share: %-48s %+.2f +- %.2f of a full smear" % (k + ":", v2["gain"], v2["gain_sd"]))

    print("blur: %s: %d pairs of neighboring frames with the airliner whole and no orb within 44 px of it or crossing it. Each frame "
          "of a pair is smeared along the other frame's path; the two are then aligned again, and their mean squared "
          "difference is compared with that of the same pair with no smear" % (s.video, len(pairs)), flush=True)

    def total(start, length, axes="xy", lag=0, kernel=blur_kernel):
        c = []
        for f, g in pairs:
            a, b, w = prep[(f, g)]
            kf = kernel(*blur_path(f + lag, start, length, z[f], gain, sizes, axes=axes))
            kg = kernel(*blur_path(g + lag, start, length, z[g], gain, sizes, axes=axes))
            c.append(align_cost(smear_with(a, kg), smear_with(b, kf), w))
        return np.array(c)

    base = total(0.0, 0.0)
    starts = np.round(np.arange(-0.5, 0.501, 0.125), 3)
    lengths = np.round(np.arange(0.125, 1.001, 0.125), 3)
    per, grid = {}, np.zeros((len(starts), len(lengths)))
    for i, a in enumerate(starts):
        for j, ln in enumerate(lengths):
            per[(a, ln)] = total(a, ln)
            grid[i, j] = per[(a, ln)].mean() / base.mean()
        print("blur: start %+.3f: " % a + " ".join("%.3f" % v for v in grid[i]), flush=True)
    print("blur: columns: exposure length " + " ".join("%.3f" % v for v in lengths) + " frame; 1.000 = no blur; the "
          "grid has steps of 0.125 frame")
    i, j = np.unravel_index(np.argmin(grid), grid.shape)
    a, ln = float(starts[i]), float(lengths[j])
    c = per[(starts[i], lengths[j])]
    half, centered = per[(0.0, 0.5)], per[(-0.25, 0.5)]
    out_d = dict(video=s.video, pairs=len(pairs), start=a, length=ln, center=a + ln / 2, cost=float(grid[i, j]),
                 cost_half=float(half.mean() / base.mean()), better=int((c < base).sum()), better_half=int((half < base).sum()),
                 cost_centered=float(centered.mean() / base.mean()), edge=edge, contrail_width=cw_,
                 starts=[float(v) for v in starts], lengths=[float(v) for v in lengths], grid=grid.tolist(), controls={},
                 controls_more={})
    print("blur: best: the exposure starts %+.3f frame after the frame time and lasts %.3f frame (center %+.3f): what "
          "is left is %.3f of that with no blur; better than no blur in %d of %d pairs" % (a, ln, a + ln / 2, grid[i, j], out_d["better"], len(pairs)))
    print("blur: the first half of the frame (start 0, length 0.5): %.3f; better than no blur in %d of %d pairs" % (
        out_d["cost_half"], out_d["better_half"], len(pairs)))
    print("blur: half a frame centered on the frame time (start -0.25, length 0.5): %.3f" % out_d["cost_centered"])
    rng = np.random.default_rng(3)
    for label, kw in (("the up-down wiggle only", dict(axes="y")), ("the left-right wiggle only", dict(axes="x")),
                      ("the same paths, turned by a quarter turn", dict(axes="turned")),
                      ("a blur of the same spread in all directions", dict(kernel=round_kernel)),
                      ("the paths of the next frame", dict(lag=1)), ("the paths 2 frames later", dict(lag=2)),
                      ("the paths 7 frames later", dict(lag=7)), ("the paths 24 frames later", dict(lag=24))):
        cc = total(a, ln, **kw)
        dd = [float((cc[ii] - c[ii]).mean() / base[ii].mean()) for ii in (blocks(np.arange(len(pairs)), rng) for _ in range(boot))]
        out_d["controls"][label] = float(cc.mean() / base.mean())
        out_d["controls_more"][label] = dict(above_best=float((cc - c).mean() / base.mean()), above_best_sd=float(np.std(dd)),
                                             worse_pairs=int((cc > c).sum()))
        print("blur: control, %-44s %.3f; above the best exposure by %.3f +- %.3f; worse than it in %d of %d pairs" % (
            label + ":", out_d["controls"][label], out_d["controls_more"][label]["above_best"],
            out_d["controls_more"][label]["above_best_sd"], out_d["controls_more"][label]["worse_pairs"], len(pairs)), flush=True)
    # between the grid points, for all pairs and for each new draw of the pairs. The grid is coarse (0.125 frame), and
    # its lowest point alone would hide that: a draw can only choose a grid point
    keys = list(per)
    m = np.array([per[k] for k in keys])                 # in the order of the grid: starts, then lengths
    fa, fl = between_grid(grid, starts, lengths)
    best, on_grid = [], []
    for _ in range(boot):
        ii = blocks(np.arange(len(pairs)), rng)
        gg = (m[:, ii].mean(1) / base[ii].mean()).reshape(grid.shape)
        ba, bl = between_grid(gg, starts, lengths)
        best.append((ba, bl, ba + bl / 2))
        k = keys[int(np.argmin(gg))]
        on_grid.append(k[0] + k[1] / 2)
    best = np.array(best)
    out_d.update(start_fine=fa, length_fine=fl, center_fine=fa + fl / 2,
                 start_boot=float(best[:, 0].mean()), start_sd=float(best[:, 0].std()), length_boot=float(best[:, 1].mean()),
                 length_sd=float(best[:, 1].std()), center_boot=float(best[:, 2].mean()), center_sd=float(best[:, 2].std()),
                 center_low=float(np.percentile(best[:, 2], 5)), center_high=float(np.percentile(best[:, 2], 95)),
                 length_low=float(np.percentile(best[:, 1], 5)), length_high=float(np.percentile(best[:, 1], 95)),
                 center_grid_share=float(np.mean(np.isclose(on_grid, a + ln / 2))))
    print("blur: between the grid points (a surface of the second degree through the best grid point and its 8 neighbors): "
          "start %+.2f, length %.2f, middle %+.2f frame" % (fa, fl, fa + fl / 2))
    print("blur: the same with the pairs drawn again %d times, in blocks of 12: start %+.2f +- %.2f, length %.2f +- %.2f (5th to "
          "95th percentile %.2f to %.2f), middle %+.2f +- %.2f (%.2f to %.2f) frame. The grid point of the best exposure is the "
          "best grid point in %.0f %% of the draws" % (
              boot, out_d["start_boot"], out_d["start_sd"], out_d["length_boot"], out_d["length_sd"], out_d["length_low"],
              out_d["length_high"], out_d["center_boot"], out_d["center_sd"], out_d["center_low"], out_d["center_high"],
              100 * out_d["center_grid_share"]))
    print("blur: the grid points beside the best one: start +0.000, length 0.375 (middle +0.19): %.3f; start +0.125, length "
          "0.250 (middle +0.25): %.3f; start +0.000, length 0.500 (middle +0.25): %.3f; start +0.125, length 0.375 (middle "
          "+0.31): %.3f" % (grid[list(starts).index(0.0), list(lengths).index(0.375)], grid[list(starts).index(0.125), list(lengths).index(0.25)],
                            grid[list(starts).index(0.0), list(lengths).index(0.5)], grid[list(starts).index(0.125), list(lengths).index(0.375)]))
    # the travel of the picture during half a frame, in these pairs
    tr = np.array([[abs(z[f] * gain * s.ay * float(w_ud([f], HALF)[0] - w_ud([f], 0.0)[0])),
                    abs(z[f] * gain * s.ax * float(w_lr([f], HALF)[0] - w_lr([f], 0.0)[0]))] for f, _ in pairs])
    out_d["travel"] = dict(updown_median=float(np.median(tr[:, 0])), updown_max=float(tr[:, 0].max()),
                           leftright_median=float(np.median(tr[:, 1])), leftright_max=float(tr[:, 1].max()))
    print("blur: the picture's travel in the first half of a frame: up-down median %.1f px, largest %.1f px; "
          "left-right median %.1f px, largest %.1f px" % (np.median(tr[:, 0]), tr[:, 0].max(), np.median(tr[:, 1]), tr[:, 1].max()))
    ok = (out_d["better"] >= 0.8 * len(pairs) and out_d["cost"] < min(out_d["controls"].values()) and out_d["cost"] < 0.9
          and -0.125 <= a <= 0.25 and 0.25 <= ln <= 0.625
          and edge["r"] > 0.5 and max(abs(edge["r_7_later"]), abs(edge["r_24_later"])) < edge["r"] - 0.3
          and edge["big_wider"] >= 0.9 * edge["big_pairs"])
    out_d["pass"] = bool(ok)
    json.dump(out_d, open(os.path.join(out, "blur.json"), "w"), indent=1)
    print("%s: the airliner's picture is softer where the wiggle moves it more: its upper edge is wider in the frame "
          "with more travel in %d of %d pairs of neighbors where the travel differs by 8 px or more, and the exposure "
          "that fits its picture best has its middle %+.2f frame after the frame time and lasts %.2f frame (between "
          "the grid points)" % ("PASS" if ok else "FAIL", edge["big_wider"], edge["big_pairs"], out_d["center_fine"], out_d["length_fine"]))
    return 0 if ok else 1


# ------------------------------------------------------------------------------------------- figures
def held_frames(video, tau):
    """The frames of the video with the stabilization of tools/stabilize.py, but with the wiggle read tau frames
    after each frame time: frame f is moved by -(zoom x size x wiggle), up-down and left-right. The sizes (fitted
    on the wide shot, frames 0-239) and the zoom (measured on the airliner) are the published ones."""
    z = zoom_curve()
    ay, ax = wide_sizes()
    for f, y, u in read_frames(video, F0, F1):
        ox = z[f] * ax * float(w_lr(np.array([f]), tau)[0])
        oy = z[f] * ay * float(w_ud(np.array([f]), tau)[0])
        yield f, shift_img(y.astype(np.float32), ox, oy), shift_img(u.astype(np.float32), 0.5 * ox, 0.5 * oy)


def fast_part(v, m, half=12):
    """v minus the mean of the kept steps (m) from 12 steps before to 12 steps after, the step itself included (25
    steps where all are kept): the slow drift taken out."""
    out = np.full(len(v), np.nan)
    for i in np.nonzero(m)[0]:
        j = np.arange(max(0, i - half), min(len(v), i + half + 1))
        out[i] = v[i] - v[j[m[j]]].mean()
    return out


def step_held(out, video):
    """Take the wiggle out of the video at more than one reading time, and see what each element keeps."""
    import stabilize
    late = stabilize.PHASE
    mid = late / 2
    s0 = Series(out)
    if os.path.basename(video) != s0.video:
        sys.exit("held: track.json in %s was made from %s; give that video with --video" % (out, s0.video))
    if not os.path.exists(os.path.join(out, "results.json")):
        sys.exit("held: results.json is not in %s; run the tests step first" % out)
    seg_main = "%d-%d" % MAIN
    tracked = {}
    for tau in (late, mid, 0.0):
        tracked[tau] = Series(out, dict(video=s0.video, frames=track_frames(held_frames(video, tau), quiet=True)))
        print("held: tracked again, with the wiggle taken out %+.3f frame after the frame time" % tau, flush=True)
    rms = lambda v: float(np.sqrt(np.mean(v ** 2)))

    def subtract(tau, sign=1.0, zoom=None, shift=0, seed=None, version="2014", size=1.0):
        """What each element keeps, with no frame moved: its measured steps minus the steps of the offsets.
        Returns the airliner's up-down and left-right steps and the contrails' up-down steps at fixed columns."""
        z, zp = (s0.z, s0.zp) if zoom is None else (zoom, zoom)
        ud = lambda f: w_ud(f, tau, shift=shift, seed=seed, version=version)
        lr = lambda f: w_lr(f, tau, shift=shift, version=version)
        oy = sign * size * s0.ay * (z * ud(s0.F) - zp * ud(s0.F - 1))
        ox = sign * size * s0.ax * (z * lr(s0.F) - zp * lr(s0.F - 1))
        return s0.pdy - oy, s0.pdx - ox, s0.tr - oy + s0.slope * ox

    def kept(py, px, tr, m, half=12):
        """RMS of the airliner's up-down steps, its left-right steps and the contrails' up-down steps."""
        if half is None:                        # the drift is left in: each series minus its mean over all steps
            return tuple(rms(v[m] - v[m].mean()) for v in (py, px, tr))
        return tuple(rms(fast_part(v, m, half)[m]) for v in (py, px, tr))

    res = dict(video=s0.video, late=late, mid=mid, segments={})
    print("\nheld: the offsets of tools/stabilize.py (zoom x size x wiggle, up-down and left-right; each frame is moved "
          "back by them), with the wiggles read at more than one time after each frame time. The sizes come from "
          "the wing and the nose of frames 0-239. The zoom was fitted on the airliner's up-down steps, in these frames, "
          "against the wiggle read %.2f frame late; so the airliner's values at that time are not a test (docs/"
          "STABILIZE.md). No number of the offsets was fitted on the contrails. Below: the RMS of the up-down frame steps, "
          "in px. The slow drift is taken out first: each step minus the mean of the measured steps from 12 before to 12 "
          "after it (the step itself included). In brackets: the same by subtraction, with no frame moved (the "
          "measured steps of the video as it is, minus the steps of the offsets)" % late)
    masks = {}
    for seg, a, b in ((seg_main, MAIN[0], MAIN[1]),) + SEGMENTS[:2]:
        m = s0.mask(a, b, s0.rel, s0.pdy, s0.pdx, s0.tr)
        n0, lost = int(m.sum()), []
        for tau, s in tracked.items():           # no outlier rule on the moved versions: their real steps are small
            ok = s.good & np.isfinite(s.pdy) & np.isfinite(s.pdx) & np.isfinite(s.tr)
            lost += [int(f) for f in s0.F[m & ~ok]]
            m &= ok
        masks[seg] = m
        rel0 = fast_part(s0.rel, m)[m]
        print("held: frames %s: %d of the %d steps of the tests are measured in all four versions%s" % (
            seg, m.sum(), n0, " (not measured in a moved version: the steps that end in frames %s)" % ", ".join(
                str(f) for f in sorted(set(lost))) if lost else ""))
        rows = []
        for name, tau, s in [("the video as it is", None, s0)] + [
                ("the wiggle taken out %+.3f frame after the frame time" % t, t, tracked[t]) for t in (late, mid, 0.0)]:
            py, px, tr, rl = (fast_part(v, m)[m] for v in (s.pdy, s.pdx, s.tr, s.rel))
            q = dict(name=name, tau=tau, airliner=rms(py), airliner_leftright=rms(px), contrails=rms(tr), relative=rms(rl),
                     airliner_largest=float(np.abs(py).max()), contrails_largest=float(np.abs(tr).max()),
                     r_airliner_relative=float(np.corrcoef(py, rel0)[0, 1]), r_contrails_relative=float(np.corrcoef(tr, rel0)[0, 1]))
            txt = ""
            if tau is not None:
                sub = subtract(tau)
                q["by_subtraction"] = dict(zip(("airliner", "airliner_leftright", "contrails"), kept(*sub, m)))
                q["step_difference"] = dict(airliner=rms((s.pdy - sub[0])[m]), contrails=rms((s.tr - sub[2])[m]))
                txt = " [by subtraction: airliner %.2f, contrails %.2f]" % (q["by_subtraction"]["airliner"], q["by_subtraction"]["contrails"])
            rows.append(q)
            print("held:   %-56s airliner %5.2f (largest %4.1f), contrails %5.2f (largest %4.1f), contrails against the "
                  "airliner %.2f%s" % (name + ":", q["airliner"], q["airliner_largest"], q["contrails"], q["contrails_largest"],
                                       q["relative"], txt))
        res["segments"][seg] = dict(steps=int(m.sum()), steps_of_tests=n0, lost=sorted(set(lost)), rows=rows)
    m = masks[seg_main]
    o, q, h, z = res["segments"][seg_main]["rows"]
    res["frames"] = [int(f) for f in s0.F[m]]
    res["series"] = [dict(name=name, airliner=[float(x) for x in fast_part(s.pdy, m)[m]], contrails=[float(x) for x in fast_part(s.tr, m)[m]])
                     for name, s in (("as it is", s0), ("late", tracked[late]), ("frame time", tracked[0.0]))]
    print("held: frames %s: moving the frames and tracking again adds only a check of the tracker. Step by step, the "
          "tracked value and the subtraction differ by %.2f px RMS for the airliner and %.2f px for the contrails "
          "(wiggle taken out %.2f frame late; at the frame time %.2f and %.2f)" % (
              seg_main, q["step_difference"]["airliner"], q["step_difference"]["contrails"], late,
              z["step_difference"]["airliner"], z["step_difference"]["contrails"]))
    print("held: frames %s: with the wiggle taken out %.2f frame late, what the contrails keep against their steps "
          "against the airliner in the video as it is: r %+.3f; at the frame time, what the airliner keeps against the "
          "same: r %+.3f. These two follow from the rows above; they are not a second finding" % (
              seg_main, late, q["r_contrails_relative"], z["r_airliner_relative"]))

    # the reading time, scanned by subtraction
    taus = np.round(np.arange(-0.30, 0.6001, 0.01), 2)
    scan = np.array([kept(*subtract(float(t)), m) for t in taus])
    ia, ic = int(np.argmin(scan[:, 0])), int(np.argmin(scan[:, 2]))
    lo, hi = sorted((ia, ic))
    ie = lo + int(np.argmin(np.abs(scan[lo:hi + 1, 0] - scan[lo:hi + 1, 2])))
    both = taus[(scan[:, 0] < 0.25 * o["airliner"]) & (scan[:, 2] < 0.25 * o["contrails"])]
    res["scan"] = dict(tau=[float(t) for t in taus], airliner=[float(x) for x in scan[:, 0]], contrails=[float(x) for x in scan[:, 2]],
                       airliner_best=float(taus[ia]), airliner_best_px=float(scan[ia, 0]), contrails_best=float(taus[ic]),
                       contrails_best_px=float(scan[ic, 2]), equal=float(taus[ie]), equal_airliner_px=float(scan[ie, 0]),
                       equal_contrails_px=float(scan[ie, 2]), both_under_quarter=[float(both.min()), float(both.max())] if len(both) else None)
    sc = res["scan"]
    print("held: frames %s, by subtraction, the reading time every 0.01 frame from %+.2f to %+.2f: the airliner keeps "
          "least at %+.2f frame (%.2f px), the contrails at %+.2f frame (%.2f px); they keep the same at %+.2f frame "
          "(%.2f and %.2f px)%s" % (seg_main, taus[0], taus[-1], sc["airliner_best"], sc["airliner_best_px"], sc["contrails_best"],
                                     sc["contrails_best_px"], sc["equal"], sc["equal_airliner_px"], sc["equal_contrails_px"],
                                     "; both keep less than a quarter of their steps in the video as it is from %+.2f to %+.2f frame" % tuple(
                                         sc["both_under_quarter"]) if sc["both_under_quarter"] else ""))
    res["other_times"] = {}
    for t in (-late, 2 * late):
        a_, _, c_ = kept(*subtract(t), m)
        res["other_times"]["%+.2f" % t] = dict(airliner=a_, contrails=c_)
    print("held:   other reading times, by subtraction: " + "; ".join(
        "%s frame: airliner %.2f, contrails %.2f" % (k, v["airliner"], v["contrails"]) for k, v in res["other_times"].items()))

    # the slow drift: how much the values depend on the way it is taken out
    res["drift"] = {}
    print("held: frames %s: the same rows with the slow drift taken out in other ways (airliner / contrails; as it is, "
          "%.2f frame late, at the frame time):" % (seg_main, late))
    for lab, hw in (("left in (each series minus its mean)", None), ("the mean from 6 steps before to 6 after", 6),
                    ("the mean from 12 before to 12 after (the rows above)", 12), ("the mean from 24 before to 24 after", 24)):
        vals = [kept(s.pdy, s.pdx, s.tr, m, hw) for s in (s0, tracked[late], tracked[0.0])]
        res["drift"][lab] = [dict(airliner=v[0], contrails=v[2]) for v in vals]
        print("held:   %-52s %5.2f / %5.2f;  %5.2f / %5.2f;  %5.2f / %5.2f" % (
            lab + ":", vals[0][0], vals[0][2], vals[1][0], vals[1][2], vals[2][0], vals[2][2]))

    # the share of its steps that the offsets take out of each one at its own time, beside the fit of tests A
    tests_a = json.load(open(os.path.join(out, "results.json")))["A"]
    m0 = s0.mask(MAIN[0], MAIN[1], s0.rel, s0.pdy, s0.pdx, s0.tr)
    share = lambda left, v, mm: float(100 * (1 - left[mm].var() / v[mm].var()))
    la, lc = subtract(late)[0], subtract(0.0)[2]
    res["shares"] = dict(steps=int(m.sum()), airliner=share(la, s0.pdy, m), contrails=share(lc, s0.tr, m),
                         steps_of_tests=int(m0.sum()), airliner_tests=share(la, s0.pdy, m0), contrails_tests=share(lc, s0.tr, m0),
                         airliner_fit=100 * tests_a["airliner"]["r2"], contrails_fit=100 * tests_a["contrails"]["r2"])
    sh = res["shares"]
    print("held: frames %s, by subtraction, the drift left in: the share of its steps that the offsets take out of each "
          "one at its own time: airliner %.1f %% and contrails %.1f %% in these %d steps; %.1f %% and %.1f %% in the %d "
          "steps of tests A, where the fit of tests A, with the size and the time free, gave %.1f %% and %.1f %%. For "
          "the airliner the two are nearly the same calculation (the zoom was fitted on it)" % (
              seg_main, sh["airliner"], sh["contrails"], sh["steps"], sh["airliner_tests"], sh["contrails_tests"],
              sh["steps_of_tests"], sh["airliner_fit"], sh["contrails_fit"]))

    # controls, by subtraction
    zmed = float(np.median(s0.z[m]))
    one = np.full(len(s0.F), zmed)
    res["one_zoom"] = dict(zoom=zmed, zoom_min=float(s0.z[m].min()), zoom_max=float(s0.z[m].max()))
    for lab, t in (("late", late), ("frame_time", 0.0)):
        a_, _, c_ = kept(*subtract(t, zoom=one), m)
        res["one_zoom"][lab] = dict(airliner=a_, contrails=c_)
    print("held: frames %s, by subtraction, with one zoom for all frames (%.1f, the median of the fitted zooms, which "
          "run from %.1f to %.1f in these steps) in place of the zoom of each frame: %.2f frame late, airliner %.2f and "
          "contrails %.2f; at the frame time, %.2f and %.2f" % (
              seg_main, zmed, res["one_zoom"]["zoom_min"], res["one_zoom"]["zoom_max"], late,
              res["one_zoom"]["late"]["airliner"], res["one_zoom"]["late"]["contrails"],
              res["one_zoom"]["frame_time"]["airliner"], res["one_zoom"]["frame_time"]["contrails"]))
    own = tests_a["contrails"]["size"]
    a_, _, c_ = kept(*subtract(0.0, size=own / s0.ay), m)
    res["own_size"] = dict(size=own, wide=float(s0.ay), airliner=a_, contrails=c_)
    print("held: frames %s, by subtraction, at the frame time, with the contrails' own size of tests A (%.3f px) in place "
          "of the size of the wide shot (%.3f px): airliner %.2f, contrails %.2f. That size was fitted on the contrails, "
          "so this row is not part of the test; it shows how much of what the contrails keep comes from the size" % (
              seg_main, own, s0.ay, a_, c_))
    res["wrong"] = {}
    print("held: frames %s, by subtraction, wrong offsets (airliner / contrails; read at the frame time, and %.2f frame "
          "late). The video as it is: %.2f / %.2f" % (seg_main, late, o["airliner"], o["contrails"]))
    for lab, kw in (("the wiggles of one frame later", dict(shift=1)), ("the wiggles of 24 frames later", dict(shift=24)),
                    ("another seed for the up-down wiggle (2)", dict(seed=2)), ("the 2026 noise", dict(version="2026")),
                    ("the right offsets, added in place of taken out", dict(sign=-1.0))):
        v0, v1 = kept(*subtract(0.0, **kw), m), kept(*subtract(late, **kw), m)
        res["wrong"][lab] = dict(frame_time=dict(airliner=v0[0], contrails=v0[2]), late=dict(airliner=v1[0], contrails=v1[2]))
        print("held:   %-48s %5.2f / %5.2f;  %5.2f / %5.2f" % (lab + ":", v0[0], v0[2], v1[0], v1[2]))
    worst = min(min(v["frame_time"]["airliner"], v["frame_time"]["contrails"], v["late"]["airliner"], v["late"]["contrails"])
                for v in res["wrong"].values())
    print("held: left-right, the airliner's steps (the contrails are lines, so they have no left-right measure): " + "; ".join(
        "frames %s: %.2f px as it is, %.2f px %.2f frame late, %.2f px at the frame time" % (
            seg, r_[0]["airliner_leftright"], r_[1]["airliner_leftright"], late, r_[3]["airliner_leftright"])
        for seg, r_ in ((k, v["rows"]) for k, v in res["segments"].items())))
    ok = (q["airliner"] < 0.25 * o["airliner"] and z["contrails"] < 0.25 * o["contrails"]
          and z["airliner"] > 2 * q["airliner"] and q["contrails"] > 2 * z["contrails"]
          and h["airliner"] > 1.5 * q["airliner"] and h["contrails"] > 1.5 * z["contrails"]
          and abs(sc["airliner_best"] - late) <= 0.05 and abs(sc["contrails_best"]) <= 0.05
          and worst > max(o["airliner"], o["contrails"]))
    res["ok"] = bool(ok)
    json.dump(res, open(os.path.join(out, "held.json"), "w"), indent=1)
    print("held: %s: each of the two reading times holds one and not the other. Taken out %.2f frame late, the wiggle "
          "leaves %.1f px of the airliner's %.1f px and %.1f px of the contrails' %.1f px; taken out at the frame time, "
          "%.1f px of the contrails' and %.1f px of the airliner's; halfway, %.1f px and %.1f px. (The rule, on the rows "
          "with the drift taken out: at its own time each keeps less than a quarter of its steps, at the other's time "
          "more than twice as much, halfway more than 1.5 times as much; the scan puts each lowest point within 0.05 "
          "frame of its time; every wrong offset leaves more than the video as it is.)" % (
              "PASS" if ok else "FAIL", late, q["airliner"], o["airliner"], q["contrails"], o["contrails"], z["contrails"], z["airliner"],
              h["airliner"], h["contrails"]))
    return 0 if ok else 1


def step_figures(out, video, folder):
    import cv2
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s = Series(out)
    res = json.load(open(os.path.join(out, "results.json")))
    blur = json.load(open(os.path.join(out, "blur.json")))
    a0 = res["A"]["contrails"]["size"]
    z = zoom_curve()
    red, blue, gray = "#c0392b", "#1f4e79", "#555555"
    plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})

    # 1. one wiggle, two readings
    fa, fb = 620, 628
    t = np.linspace(fa - 0.2, fb + 0.2, 1200)
    zc = z[624]
    fig, ax = plt.subplots(2, 1, figsize=(11, 7.2), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1]))
    ax[0].plot(t, zc * a0 * w_ud(t), color=gray, lw=1.6, label="the up-down wiggle, continuous")
    fr = np.arange(fa, fb + 1)
    at_time = zc * a0 * w_ud(fr)
    avg = zc * a0 * box(w_ud, fr, 0.0, HALF)
    for k, f in enumerate(fr):
        ax[0].axvspan(f, f + HALF, color=blue, alpha=0.10, lw=0)
        ax[0].plot([f, f + HALF], [avg[k], avg[k]], color=blue, lw=3.2, solid_capstyle="butt",
                   label="airliner: the average over the first half of the frame" if k == 0 else None)
    ax[0].plot(fr, at_time, "o", color=red, ms=8, label="contrails: the value at the frame time")
    ax[0].set_ylabel("offset of the picture (px)")
    ax[0].legend(loc="upper right", fontsize=10.5, frameon=False)
    ax[0].set_title("One wiggle, read two ways in each frame (video frames %d-%d; the zoom of frame %d)" % (fa, fb, 624), fontsize=13)
    ax[1].bar(fr + 0.25, at_time - avg, width=0.5, color="#8e44ad")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set_ylabel("contrails minus\nairliner (px)")
    ax[1].set_xlabel("time, in video frames")
    ax[1].set_xticks(fr)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_two_readings.png"), dpi=110)
    plt.close(fig)

    # 2. each element's own clock
    c = res["A"]["curve"]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.plot(c["tau"], 100 * np.array(c["airliner"]), color=blue, lw=2.2, label="airliner")
    ax.plot(c["tau"], 100 * np.array(c["contrails"]), color=red, lw=2.2, label="contrails")
    ax.axvline(res["A"]["contrails"]["tau"], color=red, ls=":", lw=1.4)
    ax.axvline(res["A"]["airliner"]["tau"], color=blue, ls=":", lw=1.4)
    ax.set_ylim(0, 100)
    ax.set_xlabel("time at which the wiggle is read, in frames after the frame time")
    ax.set_ylabel("share of the up-down steps\nthat the wiggle explains (%)")
    ax.set_title("The same wiggle fits both, at two reading times (frames %d-%d, %d frame steps)" % (MAIN[0], MAIN[1], res["A"]["steps"]), fontsize=13)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_clocks.png"), dpi=110)
    plt.close(fig)

    # 3. the relative steps, measured and computed
    b = res["B"]["series"]
    F = np.array(b["frame"])
    meas = np.array([np.nan if v is None else v for v in b["measured"]])
    pred = np.array([np.nan if v is None else v for v in b["computed"]])
    fig, ax = plt.subplots(2, 1, figsize=(11, 10), gridspec_kw=dict(height_ratios=[1, 1.15]))
    m = (F >= SEGMENTS[0][1]) & (F <= SEGMENTS[0][2])
    ax[0].plot(F[m], pred[m], "-", color=red, lw=1.7, label="computed: wiggle at the frame time minus its average over the first half frame")
    ax[0].plot(F[m], meas[m], "o", color=blue, ms=4.5, label="measured: the contrails' up-down step against the airliner")
    ax[0].set_xlabel("video frame")
    ax[0].set_ylabel("px for each frame step")
    ax[0].legend(loc="upper left", fontsize=10, frameon=False)
    ax[0].set_ylim(np.nanmin(meas[m]) - 3, np.nanmax(meas[m]) + 12)
    ax[0].set_title("The contrails against the airliner, frames %s" % SEGMENTS[0][0], fontsize=13)
    for (name, a, e), col in zip(SEGMENTS, (blue, "#2e8b57", "#e67e22")):
        mm = s.mask(a, e, s.rel, s.tr)
        ax[1].plot(pred[mm], meas[mm], "o", ms=4, color=col, alpha=0.85,
                   label="frames %s: r %.3f (%d steps)" % (name, res["B"][name]["r"], res["B"][name]["steps"]))
    lim = 1.05 * np.nanmax(np.abs(pred))
    ax[1].plot([-lim, lim], [-lim, lim], "k-", lw=0.8)
    ax[1].set_xlabel("computed step (px)")
    ax[1].set_ylabel("measured step (px)")
    ax[1].legend(fontsize=10.5, frameon=False, loc="upper left")
    ax[1].set_title("Measured against computed, with the line of equal values", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_relative.png"), dpi=110)
    plt.close(fig)

    # 4. the exposure, from the steps and from the picture
    d = res["D"]["relative"]
    fig, ax = plt.subplots(1, 3, figsize=(16.5, 4.9))
    g = np.array(d["grid"])
    hs, hl = (d["starts"][1] - d["starts"][0]) / 2, (d["lengths"][1] - d["lengths"][0]) / 2
    im = ax[0].imshow(g, origin="lower", aspect="auto", cmap="viridis_r", vmax=np.percentile(g, 70),
                      extent=[d["lengths"][0] - hl, d["lengths"][-1] + hl, d["starts"][0] - hs, d["starts"][-1] + hs])
    ax[0].plot([d["length"]], [d["start"]], "w+", ms=14, mew=2.5)
    ax[0].plot([HALF], [0.0], "o", ms=11, mfc="none", mec="white", mew=1.8)
    ax[0].set_title("From the relative steps: motion left (px)\n+ best fit, o the first half of the frame", fontsize=12)
    fig.colorbar(im, ax=ax[0])
    gb = np.array(blur["grid"])
    im = ax[1].imshow(gb, origin="lower", aspect="auto", cmap="viridis_r",
                      extent=[blur["lengths"][0] - 0.0625, blur["lengths"][-1] + 0.0625, blur["starts"][0] - 0.0625, blur["starts"][-1] + 0.0625])
    ax[1].plot([blur.get("length_fine", blur["length"])], [blur.get("start_fine", blur["start"])], "w+", ms=14, mew=2.5)
    ax[1].plot([HALF], [0.0], "o", ms=11, mfc="none", mec="white", mew=1.8)
    ax[1].set_title("From the airliner's picture (two frames, each smeared\nwith the other's path): difference left (1 = no smear)", fontsize=12)
    fig.colorbar(im, ax=ax[1])
    for a_ in ax[:2]:
        a_.set_xlabel("length of the exposure (frames)")
        a_.set_ylabel("start of the exposure\n(frames after the frame time)")
        for sp in ("top", "right"):
            a_.spines[sp].set_visible(True)
    ax[2].plot(d["lengths"], g.min(0), "-", color=blue, lw=2.2, label="steps, the contrails' size (px, left scale)")
    ax[2].plot(d["lengths"], np.array(res["D"]["free"]["grid"]).min(0), "--", color=blue, lw=1.6,
               label="steps, the airliner's size free (px, left scale)")
    ax[2].set_ylim(0.9 * g.min(), 2.6)
    ax[2].set_xlabel("length of the exposure (frames), at the best start for each length")
    ax[2].set_ylabel("motion left (px)", color=blue)
    a2 = ax[2].twinx()
    a2.plot([0] + blur["lengths"], [1.0] + list(gb.min(0)), "o-", color=red, lw=1.8, ms=5, label="picture (1 = no smear, right scale)")
    a2.set_ylabel("difference left", color=red)
    a2.set_ylim(0.7, 1.5)
    a2.spines["right"].set_visible(True)
    h1, l1 = ax[2].get_legend_handles_labels()
    h2, l2 = a2.get_legend_handles_labels()
    ax[2].legend(h1 + h2, l1 + l2, fontsize=9.5, frameon=False, loc="upper left")
    ax[2].set_title("Along the valley of each map", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_exposure.png"), dpi=110)
    plt.close(fig)

    # 5. the airliner in neighboring frames: the three pairs with the largest difference in travel across its upper edge
    ed = blur["edge"]
    sr = {int(f): (np.sqrt(12 * pv), np.sqrt(v)) for f, v, pv in ed["series"]}
    prs = []
    for _, f in sorted(((abs(sr[f + 1][0] - sr[f][0]), f) for f in sr if f + 1 in sr and f < SEGMENTS[0][2]), reverse=True):
        if len(prs) < 3 and not any(g in q for q in prs for g in (f, f + 1)):      # no frame in two pairs
            prs.append((f, f + 1))
    prs = [(f, g) if sr[f][0] < sr[g][0] else (g, f) for f, g in sorted(prs)]
    pick = {f for q in prs for f in q}
    show_f = 650                                         # the frame of the figure of the contrails
    crops, keep = {}, None
    for f, y_full, u in read_frames(video, MAIN[0], SEGMENTS[0][2]):
        if f in pick:
            pl = s.byf[f]["plane"]
            cx, cy = int(pl["x"] + pl["w"] / 2), int(pl["y"] + pl["h"] / 2)
            x0, y0 = min(max(cx - 130, 170), 1108 - 260), min(max(cy - 75, 10), 708 - 150)
            crops[f] = cv2.resize(y_full[y0:y0 + 150, x0:x0 + 260], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        if f == show_f:
            keep = (y_full.copy(), u.astype(np.float32))
    fig, ax = plt.subplots(2, 3, figsize=(13.5, 6.6))
    for k, pair in enumerate(prs):
        for row, f in enumerate(pair):
            ax[row, k].imshow(crops[f], cmap="gray", vmin=20, vmax=200)
            ax[row, k].set_title("frame %d: the picture travels %.0f px across the upper edge\nin the first half of the frame; "
                                 "the edge is %.1f px wide" % (f, sr[f][0], sr[f][1]), fontsize=10.5)
            ax[row, k].axis("off")
    fig.suptitle("Three pairs of neighboring frames (one pair in each column): the frame with less travel (top) and "
                 "the frame with more (bottom); brightness only, all at one scale", fontsize=11.5)
    fig.tight_layout(rect=[0, 0, 1, 0.95], h_pad=2.5)
    fig.savefig(os.path.join(folder, "contrail_smear.png"), dpi=110)
    plt.close(fig)

    # 6. neighboring frames: the change of the edge's width against the change of the picture's travel
    fs = np.array(sorted(sr))
    nb = fs[:-1][np.diff(fs) == 1]
    dt = np.array([sr[f + 1][0] - sr[f][0] for f in nb])
    dw = np.array([sr[f + 1][1] - sr[f][1] for f in nb])
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.axhline(0, color="k", lw=0.6)
    ax.axvline(0, color="k", lw=0.6)
    ax.plot(dt, dw, "o", color=blue, ms=4.5, alpha=0.7)
    ax.set_xlabel("travel of the picture across the edge in the first half of the frame:\nthe later frame minus the earlier one (px)")
    ax.set_ylabel("width of the airliner's upper edge:\nthe later frame minus the earlier one (px)")
    ax.set_title("From one frame to the next: more travel, wider edge (%d pairs of neighboring frames; r %+.2f)" % (
        len(nb), common.corr(dt, dw)), fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_edge.png"), dpi=110)
    plt.close(fig)

    # 7. how the contrails are measured: one frame in brightness and in the blue color plane, and one strip
    y_full, u = keep
    yb = cv2.resize(y_full.astype(np.float32), (640, 360), interpolation=cv2.INTER_AREA)
    st = sorted(good_strips(s.byf[show_f]).values(), key=lambda q: q["x"])
    one = st[len(st) // 2]
    xs = int(round(one["x"] / 2 - 5.5))
    cols = np.where(dilate(yb > HOT, 4), np.nan, u)[Y0:Y1, xs:xs + STRIP]
    cnt = np.isfinite(cols).sum(1)
    prof = np.where(cnt > 0, np.nansum(cols, 1) / np.maximum(cnt, 1), np.nan)
    yy = np.arange(Y0, Y1, dtype=float)
    lo, hi = max(int(one["yu"] / 2 - 22), Y0), min(int(one["yl"] / 2 + 22), Y1)
    fit = two_bells(yy[lo - Y0:hi - Y0], prof[lo - Y0:hi - Y0], one["yu"] / 2, one["yl"] / 2, full=True)
    pl = s.byf[show_f]["plane"]
    cy = np.mean([q["yu"] for q in st] + [q["yl"] for q in st])
    bx0, bx1 = int(max(pl["x"] - 40, 2 * X0)), 2 * X1
    by0, by1 = int(max(cy - 150, 2 * Y0)), int(min(cy + 150, 2 * Y1))
    fig = plt.figure(figsize=(13.5, 8.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[2.4, 1])
    a1, a2, a3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[:, 1])
    a1.imshow(y_full[by0:by1, bx0:bx1], cmap="gray", vmin=20, vmax=110, extent=[bx0, bx1, by1, by0])
    a1.set_title("Frame %d, brightness: the airliner and the orbs are clear, the contrails are faint" % show_f, fontsize=12)
    a2.imshow(u[by0 // 2:by1 // 2, bx0 // 2:bx1 // 2], cmap="gray", vmin=170, vmax=215, extent=[bx0, bx1, by1, by0])
    for q in st:
        a2.plot([q["x"] - STRIP, q["x"] - STRIP], [by0, by1], "-", color="#f1c40f", lw=0.5, alpha=0.6)
        a2.plot([q["x"]], [q["yu"]], ".", color=red, ms=7)
        a2.plot([q["x"]], [q["yl"]], ".", color="#2980b9", ms=7)
    a2.axvspan(one["x"] - STRIP, one["x"] + STRIP, color="#f1c40f", alpha=0.25, lw=0)
    a2.set_xlim(bx0, bx1)
    a2.set_ylim(by1, by0)
    a2.set_title("The same frame, blue color plane: the contrails. Yellow lines: the strips. Dots: the fitted centers", fontsize=12)
    for a_ in (a1, a2):
        a_.set_xlabel("x (px)")
        a_.set_ylabel("y (px)")
        for sp in ("top", "right"):
            a_.spines[sp].set_visible(True)
    a3.plot(prof[lo - Y0:hi - Y0], 2 * yy[lo - Y0:hi - Y0], "o", color=gray, ms=4, label="the strip's mean level in each row")
    a3.plot(fit[7][1], 2 * fit[7][0], "-", color="k", lw=1.8, label="two bell curves on a sloping background")
    a3.axhline(one["yu"], color=red, lw=1.2, ls=":")
    a3.axhline(one["yl"], color="#2980b9", lw=1.2, ls=":")
    a3.invert_yaxis()
    a3.set_xlabel("level in the blue color plane (0-255)")
    a3.set_ylabel("y (px)")
    a3.set_title("The marked strip: its profile and the fit", fontsize=12)
    a3.legend(frameon=False, fontsize=9.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_strips.png"), dpi=110)
    plt.close(fig)
    # 8. the wiggle taken out of the video at each of the two reading times
    held = json.load(open(os.path.join(out, "held.json")))
    hf = np.array(held["frames"])
    sel = hf <= SEGMENTS[0][2]
    full = np.arange(hf[sel].min(), hf[sel].max() + 1)

    def on_full(v):
        o = np.full(len(full), np.nan)
        o[hf[sel] - full[0]] = np.array(v)[sel]
        return o
    titles = ("The video as it is: the airliner and the contrails jump, nearly together",
              "The wiggle taken out %.2f frame after the frame time: the airliner is held, the contrails jump" % held["late"],
              "The wiggle taken out at the frame time: the contrails are held, the airliner jumps")
    fig, ax = plt.subplots(3, 1, figsize=(11, 8.8), sharex=True, sharey=True)
    rows = [r_ for r_ in held["segments"][SEGMENTS[0][0]]["rows"] if r_["tau"] in (None, held["late"], 0.0)]
    assert len(rows) == len(held["series"]) == 3
    for a_, ser, row, tt in zip(ax, held["series"], rows, titles):
        a_.axhline(0, color="k", lw=0.6)
        a_.plot(full, on_full(ser["airliner"]), "-o", color=blue, ms=3.5, lw=1.3, label="airliner (RMS %.1f px)" % row["airliner"])
        a_.plot(full, on_full(ser["contrails"]), "-o", color=red, ms=3.5, lw=1.3, label="contrails (RMS %.1f px)" % row["contrails"])
        a_.set_title(tt, fontsize=12.5, loc="left")
        a_.legend(frameon=False, loc="upper right", ncol=2, fontsize=10.5)
        a_.set_ylabel("up-down step (px)")
    ax[2].set_xlabel("video frame (the step from the frame before; the slow drift is taken out)")
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_held.png"), dpi=110)
    plt.close(fig)

    # 9. what each one keeps, by the time at which the wiggle is read
    sc, (o_, q_, h_, z_) = held["scan"], held["segments"]["%d-%d" % MAIN]["rows"]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.plot(sc["tau"], sc["airliner"], color=blue, lw=2.2, label="airliner")
    ax.plot(sc["tau"], sc["contrails"], color=red, lw=2.2, label="contrails")
    for r_ in (q_, h_, z_):
        ax.plot([r_["tau"]], [r_["airliner"]], "o", color=blue, ms=8, mfc="white", mew=2)
        ax.plot([r_["tau"]], [r_["contrails"]], "o", color=red, ms=8, mfc="white", mew=2)
    ax.axhline(o_["airliner"], color=gray, ls="--", lw=1.2)
    ax.text(sc["tau"][-1], o_["airliner"] + 0.3, "the video as it is (%.1f and %.1f px)" % (o_["airliner"], o_["contrails"]),
            ha="right", va="bottom", fontsize=10.5, color=gray)
    ax.axvline(0.0, color=red, ls=":", lw=1.2)
    ax.axvline(held["late"], color=blue, ls=":", lw=1.2)
    ax.set_ylim(0, 1.12 * o_["airliner"])
    ax.set_xlim(sc["tau"][0], sc["tau"][-1])
    ax.set_xlabel("time at which the wiggle is read, in frames after the frame time")
    ax.set_ylabel("up-down frame steps that are left\n(RMS, px)")
    ax.set_title("Take the wiggle out at any one time: each is held best at its own time (frames %d-%d)" % MAIN, fontsize=13)
    ax.legend(frameon=False, loc="center", bbox_to_anchor=(0.40, 0.70), title_fontsize=10.5,
              title="lines: by subtraction from the measured steps\ncircles: the frames moved and tracked again")
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "contrail_held_times.png"), dpi=110)
    plt.close(fig)
    print("figures: wrote contrail_strips.png, contrail_two_readings.png, contrail_clocks.png, contrail_relative.png, "
          "contrail_exposure.png, contrail_edge.png, contrail_smear.png, contrail_held.png and contrail_held_times.png in %s" % os.path.relpath(folder, common.ROOT))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", nargs="?", default="all", choices=["track", "tests", "blur", "held", "figures", "all"])
    ap.add_argument("--out", default=os.path.join(common.ROOT, "out", "contrails"))
    ap.add_argument("--video", default=common.VIDEO, help="another copy of the drone video (for example the grain-free one)")
    ap.add_argument("--figures-out", default=None, help="figures: the folder for the figures (default: --out)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    status = 0
    if a.step in ("track", "all"):
        if os.path.abspath(a.video) == os.path.abspath(common.VIDEO):
            common.check_video(a.video)
        step_track(a.out, a.video)
    if a.step in ("tests", "all"):
        status |= step_tests(a.out)
    if a.step in ("blur", "all"):
        status |= step_blur(a.out, a.video)
    if a.step in ("held", "all"):
        status |= step_held(a.out, a.video)
    if a.step in ("figures", "all"):
        folder = a.figures_out or a.out
        os.makedirs(folder, exist_ok=True)
        step_figures(a.out, a.video, folder)
    return status


if __name__ == "__main__":
    sys.exit(main())
