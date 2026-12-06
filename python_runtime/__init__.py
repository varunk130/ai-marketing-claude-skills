"""Python runtime for the AI Marketing Claude Skills library.

Each skill ships as a Markdown contract; this runtime provides shared
scoring, statistical, and IO helpers that the skills call into when
executed via Claude Code or another agent harness.
"""

from .scoring import (
    LeadScore,
    score_lead,
    score_account,
    blend_scores,
    deliverability_score,
    intent_score,
    qualification_score,
)
from .statistical import (
    confidence_interval,
    cuped_adjust,
    odds_ratio,
    prob_b_beats_a,
    sample_size_for_proportion,
    thompson_allocation,
    welch_t_test,
)
from .content import (
    decay_priority,
    readability,
)
from .io_helpers import (
    read_csv,
    write_csv,
    read_jsonl,
    write_jsonl,
)

__all__ = [
    "LeadScore",
    "score_lead",
    "score_account",
    "blend_scores",
    "deliverability_score",
    "intent_score",
    "qualification_score",
    "read_csv",
    "write_csv",
    "read_jsonl",
    "write_jsonl",
    "confidence_interval",
    "cuped_adjust",
    "odds_ratio",
    "prob_b_beats_a",
    "sample_size_for_proportion",
    "thompson_allocation",
    "welch_t_test",
    "readability",
    "decay_priority",
]
