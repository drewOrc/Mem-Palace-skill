# Memory Palace -- AI Startup Product

> Copy this entire `example/` directory to your project as `memory/` to get started.
> 
> This example shows a realistic Memory Palace for an AI startup product team, featuring 3 active wings, diverse note types (decisions, experiments, research), tunnels that connect insights across domains, and an archive section showing how to organize historical decisions.

## Wings Summary (Hot Cache)

| Wing | Status | Last Updated | Key Insights | Note Count |
|------|--------|--------------|--------------|-----------|
| product-development | active | 2026-04-08 | REST + WebSocket hybrid, autosave feature shipped | 3 |
| user-research | active | 2026-04-05 | 68% of users want offline mode, need simpler onboarding | 2 |
| infrastructure | paused | 2026-03-25 | Migration plan ready, waiting for Q2 budget approval | 1 |

## Tunnels (Connections)

| Tunnel | Connects | Core Insight |
|--------|----------|-------------|
| [user-needs-drive-api](tunnels/user-needs-drive-api.md) | user-research ↔ product-development | Offline mode request influences real-time sync architecture decisions |
| [research-informs-design](tunnels/research-informs-design.md) | user-research ↔ product-development | Interview findings on "complexity" shaped simplified dashboard design |

## Notes on Structure

**Wings** organize notes by domain. This example has:
- **product-development/** — API choices, feature launches, technical decisions
- **user-research/** — Interview synthesis, survey data, user insights
- **infrastructure/** — Deployment, migration, system design

**Tunnels** connect wings when a discovery in one wing informs work in another. They prevent silos and surface cross-functional insights.

**Archive/** preserves old palace snapshots and dated notes. See `archive/` for examples.

**Note format** follows a standard header:
```
# Title
> Date: YYYY-MM-DD
> Source: conversation / experiment / research / team discussion
> Type: decision-record / experiment-result / concept-learning / session-summary
```

See individual notes for details.

---

## How to Use This Palace

1. **At the start of each session:** Read the Hot Cache table above to know what's active and what's paused.
2. **When you make a discovery:** Add a note in the appropriate wing. Use the format shown in existing notes.
3. **When a discovery connects two wings:** Create a tunnel to document the connection.
4. **At conversation end:** Save important findings back to the relevant wings. Update dates and Hot Cache.
5. **Periodically (monthly):** Archive old notes and create a PALACE.md snapshot in `archive/`.

**Optional: Use halls** to organize large wings. For example, in product-development/, you could create a `decisions/` subdirectory to hold all decision-record notes. See SKILL.md for details. (This example keeps a flat structure for simplicity.)

---

## Archive Index

Snapshots and archived notes live in `archive/`:
- `archive/2026-03-01_palace_snapshot.md` — Example of a historical PALACE.md
- `archive/wings/` — Old notes organized by wing

See `archive/README.md` for instructions on archiving.
