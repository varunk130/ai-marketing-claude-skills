# Sales Pipeline

End-to-end pipeline automation from anonymous website visitor to closed deal. Combines multi-channel intent scoring across email, LinkedIn, and call signals with AI-powered lead enrichment and predictive deal scoring using logistic regression on your historical win/loss data.

## Key Capabilities

- **Multi-Channel Intent Scoring** -- composite score (0-100) combining website behavior (page depth, pricing page visits, return frequency), email engagement (opens, clicks, replies), LinkedIn activity (profile views, post engagement), and call signals (inbound requests, demo bookings)
- **AI Lead Enrichment Pipeline** -- auto-enriches leads via Clay, Apollo, or Clearbit. Pulls firmographics (revenue, headcount, funding), technographics (tech stack), and contact data (title, seniority, department)
- **Predictive Deal Scoring** -- logistic regression model trained on your closed-won/closed-lost deals. Features: deal size, sales cycle length, number of stakeholders, competitor mentions, engagement velocity. Outputs win probability (0-100%)
- **7-Layer Suppression Cascade** -- prevents wasted outreach: existing customer check, active deal check, recent outreach check, do-not-contact list, competitor employee filter, bounced email filter, unsubscribe check
- **Champion Tracking** -- the one place champions are tracked. Watches champions, references, and power users via LinkedIn. When one moves to a new company, alerts the owner with the new role, drafts a re-engagement note for human review, and adds the new company to the pipeline as a warm lead
- **Deal Velocity Alerts** -- flags deals that stall beyond stage-specific thresholds (e.g., Discovery > 14 days, Proposal > 7 days)
- **Deliverability Gate** -- scores each sending domain 0-100 with `python_runtime.scoring.deliverability_score` and blocks sequence enrollment until SPF, DKIM, DMARC, and warmup all pass
- **ICP Auto-Learning** -- analyzes patterns in approved vs rejected leads monthly. Adjusts ICP weights based on actual conversion data

## Workflow

1. **Visitor Identification** -- capture anonymous visitors via reverse IP lookup or pixel tracking
2. **Intent Scoring** -- calculate composite score from all available signals
3. **Enrichment** -- pull firmographic + technographic data via API
4. **Suppression Check** -- run through 7-layer cascade
5. **ICP Match** -- score against ideal customer profile (industry, size, tech stack, geography)
6. **Route Decision** -- high intent (>70) to sales, medium (40-70) to nurture, low (<40) to marketing
7. **Sequence Enrollment** -- check the deliverability gate, then queue the first batch for human approval; nothing is sent without it
8. **Deal Monitoring** -- track velocity, engagement, champion movement
9. **Predictive Scoring** -- update win probability weekly as deal progresses
10. **ICP Feedback Loop** -- monthly analysis of what converted vs what didn't

## Activation Triggers

- "Score this lead"
- "Enrich [company name]"
- "Check suppression for [email]"
- "Show stalled deals"
- "Train deal scoring model"
- "Who changed jobs this week?"
- "Update ICP weights"
- "Check deliverability for [domain]"

## Defaults

Nothing in this skill reads environment variables. These are the values the runtime uses; change them by passing different weights to the functions or stating them in the request.

| Setting | Default | Where it lives |
|---------|---------|----------------|
| Intent channel weights | website 0.35, email 0.25, LinkedIn 0.25, calls 0.15 | `INTENT_CHANNEL_WEIGHTS` |
| Routing | > 70 sales, 40-70 nurture, < 40 marketing | `HIGH_INTENT`, `MEDIUM_INTENT` |
| Stall thresholds | Discovery 14 days, Proposal 7, Negotiation 10 | applied by the agent from deal stage dates |

## Scoring Methodology

All three scores below are computed by `python_runtime.scoring`. The tables here are checked against the code by `tests/test_scoring.py`, so they cannot drift.

### Intent Score (0-100)
```
Intent = (Website * 0.35) + (Email * 0.25) + (LinkedIn * 0.25) + (Calls * 0.15)

Website signals: pricing page (30pts), case studies (20pts), docs (10pts), return visit (20pts), 3+ pages (20pts)
Email signals: opened 3+ (20pts), clicked CTA (30pts), replied (40pts), forwarded (10pts)
LinkedIn signals: viewed profile (15pts), liked post (10pts), commented (25pts), connected (20pts), messaged (30pts)
Call signals: inbound call (40pts), demo booked (50pts), referred by customer (10pts)
```
Each channel's signal points sum to 100, so every channel is on the same 0-100 scale before weighting. Run it with `intent_score({"website": {"pricing_page", ...}, ...})`.

