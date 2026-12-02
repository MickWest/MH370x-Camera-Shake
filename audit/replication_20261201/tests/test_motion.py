import importlib.util
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / "motion.py"
spec = importlib.util.spec_from_file_location("replication_motion", SOURCE)
motion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(motion)


def test_subpixel_falling_edge():
    positions = np.array([20.0, 40.3, 65.7])
    grid = np.arange(100)[:, None]
    profiles = 100 * (1 - np.tanh((grid - positions) / 1.5))
    found = motion.peak_edges(profiles, 0)
    assert np.max(np.abs(found - positions)) < 0.06


def test_gradient_edge_independent_of_brightness_scale():
    grid = np.arange(100)[:, None]
    profiles = 100 * (1 - np.tanh((grid - 43.25) / 1.5))
    assert np.allclose(motion.peak_edges(profiles, 0), motion.peak_edges(3.1 * profiles + 17, 0))
