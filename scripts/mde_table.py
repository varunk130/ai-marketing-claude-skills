"""Generate the sample-size tables in creative-ops/README.md.

    python -m scripts.mde_table

Everything comes from python_runtime.statistical.sample_size_for_proportion
(two-sided, 95% confidence, 80% power). tests/test_mde_table.py fails if the
README drifts from this output.
"""

from __future__ import annotations

from python_runtime.statistical import sample_size_for_proportion

BASELINES = (0.004, 0.005, 0.010)
RELATIVE_MDES = (0.05, 0.10, 0.20, 0.30, 0.50)
WEEKLY_IMPRESSIONS = (2_000, 5_000, 20_000, 100_000, 500_000)
WEEKS = (1, 2, 4)
REFERENCE_CTR = 0.005
START, END = "<!-- mde-table:start -->", "<!-- mde-table:end -->"


def per_arm(baseline: float, relative_mde: float) -> int:
    return sample_size_for_proportion(baseline, baseline * relative_mde)


def smallest_detectable_lift(baseline: float, total_impressions: int, arms: int = 2) -> float:
    """Smallest relative lift a test of `arms` equal arms can detect, by bisection."""
    lo, hi = 1e-4, (0.999 - baseline) / baseline
    if per_arm(baseline, hi) * arms > total_impressions:
        return float("inf")
    for _ in range(60):
        mid = (lo + hi) / 2
        if per_arm(baseline, mid) * arms <= total_impressions:
            hi = mid
        else:
            lo = mid
    return hi


def render() -> str:
    lines = [
        "Impressions needed **per arm** (95% confidence, 80% power):",
        "",
        "| Baseline CTR | " + " | ".join(f"{m:.0%} lift" for m in RELATIVE_MDES) + " |",
        "|---:|" + "---:|" * len(RELATIVE_MDES),
    ]
    for b in BASELINES:
        cells = " | ".join(f"{per_arm(b, m):,}" for m in RELATIVE_MDES)
        lines.append(f"| {b:.1%} | {cells} |")
    lines += [
        "",
        f"Smallest relative CTR lift a **2-arm** test can detect at a {REFERENCE_CTR:.1%} baseline:",
        "",
        "| Weekly impressions (all arms) | " + " | ".join(f"{w} wk" for w in WEEKS) + " |",
        "|---:|" + "---:|" * len(WEEKS),
    ]
    for w in WEEKLY_IMPRESSIONS:
        cells = " | ".join(f"{smallest_detectable_lift(REFERENCE_CTR, w * k):.0%}" for k in WEEKS)
        lines.append(f"| {w:,} | {cells} |")
    return "\n".join(lines)


def main() -> None:
    print(START)
    print(render())
    print(END)


if __name__ == "__main__":
    main()
