# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Removed
- `podcast-ops` and `team-ops`: outside the marketing-ops scope, and their scores were hand-picked weights with nothing behind them.
- `content-ops`, `outbound-engine`, and `conversion-ops` as separate skills; their useful parts were merged (see Changed). Dropped with them: the "AI detection" pass (duplicated Voice Guard), the expert panel that iterated to 90/100, tool-specific automation config, and the CRO points for countdown timers, scarcity, and exit-intent popups.
- `examples/revenue-intelligence-roi.md`, which referenced a non-existent skill and an invented $420k result.

### Added
- Runtime: `prob_b_beats_a` (exact Beta-Binomial), `thompson_allocation`, `cuped_adjust`, `odds_ratio`, `intent_score`, `deliverability_score`, `qualification_score`, `readability`, and `decay_priority`, all stdlib-only with tests.
- `examples/revenue-intelligence-win-loss.md` with a seeded synthetic deal CSV and `examples/win_loss_odds.py`; a test re-runs it and compares the pasted output.
- `scripts/mde_table.py` generates the Creative Ops sample-size tables; a test fails if the README drifts.
- Tests that the Sales Pipeline and Sales Playbook weight tables match the code.
- The validator checks that the top-level README links every skill and no removed one.
- README sections "What's Executable" and "Design Decisions".
- The documented IO helpers (`read_csv`, `write_csv`, `read_jsonl`, `write_jsonl`) are now exported from `python_runtime`, so the runtime surface described in the README actually resolves.
- Table of Contents in the README for faster navigation.
- `SKILL.md` for every skill so Claude Code, Copilot, and other agents can load them directly.
- `scripts/validate_skills.py` frontmatter validator, wired into CI.
- `scripts/validate_skills.py` also checks that each `SKILL.md` has `## When to Use` and `## Workflow` sections and that relative links in skill folders resolve.
- `scripts/install.py` to install skills into `~/.claude/skills` or a repo's `.github/skills`.
- Voice Guard quality gate (`voice-guard/`, `python_runtime/voice.py`) for scoring generated copy.

### Changed
- Voice Guard absorbs Flesch-Kincaid readability and the content-decay refresh queue; Sales Pipeline absorbs the deliverability gate and holds the first batch for human approval; Growth Engine absorbs a 10-dimension landing-page audit and the form-friction score.
- Champion tracking lives only in Sales Pipeline; battlecards only in Revenue Intelligence.
- Growth Engine: removed the "epsilon for Thompson Sampling" setting, fixed per-channel sample minimums, and the "CUPED cuts 30-50%" claim; methodology now names the runtime function behind each number.
- Creative Ops: sample-size table regenerated (the old one was more than 10x optimistic; 0.5% CTR at a 5% lift needs about 1.28M impressions per arm) and the advice to use O'Brien-Fleming for small audiences corrected.
- Sales Pipeline: website intent signals now sum to 100 (were 80), and `score_lead` weights are documented.
- Sales Playbook: BANT Authority and Need are no longer scored on top of MEDDPICC.
- Revenue Intelligence uses Sales Playbook's discount approval tiers (manager >10%, VP >20%, C-level >30%).
- Env-var `Configuration` blocks that no code reads are labelled illustrative or replaced by defaults tables.
- README and hero image updated to the 8 remaining skills; removed "battle-tested" and the untested "Full support" compatibility table.
- Capitalized Markdown in the content-ops, growth-engine, and sales-pipeline docs.
- Corrected the ai-ux-skill-library reference in Related Work to 13 frameworks.
- Reworded the footer to list Claude Code, OpenAI Codex, and GitHub Copilot.
- Normalized Python file line endings to LF and restored the missing final newline in `CODE_OF_CONDUCT.md`.
- Corrected the AI-Eval-Skills reference in Related Work to 7 skills (the upstream repo added the tool-use-eval skill).
- Added the three Next.js multi-agent demos (Compound, Beacon, Atlas) to the Related Work section.
- Documentation polish across skill READMEs.
- Updated the ai-customer-discovery-skills status in Related Work (5 of 12 skills shipped).

## [1.0.0] - 2026-04-03

### Added
- Initial release with 11 AI marketing skills
- Growth Engine: Bayesian A/B testing, multi-armed bandits, CUPED variance reduction
- Sales Pipeline: Multi-channel intent scoring, AI enrichment, predictive deal scoring
- Content: Expert panel scoring, readability analysis, content decay monitoring
- Conversion: Heatmap-aware CRO audits, Cialdini scoring, micro-conversion funnels
- Outbound Engine: Multi-channel sequences, deliverability warmup, timezone scheduling
- SEO: GEO/AEO optimization, topical authority mapping, SERP feature scoring
- Finance: Cohort LTV/CAC modeling, SaaS magic number, budget allocation
- Revenue Intelligence: Win/loss pattern recognition, auto-generated battlecards
- Podcast: Guest fit scoring, sponsorship CPM calculator, cross-promo mapping
- Team: Skills gap matrix, capacity planning, 1:1 prep generator
- Sales Playbook: MEDDPICC+BANT hybrid, mutual action plans, ROI calculator
- Example usage sections for all 11 skills
- Branch protection with required PR reviews
