<div align="center">

<img src="assets/hero.svg" alt="AI Marketing Claude Skills: 8 marketing-ops skills with scoring and statistics backed by a tested Python runtime" width="100%"/>

# AI Marketing Claude Skills

### Marketing-ops skills for AI coding agents, with the math in code instead of prose

Built by **[Varun Kulkarni](https://github.com/varunk130)**

**8 skills** for experimentation, pipeline, sales execution, and copy quality. Where a skill reports a score or a statistic, a stdlib-only Python runtime computes it and a test pins it.

[![Skills](https://img.shields.io/badge/Skills-8-blue?style=for-the-badge)](#skill-catalog)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Built with Claude Code](https://img.shields.io/badge/Built_with-Claude_Code-D97757?logo=anthropic&logoColor=white&style=for-the-badge)](https://claude.ai/code)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white&style=for-the-badge)](#python-runtime)

</div>

## Table of Contents

- [What This Is](#what-this-is)
- [Quick Start](#quick-start)
- [Skill Catalog](#skill-catalog)
- [What's Executable](#whats-executable)
- [Design Decisions](#design-decisions)
- [How Skills Work](#how-skills-work)
- [Skill Interaction Map](#skill-interaction-map)
- [Compatibility](#compatibility)
- [Repository Structure](#repository-structure)
- [Python Runtime](#python-runtime)
- [Contributing](#contributing)
- [Related Work](#related-work)
- [License](#license)

---

## What This Is

Each skill is a folder with a `SKILL.md` (what the agent loads: triggers and workflow) and a `README.md` (the full method: formulas, defaults, worked examples). Point your agent at a skill and give it a plain-language request.

> **"Did variant B win the pricing-page test?"** → Growth Engine calls `prob_b_beats_a` and applies the 90% / 10%-lift decision gate
>
> **"Score this lead from Acme Corp"** → Sales Pipeline runs `intent_score` and `score_lead` and routes the lead
>
> **"Can our LinkedIn audience support a creative test?"** → Creative Ops computes the smallest detectable CTR lift before any spend

---

## Quick Start

```bash
git clone https://github.com/varunk130/ai-marketing-claude-skills.git
cd ai-marketing-claude-skills

# Install every skill into ~/.claude/skills (validates each SKILL.md first)
python -m scripts.install

# Or into a repo for GitHub Copilot
python -m scripts.install --target .github/skills

# Check the runtime the skills call into
python -m unittest discover
```

Then ask in plain language:

```
> "Score this test: A had 480 of 12,000 convert, B had 552 of 12,000"
> "Check deliverability for mail.acme.com before we enroll this list"
> "Run voice guard on landing-hero.md"
```

---

## Skill Catalog

| # | Skill | What it does | Runtime functions |
|:-:|-------|--------------|-------------------|
| 1 | [**Growth Engine**](./growth-engine/) | Bayesian A/B decisions, Thompson-sampling bandits, CUPED, sample sizing, and a landing-page audit that feeds hypotheses | `prob_b_beats_a`, `thompson_allocation`, `cuped_adjust`, `sample_size_for_proportion` |
| 2 | [**Creative Ops**](./creative-ops/) | LinkedIn ad testing: 3-angle variants, a feasibility check on audience size, Bayesian readout | `sample_size_for_proportion`, `prob_b_beats_a` |
| 3 | [**Sales Pipeline**](./sales-pipeline/) | Intent and lead scoring with routing, a deliverability gate before any send, champion tracking | `intent_score`, `score_lead`, `deliverability_score` |
| 4 | [**Sales Playbook**](./sales-playbook/) | MEDDPICC qualification (plus BANT budget and timeline), mutual action plans, ROI/NPV model, discount approval tiers | `qualification_score` |
| 5 | [**Revenue Intelligence**](./revenue-intelligence/) | Win/loss factor analysis with odds ratios, battlecards (the single source), pricing sensitivity | `odds_ratio` |
| 6 | [**Voice Guard**](./voice-guard/) | Quality gate for generated copy: voice score, reading grade, content-decay refresh queue | `check_voice`, `readability`, `decay_priority` |
| 7 | [**SEO Ops**](./seo-ops/) | Keyword scoring, topical authority, SERP features, GEO/AEO readiness, cannibalization | none yet |
| 8 | [**Finance Ops**](./finance-ops/) | Cohort LTV/CAC, payback, magic number, scenario modelling | none yet |

---

## What's Executable

Be clear about what you are getting:

- **Computed and tested.** Every function in the catalog's last column lives in `python_runtime/`, uses only the standard library, and has unit tests. Three docs are checked against code by tests: the Sales Pipeline weight tables, the Sales Playbook qualification weights, and the Creative Ops sample-size tables. The win/loss example's pasted output is re-run in CI.
- **Documented, not executed.** SEO Ops and Finance Ops describe formulas the agent applies by hand from your data. Sequential (O'Brien-Fleming) boundaries, logistic-regression deal scoring, and the dependency graph in Growth Engine are described but not implemented here.
- **Integrations are guidance.** Tools named under "Integration Points" (HubSpot, Gong, GA4, and so on) are where the inputs usually come from. This repo ships no connectors, and blocks of `KEY=value` settings are labelled illustrative because nothing reads them.

A reproducible worked example: [examples/revenue-intelligence-win-loss.md](examples/revenue-intelligence-win-loss.md) runs odds ratios over a seeded synthetic deal export and shows the real output.

---

## Design Decisions

- **Deterministic scoring.** Scores come from fixed formulas and seeded or closed-form statistics, so the same input always gives the same number and a reviewer can trace each point. The agent writes and explains; it does not invent the number. `prob_b_beats_a` uses an exact closed form rather than sampling for this reason.
- **Human approval before anything is sent.** Skills draft outreach, re-engagement notes, and proposals; a person approves the first batch. Sales Pipeline also refuses to enroll a sequence while the sending domain fails SPF, DKIM, DMARC, or warmup.
- **No dark patterns.** The landing-page audit awards no points for countdown timers, fake scarcity, exit-intent popups, or confirm-shaming.
- **Check feasibility before spend.** Creative Ops and Growth Engine compute what a test can detect before it runs, and say so when the answer is "nothing useful".
- **One owner per concept.** Battlecards live in Revenue Intelligence, champion tracking in Sales Pipeline, discount approval tiers in Sales Playbook. Other skills refer to them instead of restating them.
- **Stdlib only.** The runtime has no dependencies, so it runs anywhere Python 3.10+ does.

---

## How Skills Work

```mermaid
flowchart LR
    A["You ask:<br/><i>'Score this lead'</i>"] --> B["Agent matches<br/>skill trigger"]
    B --> C["SKILL.md workflow<br/>and README method load"]
    C --> D["Runtime computes<br/>the score"]
    D --> E["Agent reports it,<br/>human approves actions"]
```

Each skill's `README.md` covers:

| Component | What It Covers |
|-----------|----------------|
| **Capabilities** | What the skill does |
| **Workflow** | Step-by-step execution sequence |
| **Triggers** | Plain-language requests that activate it |
| **Defaults** | Thresholds and settings the skill assumes |
| **Methodology** | Formulas, and which runtime function computes each |
| **Outputs** | Report formats and deliverables |
| **Integrations** | Where inputs usually come from |

---

## Skill Interaction Map

Skills work alone or together:

```mermaid
graph LR
    SP["Sales<br/>Pipeline"] -->|qualified leads| SB["Sales<br/>Playbook"]
    SB -->|deal outcomes| RI["Revenue<br/>Intel"]
    RI -->|battlecards| SB
    RI -->|winning messages| CR["Creative<br/>Ops"]

    SE["SEO"] -->|traffic| GE["Growth<br/>Engine"]
    GE -->|winning variants| VG["Voice<br/>Guard"]
    CR -->|ad variants| VG
    VG -->|refresh queue| SE

    FO["Finance"] -.->|budget| SP
    FO -.->|budget| CR
```

| Track | Skills | Flow |
|:------|:-------|:-----|
| **Sales & Revenue** | Sales Pipeline → Sales Playbook → Revenue Intelligence | Lead to close, with win/loss findings fed back |
| **Growth & Content** | SEO Ops → Growth Engine → Creative Ops | Traffic, tests, and ad creative |
| **Operations** | Finance Ops · Voice Guard | Budget, and a quality gate on everything that ships |

---

## Compatibility

The skills follow the Agent Skills layout: a `SKILL.md` with `name` and `description` frontmatter next to a `README.md`. Claude Code loads that format from `~/.claude/skills`, which is where `python -m scripts.install` puts it, and `--target .github/skills` places the same files for GitHub Copilot. Other agents that read Markdown instructions (Cursor, Codex, Windsurf) can be pointed at the files, but this repo does not test them. `scripts/validate_skills.py` checks the format in CI; it does not run any agent.

---

## Repository Structure

```text
ai-marketing-claude-skills/
├── growth-engine/          Bayesian testing, bandits, CUPED, landing-page audit
├── creative-ops/           LinkedIn creative testing and feasibility
├── sales-pipeline/         Intent and lead scoring, deliverability gate, champions
├── sales-playbook/         Qualification, MAPs, ROI, discount tiers
├── revenue-intelligence/   Win/loss odds ratios, battlecards, pricing
├── voice-guard/            Copy quality gate, readability, content decay
├── seo-ops/                SEO and GEO/AEO
├── finance-ops/            Unit economics and budget modelling
├── python_runtime/         Scoring, statistics, readability, IO helpers
├── examples/               Runnable examples and the synthetic deal export
├── scripts/                install, validate_skills, mde_table
└── tests/                  unittest suite
```

---

## Python Runtime

`python_runtime/` holds the code the skills call. Python 3.10+, standard library only.

| Module | Functions |
|--------|-----------|
| `statistical` | `prob_b_beats_a`, `thompson_allocation`, `cuped_adjust`, `odds_ratio`, `sample_size_for_proportion`, `confidence_interval`, `welch_t_test` |
| `scoring` | `intent_score`, `score_lead`, `score_account`, `deliverability_score`, `qualification_score` |
| `voice` | `check_voice` |
| `content` | `readability`, `decay_priority` |
| `io_helpers` | `read_csv`, `write_csv`, `read_jsonl`, `write_jsonl` |

```bash
python -m unittest discover -v           # the test suite
python examples/run_skill.py             # lead scoring end to end
python examples/win_loss_odds.py         # win/loss odds ratios on the synthetic CSV
python -m scripts.mde_table              # regenerate the Creative Ops sample-size tables

python -m python_runtime.cli score-lead --features '{"title_match":80,"engagement":70}'
python -m python_runtime.cli ci --successes 120 --trials 1000
python -m python_runtime.cli sample-size --baseline 0.05 --mde 0.01
```

---

## Contributing

The `main` branch is protected. Fork, create a feature branch, and open a pull request; every PR needs review. CI compiles the code, validates every `SKILL.md`, runs the tests, and runs the example. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Related Work

Part of a portfolio of AI agent and skill libraries for product, GTM, and decision-making teams.

**Discovery & research**

- [ai-customer-discovery-skills](https://github.com/varunk130/ai-customer-discovery-skills) — Turn raw customer signal into validated product opportunities (5 of 12 shipped)
- [jtbd-extractor](https://github.com/varunk130/ai-customer-discovery-skills/tree/main/skills/jtbd-extractor) — Extract Jobs-to-be-Done statements from research, with opportunity scoring

**Strategy & decisions**

- [claude-code-skills](https://github.com/varunk130/claude-code-skills) — 42 production-grade skills across AI UX, AI marketing, finance, product, strategy, and game theory
- [AI-Builder-Decision-Analyst](https://github.com/varunk130/AI-Builder-Decision-Analyst) — 11 skills that catch bad bets before you ship across DECIDE / BUILD / COMMUNICATE / LEARN

**Go-to-market**

- [ai-gtm-skill-library](https://github.com/varunk130/ai-gtm-skill-library) — 37 opinionated GTM skills across the full discover → renew lifecycle
- [ai-marketing-os](https://github.com/varunk130/ai-marketing-os) — Run a marketing org as an orchestrated AI team: 9 agents, 12 expert skills, end-to-end missions that ship real artifacts
- [ai-partner-ecosystem-analysis](https://github.com/varunk130/ai-partner-ecosystem-analysis) — Deep research on any ISV, partner, or competitor with a 1-slide PPTX output
- [ai-strategic-partnerships-skills](https://github.com/varunk130/ai-strategic-partnerships-skills) — 12 skills for partnership strategy, deal design, negotiation, and agentic trust terms

**UX & design**

- [ai-ux-skill-library](https://github.com/varunk130/ai-ux-skill-library) — 13 frameworks for designing UX for AI products, agents, and AI-powered experiences

**Multi-agent demos**

- [ai-pm-agents-suite](https://github.com/varunk130/ai-pm-agents-suite) — 6-agent pipeline plus 3 standalone PM agents (decision engine, financial analyst, stakeholder translator) that turn customer feedback into strategy, PRDs, and comms
- [ai-legal-agents-skills-os](https://github.com/varunk130/ai-legal-agents-skills-os) — Agentic operating system for legal work: one master agent, nine specialist skills, MCP + MCP Apps
- [ai-growth-os](https://github.com/varunk130/ai-growth-os) — Compound: a multi-agent growth experiment engine that runs the find → design → ship → learn loop end-to-end, offline
- [ai-customer-acquisition](https://github.com/varunk130/ai-customer-acquisition) — Beacon: five agents allocate a budget across channels, build the creative, and reallocate on week-1 results
- [ai-revops](https://github.com/varunk130/ai-revops) — Atlas: nine agents across GTM, Partnerships, and RevOps take a company into a new market with one Vertical Launch Plan

**Evaluation & operations**

- [AI-Eval-Skills](https://github.com/varunk130/AI-Eval-Skills) — 7 skills to plan, generate, run, interpret, and triage AI agent evaluations
- [ai-workflow-playbooks](https://github.com/varunk130/ai-workflow-playbooks) — 21 playbooks + 10 skills + 4 guardians + 5 runbooks across the 7-stage delivery pipeline

---

## License

MIT. See [LICENSE](LICENSE) for the full text.

---

<div align="center">

**Built by [Varun Kulkarni](https://github.com/varunk130)**

</div>
