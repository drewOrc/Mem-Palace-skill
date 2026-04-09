# Survey Results -- Agent Reliability & Pricing

> Date: 2026-04-05
> Source: Online survey (142 respondents, 3-day window)
> Type: experiment-result

## Key Content

Launched quantitative survey to validate interview themes. Response rate: 23.6% (142 of 600 beta users).

**Key Findings:**

- **Offline mode demand:** 68% of respondents want agents to work without internet. 42% said it's "critical" or "very important."
- **Price sensitivity:** 71% prefer pay-per-task over annual licensing. Median acceptable price: $0.10-0.30 per task.
- **Simplicity score:** On 1-5 scale, UI simplicity averaged 3.1 (current), desired 4.4. Main complaint: "Too many hidden features in dropdowns."
- **Reliability score:** 4.2/5, but 34% reported at least one task failure in past month.

**Segment Analysis:**
Enterprise users (n=48) prioritize reliability (4.6/5 importance) over price. Startup users (n=94) are price-sensitive (71% mention cost as deciding factor).

## Connection to Current Work

Offline mode demand (68%) validates infrastructure team's migration proposal. Price findings inform Q2 pricing model review. Reliability concerns (34% failure rate) connect to benchmark work (see [benchmark-results](../product-development/2026-04-01_benchmark-results.md)) — we're hitting 79.8% pass@1, suggesting user expectations exceed current capability.

## References

- Survey link: typeform.com/to/xyz (closed, archive in internal/)
- Raw data: data/survey_2026-04-05.csv
- Statistical summary: analysis/survey_summary.md
