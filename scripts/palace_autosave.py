#!/usr/bin/env python3
"""
Memory Palace Auto-Save Hook

Automatically saves session findings to the Memory Palace at conversation end.
Designed to be called by Claude Code's Stop hook or manually from CLI.

Usage:
    python palace_autosave.py <memory_dir> --summary "Session summary" [options]

Options:
    --summary TEXT              One-line session summary (required)
    --wing NAME                 Target wing name (optional; auto-detect if possible)
    --discoveries TEXT          Key findings (can be multi-line, semicolon-separated)
    --decisions TEXT            Decisions made (can be multi-line, semicolon-separated)
    --data TEXT                 Numbers/metrics found (can be multi-line)
    --dry-run                   Preview without writing

Example:
    python palace_autosave.py ./memory \
      --summary "Completed router baseline experiments" \
      --wing paper2-tau-bench \
      --discoveries "R4 achieves 82.6% accuracy; 74% cost reduction vs R3" \
      --decisions "Router cascade approach validated; proceed to decomposer" \
      --dry-run

Output:
    Prints save confirmation to stderr (preserves stdout for Claude)
    Creates note file in wings/<wing>/YYYY-MM-DD_autosave.md (or _autosave_2.md if collision)
    Updates PALACE.md Hot Cache for the affected wing
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime
import re


def find_palace(memory_dir):
    """Validate that memory_dir contains a valid palace structure."""
    memory_path = Path(memory_dir).resolve()
    palace_file = memory_path / 'PALACE.md'
    wings_dir = memory_path / 'wings'

    if not memory_path.exists():
        print(f"Error: Memory directory does not exist: {memory_dir}", file=sys.stderr)
        sys.exit(1)

    if not palace_file.exists():
        print(f"Error: PALACE.md not found in {memory_dir}", file=sys.stderr)
        sys.exit(1)

    if not wings_dir.exists():
        print(f"Error: wings/ directory not found in {memory_dir}", file=sys.stderr)
        sys.exit(1)

    return memory_path


def get_available_wings(memory_path):
    """List all available wing directories."""
    wings_dir = memory_path / 'wings'
    wings = [d.name for d in sorted(wings_dir.iterdir()) if d.is_dir()]
    return wings


def detect_wing_from_palace(palace_path, preferred_wing=None):
    """
    Auto-detect the most likely wing based on recent activity in PALACE.md.
    If preferred_wing is specified, return it if valid.
    """
    with open(palace_path, 'r', encoding='utf-8') as f:
        content = f.read()

    available_wings = get_available_wings(palace_path.parent)

    if preferred_wing:
        if preferred_wing in available_wings:
            return preferred_wing
        else:
            print(f"Warning: Specified wing '{preferred_wing}' not found. Available wings: {', '.join(available_wings)}", file=sys.stderr)
            return None

    # Parse Hot Cache table to find most recently active wing
    # Format: | wing | status | date: info | numbers |
    cache_match = re.search(r'## Wings Summary.*?\n\n(.*?)\n\n', content, re.DOTALL)
    if not cache_match:
        # Fallback: if no clear cache, return first available wing
        return available_wings[0] if available_wings else None

    cache_text = cache_match.group(1)
    lines = cache_text.split('\n')

    # Skip header and divider
    wing_candidates = []
    for line in lines[2:]:
        parts = [p.strip() for p in line.split('|')]
        if len(parts) >= 2 and parts[1]:
            wing_name = parts[1]
            if wing_name in available_wings and wing_name != '(空)':
                wing_candidates.append(wing_name)

    return wing_candidates[0] if wing_candidates else (available_wings[0] if available_wings else None)


def find_next_autosave_filename(wing_path):
    """
    Find the next available autosave filename.
    If YYYY-MM-DD_autosave.md exists, return YYYY-MM-DD_autosave_2.md, etc.
    """
    today = datetime.now().strftime('%Y-%m-%d')
    base_name = f'{today}_autosave'
    base_path = wing_path / f'{base_name}.md'

    if not base_path.exists():
        return base_name + '.md'

    counter = 2
    while True:
        alt_name = f'{base_name}_{counter}.md'
        alt_path = wing_path / alt_name
        if not alt_path.exists():
            return alt_name
        counter += 1


def format_note_content(summary, discoveries=None, decisions=None, data=None):
    """Generate the note file content in standard format."""
    now = datetime.now()
    timestamp = now.strftime('%Y-%m-%d %H:%M')

    content = f"""# Auto-saved Session Notes

