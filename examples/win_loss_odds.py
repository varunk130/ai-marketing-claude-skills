"""Win/loss factor analysis on the synthetic deal export, using the runtime.

    python examples/win_loss_odds.py [path/to/deals.csv]

Prints a Markdown table of odds ratios with 95% confidence intervals. The
output is pasted verbatim into examples/revenue-intelligence-win-loss.md, and
tests/test_examples.py fails if the two disagree.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from python_runtime import read_csv  # noqa: E402
from python_runtime.statistical import odds_ratio  # noqa: E402

DEFAULT_CSV = ROOT / "examples" / "data" / "deals.csv"
FACTORS = (
    "champion_identified",
    "three_plus_stakeholders",
    "competitor_present",
    "discount_over_20pct",
)


def _p(value: float) -> str:
    return "<0.001" if value < 0.001 else f"{value:.3f}"


def report(path: Path = DEFAULT_CSV) -> str:
    deals = read_csv(path)
    won = sum(d["outcome"] == "won" for d in deals)
    lines = [
        f"{len(deals)} closed deals, {won} won ({won / len(deals):.0%} win rate)",
        "",
        "| Factor | Win rate with | Win rate without | Odds ratio | 95% CI | p |",
        "|---|---:|---:|---:|---|---:|",
    ]
    for f in FACTORS:
        def count(has: str, outcome: str) -> int:
            return sum(d[f] == has and d["outcome"] == outcome for d in deals)

        ww, lw, wo, lo = count("yes", "won"), count("yes", "lost"), count("no", "won"), count("no", "lost")
        r = odds_ratio(ww, lw, wo, lo)
        lines.append(
            f"| {f} | {ww}/{ww + lw} ({ww / (ww + lw):.0%}) | {wo}/{wo + lo} ({wo / (wo + lo):.0%}) "
            f"| {r.odds_ratio:.2f} | {r.lower:.2f}-{r.upper:.2f} | {_p(r.p_value)} |"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV))
