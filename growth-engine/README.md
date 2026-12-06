# Growth Engine

Experimentation framework for marketing tests. Combines Bayesian inference, multi-armed bandits, CUPED variance reduction, and experiment dependency graphs to run statistically rigorous growth experiments across all marketing channels.

## Key Capabilities

- **Bayesian A/B Testing** -- reports "Variant B has a 98.9% probability of beating A" from `prob_b_beats_a`, an exact Beta-Binomial calculation, instead of a bare p-value
- **Multi-Armed Bandit Mode** -- `thompson_allocation` turns each arm's posterior into its share of the next traffic batch
- **CUPED Variance Reduction** -- `cuped_adjust` removes the part of the metric explained by each user's pre-experiment value. The saving is corr(Y, X)^2: 25% fewer samples at a correlation of 0.5, 49% at 0.7, almost nothing for a binary conversion metric with a weak pre-period signal
- **Experiment Dependency Graphs** -- model upstream/downstream relationships between experiments. Flag conflicts before launch (e.g., pricing test affects checkout test)
- **Sequential Testing** -- optional early stopping with O'Brien-Fleming alpha spending. Not implemented in `python_runtime`; use a dedicated library (for example statsmodels or your experimentation platform) for the boundaries
- **Sample Size From the Baseline** -- `sample_size_for_proportion` gives users per arm for a baseline rate and minimum detectable effect; no fixed per-channel minimums
- **Landing Page Audit** -- 10-dimension conversion audit plus a form-friction score, used to generate test hypotheses. Audit scores are a checklist, not evidence of lift; only a test result is
- **Living Playbook** -- auto-promotes winners with full context. Searchable by channel, lift magnitude, experiment type

## Workflow

1. **Audit the Page** (optional) -- run the landing page audit and turn the lowest-scoring dimensions into hypotheses
2. **Define Hypothesis** -- state expected lift, primary metric, guardrail metrics
3. **Check Dependency Graph** -- verify no conflicting experiments are running
4. **Calculate Sample Size** -- `sample_size_for_proportion(baseline, absolute_mde)`; if a pre-period covariate exists, multiply by (1 - corr^2) for the CUPED-adjusted size
5. **Select Testing Mode** -- Bayesian (fixed horizon), Bandit (continuous), or Sequential (early stopping)
6. **Run Experiment** -- log daily variant metrics
7. **Score Results** -- `prob_b_beats_a` for conversion metrics; for revenue per user, `cuped_adjust` then `welch_t_test`
8. **Decision Gate** -- requires >90% posterior probability AND >10% relative lift to declare winner
9. **Archive to Playbook** -- winning variant, context, screenshots, follow-up ideas

## Activation Triggers

- "Run experiment on [channel]"
- "Check for conflicting experiments"
- "Score this test"
- "What's in the playbook for [channel]?"
- "Calculate sample size for [metric] with [MDE]"
- "Switch to bandit mode"
- "Audit this landing page"
- "Analyze form friction"

## Decision Thresholds

These are the defaults the skill applies. Nothing reads them from the environment; change them by stating different values in the request.

| Setting | Default | Meaning |
|---------|---------|---------|
| Posterior threshold | 0.90 | P(B > A) needed to declare B the winner |
| Minimum relative lift | 10% | Smaller observed lifts are logged as "no practical difference" |
| Prior | Beta(1, 1) | Uniform prior on each arm's rate |
| Thompson draws | 10,000, seed 0 | Monte Carlo draws per allocation; fixed seed for reproducibility |

## Scoring Methodology

### Bayesian Framework
- Prior: Beta(1,1) per variant
- Posterior: Beta(1 + conversions, 1 + non-conversions)
- Decision: P(B > A) from the closed-form sum in `prob_b_beats_a`, no sampling noise
- Revenue and other continuous metrics: not modelled as Bayesian here; use `cuped_adjust` and `welch_t_test`

### CUPED Adjustment
- Covariate X: the same metric per user over the 14 days before the experiment
- Theta: cov(Y, X) / var(X), computed on both arms pooled
- Adjusted metric: Y_cuped = Y - theta * (X - mean(X)); the mean is unchanged
- Variance reduction: corr(Y, X)^2, returned as `variance_reduction`. Measure it on your data; do not assume a range

### Multi-Armed Bandit
- Algorithm: Thompson sampling, no epsilon parameter. Exploration comes from posterior width, so an arm with little data keeps getting traffic until its posterior narrows
- Each batch: draw once from every arm's Beta posterior, credit the highest draw, repeat 10,000 times; the win shares are the traffic split
- Use for always-on allocation (ad rotation, email subject lines). For a launch decision, keep a fixed split and use the decision gate

### Sample Size Reference

Users per arm at 95% confidence and 80% power, from `sample_size_for_proportion`:

