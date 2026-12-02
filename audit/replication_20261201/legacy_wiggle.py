"""Independent NumPy reconstruction from ALGORITHM.md and CC 12.2.1 bytes.

No upstream Python is imported. The arithmetic follows the documented 1985
Perlin lattice and the statically read wrapper, not a live 2014 expression
engine. Inputs cover the finite coordinate range used by the experiment.
"""
from functools import lru_cache
import math
import numpy as np


@lru_cache(maxsize=2)
def _tables(version):
    if version not in ("2014", "2026"):
        raise ValueError("version must be '2014' or '2026'")
    state = 0x496347CD

    def draw():
        nonlocal state
        state = (1103515245 * state + 12345) & 0xFFFFFFFF
        return state

    gradients = np.empty((4096, 3), dtype=np.float64)
    for row in range(4096):
        values = []
        for _ in range(3):
            integer = (draw() & 8191) - 4096
            if version == "2014":
                integer &= 0xFFFFFFFF
            values.append(integer / 4096.0)
        x, y, z = values
        length = math.sqrt(x*x + y*y + z*z)
        gradients[row] = (x/length, y/length, z/length)
    permutation = np.arange(4096, dtype=np.int64)
    for row in range(4095, 0, -1):
        other = draw() & 4095
        permutation[row], permutation[other] = permutation[other], permutation[row]
    gradients.setflags(write=False)
    permutation.setflags(write=False)
    return gradients, permutation


def noise3(x, y, z, version="2014"):
    """Unit-amplitude 3D noise; arrays broadcast, and scalar inputs give 0-D arrays.

    Restrict the offset coordinates to the nonnegative signed-32-bit domain:
    outside it the compiled routine's truncation/overflow requires another
    contract. All experiment and verification points lie well inside it.
    """
    gradients, permutation = _tables(version)
    coordinates = np.broadcast_arrays(*[np.asarray(v, dtype=float) for v in (x, y, z)])
    shifted = [value + 65536.0 for value in coordinates]
    if any(np.any(~np.isfinite(v) | (v < 0) | (v >= 2**31)) for v in shifted):
        raise ValueError("coordinates outside the verified lattice domain")
    integer = [v.astype(np.int64) for v in shifted]
    fraction = [v - n for v, n in zip(shifted, integer)]
    cell = [n & 4095 for n in integer]
    weights = [f*f*(3.0 - 2.0*f) for f in fraction]

    def corner(dx, dy, dz):
        # Two permutation reads, followed by z; a third permutation is wrong.
        first = permutation[(cell[0] + dx) & 4095]
        second = permutation[(first + cell[1] + dy) & 4095]
        gradient = gradients[(second + cell[2] + dz) & 4095]
        return (gradient[..., 0]*(fraction[0]-dx)
                + gradient[..., 1]*(fraction[1]-dy)
                + gradient[..., 2]*(fraction[2]-dz))

    def blend(a, b, w):
        return a + w*(b-a)

    low = blend(blend(corner(0, 0, 0), corner(1, 0, 0), weights[0]),
                blend(corner(0, 1, 0), corner(1, 1, 0), weights[0]), weights[1])
    high = blend(blend(corner(0, 0, 1), corner(1, 0, 1), weights[0]),
                 blend(corner(0, 1, 1), corner(1, 1, 1), weights[0]), weights[1])
    return np.asarray(blend(low, high, weights[2]) * (3.0 if version == "2014" else 2.4))


def wiggle(times, frequency, prop=10, seed=1, version="2014", dim=0):
    """Single-octave, amplitude-one contribution, without the property's baseline.

    The static wrapper mapping is used at exact times. A 2014 layer's time
    quantization is unverified; this function does not claim to emulate it.
    """
    if dim not in (0, 1, 2):
        raise ValueError("dim must be 0, 1 or 2")
    times = np.asarray(times, dtype=float)
    if np.any(~np.isfinite(times)) or np.any(np.abs(times) > 10800):
        raise ValueError("times must be finite and within +/-10800 seconds")
    if not all(np.isfinite(v) for v in (frequency, prop, seed)):
        raise ValueError("frequency, prop and seed must be finite")
    a = prop / 7.3923 + 0.17312
    b = dim / 2.5271 + seed * 0.3373 + 0.47512
    c = frequency * (times + 0.761234) + seed * 0.5123
    point = ((c, b, a), (a, c, b), (a, b, c))[dim]
    return noise3(*point, version=version)
