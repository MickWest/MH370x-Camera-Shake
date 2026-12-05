"""The After Effects expression wiggle(), rebuilt from a reading of the program's machine code.

wiggle(freq, amp) moves a property (a position, a rotation, ...) around its value in a smooth, random-looking way.
It has no random part of its own: the numbers come from a fixed noise table inside the program. So the same
settings give the same numbers on every computer, and a wiggle in a video can be recognized frame by frame (with
its sizes, a slow drift and the clock fitted; docs/METHOD.md, section 3).

Two versions are here, because the noise changed between them (docs/ALGORITHM.md):
  "2014"  After Effects CC 12.2.1 (signed by Adobe on 29 January 2014, 05:27 GMT)
  "2026"  After Effects 2025 and 2026

    from ae_wiggle import wiggle
    offset = wiggle(t, freq=12, amp=1, prop=10, seed=1, version="2014")     # what wiggle(12, 1) adds to X Rotation of layer 2

  python3 tools/ae_wiggle.py --selftest       # checks the rebuilt function against its own fixed values
  python3 tools/ae_wiggle.py --freq 12 --prop 10 --seed 1 --fps 23.976 --frames 8 --start 36 --version 2014
"""
import sys
import math
import argparse
import numpy as np

B = 4096                       # size of the noise table; the noise repeats after B units of its time axis
START = 0x496347CD             # start value of the table generator (the same in both versions)
PROPERTY = {"anchor point (2014 only)": 2, "position": 3, "scale": 4, "rotation (z)": 5, "opacity": 6, "x rotation": 10,
            "y rotation": 11, "zoom": 12, "orientation": 28}
VERSIONS = ("2014", "2026")
_TABLES = {}


def tables(version="2014"):
    """The gradient table (8194 x 3) and the permutation table (8194) of one version."""
    if version not in VERSIONS:
        raise ValueError("version must be one of %s" % (VERSIONS,))
    if version in _TABLES:
        return _TABLES[version]
    state = START
    g = np.zeros((2 * B + 2, 3))
    for i in range(B):
        v = []
        for _ in range(3):
            state = (state * 1103515245 + 12345) & 0xFFFFFFFF
            d = (state & 0x1FFF) - 4096                 # -4096 .. 4095
            if version == "2014" and d < 0:             # the 2014 code reads this number as unsigned 32-bit
                d += 1 << 32
            v.append(d / 4096.0)
        n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
        g[i] = (v[0] / n, v[1] / n, v[2] / n)
    g[B:2 * B] = g[:B]
    g[2 * B:] = g[:2]
    p = list(range(B))
    for i in range(B - 1, 0, -1):                       # the shuffle; it goes on with the same generator
        state = (state * 1103515245 + 12345) & 0xFFFFFFFF
        j = state & 0xFFF
        p[i], p[j] = p[j], p[i]
    _TABLES[version] = (g, np.array(p + p + p[:2], dtype=np.int64))
    return _TABLES[version]


def noise3(x, y, z, version="2014"):
    """The program's noise function (Ken Perlin's 1985 noise) at points (x, y, z); arrays are allowed."""
    g, p = tables(version)
    scale = 3.0 if version == "2014" else 2.4
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))

    def setup(v):
        t = v + 65536.0
        it = np.trunc(t).astype(np.int64)
        r0 = t - it
        return it & (B - 1), (it + 1) & (B - 1), r0, r0 - 1.0
    bx0, bx1, rx0, rx1 = setup(x)
    by0, by1, ry0, ry1 = setup(y)
    bz0, bz1, rz0, rz1 = setup(z)
    i, j = p[bx0], p[bx1]
    b00, b10, b01, b11 = p[i + by0], p[j + by0], p[i + by1], p[j + by1]
    sx, sy, sz = rx0 * rx0 * (3 - 2 * rx0), ry0 * ry0 * (3 - 2 * ry0), rz0 * rz0 * (3 - 2 * rz0)

    def dot(q, rx, ry, rz):
        return rx * q[..., 0] + ry * q[..., 1] + rz * q[..., 2]

    def plane(bz, rz):
        u, v = dot(g[b00 + bz], rx0, ry0, rz), dot(g[b10 + bz], rx1, ry0, rz)
        a = u + sx * (v - u)
        u, v = dot(g[b01 + bz], rx0, ry1, rz), dot(g[b11 + bz], rx1, ry1, rz)
        b = u + sx * (v - u)
        return a + sy * (b - a)
    c, d = plane(bz0, rz0), plane(bz1, rz1)
    return scale * (c + sz * (d - c))