| Baseline rate | Relative MDE | Per arm | With CUPED, corr 0.5 | With CUPED, corr 0.7 |
|---:|---:|---:|---:|---:|
| 0.5% (ad CTR) | 20% | 85,888 | 64,416 | 43,803 |
| 2% (homepage conversion) | 10% | 80,706 | 60,530 | 41,160 |
| 3% (email click) | 15% | 24,200 | 18,150 | 12,342 |
| 5% (trial signup) | 10% | 31,243 | 23,432 | 15,934 |

### Worked Example

Pricing-page test, 12,000 visitors per arm: A converts 480 (4.0%), B converts 552 (4.6%).

```python
>>> prob_b_beats_a(480, 12000, 552, 12000)
0.9890...
```

Relative lift is 15% and P(B > A) is 98.9%, so B clears both gates. Had this been a bandit with a third arm C at 500/12,000, `thompson_allocation([(480, 12000), (552, 12000), (500, 12000)])` would send about 94% of the next batch to B, 5% to C, and 1% to A.

### Landing Page Audit (0-100)
Ten dimensions, 0-10 each, so the total is already on a 0-100 scale:

| Dimension | What earns the points |
|-----------|-----------------------|
| Headline Clarity | Value proposition in under 8 words, benefit first |
| CTA Visibility | Above the fold, contrast ratio of at least 4.5:1, action verb |
| Social Proof | Named customers, logos, case studies with numbers |
| Trust Signals | Security and privacy links, guarantees, refund terms stated plainly |
| Page Speed | Core Web Vitals "good": LCP < 2.5s, CLS < 0.1, INP < 200ms |
| Visual Hierarchy | One primary action per screen, clear reading order |
| Form Optimization | Few fields, autofill, progressive profiling (see friction score) |
| Mobile Experience | Tap targets at least 44x44px, CTA reachable by thumb, no horizontal scroll |
| Content Scannability | Headers, bullets, short paragraphs; run Voice Guard for readability grade |
| Objection Handling | FAQ, comparison table, pricing shown, risk reversal |

Not scored, on purpose: countdown timers, "only N left" banners, fake-urgency deadlines, exit-intent popups, and confirm-shaming. They can lift a short-term metric while eroding trust and repeat conversion, and fake scarcity can breach consumer-protection rules (the FTC and the EU's Unfair Commercial Practices Directive both treat it as deceptive). If a real constraint exists, state it plainly in the copy; it earns no extra points.

### Form Friction Score
```
Friction = sum(field_weight * position_multiplier)
field_weight: name=1, email=1, company=2, phone=4, address=4, budget=5
position_multiplier: fields 1-3 = 1.0, fields 4-6 = 1.3, fields 7+ = 1.8
```
A name + email + company form scores 4. Adding phone and budget as fields 4 and 5 adds 11.7, for 15.7. The weights are a heuristic for ranking which field to cut first; test the cut before claiming a lift.

## Output Formats

- **Experiment Report** -- Markdown with posterior plots, credible intervals, sample sizes, duration
- **Playbook Entry** -- structured JSON with tags, channel, lift, confidence, screenshots
- **Dependency Graph** -- mermaid diagram of active experiments and conflicts
- **Page Audit** -- 10-dimension scorecard with the specific finding behind each score and the hypothesis it suggests
- **Weekly Scorecard** -- aggregated experiment velocity, win rate, cumulative lift

## Integration Points

- Google Analytics 4 (experiment events)
- Amplitude / Mixpanel (cohort metrics)
- LaunchDarkly / Statsig (feature flags)
- Slack (experiment alerts and weekly digests)
- Any CSV export (manual metric logging)
- Google PageSpeed Insights (Core Web Vitals for the audit)
- Hotjar / Microsoft Clarity (optional heatmaps to support audit findings)

## Example Usage

```
> "Run a Bayesian A/B test on our pricing page with 90% confidence threshold"
> "Check for conflicting experiments before launching the checkout flow test"
> "Calculate sample size for a 15% MDE on email click-through rate"
```

## Prerequisites

- Access to experiment tracking tool (LaunchDarkly, Statsig, or CSV logs)
- Historical conversion data (minimum 2 weeks)
- Defined success metrics and guardrail metrics

## Frequently Asked Questions

**How many samples do I need before results are reliable?**
It depends on the baseline rate and the smallest lift you care about, not the channel. See the sample size table: a 2% baseline needs about 81k users per arm to detect a 10% relative lift. CUPED cuts that by corr(Y, X)^2.

**When should I use Bayesian vs frequentist testing?**
Bayesian is recommended for most marketing tests - it gives probability statements (94% chance B is better) instead of binary p-values. Use frequentist when you need regulatory-style rigor.

**Can I run multiple experiments at once?**
Yes, but check the dependency graph first. Overlapping experiments on the same funnel stage can contaminate results.
