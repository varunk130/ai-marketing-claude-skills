# Worked Example: Win/Loss Factors with `revenue-intelligence`

> Synthetic data. The 120 deals in [data/deals.csv](data/deals.csv) were generated with a fixed seed so the example is reproducible; no real company's results are shown. Replace the CSV with your own CRM export (same columns) to run it on real deals.

This is step 4 of the Revenue Intelligence workflow (pattern analysis), run with the repository's runtime rather than estimated by an agent.

## Input

One row per closed deal: `outcome` (won/lost) and yes/no columns for each factor to test.

| Column | Meaning |
|---|---|
| `champion_identified` | An internal advocate was named in the CRM before the proposal stage |
| `three_plus_stakeholders` | Three or more buyer-side contacts engaged |
| `competitor_present` | A named competitor was in the evaluation |
| `discount_over_20pct` | Final discount above 20%, which needs VP approval (see sales-playbook) |

## Run

```bash
python examples/win_loss_odds.py
```

The script reads the CSV with `python_runtime.read_csv` and calls `python_runtime.statistical.odds_ratio` on the 2x2 won/lost table for each factor.

## Output

```text
120 closed deals, 55 won (46% win rate)

| Factor | Win rate with | Win rate without | Odds ratio | 95% CI | p |
|---|---:|---:|---:|---|---:|
| champion_identified | 34/52 (65%) | 21/68 (31%) | 4.23 | 1.96-9.12 | <0.001 |
| three_plus_stakeholders | 36/59 (61%) | 19/61 (31%) | 3.46 | 1.63-7.35 | 0.001 |
| competitor_present | 24/67 (36%) | 31/53 (58%) | 0.40 | 0.19-0.83 | 0.014 |
| discount_over_20pct | 19/35 (54%) | 36/85 (42%) | 1.62 | 0.73-3.57 | 0.235 |
```

## Reading It

- **Champion identified** and **three or more stakeholders** each multiply the odds of winning by about 3.5-4x, and both confidence intervals sit well above 1. These belong in deal reviews as hard checks.
- **A named competitor** cuts the odds of winning to about 0.4x. That is the case for pulling the competitor's battlecard early, not for discounting.
- **Discounts over 20%** show a higher raw win rate, but the interval (0.73-3.57) includes 1 and p = 0.235. This data does not show that deeper discounts win more deals, so it does not justify loosening the approval tiers.
- Odds ratios here are one factor at a time. Champions and multi-threading tend to travel together; before acting on the size of either effect, fit them jointly (logistic regression) on a larger sample.

## What This Example Does Not Claim

No revenue impact, forecast accuracy, or time savings are estimated. Those would need a before/after comparison on real deals, which a synthetic dataset cannot provide.
