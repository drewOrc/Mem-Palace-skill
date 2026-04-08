---
name: memory-palace
description: >
  Cross-conversation memory system using a "Memory Palace" metaphor (wings, rooms, tunnels).
  Gives AI persistent context across sessions by storing research notes, decisions, and discoveries
  in a structured file hierarchy. Use whenever the user says "save to palace", "remember this",
  "what did we discuss last time", "recall", "read palace", "palace status", "store today's notes",
  "update memory", "show palace map", "palace stats", or "export palace". Also triggers when
  the user starts any task that needs prior conversation context (e.g. "continue working on X",
  "last time we talked about Y", "where did we leave off"). If a memory/ directory with PALACE.md
  exists in the project, always read it at conversation start.
user-invocable: true
---

# Memory Palace — Cross-Conversation Memory System

A file-based memory system inspired by [MemPalace](https://github.com/milla-jovovich/mempalace)
and the ancient Greek *Method of Loci*. It organizes AI conversation history into a navigable
"palace" structure, so every new conversation can pick up exactly where the last one left off.

## Why This Exists

The #1 frustration with AI assistants: **they forget everything between conversations.**
You spend an hour discussing architecture decisions, reading papers, analyzing data — then next
session, it's all gone. Memory Palace solves this by persisting the important parts as structured
files that the AI reads at the start of each new conversation.

## Architecture

```
memory/
├── PALACE.md              ← Lobby: global index + hot cache (always read first)
├── wings/                 ← Topic-based memory sections
│   ├── <wing-name>/
│   │   ├── YYYY-MM-DD_topic.md   ← Notes from a conversation
│   │   └── ...
│   └── ...
└── tunnels/               ← Cross-wing conceptual links
    └── <connection-name>.md
```

**Wings** = major topics or projects (like floors of a building)
**Notes** = conversation summaries within a wing (like rooms on a floor)
**Tunnels** = cross-references connecting related ideas across different wings (like secret passages)

## Locating the Palace

Search for the palace in this order:

1. `memory/PALACE.md` in the current working directory
2. `memory/PALACE.md` in any mounted/workspace folder
3. If not found, offer to initialize a new palace

## Core Actions

### Action 1: Load Memory (every new conversation)

This is the most important action. At conversation start, or when the user's question involves prior work:

1. **Read PALACE.md** — scan the Hot Cache table for each wing's latest status
2. **Read relevant wing notes** — based on what the user is asking about (don't read everything)
3. **Scan tunnels/** — check for cross-topic links that add useful context

After loading, proactively tell the user what you remember:

> "I see from your palace that you were working on X last time (Apr 8), and discovered Y.
> Want to continue from there?"

This matters because the user's biggest pain point is "AI amnesia." Showing you remember
builds trust and saves them from re-explaining context.

### Action 2: Save to Memory (end of conversation or on significant progress)

Triggers: user says "save to palace", "remember this", "store today's notes", or you judge
there's something worth recording.

1. **Determine the right wing** — classify by topic
2. **Write a note file** — save to `wings/<wing>/YYYY-MM-DD_<topic>.md`
3. **Update PALACE.md** — modify the Hot Cache table for that wing
4. **Create tunnels** — if you discovered cross-topic connections

#### Note Format

```markdown
# Title

> Date: YYYY-MM-DD
> Source: conversation / paper / experiment / tool review
> Type: concept-learning / experiment-result / decision-record / paper-analysis / tool-evaluation

## Key Content
(Write for "future you who forgot the details" — clear but not verbose)

## Connection to Current Work
(How does this relate to what the user is working on?)

## References
(URLs, paper IDs, file paths)
```

Writing principles:
- Write for someone reading this 3 months later with no memory of the conversation
- Include specific numbers and conclusions, not just "discussed X"
- The "Connection to Current Work" section is the anchor for future recall — always fill it in

#### Tunnel Format

```markdown
# Tunnel: <connection-name>

> Created: YYYY-MM-DD
> Connects: wing-A ↔ wing-B

## Core Insight
(Why are these two topics related? What new perspective does this connection provide?)

## Where to Apply
(Research statement? Paper? System design? Email to professor?)
```

### Action 3: Initialize New Palace

If no palace exists, guide the user through setup:

1. Ask what major topics/projects they want to track (→ becomes wings)
2. Create the `memory/` directory structure
3. Write an initial `PALACE.md` with an empty Hot Cache table
4. Create wing directories
5. If the project has a `CLAUDE.md`, add Memory Palace instructions to it

### Action 4: Visualize Palace (when user asks "show palace map" or "visualize")

Generate a Mermaid diagram showing the palace structure. Run:

```bash
python <skill-path>/scripts/palace_map.py <path-to-memory-dir>
```

This produces a `.mermaid` file showing wings, notes, and tunnel connections.
If the user is in Cowork, also generate an HTML version they can open in their browser.

### Action 5: Show Palace Stats (when user asks "palace stats" or "how big is my palace")

Run:

```bash
python <skill-path>/scripts/palace_stats.py <path-to-memory-dir>
```

This outputs:
- Total wings, notes, and tunnels
- Most active wing (by note count)
- Most recent activity per wing
- Estimated token count for full palace load vs. hot-cache-only load
- Timeline of note creation

### Action 6: Import/Export (when user asks "export palace" or "import conversations")

**Export to Obsidian vault:**
```bash
python <skill-path>/scripts/palace_export.py <path-to-memory-dir> --format obsidian --output <output-dir>
```

**Export to single Markdown:**
```bash
python <skill-path>/scripts/palace_export.py <path-to-memory-dir> --format markdown --output palace_export.md
```

**Import from conversation transcript (Claude/ChatGPT JSON export):**
```bash
python <skill-path>/scripts/palace_import.py <transcript-file> <path-to-memory-dir> --wing <target-wing>
```

The import script extracts key decisions, discoveries, and action items from conversation
transcripts and creates note files in the appropriate wing.

## PALACE.md Hot Cache Format

```markdown
# Memory Palace — <Project Name>

## Wings Summary (Hot Cache)

| Wing | Status | Recent Activity | Key Numbers/Conclusions |
|------|--------|----------------|------------------------|
| wing-name | active/done/paused | YYYY-MM-DD: what happened | important data points |

## Tunnels

| Tunnel | Connects | Core Insight |
|--------|----------|-------------|
| [name](tunnels/file.md) | A ↔ B | one-line description |
```

The Hot Cache is designed after MemPalace's wake-up mechanism — use minimal tokens (~200 lines max)
to restore the AI to the previous session's state. Only dive into wing notes when details are needed.

## What to Save vs. Skip

**Worth saving:**
- Research insights and "aha moments"
- Decisions and their reasoning (why A over B)
- Experiment results with specific numbers
- Paper reading notes with connections to current work
- New conceptual frameworks learned
- Unexpected cross-topic connections

**Not worth saving:**
- Code itself (it's in the repo)
- Git history (`git log` is authoritative)
- Pure engineering details (better in DEVLOG)
- Temporary debugging steps

## Maintenance Principles

- **Keep PALACE.md lean** — Hot Cache table should have ≤10 wings
- **Notes can grow freely** — each wing can have many notes, find them by date and title
- **Don't delete outdated notes** — mark them `[outdated]` but keep them for decision history
- **Tunnel quality over quantity** — only record genuinely insightful cross-topic links
