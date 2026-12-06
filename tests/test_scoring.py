"""Tests for the scoring module."""

import math
import re
import unittest
from pathlib import Path

from python_runtime.scoring import (
    DEFAULT_WEIGHTS,
    DELIVERABILITY_CHECKS,
    INTENT_CHANNEL_WEIGHTS,
    INTENT_SIGNAL_POINTS,
    QUALIFICATION_WEIGHTS,
    blend_scores,
    deliverability_score,
    intent_score,
    qualification_score,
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


README = Path(__file__).resolve().parent.parent / "sales-pipeline" / "README.md"
DOC_CHANNELS = {"Website": "website", "Email": "email", "LinkedIn": "linkedin", "Call": "calls"}

HOT_LEAD = {
    "website": {"pricing_page", "case_studies", "return_visit", "three_plus_pages"},
    "email": {"opened_3_plus", "clicked_cta", "replied"},
    "linkedin": {"connected", "commented"},
    "calls": {"demo_booked"},
}


class IntentScoreTests(unittest.TestCase):
    def test_each_channel_sums_to_100(self):
        for channel, table in INTENT_SIGNAL_POINTS.items():
            with self.subTest(channel=channel):
                self.assertEqual(sum(table.values()), 100)

    def test_readme_signal_points_match_code(self):
        text = README.read_text(encoding="utf-8")
        for label, channel in DOC_CHANNELS.items():
            line = re.search(rf"^{label} signals: (.*)$", text, re.MULTILINE).group(1)
            doc_points = sorted(int(p) for p in re.findall(r"\((\d+)pts\)", line))
            with self.subTest(channel=channel):
                self.assertEqual(doc_points, sorted(INTENT_SIGNAL_POINTS[channel].values()))

    def test_readme_channel_weights_match_code(self):
        text = README.read_text(encoding="utf-8")
        formula = re.search(r"^Intent = (.*)$", text, re.MULTILINE).group(1)
        doc = {DOC_CHANNELS.get(n, n.lower()): float(w) for n, w in re.findall(r"\((\w+) \* ([\d.]+)\)", formula)}
        self.assertEqual(doc, INTENT_CHANNEL_WEIGHTS)

    def test_readme_lead_weights_match_code(self):
        text = README.read_text(encoding="utf-8")
        doc = {k: float(w) for k, w in re.findall(r"^\| (\w+) \| ([\d.]+) \|$", text, re.MULTILINE)}
        self.assertEqual(doc, DEFAULT_WEIGHTS)

    def test_worked_example(self):
        r = intent_score(HOT_LEAD)
        self.assertEqual(r["channels"], {"website": 90, "email": 90, "linkedin": 45, "calls": 50})
        self.assertEqual((r["total"], r["route"]), (72.75, "sales"))
        lead = score_lead({"title_match": 90, "company_size": 70, "industry_match": 80,
                           "intent_signal": r["total"], "engagement": 70, "tech_stack_match": 50})
        self.assertEqual((lead.total, lead.band), (75.05, "B"))

    def test_low_intent_routes_to_marketing(self):
        r = intent_score({"website": {"pricing_page", "docs"}, "email": {"opened_3_plus"}})
        self.assertEqual((r["total"], r["route"]), (19.0, "marketing"))

    def test_rejects_unknown_signal(self):
        with self.assertRaises(ValueError):
            intent_score({"website": {"pricng_page"}})


PLAYBOOK = Path(__file__).resolve().parent.parent / "sales-playbook" / "README.md"
EXAMPLE_DEAL = {
    "metrics": "complete", "economic_buyer": "partial", "decision_process": "partial",
    "decision_criteria": "complete", "paper_process": "missing", "implicate_pain": "partial",
    "champion": "complete", "competition": "partial", "budget": "partial", "timeline": "complete",
}


class QualificationTests(unittest.TestCase):
    def test_weights_sum_to_one(self):
        self.assertAlmostEqual(sum(QUALIFICATION_WEIGHTS.values()), 1.0)

    def test_bant_authority_and_need_are_not_scored_twice(self):
        self.assertNotIn("authority", QUALIFICATION_WEIGHTS)
        self.assertNotIn("need", QUALIFICATION_WEIGHTS)

    def test_readme_weights_match_code(self):
        rows = re.findall(r"^\| ([A-Z][\w ()]+?) \| (\d+)% \|", PLAYBOOK.read_text(encoding="utf-8"), re.MULTILINE)
        doc = {re.sub(r" \(BANT\)$", "", n).lower().replace(" ", "_"): int(w) / 100 for n, w in rows}
        self.assertEqual(doc, QUALIFICATION_WEIGHTS)

    def test_worked_example(self):
        r = qualification_score(EXAMPLE_DEAL)
        self.assertEqual(r["score"], 70.0)
        self.assertEqual(r["gaps"][0], "paper_process")

    def test_all_complete_is_100_and_empty_is_0(self):
        self.assertEqual(qualification_score({c: "complete" for c in QUALIFICATION_WEIGHTS})["score"], 100.0)
        self.assertEqual(qualification_score({})["score"], 0.0)

    def test_rejects_unknown_level(self):
        with self.assertRaises(ValueError):
            qualification_score({"metrics": "mostly"})


if __name__ == "__main__":
    unittest.main()
