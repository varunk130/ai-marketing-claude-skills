# Growth Engine

Autonomous experimentation framework that goes beyond basic A/B testing. Combines Bayesian inference, multi-armed bandits, CUPED variance reduction, and experiment dependency graphs to run statistically rigorous growth experiments across all marketing channels.

## Key Capabilities

- **Bayesian A/B Testing** -- posterior probability distributions instead of p-values. Get "Variant B has 94% probability of being better" instead of "p < 0.05"
- **Multi-Armed Bandit Mode** -- Thompson Sampling for continuous traffic allocation. Automatically shifts traffic to winning variants during the test
- **CUPED Variance Reduction** -- uses pre-experiment covariates (prior conversion rate, session count) to reduce noise by 30-50%, requiring fewer samples for significance
- **Experiment Dependency Graphs** -- model upstream/downstream relationships between experiments. Flag conflicts before launch (e.g., pricing test affects checkout test)
- **Sequential Testing** -- optional early stopping with alpha-spending functions (O'Brien-Fleming boundaries). Stop tests early when results are conclusive without inflating false positive rates
- **Channel-Specific Sample Calculators** -- minimum detectable effect varies by channel. Email needs 2,000/variant, paid ads 500/variant, homepage 10,000/variant
- **Landing Page Audit** -- 10-dimension conversion audit plus a form-friction score, used to generate test hypotheses. Audit scores are a checklist, not evidence of lift; only a test result is
- **Living Playbook** -- auto-promotes winners with full context. Searchable by channel, lift magnitude, experiment type

## Workflow

1. **Audit the Page** (optional) -- run the landing page audit and turn the lowest-scoring dimensions into hypotheses
2. **Define Hypothesis** -- state expected lift, primary metric, guardrail metrics
3. **Check Dependency Graph** -- verify no conflicting experiments are running
4. **Calculate Sample Size** -- CUPED-adjusted MDE with channel-specific minimums
5. **Select Testing Mode** -- Bayesian (fixed horizon), Bandit (continuous), or Sequential (early stopping)
6. **Run Experiment** -- log daily variant metrics
7. **Score Results** -- posterior distributions + credible intervals (Bayesian) or confidence intervals (frequentist)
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

## Configuration

```
EXPERIMENT_DB_PATH=~/.growth-engine/experiments.json
PLAYBOOK_PATH=~/.growth-engine/playbook.json
DEFAULT_MODE=bayesian           # bayesian | bandit | sequential
SIGNIFICANCE_THRESHOLD=0.90     # posterior probability threshold
MIN_RELATIVE_LIFT=0.10          # 10% minimum lift to declare winner
CUPED_ENABLED=true
BANDIT_EXPLORATION_RATE=0.1     # epsilon for Thompson Sampling
```

## Scoring Methodology

### Bayesian Framework
- Prior: Beta(1,1) uninformative prior per variant
- Likelihood: Bernoulli for conversion, Normal for revenue
- Posterior: updated daily via conjugate updates
- Decision: P(B > A) computed via 10,000 Monte Carlo samples

### CUPED Adjustment
- Covariate: 14-day pre-experiment metric per user
- Theta: cov(Y, X) / var(X)
- Adjusted metric: Y_cuped = Y - theta * (X - mean(X))
- Variance reduction: typically 30-50%

### Multi-Armed Bandit
- Algorithm: Thompson Sampling
- Each variant draws from its posterior Beta distribution
- Traffic allocated to variant with highest draw
- Regret minimization vs fixed-split testing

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
Depends on channel. Email: ~2,000 per variant. Paid ads: ~500. Homepage: ~10,000. CUPED can reduce these by 30-50%.

**When should I use Bayesian vs frequentist testing?**
Bayesian is recommended for most marketing tests - it gives probability statements (94% chance B is better) instead of binary p-values. Use frequentist when you need regulatory-style rigor.

**Can I run multiple experiments at once?**
Yes, but check the dependency graph first. Overlapping experiments on the same funnel stage can contaminate results.
