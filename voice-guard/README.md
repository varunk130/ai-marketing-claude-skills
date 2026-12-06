# Voice Guard

Quality gate for marketing copy. Scores a draft for machine-sounding writing (filler openers, hype vocabulary, hedging, em-dash overuse, reflexive three-item lists, and flat sentence rhythm), reports a Flesch-Kincaid grade, and points at the exact phrases to fix. After publishing, ranks decaying pages for refresh. Run it on anything another skill generates before it ships.

Every number this skill reports comes from `python_runtime.voice` or `python_runtime.content`. Nothing is estimated by the agent.

## Key Capabilities

- **Voice Score (0-100)** -- starts at 100 and subtracts a fixed penalty per finding, so the number is explainable line by line
- **Pinpointed findings** -- every finding quotes the original text, not a paraphrase
- **Rhythm check** -- flags copy whose sentences are all about the same length (spread under 15% of the mean), a common tell of generated text
- **Readability grade** -- Flesch-Kincaid grade level plus every sentence over 25 words
- **Content decay queue** -- ranks published pages by visits lost per month, weighted by page age
- **Ship / revise / rewrite band** -- one call for the reviewer instead of a wall of warnings
- **Deterministic** -- same input, same score; no model call needed for the check itself

## Workflow

1. **Collect the draft** -- paste copy or point at a file produced by another skill
2. **Score** -- run `check_voice(text)` and `readability(text)`
3. **Triage** -- group findings by kind; fix filler and hype first (largest penalties), then split long sentences
4. **Rewrite** -- replace flagged phrases with concrete claims: numbers, named outcomes, specific users
5. **Re-score** -- repeat until the band is `ship` (85+) and the grade is inside the audience target
6. **Log** -- keep the before/after scores with the asset so reviewers see what changed
7. **Monitor after publishing** -- once a month, feed page traffic into `decay_priority` and refresh from the top of the list

## Activation Triggers

- "Check this copy for AI tone"
- "Voice check this landing page"
- "Does this email sound human?"
- "Score this draft before we ship it"
- "Clean up the hype in this post"
- "Run voice guard on [file]"
- "What's the reading grade of this page?"
- "Which posts need a refresh?"

## Scoring Methodology

### Voice score

| Finding | Penalty | Example |
| --- | --- | --- |
| Filler opener | 8 | "In today's fast-paced world" |
| Uniform rhythm | 10 | four or more sentences of near-identical length |
| Hype word | 5 | "revolutionary", "seamless", "unlock" |
| Em-dash overuse | 4 | more than one per 60 words |
| Reflexive triplet | 4 | "fast, simple, and powerful" |
| Hedge | 3 | "arguably", "potentially" |

`score = max(0, 100 - sum(penalties))` → **ship** ≥ 85, **revise** 60–84, **rewrite** < 60.

The penalties are editorial choices, not fitted weights: filler and flat rhythm cost the most because readers notice them first. Change `PENALTY` in `python_runtime/voice.py` if your team disagrees; the tests pin behaviour, not the exact weights.

### Readability

```
grade = 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59
```

Targets: grade 6-8 for consumer copy, 10-12 for technical B2B. Syllables are counted with a vowel-group heuristic, so expect up to about half a grade of difference from dictionary-based tools. Dale-Chall is not implemented: it needs the licensed 3,000-word familiar-word list.

### Content decay priority

```
priority = monthly_traffic * traffic_decline * age_multiplier
age_multiplier: <6 mo = 0.5, 6-12 mo = 1.0, 12-24 mo = 1.5, >24 mo = 2.0
```

`traffic_decline` is the fractional drop over the last 90 days. Pages that lost less than 20% score 0 and stay out of the queue.

## Worked Example

Draft from a generated landing page:

> In today's fast-paced world, content teams need a robust way to unlock growth. Our platform seamlessly helps you leverage your existing articles, and it is arguably the most comprehensive solution for organizations that want to systematically modernize their editorial infrastructure across every channel they operate in.

| Check | Result |
| --- | --- |
| Voice score | **69, revise** (filler -8, four hype words -20, one hedge -3) |
| Findings | `In today's fast-paced world`, `seamlessly`, `unlock`, `robust`, `leverage`, `arguably` |
| Readability | grade **16.4**; one 33-word sentence flagged |

Rewrite:

> Half our blog traffic came from 40 posts written before 2024. We rewrote the 12 that lost the most visits. Nine recovered within two months. The other three were on topics nobody searches for anymore, so we retired them.

| Check | Result |
| --- | --- |
| Voice score | **100, ship**, no findings |
| Readability | grade **5.6**, no long sentences |

Decay queue for four pages (visits/month, 90-day decline, age in months):

| Page | Inputs | Priority |
| --- | --- | ---: |
| /blog/pricing-guide | 4,000, 35%, 18 | 2,100 |
| /blog/launch-recap | 12,000, 22%, 4 | 1,320 |
| /blog/old-benchmark | 900, 60%, 30 | 1,080 |
| /blog/evergreen-howto | 20,000, 12%, 26 | 0 (below 20%) |

These numbers are the real output of the functions above; rerun them to check.

## Output Formats

```json
{"score": 69, "band": "revise", "findings": [{"kind": "hype", "match": "seamlessly"}]}
```

`readability(text)` returns `words`, `sentences`, `syllables`, `grade`, and `long_sentences`. `decay_priority(...)` returns a float; sort descending for the refresh queue.

## Integration Points

- **sales-pipeline**, **creative-ops**, **growth-engine** -- run Voice Guard on every generated email, ad, and landing-page variant before handoff
- Google Search Console or GA4 exports -- source of monthly traffic and 90-day decline for the decay queue
- CI -- call `check_voice` in a test to fail builds when published copy drops below `ship`

## Example Usage

```python
from python_runtime.voice import check_voice
from python_runtime.content import readability, decay_priority

text = open("landing-hero.md").read()
report = check_voice(text)
print(report.score, report.band)
for f in report.findings:
    print(f"{f['kind']}: {f['match']}")
print(readability(text).grade)
print(decay_priority(4000, 0.35, 18))  # 2100.0
```
