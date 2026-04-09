# Memory Palace Quickstart

Welcome! This is a complete, realistic example of a Memory Palace for an AI startup product team. Use this as a template for your own project.

## What You'll Find Here

**PALACE.md** — The entry point. Shows:
- All active wings and their status (active/paused/done)
- Tunnels connecting insights across domains
- Quick reference table for recent activity

**Wings** (organized by domain):
- `wings/product-development/` — API decisions, feature launches, benchmarks
- `wings/user-research/` — Interview synthesis, survey results, user insights
- `wings/infrastructure/` — System design, migration plans, ops notes

**Tunnels** (cross-wing connections):
- Show how research informs design decisions
- Prevent silos between teams
- Document the "why" behind architectural choices

**Archive** (historical records):
- `archive/PALACE.md` snapshots — Track palace evolution over time
- Archived notes — Old decisions kept for reference

## How to Use This Example

1. **Read PALACE.md first** — It's the entry point to all information
2. **Scan the Hot Cache table** — Know what's active and what's paused
3. **Follow a tunnel** — Pick one, see how it connects different wings
4. **Read a note** — Pick any note to see the standard format
5. **Create your own** — Copy this directory to your project as `memory/`, then start adding notes

## Standard Note Format

Every note follows this header:

```markdown
# Title

> Date: YYYY-MM-DD
> Source: conversation / experiment / research / team discussion
> Type: decision-record / experiment-result / concept-learning / session-summary

## Key Content
[Your findings, data, or decision]

## Connection to Current Work
[How this relates to other work / links to other notes]

## References
[Links to code, docs, recordings, etc.]
```

## Structure at a Glance

```
example/                          ← Copy this to your project as memory/
├── PALACE.md                      ← Start here
├── QUICKSTART.md                  ← This file
├── wings/                         ← Organized by domain
│   ├── product-development/       ← 3 notes: decisions, benchmarks, features
│   ├── user-research/             ← 2 notes: interviews, surveys
│   └── infrastructure/            ← 1 note: migration plan
├── tunnels/                       ← Cross-wing connections
│   ├── user-needs-drive-api.md
│   └── research-informs-design.md
└── archive/                       ← Historical snapshots & old notes
    ├── README.md                  ← Archive instructions
    ├── 2026-03-01_palace_snapshot.md
    └── wings/
        └── infrastructure/
            └── 2026-02-15_old-server-setup.md
```

## Key Features Demonstrated

- **3 wings** with different note types (decisions, data, research)
- **Active/paused status** in the Hot Cache table
- **Tunnels** showing cross-wing insights
- **Archive section** with snapshots and superseded notes
- **Realistic content** — product decisions, user research, infrastructure planning

## Next Steps

1. Copy this `example/` directory to your project as `memory/`
2. Rename it from "AI Startup Product" to your project name
3. Replace the example notes with your own, keeping the format
4. Start a new conversation with `memory-palace` skill, reading PALACE.md first
5. Use the skill commands to search, archive, and visualize your palace

## Available Skills

See `SKILL.md` in the parent directory for the full command reference:
- `memory-palace list` — Show all notes
- `memory-palace search "keyword"` — Find notes
- `memory-palace stats` — Show palace statistics
- `memory-palace export` — Generate Markdown or Obsidian format

---

Questions? Check `../SKILL.md` or see notes in the palace itself for examples of every feature.
