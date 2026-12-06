"""Tests for the scoring module."""

import math
import unittest

from python_runtime.scoring import (
    DEFAULT_WEIGHTS,
    DELIVERABILITY_CHECKS,
    blend_scores,
    deliverability_score,
    score_account,
    score_lead,
)


PERFECT = {k: 100 for k in DEFAULT_WEIGHTS}
ZERO = {k: 0 for k in DEFAULT_WEIGHTS}


class ScoringTests(unittest.TestCase):
    def test_perfect_lead_is_band_a(self):
        s = score_lead(PERFECT)
        self.assertGreaterEqual(s.total, 80)
        self.assertEqual(s.band, "A")

    def test_zero_lead_is_band_d(self):
        s = score_lead(ZERO)
        self.assertEqual(s.total, 0.0)
        self.assertEqual(s.band, "D")

    def test_breakdown_sums_to_total(self):
        s = score_lead(PERFECT)
        self.assertTrue(math.isclose(sum(s.breakdown.values()), s.total, rel_tol=1e-3))

    def test_account_aggregates_top_quartile(self):
        leads = [PERFECT, PERFECT, ZERO, ZERO]
        s = score_account(leads)
        self.assertGreaterEqual(s.total, 80)

    def test_blend_respects_weights(self):
        a = score_lead(PERFECT)
        b = score_lead(ZERO)
        blended = blend_scores(a, b, weights=[0.75, 0.25])
        self.assertGreater(blended.total, 50)

    def test_blend_rejects_mismatched_weights(self):
        a = score_lead(PERFECT)
        b = score_lead(ZERO)
        with self.assertRaises(ValueError):
            blend_scores(a, b, weights=[1.0])


HEALTHY_DOMAIN = dict(
    spf=True, dkim=True, dmarc=True, warmup_complete=True,
    bounce_rate=0.01, spam_complaint_rate=0.0005, reply_rate=0.03, domain_age_days=120,
)


class DeliverabilityTests(unittest.TestCase):
    def test_points_sum_to_100(self):
        self.assertEqual(sum(p for p, _ in DELIVERABILITY_CHECKS.values()), 100)

    def test_healthy_domain_scores_100(self):
        s = deliverability_score(**HEALTHY_DOMAIN)
        self.assertEqual((s.total, s.ready_to_send, s.failed), (100, True, []))

    def test_missing_dmarc_blocks_sending_despite_high_score(self):
        s = deliverability_score(**{**HEALTHY_DOMAIN, "dmarc": False})
        self.assertEqual(s.total, 85)
        self.assertFalse(s.ready_to_send)
        self.assertEqual(s.failed, ["dmarc_valid"])

    def test_soft_signals_lower_score_but_do_not_block(self):
        s = deliverability_score(**{**HEALTHY_DOMAIN, "bounce_rate": 0.04, "domain_age_days": 10})
        self.assertEqual(s.total, 80)
        self.assertTrue(s.ready_to_send)


if __name__ == "__main__":
    unittest.main()
