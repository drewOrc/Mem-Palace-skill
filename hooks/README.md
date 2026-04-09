# Memory Palace Auto-Save Hooks

This directory explains how to set up automatic session-end persistence for your Memory Palace.

## What This Does

Instead of manually calling `save to palace` at the end of every conversation, the auto-save hook automatically captures session learnings and saves them to your palace without any extra effort.

**Benefits:**
- No more forgetting to save mid-project conversations
- Transparent persistence — findings are recorded without interrupting your workflow
- Supports Claude Code users via the Stop hook, and Cowork users via automatic SKILL.md handling

## How It Works

### For Claude Code Users: Stop Hook

Claude Code supports lifecycle hooks that run when a tool or session stops. You can configure a hook to auto-save your Memory Palace at conversation end.

#### Setup Steps

1. **Locate your `.claude/settings.json`**
   - On macOS/Linux: `~/.claude/settings.json`
   - On Windows: `%APPDATA%\.claude\settings.json`

2. **Add the Stop hook** (or update the existing hooks section):

```json
{
  "hooks": {
    "Stop": [
      {
        "type": "command",
        "command": "python /path/to/Mem-Palace-skill/scripts/palace_autosave.py /path/to/memory --summary \"$SUMMARY\""
      }
    ]
  }
}
```

Replace:
- `/path/to/Mem-Palace-skill/` with the actual path to this skill directory
- `/path/to/memory/` with the actual path to your memory directory (e.g., `~/projects/research/memory`)

3. **Optional: Enhance the hook with more context**

If you want to capture discoveries and decisions too, you can use environment variables or command-line arguments. The hook will have access to:
- `$SUMMARY` — one-line session summary (you can set this manually before ending)
- `$WING` — target wing name (optional; auto-detection falls back if not provided)

Example with more context:

```json
{
  "hooks": {
    "Stop": [
      {
        "type": "command",
        "command": "python /path/to/scripts/palace_autosave.py /path/to/memory --summary \"$SUMMARY\" --wing \"$WING\" --discoveries \"$DISCOVERIES\""
      }
    ]
  }
}
```

#### Testing Your Hook

Test the hook manually before relying on it:

```bash
python /path/to/scripts/palace_autosave.py /path/to/memory \
  --summary "Testing auto-save hook setup" \
  --wing paper1-cost-router \
  --discoveries "Hook is working correctly" \
  --dry-run
```

The `--dry-run` flag shows what would be saved without actually writing to disk. Once you're confident, remove `--dry-run` to enable real saves.

### For Cowork Users: Automatic Behavior

In Cowork, Memory Palace instructions are embedded in the SKILL.md file. Claude automatically:

1. **Reads the palace** at conversation start (Action 1)
2. **Detects saveable moments** throughout the conversation
3. **Auto-saves at conversation end** (when the task completes)

No hook setup needed — it's handled by the skill's embedded instructions. If you want to review what was saved, check the generated note files in `wings/<wing>/`.

## Manual Usage (Anytime)

You don't need a hook to use auto-save. Call the script directly anytime:

### Simple save with just a summary:

```bash
python scripts/palace_autosave.py ./memory \
  --summary "Completed baseline reproduction for tau-bench"
```

### Save with discoveries and decisions:

```bash
python scripts/palace_autosave.py ./memory \
  --summary "Analyzed router metrics" \
  --wing paper1-cost-router \
  --discoveries "R4 achieves 82.6% accuracy; maintains 74% cost reduction" \
  --decisions "Hybrid cascade approach validated; ready for paper submission"
```

### Save with experiment data:

```bash
python scripts/palace_autosave.py ./memory \
  --summary "Paper 1 baseline completed on 3 seeds" \
  --wing paper1-cost-router \
  --data "Seed 42: 82.3%
Seed 43: 82.8%
Seed 44: 82.7%
Mean: 82.6% ± 0.25pp"
```

### Preview before saving (--dry-run):

```bash
python scripts/palace_autosave.py ./memory \
  --summary "Session findings" \
  --discoveries "Key discovery 1; Key discovery 2" \
  --dry-run
```

The `--dry-run` flag shows what would be saved to stderr without modifying any files. Useful for reviewing before committing.

## What Gets Saved

Each auto-save creates a note file in the appropriate wing:

```
wings/<wing>/YYYY-MM-DD_autosave.md
```

Or if one already exists for today:

```
wings/<wing>/YYYY-MM-DD_autosave_2.md
wings/<wing>/YYYY-MM-DD_autosave_3.md
(etc.)
```

The note includes:
- **Session Summary** — one-line summary you provided
- **Key Discoveries** — research insights found
- **Decisions Made** — why A over B
- **Data Points** — experiment results and metrics
- **Connection to Current Work** — placeholder for next session's review

## Auto-Detection

If you don't specify `--wing`, the script auto-detects the most likely target wing by:
1. Checking PALACE.md's Hot Cache table for recent activity
2. Returning the most recently active wing

This works ~90% of the time. If it guesses wrong, just specify `--wing` explicitly.

## Troubleshooting

### Hook not running

**Problem:** You set up the hook in `.claude/settings.json` but it's not being called.

**Solutions:**
- Verify the file path is correct: `cat ~/.claude/settings.json | grep hooks`
- Ensure the Python script path is absolute (not relative): `/full/path/to/palace_autosave.py`
- Test manually to confirm the script works: `python /path/to/palace_autosave.py /path/to/memory --summary "Test" --dry-run`
- Check that your memory directory contains a valid PALACE.md

### "Error: PALACE.md not found"

**Problem:** The script can't find your palace.

**Solution:** Verify the memory directory path is correct. It should contain:
```
memory/
├── PALACE.md
└── wings/
```

### Multiple saves per day

By design, if you call auto-save multiple times in one day, it creates `_autosave_2.md`, `_autosave_3.md`, etc. This prevents overwriting earlier session notes. You can merge them manually later if needed.

## Tips

1. **Set a summary context** — Before ending a session, mentally summarize what you accomplished. If using hooks, you might define `SUMMARY` as an environment variable for the hook to use.

2. **Use semicolon-separated discoveries** — Multi-line strings work too, but semicolons are cleaner:
   ```bash
   --discoveries "Discovery 1; Discovery 2; Discovery 3"
   ```

3. **Review palace-end of week** — Periodically read through auto-saved notes to reinforce learning and catch cross-topic connections (→ tunnel creation).

4. **Don't over-save** — Not every conversation needs saving. Use auto-save for:
   - Research breakthroughs
   - Experiment results with numbers
   - Major decisions
   - New conceptual frameworks

   Skip saving for:
   - Pure debugging sessions with no conclusion
   - Reading/reviewing existing content only
   - Conversations that didn't produce new insights

## See Also

- `SKILL.md` — Full Memory Palace documentation
- `../scripts/palace_autosave.py` — Source code (well-commented)
- `../scripts/palace_*.py` — Other palace utilities (map, stats, search, health check, etc.)
