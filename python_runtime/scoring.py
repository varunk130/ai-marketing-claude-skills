"""Lead and account scoring used by multiple marketing skills."""

from dataclasses import dataclass, field


DEFAULT_WEIGHTS: dict[str, float] = {
    "title_match": 0.25,
    "company_size": 0.15,
    "industry_match": 0.15,
    "intent_signal": 0.20,
    "engagement": 0.15,
    "tech_stack_match": 0.10,
}


@dataclass
class LeadScore:
    total: float
    band: str
    breakdown: dict[str, float] = field(default_factory=dict)


def _band(total: float) -> str:
    if total >= 80:
        return "A"
    if total >= 60:
        return "B"
    if total >= 40:
        return "C"
    return "D"


def score_lead(features: dict[str, float], weights: dict[str, float] | None = None) -> LeadScore:
    """Score a lead 0..100 from feature -> raw_score (0..100) inputs."""
    weights = weights or DEFAULT_WEIGHTS
    breakdown: dict[str, float] = {}
    total = 0.0
    for k, w in weights.items():
        raw = float(features.get(k, 0.0))
        contribution = round(raw * w, 3)
        breakdown[k] = contribution
        total += contribution
    total = round(min(100.0, max(0.0, total)), 2)
    return LeadScore(total=total, band=_band(total), breakdown=breakdown)


