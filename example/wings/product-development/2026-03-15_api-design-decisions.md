# API Design Decisions

> Date: 2026-03-15
> Source: Team architecture discussion
> Type: decision-record

## Key Content

Decided on REST + WebSocket hybrid approach:
- **REST** for CRUD operations (standard, cacheable, widely documented)
- **WebSocket** for real-time agent status updates and event streaming
- **GraphQL** was considered but rejected (team unfamiliar with tooling, added complexity for read-heavy queries)

Authentication: JWT with refresh tokens. Session tokens stored server-side only (compliance requirement from legal).

Rate limiting: 1000 req/min per API key at tier 1, with burst allowance of 200 requests.

## Connection to Current Work

This decision directly affects how agents report their status to the frontend. The WebSocket channel carries live task updates while REST handles agent submission and result retrieval. Design reduces latency for real-time feedback (tunnel: [user-needs-drive-api](../../tunnels/user-needs-drive-api.md) shows how this connects to user interview findings on responsiveness).

## References

- Architecture doc: docs/architecture/api-design.md
- Legal review: docs/compliance/session-storage.md
- WebSocket best practices: https://developer.mozilla.org/en-US/docs/Web/API/WebSocket
