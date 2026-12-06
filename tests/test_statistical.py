"""Tests for the statistical helpers."""

import unittest

from python_runtime.statistical import confidence_interval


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


if __name__ == "__main__":
    unittest.main()
