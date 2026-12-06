---
name: voice-guard
description: 'Quality gate for marketing copy: voice score, readability grade, and a content-decay refresh queue, all computed by code. Use when: check this copy for ai tone, voice check this landing page, does this email sound human?, score this draft before we ship it, what reading grade is this page?, which posts need a refresh?, run voice guard on [file].'
---

# Voice Guard

Quality gate for marketing copy. Scores a draft for machine-sounding writing (filler openers, hype vocabulary, hedging, em-dash overuse, reflexive three-item lists, and flat sentence rhythm), reports its Flesch-Kincaid grade, and points at the exact phrases to fix. After publishing, ranks decaying pages for refresh. Run it on anything another skill generates before it ships.

## When to Use
- Check this copy for AI tone
- Voice check this landing page
- Does this email sound human?
- Score this draft before we ship it
- What reading grade is this page?
- Which posts need a refresh?
- Run voice guard on [file]

## Workflow
1. **Collect the draft** -- paste copy or point at a file produced by another skill
2. **Score** -- run `python_runtime.voice.check_voice(text)` and `python_runtime.content.readability(text)`; report the numbers they return, never estimates
3. **Triage** -- group findings by kind; fix filler and hype first (largest penalties), then split sentences over 25 words
4. **Rewrite** -- replace flagged phrases with concrete claims: numbers, named outcomes, specific users
5. **Re-score** -- repeat until the band is `ship` (85+) and the grade is inside the audience target (6-8 consumer, 10-12 B2B)
6. **Log** -- keep the before/after scores with the asset so reviewers see what changed
7. **Refresh queue** -- for published pages, compute `python_runtime.content.decay_priority(monthly_traffic, traffic_decline, age_months)` and sort descending

## Reference
Full methodology lives in [README.md](README.md) in this folder: scoring formulas, a worked example with real output, and integration points. Read it before producing scored output.
