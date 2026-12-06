---
name: revenue-intelligence
description: 'Sales intelligence system that transforms call recordings, deal data, and content performance into actionable insights. Use when: analyze this call transcript, generate battlecard for [competitor], show win/loss patterns, score deal risk for [opportunity], which content drives deals?.'
---

# Revenue Intelligence

Sales intelligence system that transforms call recordings, deal data, and content performance into actionable insights. Combines win/loss pattern recognition, auto-generated competitive battlecards, and pricing sensitivity analysis.

## When to Use
- Analyze this call transcript
- Generate battlecard for [competitor]
- Show win/loss patterns
- Score deal risk for [opportunity]
- Which content drives deals?
- Pricing sensitivity report
- Weekly intelligence brief

## Workflow
1. **Data Ingestion** -- pull call recordings (Gong/Chorus), deal data (CRM), content analytics (GA4)
2. **Call Analysis** -- extract objections, signals, competitors, pricing from transcripts
3. **Win/Loss Classification** -- tag deals with outcome + contributing factors
4. **Pattern Analysis** -- for each yes/no factor, build the won/lost 2x2 table and run `python_runtime.statistical.odds_ratio`; report odds ratio, 95% CI, and p as returned (pattern: `examples/win_loss_odds.py`)
5. **Battlecard Generation** -- compile competitor intel from calls + public sources into structured cards
6. **Content Mapping** -- link content touches to deal journeys, calculate influence scores
7. **Pricing Analysis** -- map discount patterns to outcomes, identify sensitivity ranges
8. **Risk Scoring** -- score all open deals daily, flag at-risk opportunities
9. **Weekly Intelligence Brief** -- synthesize insights for sales leadership

## Reference
Full methodology lives in [README.md](README.md) in this folder: configuration, scoring formulas, output formats, integration points, and worked examples. Read it before producing scored output.