def score_account(leads: list[dict[str, float]]) -> LeadScore:
    """Aggregate lead scores into an account score (mean of top quartile)."""
    if not leads:
        return LeadScore(total=0.0, band=_band(0.0))
    scored = sorted((score_lead(f).total for f in leads), reverse=True)
    cut = max(1, len(scored) // 4)
    top = scored[:cut]
    total = round(sum(top) / len(top), 2)
    return LeadScore(total=total, band=_band(total))


def blend_scores(*scores: LeadScore, weights: list[float] | None = None) -> LeadScore:
    if not scores:
        return LeadScore(total=0.0, band=_band(0.0))
    weights = weights or [1.0 / len(scores)] * len(scores)
    if len(weights) != len(scores):
        raise ValueError(f"got {len(weights)} weights for {len(scores)} scores")
    total = round(sum(s.total * w for s, w in zip(scores, weights)), 2)
    return LeadScore(total=total, band=_band(total))


# Deliverability: authentication and warmup are hard requirements (60 pts);
# the other 40 pts are health signals to watch once sending starts.
DELIVERABILITY_CHECKS: dict[str, tuple[int, bool]] = {
    # name: (points, hard requirement)
    "spf_valid": (15, True),
    "dkim_valid": (15, True),
    "dmarc_valid": (15, True),
    "warmup_complete": (15, True),
    "bounce_rate_under_2pct": (10, False),
    "spam_complaints_under_0_1pct": (10, False),
    "reply_rate_over_2pct": (10, False),
    "domain_older_than_30d": (10, False),
}


@dataclass
class DeliverabilityScore:
    total: int
    ready_to_send: bool
    failed: list[str] = field(default_factory=list)


def deliverability_score(
    *,
    spf: bool,
    dkim: bool,
    dmarc: bool,
    warmup_complete: bool,
    bounce_rate: float,
    spam_complaint_rate: float,
    reply_rate: float,
    domain_age_days: int,
) -> DeliverabilityScore:
    """Score a sending domain 0..100 and say whether it may send at all.

    Rates are fractions (0.015 = 1.5%). `ready_to_send` is False whenever a
    hard requirement fails, regardless of the total.
    """
    passed = {
        "spf_valid": spf,
        "dkim_valid": dkim,
        "dmarc_valid": dmarc,
        "warmup_complete": warmup_complete,
        "bounce_rate_under_2pct": bounce_rate < 0.02,
        "spam_complaints_under_0_1pct": spam_complaint_rate < 0.001,
        "reply_rate_over_2pct": reply_rate > 0.02,
        "domain_older_than_30d": domain_age_days > 30,
    }
    total = sum(DELIVERABILITY_CHECKS[k][0] for k, ok in passed.items() if ok)
    failed = [k for k, ok in passed.items() if not ok]
    ready = all(passed[k] for k, (_, hard) in DELIVERABILITY_CHECKS.items() if hard)
    return DeliverabilityScore(total=total, ready_to_send=ready, failed=failed)


# Intent: each channel scores 0..100 from the signals observed, then the
# channels are blended. These tables are the ones documented in
# sales-pipeline/README.md; tests/test_scoring.py checks the two agree.
INTENT_CHANNEL_WEIGHTS: dict[str, float] = {
    "website": 0.35,
    "email": 0.25,
    "linkedin": 0.25,
    "calls": 0.15,
}
INTENT_SIGNAL_POINTS: dict[str, dict[str, int]] = {
    "website": {"pricing_page": 30, "case_studies": 20, "docs": 10, "return_visit": 20, "three_plus_pages": 20},
    "email": {"opened_3_plus": 20, "clicked_cta": 30, "replied": 40, "forwarded": 10},
    "linkedin": {"viewed_profile": 15, "liked_post": 10, "commented": 25, "connected": 20, "messaged": 30},
    "calls": {"inbound_call": 40, "demo_booked": 50, "customer_referral": 10},
}
HIGH_INTENT, MEDIUM_INTENT = 70, 40


def intent_score(signals: dict[str, set[str] | list[str]]) -> dict[str, object]:
    """Blend observed signals into a 0..100 intent score and a route.

    `signals` maps channel -> names of signals seen, e.g.
    {"website": {"pricing_page", "return_visit"}, "calls": {"demo_booked"}}.
    Unknown channels or signal names raise, so typos cannot score silently.
    """
    channels: dict[str, int] = {}
    for channel, seen in signals.items():
        if channel not in INTENT_SIGNAL_POINTS:
            raise ValueError(f"unknown channel: {channel}")
        table = INTENT_SIGNAL_POINTS[channel]
        unknown = set(seen) - set(table)
        if unknown:
            raise ValueError(f"unknown {channel} signals: {sorted(unknown)}")
        channels[channel] = sum(table[s] for s in set(seen))
    total = round(sum(INTENT_CHANNEL_WEIGHTS[c] * channels.get(c, 0) for c in INTENT_CHANNEL_WEIGHTS), 2)
    route = "sales" if total > HIGH_INTENT else "nurture" if total >= MEDIUM_INTENT else "marketing"
    return {"total": total, "route": route, "channels": channels}


# MEDDPICC plus the two BANT items MEDDPICC lacks. BANT Authority and Need are
# deliberately absent: they are Economic Buyer and Metrics/Implicate Pain.
QUALIFICATION_WEIGHTS: dict[str, float] = {
    "metrics": 0.15,
    "economic_buyer": 0.15,
    "decision_process": 0.10,
    "decision_criteria": 0.10,
    "paper_process": 0.05,
    "implicate_pain": 0.10,
    "champion": 0.15,
    "competition": 0.10,
    "budget": 0.05,
    "timeline": 0.05,
}
QUALIFICATION_POINTS = {"complete": 10, "partial": 5, "missing": 0}


def qualification_score(status: dict[str, str]) -> dict[str, object]:
    """Deal qualification 0..100 from criterion -> complete | partial | missing.

    Criteria left out count as missing. Returns the score and the gaps
    (missing first, then partial), each list ordered by weight.
    """
    unknown = set(status) - set(QUALIFICATION_WEIGHTS)
    if unknown:
        raise ValueError(f"unknown criteria: {sorted(unknown)}")
    total = 0.0
    for criterion, weight in QUALIFICATION_WEIGHTS.items():
        level = status.get(criterion, "missing")
        if level not in QUALIFICATION_POINTS:
            raise ValueError(f"{criterion}: {level!r} is not complete, partial, or missing")
        total += weight * QUALIFICATION_POINTS[level]
    by_weight = sorted(QUALIFICATION_WEIGHTS, key=lambda c: -QUALIFICATION_WEIGHTS[c])
    gaps = [c for c in by_weight if status.get(c, "missing") == "missing"]
    gaps += [c for c in by_weight if status.get(c) == "partial"]
    return {"score": round(total * 10, 2), "gaps": gaps}
