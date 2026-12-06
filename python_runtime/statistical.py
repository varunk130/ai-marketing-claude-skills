"""Statistical helpers for A/B tests, sample sizing, and CIs."""

import math
import random
from dataclasses import dataclass
from statistics import NormalDist


Z_BY_CONFIDENCE = {
    0.80: 1.282,
    0.90: 1.645,
    0.95: 1.96,
    0.99: 2.576,
}

Z_BY_POWER = {
    0.80: 0.842,
    0.90: 1.282,
}


def confidence_interval(
    successes: int, trials: int, confidence: float = 0.95
) -> tuple[float, float]:
    """Wald confidence interval for a single proportion."""
    if trials <= 0:
        raise ValueError("trials must be > 0")
    if not 0 <= successes <= trials:
        raise ValueError("successes must be between 0 and trials")
    z = Z_BY_CONFIDENCE.get(confidence)
    if z is None:
        raise ValueError(f"unsupported confidence: {confidence}")
    p = successes / trials
    margin = z * math.sqrt(p * (1 - p) / trials)
    return max(0.0, p - margin), min(1.0, p + margin)


def sample_size_for_proportion(
    baseline: float, mde: float, confidence: float = 0.95, power: float = 0.8
) -> int:
    """Approximate per-arm sample size for a 2-proportion z-test."""
    if not 0 < baseline < 1:
        raise ValueError("baseline must be in (0,1)")
    if not 0 < mde < 1:
        raise ValueError("mde must be in (0,1)")
    if baseline + mde >= 1:
        raise ValueError("baseline + mde must be < 1")
    z_alpha = Z_BY_CONFIDENCE.get(confidence)
    if z_alpha is None:
        raise ValueError(f"unsupported confidence: {confidence}")
    z_beta = Z_BY_POWER.get(power)
    if z_beta is None:
        raise ValueError(f"unsupported power: {power}")
    p1 = baseline
    p2 = baseline + mde
    p_bar = (p1 + p2) / 2
    numerator = (z_alpha * math.sqrt(2 * p_bar * (1 - p_bar))) + (
        z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    )
    n = (numerator**2) / (mde**2)
    return int(math.ceil(n))


def welch_t_test(
    mean_a: float, var_a: float, n_a: int,
    mean_b: float, var_b: float, n_b: int,
) -> float:
    """Return the Welch t statistic. Caller looks up p separately."""
    if n_a < 2 or n_b < 2:
        raise ValueError("each sample needs n>=2")
    se = math.sqrt(var_a / n_a + var_b / n_b)
    if se == 0:
        return 0.0
    return (mean_a - mean_b) / se


def _log_beta(a: float, b: float) -> float:
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def prob_b_beats_a(
    successes_a: int, trials_a: int,
    successes_b: int, trials_b: int,
    prior: tuple[float, float] = (1.0, 1.0),
) -> float:
    """P(rate_B > rate_A) under independent Beta-Binomial posteriors.

    Exact closed form (Evan Miller's sum), so the answer is deterministic and
    needs no sampling. The prior's alpha must be a whole number, which holds
    for the default Beta(1, 1); the loop runs alpha_B times.
    """
    for s, n in ((successes_a, trials_a), (successes_b, trials_b)):
        if n <= 0 or not 0 <= s <= n:
            raise ValueError("need 0 <= successes <= trials and trials > 0")
    a0, b0 = prior
    if a0 <= 0 or b0 <= 0 or a0 != int(a0):
        raise ValueError("prior must be (positive integer alpha, positive beta)")
    alpha_a, beta_a = a0 + successes_a, b0 + trials_a - successes_a
    alpha_b, beta_b = a0 + successes_b, b0 + trials_b - successes_b
    base = _log_beta(alpha_a, beta_a)
    total = 0.0
    for i in range(int(alpha_b)):
        total += math.exp(
            _log_beta(alpha_a + i, beta_a + beta_b)
            - math.log(beta_b + i)
            - _log_beta(1 + i, beta_b)
            - base
        )
    return min(1.0, max(0.0, total))