> Date: {timestamp}
> Source: auto-save hook
> Type: session-summary

## Session Summary

{summary}
"""

    if discoveries:
        # Parse semicolon-separated discoveries
        items = [line.strip() for line in discoveries.split(';') if line.strip()]
        content += "\n## Key Discoveries\n\n"
        for item in items:
            content += f"- {item}\n"

    if decisions:
        # Parse semicolon-separated decisions
        items = [line.strip() for line in decisions.split(';') if line.strip()]
        content += "\n## Decisions Made\n\n"
        for item in items:
            content += f"- {item}\n"

    if data:
        # Data can be multi-line or semicolon-separated
        content += "\n## Data Points\n\n"
        content += data.rstrip() + "\n"

    content += "\n## Connection to Current Work\n\n(To be filled in by next session's review)\n"

    return content


def update_palace_cache(palace_path, wing_name, activity_text):
    """
    Update PALACE.md Hot Cache table for the specified wing.
    Updates the "Recent Activity" column with today's activity.
    """
    with open(palace_path, 'r', encoding='utf-8') as f:
        content = f.read()

    today = datetime.now().strftime('%Y-%m-%d')

    # Find and update the wing's row in the Hot Cache table
    lines = content.split('\n')
    updated = False

    for i, line in enumerate(lines):
        # Match table rows: | wing_name | ... |
        if line.strip().startswith('|') and wing_name in line:
            # Parse the row
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 4 and parts[1] == wing_name:
                # Update the "Recent Activity" column (typically index 3)
                parts[3] = f"{today}: {activity_text}"
                updated_line = '| ' + ' | '.join(parts[1:-1]) + ' |'
                lines[i] = updated_line
                updated = True
                break

    if updated:
        with open(palace_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))


def autosave(memory_dir, summary, wing=None, discoveries=None, decisions=None, data=None, dry_run=False):
    """Main autosave logic."""
    memory_path = find_palace(memory_dir)
    palace_file = memory_path / 'PALACE.md'

    # Detect wing
    target_wing = detect_wing_from_palace(palace_file, wing)
    if not target_wing:
        print("Error: Could not auto-detect wing and no wing specified", file=sys.stderr)
        sys.exit(1)

    wing_path = memory_path / 'wings' / target_wing

    if not wing_path.exists():
        print(f"Error: Wing directory not found: {wing_path}", file=sys.stderr)
        sys.exit(1)

    # Generate note filename and content
    note_filename = find_next_autosave_filename(wing_path)
    note_path = wing_path / note_filename
    note_content = format_note_content(summary, discoveries, decisions, data)

    # Prepare activity text for Hot Cache
    activity_preview = summary[:60] + ('...' if len(summary) > 60 else '')

    if dry_run:
        print(f"\n[DRY RUN] Would save to: {note_path}", file=sys.stderr)
        print(f"[DRY RUN] Note content:\n{note_content}", file=sys.stderr)
        print(f"[DRY RUN] Would update PALACE.md for wing '{target_wing}'", file=sys.stderr)
        return

    # Write note file
    with open(note_path, 'w', encoding='utf-8') as f:
        f.write(note_content)

    # Update PALACE.md
    update_palace_cache(palace_file, target_wing, activity_preview)

    # Print confirmation to stderr
    print(f"Auto-saved session notes to {note_path.name}", file=sys.stderr)
    print(f"Updated PALACE.md for wing: {target_wing}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description='Auto-save session findings to Memory Palace',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument('memory_dir', help='Path to memory directory')
    parser.add_argument('--summary', required=True, help='One-line session summary')
    parser.add_argument('--wing', help='Target wing name (auto-detect if omitted)')
    parser.add_argument('--discoveries', help='Key findings (semicolon-separated or multi-line)')
    parser.add_argument('--decisions', help='Decisions made (semicolon-separated or multi-line)')
    parser.add_argument('--data', help='Numbers/metrics (can be multi-line)')
    parser.add_argument('--dry-run', action='store_true', help='Preview without writing')

    args = parser.parse_args()

    autosave(
        args.memory_dir,
        args.summary,
        wing=args.wing,
        discoveries=args.discoveries,
        decisions=args.decisions,
        data=args.data,
        dry_run=args.dry_run
    )


if __name__ == '__main__':
    main()
