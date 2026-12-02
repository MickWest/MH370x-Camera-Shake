import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recover import sliding_scores


def test_sliding_search_finds_embedded_motion_with_quadratic_drift():
    rng = np.random.default_rng(673)
    series = rng.normal(size=800)
    t = np.linspace(-1, 1, 120)
    measured = -2.3 * series[321:441] + 12 + 3*t - 4*t*t
    scores = sliding_scores(series, measured)
    assert np.argmax(np.abs(scores)) == 321
    assert abs(scores[321] + 1) < 1e-10


def test_scores_match_direct_projection():
    from recover import remove_drift
    rng = np.random.default_rng(16)
    series, measured = rng.normal(size=300), rng.normal(size=120)
    scores = sliding_scores(series, measured)
    direct_y, _ = remove_drift(measured)
    for start in (0, 53, 180):
        direct_x, _ = remove_drift(series[start:start+120])
        expected = np.dot(direct_x, direct_y) / np.linalg.norm(direct_x) / np.linalg.norm(direct_y)
        assert abs(scores[start] - expected) < 1e-12
