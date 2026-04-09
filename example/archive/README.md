# Archive Guide

This `archive/` directory preserves historical palace snapshots and dated notes.

## What Goes Here

1. **PALACE.md snapshots** — Monthly or milestone snapshots (e.g., `2026-03-01_palace_snapshot.md`)
   - Useful for reviewing progress over time
   - Show what was known/decided at a point in time
   - Help recover context if you need to understand why a decision was made

2. **Superseded notes** — Old notes that are no longer current
   - Move them here when they're replaced by new ones
   - Mark them with `Status: ARCHIVED` in the header
   - Include a link to the replacement note
   - Useful for historical traceability and reverting decisions

3. **Old palace states** — `wings/` organized by domain, mirroring the main structure

## How to Archive a Note

When a note becomes obsolete:

1. Move it to `archive/wings/{wing_name}/`
2. Add a note at the top:
   ```
   > Status: ARCHIVED (superseded by [new-note](../../../wings/wing-name/new-note.md))
   ```
3. In the new note, optionally link back to the archived version for context
4. Update PALACE.md in the parent directory to reflect the change

## How to Create a Snapshot

At important milestones (e.g., end of month or before major changes):

1. Copy `../PALACE.md` to `archive/YYYY-MM-DD_palace_snapshot.md`
2. Add a header note explaining when/why it was captured
3. Don't edit it further — it's a historical record

## Example Archive Structure

```
archive/
├── README.md                          ← You are here
├── 2026-03-01_palace_snapshot.md      ← Early-month snapshot
├── wings/
│   ├── infrastructure/
│   │   └── 2026-02-15_old-server-setup.md  ← Superseded note
│   ├── product-development/
│   └── user-research/
```

## Current Example

This archive includes:
- `2026-03-01_palace_snapshot.md` — State before recent changes
- `wings/infrastructure/2026-02-15_old-server-setup.md` — Old Firebase setup (replaced by PostgreSQL migration plan)

Use these as templates for your own archives.
