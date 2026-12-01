"""Independent invariants for the bounded empirical chance calculation."""
import importlib.util
from pathlib import Path
import unittest

import numpy as np

SPEC = importlib.util.spec_from_file_location("chance", Path(__file__).resolve().parents[1] / "chance.py")
chance = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(chance)


class ChanceTests(unittest.TestCase):
    def test_joint_surrogates_preserve_spectra_cross_spectrum_and_nyquist(self):
        rng = np.random.default_rng(413)
        alternating = (-1.0) ** np.arange(240)
        motion = rng.normal(size=(2, 240)) + np.array([[2.0], [-0.8]]) * alternating
        original = np.fft.rfft(motion, axis=-1)
        draws = chance.phase_surrogates(motion, 7, rng)
        spectra = np.fft.rfft(draws, axis=-1)
        np.testing.assert_allclose(np.abs(spectra), np.broadcast_to(np.abs(original), spectra.shape), atol=1e-11)
        cross = spectra[:, 0] * spectra[:, 1].conj()
        np.testing.assert_allclose(cross, np.broadcast_to(original[0] * original[1].conj(), cross.shape), atol=1e-10)
        self.assertTrue(np.all(spectra[:, :, -1].imag == 0))
        self.assertGreater(np.max(np.abs(draws[0] - motion)), 0.1)

    def test_search_recovers_planted_templates_with_free_sign_and_size(self):
        rng = np.random.default_rng(85)
        bank = rng.normal(size=(17, 240))
        bank = chance.normalize(chance.detrend(bank))
        target = np.array([3.0 * bank[4] + 8, -0.01 * bank[12] - 20])
        score, index = chance.search_bank(bank, target[None])
        np.testing.assert_array_equal(index, [[4, 12]])
        np.testing.assert_allclose(score, [[1, 1]], atol=1e-12)
        self.assertAlmostEqual(chance.joint_scores(score)[0], 1.0)

    def test_templates_and_all_targets_have_identical_polynomial_freedom(self):
        plan = dict(frames=64, offsets=[0, 2], frequencies=[1], properties=[10],
                    seeds=[0], fps=24, phases=[0], dimensions=[0], version="2014")
        signal = lambda t: np.sin(13*t) + 0.2*np.sin(4*t)
        plain = lambda times, frequency, **kwargs: signal(times)
        nuisance = lambda times, frequency, **kwargs: signal(times) + 8 - 3*times + 0.7*times**2
        bank, _ = chance.build_bank(plain, plan)
        altered_bank, _ = chance.build_bank(nuisance, plan)
        np.testing.assert_allclose(bank, altered_bank, atol=1e-12)
        n = np.arange(64)
        trend = 20 + 0.3*n - 0.01*n*n
        # Treat these as observed and surrogate targets in the same search call.
        targets = np.array([[bank[0], bank[1]], [bank[0] + trend, bank[1] - trend]])
        score, index = chance.search_bank(bank, targets)
        np.testing.assert_allclose(score, 1, atol=1e-12)
        np.testing.assert_array_equal(index, [[0, 1], [0, 1]])

    def test_detrend_removes_quadratic_and_mean(self):
        n = np.arange(240)
        motion = np.array([2 + 0.5*n - 0.03*n*n, 8 - 2*n + 0.001*n*n])
        np.testing.assert_allclose(chance.detrend(motion), 0, atol=1e-10)

    def test_joint_score_does_not_multiply_axes(self):
        np.testing.assert_allclose(chance.joint_scores(np.array([[0.9, 0.6], [0.4, 0.8]])), [0.6, 0.4])

    def test_finite_monte_carlo_resolution_and_upper_bound(self):
        result = chance.calibration(0.9, np.arange(99) / 110)
        self.assertEqual(result["exceedances"], 0)
        self.assertAlmostEqual(result["p_monte_carlo"], 0.01)
        self.assertAlmostEqual(result["upper_95_one_sided"], 1 - 0.05**(1/99))
        ties = chance.calibration(0.8, np.array([0.8, 0.9, 0.1]))
        self.assertEqual(ties["exceedances"], 2)
        self.assertEqual(ties["p_monte_carlo"], 0.75)


if __name__ == "__main__":
    unittest.main()
