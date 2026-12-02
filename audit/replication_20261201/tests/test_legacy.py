"""Mathematical invariants, independent of upstream recorded fit numbers."""
import sys
from pathlib import Path
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from legacy_wiggle import noise3, wiggle


@pytest.mark.parametrize("version", ["2014", "2026"])
def test_integer_lattice_zero(version):
    grid = np.arange(-10, 11)
    np.testing.assert_array_equal(noise3(grid, 3, -7, version), np.zeros_like(grid))


@pytest.mark.parametrize("version", ["2014", "2026"])
def test_period_and_broadcast(version):
    points = np.random.default_rng(841).uniform(-20, 20, (3, 100))
    original = noise3(*points, version)
    for axis in range(3):
        shifted = points.copy()
        shifted[axis] += 4096
        np.testing.assert_allclose(noise3(*shifted, version), original, atol=2e-10, rtol=0)
    np.testing.assert_array_equal(noise3(points[0], 0.5, 0.25, version),
                                  noise3(points[0], np.full(100, .5), .25, version))


def test_versions_are_distinct_and_deterministic():
    times = np.arange(40) / 24
    first = wiggle(times, 12)
    np.testing.assert_array_equal(first, wiggle(times, 12))
    assert np.max(abs(first-wiggle(times, 12, version="2026"))) > .1


def test_invalid_inputs():
    with pytest.raises(ValueError):
        wiggle([np.nan], 12)
    with pytest.raises(ValueError):
        wiggle([0], 12, dim=3)
    with pytest.raises(ValueError):
        noise3(-70000, 0, 0)
    with pytest.raises(ValueError):
        noise3(0, 0, 0, version="unknown")