def wiggle(t, freq, amp=1.0, prop=10, seed=1, dim=0, octaves=1.0, amp_mult=0.5, version="2014"):
    """What wiggle(freq, amp, octaves, amp_mult) adds to one dimension of a property at the times t (seconds).

    prop: the program's number of the property (PROPERTY). seed: the number of the layer minus 1 (0 = the top
    layer of the timeline), or the value given to seedRandom(). dim: 0, 1 or 2 for the x, y or z part of the
    property (0 for a one-number property).
    """
    t = np.asarray(t, float)
    a = np.full(t.shape, prop / 7.3923 + 0.17312)
    b = np.full(t.shape, dim / 2.5271 + seed * 0.3373 + 0.47512)
    c = freq * (t + 0.761234) + seed * 0.5123
    if not 0 < octaves <= 10:
        raise ValueError("octaves must be above 0 and at most 10: the program adds nothing for 0 or less and uses at "
                         "most 10 (read by the audit, audit/Audit.md), and this function was not checked there")
    out = np.zeros(t.shape)
    k = 1
    while True:
        point = [(c, b, a), (a, c, b), (a, b, c)][dim % 3]
        out = out + amp * noise3(*point, version=version)
        amp = amp * amp_mult
        c = c * 2.0
        if not octaves > k:
            return out
        k += 1


def selftest():
    for v in VERSIONS:
        g, p = tables(v)
        assert sorted(p[:B].tolist()) == list(range(B)), "the permutation is not a permutation"
        assert np.allclose((g ** 2).sum(1), 1.0), "a gradient is not of unit length"
        assert abs(float(noise3(3.0, -7.0, 11.0, v))) < 1e-12, "the noise is not zero at a grid point"
        x = np.random.default_rng(1).uniform(-50, 50, (2000, 3))
        assert np.allclose(noise3(x[:, 0], x[:, 1], x[:, 2], v), noise3(x[:, 0] + B, x[:, 1], x[:, 2] - B, v)), "the noise does not repeat after 4096"
    g14, g26 = tables("2014")[0][:B], tables("2026")[0][:B]
    assert (tables("2014")[1] == tables("2026")[1]).all()
    same = int(np.all(np.abs(g14 - g26) < 1e-12, 1).sum())
    assert same == 530 and g14.min() >= 0.0 and g26.min() < -0.99, (same, g14.min(), g26.min())
    t = (np.arange(8) + 36) / 23.976           # a frame of a 23.976 comp lasts 1 / 23.976 s, as in After Effects
    want = {"2026": [-0.878535, -0.403665, -0.018409, -0.124745, -0.014052, -0.403203, 0.182181, 0.357824],
            "2014": [0.629230, 0.437091, -0.103951, 0.115796, -0.283785, 0.241261, -0.437105, -0.566776]}
    for v in VERSIONS:
        got = wiggle(t, 12.0, 1.0, prop=10, seed=1, version=v)
        assert np.allclose(got, want[v], atol=2e-6), (v, got.tolist())
        print("%s: wiggle(12, 1) on X Rotation, seed 1 (layer 2), frames 36-43 at 23.976 fps: %s" % (v, " ".join("%+.6f" % q for q in got)))
    print("gradients equal in both versions: %d of %d; smallest gradient number: %.3f (2014), %.3f (2026)" % (same, B, g14.min(), g26.min()))
    print("selftest passed (the values are compared with values stored in this file: it shows that your Python gives our")
    print("numbers. That the 2026 numbers are After Effects' own is the job of tools/check_after_effects.py.)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--freq", type=float, default=12.0)
    ap.add_argument("--amp", type=float, default=1.0)
    ap.add_argument("--prop", type=int, default=10, help="property number: " + ", ".join("%d = %s" % (v, k) for k, v in PROPERTY.items()))
    ap.add_argument("--seed", type=float, default=1, help="the layer number minus 1 (0 = the top layer), or the seedRandom() value")
    ap.add_argument("--dim", type=int, default=0)
    ap.add_argument("--fps", type=float, default=23.976, help="frames a second; a frame lasts 1 / fps s, as in After Effects")
    ap.add_argument("--start", type=int, default=0, help="first frame")
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--version", default="2014", choices=VERSIONS)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    n = np.arange(a.start, a.start + a.frames)
    for k, v in zip(n, wiggle(n / a.fps, a.freq, a.amp, a.prop, a.seed, a.dim, version=a.version)):
        print("frame %d: %+.6f" % (k, v))


if __name__ == "__main__":
    sys.exit(main())
