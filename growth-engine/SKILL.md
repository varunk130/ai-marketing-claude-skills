---
name: growth-engine
description: 'Experimentation framework for marketing tests. Use when: run experiment on [channel], check for conflicting experiments, score this test, what’s in the playbook for [channel]?, calculate sample size for [metric] with [mde], switch to bandit mode, audit this landing page, analyze form friction.'
---

# Growth Engine

Experimentation framework for marketing tests. Combines Bayesian inference, multi-armed bandits, CUPED variance reduction, and experiment dependency graphs to run statistically rigorous growth experiments across all marketing channels.

## When to Use
- Run experiment on [channel]
- Check for conflicting experiments
- Score this test
- What's in the playbook for [channel]?
- Calculate sample size for [metric] with [MDE]
- Switch to bandit mode
- Audit this landing page
- Analyze form friction

## Workflow
1. **Audit the Page** (optional) -- score the 10 landing-page dimensions in README.md; never award points for countdown timers, fake scarcity, or exit-intent popups. Turn the weakest dimensions into hypotheses
2. **Define Hypothesis** -- state expected lift, primary metric, guardrail metrics
3. **Check Dependency Graph** -- verify no conflicting experiments are running
4. **Calculate Sample Size** -- run `python_runtime.statistical.sample_size_for_proportion(baseline, absolute_mde)`; with a pre-period covariate, multiply by (1 - corr^2)
5. **Select Testing Mode** -- Bayesian (fixed horizon), Bandit (continuous), or Sequential (early stopping)
6. **Run Experiment** -- log daily variant metrics
7. **Score Results** -- conversion metrics: `prob_b_beats_a(...)`; bandit allocation: `thompson_allocation(...)`; continuous metrics: `cuped_adjust(...)` then `welch_t_test(...)`. Report the numbers these return, never estimates
8. **Decision Gate** -- requires >90% posterior probability AND >10% relative lift to declare winner
9. **Archive to Playbook** -- winning variant, context, screenshots, follow-up ideas

## Reference
Full methodology lives in [README.md](README.md) in this folder: configuration, scoring formulas, output formats, integration points, and worked examples. Read it before producing scored output.
