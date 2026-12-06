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
