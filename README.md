# Memory Palace

> Cross-conversation memory for AI assistants. Never lose context again.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-compatible-blueviolet)](https://claude.ai/claude-code)
[![Cowork](https://img.shields.io/badge/Cowork-plugin-orange)](https://claude.ai)

**Built on [MemPalace](https://github.com/milla-jovovich/mempalace) by [Milla Jovovich](https://github.com/milla-jovovich) & [Ben Sigman](https://github.com/bensigman).** Their work on structured AI memory (wings, rooms, tunnels, ChromaDB wake-up) is the foundation this project adapts for Claude Code and Cowork.

Memory Palace is an open-source skill/plugin for **Claude Code** and **Cowork** that gives your AI assistant persistent memory across conversations. It uses the MemPalace "Memory Palace" metaphor (wings, notes, tunnels) to organize knowledge so every new session picks up where the last one left off.

## The Problem

You spend an hour discussing architecture decisions with Claude. Next conversation? It remembers nothing. You re-explain, re-share context, waste time.

## The Solution

Memory Palace stores your conversation highlights in a structured file hierarchy that the AI reads at the start of each new session:

```
memory/
├── PALACE.md                    # Hot cache: global status (~200 lines, always loaded)
├── wings/
│   ├── my-project/
│   │   ├── 2026-04-08_api-design-decisions.md
│   │   └── 2026-04-10_benchmark-results.md
│   ├── research/
│   │   └── 2026-04-08_harness-engineering.md
│   └── ...
└── tunnels/
    └── routing-patterns-across-layers.md   # Cross-topic insight links
```

**Wings** = major topics (like floors of a building)
**Notes** = session summaries (like rooms on a floor)
**Tunnels** = cross-topic connections (like secret passages between floors)

## Quick Start

### Option 1: Install as Cowork Plugin

Download the `.skill` file from [Releases](../../releases) and install it in Cowork.

### Option 2: Claude Code / Manual Install

```bash
# Clone into your project's skill directory
git clone https://github.com/drewOrc/Mem-Palace-skill.git .claude/skills/memory-palace
```

### Option 3: Just Use the Structure

You don't need the skill at all. Copy the `example/` directory into your project as `memory/`, add the [CLAUDE.md snippet](#claudemd-snippet) to your project, and you're set.

## Usage

Once installed, just talk to Claude naturally:

| What you say | What happens |
|---|---|
| *"What did we discuss last time?"* | Claude reads your palace and summarizes recent activity |
| *"Save to palace"* | Claude writes today's key findings into the right wing |
| *"Show palace map"* | Generates a visual Mermaid diagram of your memory structure |
| *"Palace stats"* | Shows token counts, note counts, and activity timeline |
| *"Export palace"* | Exports to Markdown or Obsidian vault format |
| *"Continue working on X"* | Claude auto-loads relevant wing context |

## Features

### Core: Read & Write Memory
- Auto-loads palace at conversation start
- Saves notes with structured format (key content, connections, references)
- Updates hot cache table in PALACE.md

### Visualization
Generate an interactive map of your entire memory palace:

```bash
python scripts/palace_map.py ./memory
# Outputs: palace_map.mermaid + palace_map.html
```

### Statistics
See how your palace is growing:

```bash
python scripts/palace_stats.py ./memory
```

```
┌──────────────────────────────────────┐
│      MEMORY PALACE STATISTICS        │
├──────────────────────────────────────┤
│ Wings: 5    Notes: 12    Tunnels: 3  │
│ Hot Cache:  448 tokens               │
│ Full Load:  2,526 tokens             │
│ Most Active: research-learning       │
└──────────────────────────────────────┘
```

### Import / Export

**Export to Obsidian:**
```bash
python scripts/palace_export.py ./memory --format obsidian --output ./my-vault
```

**Export to single Markdown:**
```bash
python scripts/palace_export.py ./memory --format markdown --output palace_backup.md
```

**Import from Claude/ChatGPT transcript:**
```bash
python scripts/palace_import.py transcript.json ./memory --wing my-project
```

## CLAUDE.md Snippet

Add this to your project's `CLAUDE.md` so Claude knows to use the palace:

```markdown
## Memory Palace

This project uses a Memory Palace for cross-conversation context.

**Every new conversation:**
1. Read `memory/PALACE.md` for global status
2. Read relevant wing notes based on the user's question
3. Check `memory/tunnels/` for cross-topic links

**End of conversation (or on significant progress):**
1. Save key findings to `wings/<wing>/YYYY-MM-DD_<topic>.md`
2. Update PALACE.md hot cache table
3. Create tunnels for cross-topic discoveries
```

## How It Works (for the curious)

Memory Palace is essentially **context engineering** applied to conversation persistence. The key insight from [MemPalace](https://github.com/milla-jovovich/mempalace) is that you don't need vector databases or embeddings for effective AI memory. A well-organized file hierarchy with metadata filtering gives you most of the benefits at near-zero cost.

The hot cache pattern (PALACE.md) mirrors what MemPalace calls "wake-up": load ~200 lines to restore the AI's state, then selectively read deeper files only when needed. This keeps token costs minimal while preserving full recall capability.

## Project Structure

```
memory-palace/
├── SKILL.md              # Skill definition (instructions for Claude)
├── scripts/
│   ├── palace_map.py     # Mermaid visualization generator
│   ├── palace_stats.py   # Statistics analyzer
│   ├── palace_export.py  # Export to Markdown/Obsidian
│   └── palace_import.py  # Import from conversation transcripts
├── example/              # Example palace you can copy into your project
│   └── memory/
│       ├── PALACE.md
│       ├── wings/...
│       └── tunnels/...
├── README.md
└── README_zh.md          # Chinese documentation
```

## Requirements

- Python 3.8+ (for scripts, standard library only)
- Claude Code or Cowork (for the skill)
- No external dependencies. No API keys. Everything runs locally.

## Contributing

PRs welcome! Some ideas:

- [ ] Auto-detect when to save (instead of waiting for user to say "save to palace")
- [ ] Semantic search across notes (optional ChromaDB integration)
- [ ] VS Code extension for palace navigation
- [ ] Support for other AI assistants (Cursor, Copilot)

## License

MIT

## Acknowledgments

This project would not exist without:

- **[MemPalace](https://github.com/milla-jovovich/mempalace) by [Milla Jovovich](https://github.com/milla-jovovich) & [Ben Sigman](https://github.com/bensigman)** — the original Memory Palace architecture for AI agents. Their design of wings/rooms/tunnels, ChromaDB-backed retrieval, and the wake-up mechanism (restoring agent state in ~170 tokens) is what this entire project is built on. We adapted their architecture into a file-based skill for Claude Code and Cowork. Go star their repo.
- The concept of [harness engineering](https://martinfowler.com/articles/harness-engineering.html) and [context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) which this skill implements at the conversation level