def thompson_allocation(
    arms: list[tuple[int, int]],
    draws: int = 10000,
    seed: int = 0,
    prior: tuple[float, float] = (1.0, 1.0),
) -> list[float]:
    """Traffic share per arm under Thompson sampling.

    `arms` is a list of (successes, trials). Each draw samples every arm's
    Beta posterior and credits the arm with the highest sample; the share of
    draws an arm wins is the share of the next batch of traffic it gets. This
    is also each arm's Monte Carlo probability of being best. There is no
    epsilon: exploration comes from posterior uncertainty, so arms with little
    data keep getting traffic until their posterior narrows.
    """
    if len(arms) < 2:
        raise ValueError("need at least two arms")
    if draws <= 0:
        raise ValueError("draws must be > 0")
    for s, n in arms:
        if n < 0 or not 0 <= s <= n:
            raise ValueError("need 0 <= successes <= trials")
    a0, b0 = prior
    rng = random.Random(seed)
    params = [(a0 + s, b0 + n - s) for s, n in arms]
    wins = [0] * len(arms)
    for _ in range(draws):
        samples = [rng.betavariate(a, b) for a, b in params]
        wins[samples.index(max(samples))] += 1
    return [w / draws for w in wins]


@dataclass
class CupedResult:
    adjusted: list[float]
    theta: float
    variance_reduction: float  # fraction of variance removed, equals corr(Y, X)^2


def cuped_adjust(y: list[float], x: list[float]) -> CupedResult:
    """CUPED: Y_adj = Y - theta * (X - mean(X)), theta = cov(Y, X) / var(X).

    `x` is each user's pre-experiment value of the metric (or a correlated
    covariate). Compute theta on control and treatment pooled, then compare
    arm means of `adjusted` with any test you would run on raw Y. The mean is
    unchanged; only noise drops, by corr(Y, X)^2.
    """
    if len(y) != len(x):
        raise ValueError("y and x must be the same length")
    if len(y) < 2:
        raise ValueError("need at least two observations")
    mx, my = sum(x) / len(x), sum(y) / len(y)
    var_x = sum((v - mx) ** 2 for v in x)
    var_y = sum((v - my) ** 2 for v in y)
    if var_x == 0:
        raise ValueError("covariate has zero variance")
    cov = sum((a - my) * (b - mx) for a, b in zip(y, x))
    theta = cov / var_x
    adjusted = [a - theta * (b - mx) for a, b in zip(y, x)]
    reduction = (cov * cov) / (var_x * var_y) if var_y else 0.0
    return CupedResult(adjusted=adjusted, theta=theta, variance_reduction=reduction)


@dataclass
class OddsRatio:
    odds_ratio: float
    lower: float
    upper: float
    p_value: float


def odds_ratio(
    won_with: int, lost_with: int, won_without: int, lost_without: int,
    confidence: float = 0.95,
) -> OddsRatio:
    """Odds ratio for a 2x2 table with a Woolf (log) confidence interval.

    OR > 1 means deals with the factor are more likely to be won. If any
    cell is zero, 0.5 is added to every cell (Haldane-Anscombe). The p-value
    is the two-sided Wald test on log(OR); with small cells prefer an exact
    test.
    """
    cells = [won_with, lost_with, won_without, lost_without]
    if any(c < 0 for c in cells):
        raise ValueError("counts must be >= 0")
    if (won_with + lost_with) == 0 or (won_without + lost_without) == 0:
        raise ValueError("each group needs at least one deal")
    z = Z_BY_CONFIDENCE.get(confidence)
    if z is None:
        raise ValueError(f"unsupported confidence: {confidence}")
    if 0 in cells:
        cells = [c + 0.5 for c in cells]
    a, b, c, d = cells
    log_or = math.log((a * d) / (b * c))
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    p = 2 * (1 - NormalDist().cdf(abs(log_or) / se))
    return OddsRatio(
        odds_ratio=math.exp(log_or),
        lower=math.exp(log_or - z * se),
        upper=math.exp(log_or + z * se),
        p_value=p,
    )
