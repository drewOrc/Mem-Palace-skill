# Agent Performance Benchmark Results

> Date: 2026-04-01
> Source: Experiment run (3 seeds: 42, 43, 44)
> Type: experiment-result

## Key Content

Ran comprehensive agent performance benchmark on baseline + new routing logic. Setup: 5 agents, 500 total tasks.

**Results:**

| Metric | Baseline | New Routing | Δ | Significance |
|--------|----------|-------------|---|---|
| Avg Task Latency | 2340ms | 1890ms | -19% | p < 0.01 |
| Error Rate | 3.2% | 2.1% | -34% | p < 0.05 |
| API Cost per Task | $0.18 | $0.14 | -22% | Cumulative: $20/1000 tasks |
| Pass@1 (3 agents, single attempt) | 76.3% | 79.8% | +3.5pp | Within 2pp variance |

Variance across seeds ≤ 1.2pp for all metrics. Latency improvement consistent across all agent types.

## Connection to Current Work

These results validate the hybrid routing approach. Cost savings align with product roadmap goals for tiered pricing. Latency improvement enables real-time agent interactions, supporting the WebSocket design from [api-design-decisions](./2026-03-15_api-design-decisions.md).

## References

- Experiment code: experiments/benchmark_v2.py
- Raw data: results/benchmark_2026-04-01/
- Statistical analysis: scripts/analysis/significance_test.py
