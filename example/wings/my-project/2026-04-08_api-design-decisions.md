# API Design Decisions

> Date: 2026-04-08
> Source: Team discussion
> Type: decision-record

## Key Content

Decided on REST + WebSocket hybrid approach:
- REST for CRUD operations (standard, cacheable)
- WebSocket for real-time agent status updates
- GraphQL considered but rejected (team unfamiliar, added complexity)

Authentication: JWT with refresh tokens. Session tokens stored server-side only
(compliance requirement from legal review).

## Connection to Current Work

This directly affects the agent orchestrator design. The WebSocket channel
will carry agent status updates, while REST handles task submission.

## References

- Architecture doc: docs/architecture/api-design.md
- Legal review notes: docs/compliance/session-storage.md
