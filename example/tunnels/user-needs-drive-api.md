# Tunnel: User Needs Drive API Architecture

> Connects: user-research ↔ product-development
> Date Created: 2026-03-28

## The Connection

User research revealed two critical needs that shaped API design:

1. **"I lose my progress if the browser crashes"** (6/8 interviews) → Led to WebSocket + autosave architecture
2. **"Real-time feedback is important"** (implicit in latency complaints) → Chose WebSocket for live updates instead of polling

These findings directly informed the REST + WebSocket decision in [api-design-decisions](../wings/product-development/2026-03-15_api-design-decisions.md).

## Why This Connection Matters

Without this tunnel, the product team might have chosen a simpler REST-only approach. The user research context prevents decisions that look "optimal in isolation" but don't solve real user problems. It also prevents duplicating analysis work — the product team can reference this tunnel to understand the "why" behind architectural choices.

## Supporting Notes

**From user-research:**
- [interview-synthesis](../wings/user-research/2026-03-20_interview-synthesis.md) — pain point #2 and discovery about responsiveness
- [survey-results](../wings/user-research/2026-04-05_survey-results.md) — 68% value offline/persistence

**From product-development:**
- [api-design-decisions](../wings/product-development/2026-03-15_api-design-decisions.md) — WebSocket choice
- [autosave](../wings/product-development/2026-04-08_autosave.md) — implementation & early feedback

## Next Steps

- Monitor autosave user feedback for latency issues (early flag in [autosave](../wings/product-development/2026-04-08_autosave.md))
- Consider connection pooling optimizations if latency persists
