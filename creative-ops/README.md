# Creative Ops

LinkedIn ad creative testing and iteration engine. Closes the loop performance marketers burn the most cycles on: generating fresh creative variants across multiple angles, structuring statistically valid A/B tests against realistic audience sizes, and learning from results so the *next* iteration is sharper than the last - not just different.

Pairs naturally with **Sales Pipeline** (audience signals from intent scoring) and **Revenue Intelligence** (which messaging wins deals downstream).

## Key Capabilities

- **3-Angle Variant Generation** - every brief produces 6 creative variants across 3 distinct strategic angles (Problem/Solution, Social Proof, Contrarian). No "10 variations of the same headline" trap.
- **Audience-Aware Sample Sizing** - minimum detectable effect (MDE) is computed against the *actual* LinkedIn audience size you provide, with realistic CTR baselines per industry. Flags tests that need a wider audience or a larger MDE before launch.
- **Multi-Layer A/B Structure** - separates *creative* tests (visual + copy) from *targeting* tests (audience + placement). Prevents the most common LinkedIn mistake: changing both at once and learning nothing.
- **Feasibility Check Before Spend** - computes the smallest lift the audience can detect in the test window. If that lift is unrealistic, the skill says so and recommends fewer arms, a wider audience, or a higher-rate metric instead of launching a test that cannot conclude.
- **Post-Test Diagnostic** - not just "winner / loser" but *why*: which angle won, which segment drove the lift, and which insight should propagate to the next test.
- **Creative Decay Watcher** - tracks CTR / CPL drift on running ads and flags when creative fatigue starts (typically 3-4× frequency on LinkedIn) so refresh cycles aren't reactive.
- **Pre-Mortem on the Brief** - surfaces the 3 most likely reasons the test will fail to declare a winner, *before* spend starts.

## Workflow

1. **Brief Intake** - target audience description, value prop, optional current best-performing creative, audience size estimate, weekly budget
2. **3-Angle Variant Generation** - produce 6 creatives:
   - 2 × Problem/Solution (lead with pain → product as resolution)
   - 2 × Social Proof (lead with customer outcome → product as the cause)
   - 2 × Contrarian (challenge conventional wisdom → product as the new way)
   Each variant includes: headline, intro line (first 150 chars), CTA, visual brief, and the *single hypothesis* it tests
3. **Test Structure Design**:
   - Map each variant to a budget split (typically equal allocation unless a control needs protection)
   - Compute the smallest detectable lift for the audience at 80% power, α = 0.05 (`sample_size_for_proportion`); if it is above what the variants could plausibly achieve, stop and say so
   - Use a fixed-horizon window with a Bayesian readout by default; consider sequential stopping only for large audiences
4. **Pre-Mortem** - list the top 3 failure modes with mitigations (e.g., "Audience too narrow → MDE > 30% → relax interest filters or extend test 2 weeks")
5. **Live Monitoring Plan** - daily KPIs to watch (CTR, CPL, frequency), early-stop triggers, and which variant gets cut first if budget reallocation is needed
6. **Post-Test Diagnostic**:
   - Winning variant + `prob_b_beats_a` posterior probability (or p-value if the window was pre-registered as frequentist)
   - Angle-level signal: did one of the 3 strategic angles dominate? If yes, that's a *learning*, not just a win
   - Segment cuts: did the win hold across job titles / company sizes, or was it driven by one segment?
   - Next-iteration recommendation: which winning element to lock in and which dimension to test next
7. **Promote to Playbook** - winning creative + full context archived so future iterations build on prior learnings instead of starting from scratch

## Activation Triggers

- "Test new creative for [audience]"
- "Generate LinkedIn ad variants for [campaign]"
- "Design an A/B test for our [value prop] ads"
- "Why did our last LinkedIn test fail to declare a winner?"
- "Refresh ads - we're seeing creative fatigue"
- "Score our LinkedIn ad performance"

## Default Frameworks

| Framework | Used When |
|-----------|-----------|
| **3-Angle Variant Generation** | Every brief - guarantees strategic diversity, not just copy variation |
| **Bayesian (Beta-Binomial)** | Default readout: `prob_b_beats_a` gives the posterior probability that a variant's CTR beats control |
| **Fixed-Horizon Frequentist** | Pre-committed test windows for stakeholder reporting |
| **Sequential (O'Brien-Fleming)** | Large audiences only, when stopping early on a big effect would save real budget. It does not help small audiences: O'Brien-Fleming spends almost no alpha at early looks and needs slightly *more* total sample than a fixed-horizon test |
| **Thompson Sampling** | Always-on creative rotation after the test, via `thompson_allocation` |
| **CUPED Variance Reduction** | Rarely useful here: impression-level CTR has no per-user pre-period metric. Applies to per-account metrics such as conversions per account |

## Sample Size: What LinkedIn Audiences Can Actually Detect

Generated by `python -m scripts.mde_table` from `sample_size_for_proportion`; a test fails if this section drifts from the script.

<!-- mde-table:start -->
Impressions needed **per arm** (95% confidence, 80% power):

| Baseline CTR | 5% lift | 10% lift | 20% lift | 30% lift | 50% lift |
|---:|---:|---:|---:|---:|---:|
| 0.4% | 1,602,897 | 410,456 | 107,478 | 49,929 | 19,529 |
| 0.5% | 1,280,998 | 328,019 | 85,888 | 39,897 | 15,604 |
| 1.0% | 637,199 | 163,143 | 42,706 | 19,833 | 7,752 |

Smallest relative CTR lift a **2-arm** test can detect at a 0.5% baseline:

| Weekly impressions (all arms) | 1 wk | 2 wk | 4 wk |
|---:|---:|---:|---:|
| 2,000 | 270% | 169% | 110% |
| 5,000 | 147% | 96% | 64% |
| 20,000 | 64% | 44% | 30% |
| 100,000 | 27% | 18% | 13% |
| 500,000 | 11% | 8% | 6% |
<!-- mde-table:end -->

How to read it:

- At a 0.5% CTR, detecting a 5% relative lift needs about **1.28M impressions per arm**. Most B2B LinkedIn audiences never get there, so creative tests should aim for big, angle-level differences, not headline tweaks.
- Below roughly 20k weekly impressions, even a 4-week test can only see lifts of 30% or more. At that size, run fewer arms, broaden targeting, or judge on a higher-rate metric (landing-page conversions per click) and treat the CTR result as directional.
- The second table assumes 2 arms. Six variants split traffic six ways: per-arm impressions drop to a third of the 2-arm case, so test the 3 angles first (one variant each) and the within-angle variants after.

The skill always computes the audience-specific number from the actual baseline CTR and weekly impressions you give it; the tables are for orientation.

## Output Structure

Each brief produces:

1. **Test Card** (one-page summary): hypothesis, audience, variants, budget split, stopping rule, MDE, pre-mortem
2. **Creative Briefs** (one per variant): headline, intro line, CTA, visual brief, hypothesis, kill criteria
3. **Monitoring Dashboard Spec**: KPIs, daily check-in cadence, early-stop triggers
4. **Post-Test Report Template**: pre-filled with the winners-and-learnings structure so post-mortems aren't ad-hoc

## Pairs With

- **Sales Pipeline** - feed intent-scored audiences into LinkedIn Matched Audiences for higher-precision targeting
- **Growth Engine** - landing-page audit ensures the post-click experience matches the ad promise
- **Revenue Intelligence** - closed-won data feeds back into "which messaging actually moved deals" so creative learning loops connect to revenue, not just CTR
