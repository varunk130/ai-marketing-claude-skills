"""Tests for the statistical helpers."""

import random
import statistics
import unittest

from python_runtime.statistical import (
    confidence_interval,
    cuped_adjust,
    odds_ratio,
    prob_b_beats_a,
    sample_size_for_proportion,
    thompson_allocation,
)


class ConfidenceIntervalTests(unittest.TestCase):
    def test_interval_brackets_observed_rate(self):
        lo, hi = confidence_interval(120, 1000)
        self.assertLess(lo, 0.12)
        self.assertGreater(hi, 0.12)

    def test_rejects_more_successes_than_trials(self):
        with self.assertRaisesRegex(ValueError, "successes"):
            confidence_interval(12, 10)

    def test_rejects_negative_successes(self):
        with self.assertRaisesRegex(ValueError, "successes"):
            confidence_interval(-1, 10)

    def test_rejects_unsupported_confidence(self):
        with self.assertRaises(ValueError):
            confidence_interval(5, 10, confidence=0.97)


class SampleSizeTests(unittest.TestCase):
    def test_known_value(self):
        # 5% -> 6% at 95% confidence / 80% power is ~8.2k per arm.
        self.assertEqual(sample_size_for_proportion(0.05, 0.01), 8161)

    def test_higher_power_needs_more_samples(self):
        self.assertGreater(
            sample_size_for_proportion(0.05, 0.01, power=0.9),
            sample_size_for_proportion(0.05, 0.01, power=0.8),
        )

    def test_rejects_unsupported_confidence(self):
        with self.assertRaisesRegex(ValueError, "confidence"):
            sample_size_for_proportion(0.05, 0.01, confidence=0.97)

    def test_rejects_unsupported_power(self):
        with self.assertRaisesRegex(ValueError, "power"):
            sample_size_for_proportion(0.05, 0.01, power=0.95)

    def test_rejects_target_rate_above_one(self):
        with self.assertRaisesRegex(ValueError, "baseline \\+ mde"):
            sample_size_for_proportion(0.95, 0.06)


class ProbBBeatsATests(unittest.TestCase):
    def test_known_value(self):
        # 10.0% vs 13.0% on 1,000 users each, Beta(1,1) prior.
        self.assertAlmostEqual(prob_b_beats_a(100, 1000, 130, 1000), 0.9822, places=4)

    def test_identical_data_is_a_coin_flip(self):
        self.assertAlmostEqual(prob_b_beats_a(50, 1000, 50, 1000), 0.5, places=9)

    def test_complement(self):
        p = prob_b_beats_a(5, 40, 9, 40)
        q = prob_b_beats_a(9, 40, 5, 40)
        self.assertAlmostEqual(p + q, 1.0, places=9)

    def test_matches_seeded_monte_carlo(self):
        rng = random.Random(42)
        draws = 20000
        wins = sum(
            rng.betavariate(1 + 9, 1 + 31) > rng.betavariate(1 + 5, 1 + 35)
            for _ in range(draws)
        )
        self.assertAlmostEqual(prob_b_beats_a(5, 40, 9, 40), wins / draws, delta=0.01)

    def test_rejects_bad_counts(self):
        with self.assertRaises(ValueError):
            prob_b_beats_a(11, 10, 5, 10)

    def test_rejects_fractional_prior_alpha(self):
        with self.assertRaises(ValueError):
            prob_b_beats_a(1, 10, 2, 10, prior=(0.5, 0.5))


class ThompsonAllocationTests(unittest.TestCase):
    def test_shares_sum_to_one(self):
        shares = thompson_allocation([(40, 1000), (52, 1000), (45, 1000)])
        self.assertAlmostEqual(sum(shares), 1.0, places=9)

    def test_is_deterministic_for_a_seed(self):
        arms = [(40, 1000), (52, 1000)]
        self.assertEqual(thompson_allocation(arms, seed=3), thompson_allocation(arms, seed=3))

    def test_agrees_with_exact_probability_of_being_best(self):
        share_b = thompson_allocation([(100, 1000), (130, 1000)], draws=20000)[1]
        self.assertAlmostEqual(share_b, prob_b_beats_a(100, 1000, 130, 1000), delta=0.01)

    def test_no_data_splits_evenly(self):
        for share in thompson_allocation([(0, 0)] * 3, draws=30000):
            self.assertAlmostEqual(share, 1 / 3, delta=0.02)

    def test_uncertain_arm_keeps_exploration_traffic(self):
        # Arm 3 has 10x less data; its wide posterior earns it traffic
        # even though its observed rate is not the best.
        shares = thompson_allocation([(40, 1000), (52, 1000), (5, 100)])
        self.assertGreater(shares[2], 0.2)

    def test_rejects_single_arm(self):
        with self.assertRaises(ValueError):
            thompson_allocation([(1, 10)])


class CupedTests(unittest.TestCase):
    def setUp(self):
        rng = random.Random(1)
        self.x = [rng.gauss(10, 3) for _ in range(5000)]
        # Outcome = 0.8 * pre-period value + independent noise.
        self.y = [0.8 * v + rng.gauss(0, 2) for v in self.x]

    def test_recovers_theta(self):
        self.assertAlmostEqual(cuped_adjust(self.y, self.x).theta, 0.8, delta=0.03)

    def test_reduction_matches_observed_variance_drop(self):
        r = cuped_adjust(self.y, self.x)
        observed = 1 - statistics.pvariance(r.adjusted) / statistics.pvariance(self.y)
        self.assertAlmostEqual(r.variance_reduction, observed, places=9)
        # Theory: 0.8^2*9 / (0.8^2*9 + 4) = 0.59
        self.assertAlmostEqual(r.variance_reduction, 0.59, delta=0.03)

    def test_mean_is_preserved(self):
        r = cuped_adjust(self.y, self.x)
        self.assertAlmostEqual(statistics.fmean(r.adjusted), statistics.fmean(self.y), places=9)

    def test_uncorrelated_covariate_removes_almost_nothing(self):
        rng = random.Random(2)
        noise = [rng.gauss(0, 1) for _ in self.y]
        self.assertLess(cuped_adjust(self.y, noise).variance_reduction, 0.01)

    def test_rejects_constant_covariate(self):
        with self.assertRaises(ValueError):
            cuped_adjust([1.0, 2.0, 3.0], [5.0, 5.0, 5.0])


class OddsRatioTests(unittest.TestCase):
    def test_known_table(self):
        # OR = (20*20)/(10*10) = 4, log SE = sqrt(0.3)
        r = odds_ratio(20, 10, 10, 20)
        self.assertAlmostEqual(r.odds_ratio, 4.0)
        self.assertAlmostEqual(r.lower, 1.367, places=3)
        self.assertAlmostEqual(r.upper, 11.703, places=3)
        self.assertAlmostEqual(r.p_value, 0.0114, places=4)

    def test_no_association(self):
        r = odds_ratio(10, 10, 10, 10)
        self.assertAlmostEqual(r.odds_ratio, 1.0)
        self.assertAlmostEqual(r.p_value, 1.0)

    def test_zero_cell_uses_haldane_correction(self):
        r = odds_ratio(5, 0, 3, 4)
        self.assertAlmostEqual(r.odds_ratio, (5.5 * 4.5) / (0.5 * 3.5))

    def test_rejects_empty_group(self):
        with self.assertRaises(ValueError):
            odds_ratio(0, 0, 3, 4)


if __name__ == "__main__":
    unittest.main()
