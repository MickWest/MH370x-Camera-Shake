"""Known-signal recovery and a destructive validation-data leakage control.

The expected gains and drift come from how the fixture is constructed, rather
than from the fitted output or any published measurement table.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from legacy_wiggle import wiggle
from recover import evaluate_pair, refine_pair


def planted_pair():
    frames = np.arange(240)
    settings = [
        dict(frequency=13, prop=11, seed=2, dim=0, offset=36),
        dict(frequency=12, prop=10, seed=1, dim=0, offset=36),
    ]
    x = wiggle((frames + 36.25) / 24, 13, prop=11, seed=2)
    y = wiggle((frames + 36.25) / 24, 12, prop=10, seed=1)
    data = np.column_stack([
        .7*x - .1*y + .2*(frames/240)**2,
        -.1*x + .9*y + .3*frames/240,
    ])
    return data, settings


def test_planted_pair_recovers_known_gains_drift_and_validation():
    data, settings = planted_pair()
    result = evaluate_pair(data, settings, "2014", 24, .25)
    np.testing.assert_allclose(result["coefficients"],
                               [[.7, -.1], [-.1, .9], [0, .3/240], [.4/240, 0]],
                               atol=1e-12, rtol=0)
    for axis in result["axes"].values():
        assert axis["validation_r"] > 1 - 1e-12
        assert axis["validation_step_rmse_pixels"] < 1e-12


def test_validation_replacement_cannot_change_fit_or_clock_selection():
    data, settings = planted_pair()
    altered = data.copy()
    altered[120:] += np.random.default_rng(5).normal(0, 5, (120, 2))
    before = refine_pair(data, settings, "2014")
    after = refine_pair(altered, settings, "2014")
    assert before["fps"] == after["fps"] == 24
    assert before["phase_frames"] == after["phase_frames"] == .25
    np.testing.assert_array_equal(before["coefficients"], after["coefficients"])
    assert before["train_step_mse"] == after["train_step_mse"]
    for name in ("x", "y"):
        assert before["axes"][name]["validation_r"] > .999999
        assert abs(after["axes"][name]["validation_r"]) < .2
        assert after["axes"][name]["validation_step_rmse_pixels"] > 5