### Lead Score (0-100)

`score_lead` combines fit and intent. Each input is 0-100; `intent_signal` is the intent score above.

| Feature | Weight |
|---------|-------:|
| title_match | 0.25 |
| intent_signal | 0.20 |
| company_size | 0.15 |
| industry_match | 0.15 |
| engagement | 0.15 |
| tech_stack_match | 0.10 |

Bands: A ≥ 80, B 60-79, C 40-59, D < 40.

### Worked Example

A visitor viewed pricing and case studies, came back, and read 3+ pages (website 90); opened 3+ emails, clicked, and replied (email 90); connected and commented on LinkedIn (45); booked a demo (calls 50).

```
Intent = 90*0.35 + 90*0.25 + 45*0.25 + 50*0.15 = 72.75  -> route: sales
```

With title 90, size 70, industry 80, engagement 70, and tech stack 50, `score_lead` returns **75.05, band B**. A second visitor who only saw pricing and docs and opened 3 emails scores 19.0 and goes to marketing.

### Deliverability Score (0-100)
```
Score = SPF_valid(15) + DKIM_valid(15) + DMARC_valid(15) + warmup_complete(15) +
        bounce_rate_under_2pct(10) + spam_complaints_under_0.1pct(10) +
        reply_rate_over_2pct(10) + domain_older_than_30d(10)
```
The first four checks are hard requirements: if any fails, `ready_to_send` is False whatever the total. A domain with everything except DMARC scores 85 and still cannot send. The 2% bounce and 0.1% complaint lines follow the bulk-sender limits Gmail and Yahoo published in 2024; the reply-rate and domain-age lines are monitoring signals, not hard rules.

Send limits while a domain is healthy: 50 cold emails per inbox per day, at most 12 touches per prospect across channels in 30 days.

### Predictive Deal Score
- Model: L2-regularized logistic regression
- Features: deal_size, cycle_days, stakeholder_count, competitor_mentioned, engagement_velocity, industry_match, champion_seniority
- Training: retrained monthly on last 12 months of closed deals
- Output: win probability 0-100% with feature importance breakdown

## Output Formats

- **Lead Scorecard** -- enriched profile with intent score, ICP match, recommended action
- **Domain Health Report** -- deliverability score, failed checks, and whether the domain may send
- **Pipeline Dashboard** -- deals by stage with velocity indicators (green/yellow/red)
- **Champion Alert** -- Markdown notification with old role, new role, recommended outreach
- **ICP Drift Report** -- monthly comparison of ICP vs actual conversions with weight adjustments
- **Deal Forecast** -- probability-weighted pipeline value by close date

## Integration Points

- HubSpot / Salesforce / Pipedrive (CRM)
- Clay / Apollo / Clearbit (enrichment)
- Instantly / Smartlead / Lemlist (sequences)
- Google Postmaster Tools (spam complaint rate, domain reputation)
- LinkedIn Sales Navigator (champion tracking)
- Slack (alerts and digests)
- PostgreSQL (historical deal data)

## Example Usage

```
> "Score this lead from Acme Corp and check ICP match"
> "Show all stalled deals past discovery stage"
> "Enrich the Q2 lead list with firmographic data via Clay"
```

## Prerequisites

- CRM with deal data (HubSpot, Salesforce, or Pipedrive)
- Lead enrichment API key (Clay, Apollo, or Clearbit)
- Minimum 30 closed deals for predictive model training

## Frequently Asked Questions

**How often should the predictive model be retrained?**
Monthly, using the last 12 months of closed deals. More frequent retraining helps if your market changes quickly.

**What if I have fewer than 30 closed deals?**
The predictive scoring model needs minimum 30 deals per segment. Use rule-based intent scoring in the meantime.

**How does champion tracking work?**
Weekly LinkedIn scans check if your key contacts have changed roles. When detected, you get an alert with their new company for re-engagement.
