#!/usr/bin/env python3
"""
Memory Palace Archiving Manager

Manages aging and archiving of PALACE.md Hot Cache and wing notes to keep the
Memory Palace lean and token-efficient. Implements gradual aging of older notes
and creation of snapshot archives.

Usage:
    python palace_archive.py <memory_dir> [options]

Options:
    --max-lines <N>              Max lines for PALACE.md before archiving (default: 200)
    --max-notes-per-wing <N>     Max notes per wing before archiving old ones (default: 20)
    --archive-age <days>         Archive notes older than N days (default: 90)
    --dry-run                    Preview changes without making them
    -v, --verbose                Print detailed output

Examples:
    python palace_archive.py ./memory
    python palace_archive.py ./memory --max-lines 150 --archive-age 60 -v
    python palace_archive.py ./memory --dry-run
"""

import sys
import os
import argparse
import shutil
from datetime import datetime, timedelta
from pathlib import Path
import re

# Import shared utilities (with fallback for backward compatibility)
try:
    from palace_utils import estimate_tokens, extract_date_from_filename, format_tokens, format_size
except ImportError:
    # Fallback for backward compatibility if utils not available
    sys.path.insert(0, str(Path(__file__).parent))
    from palace_utils import estimate_tokens, extract_date_from_filename, format_tokens, format_size


def count_lines(text):
    """Count lines in text."""
    return len(text.split('\n'))


def archive_palace_snapshot(memory_dir, verbose=False):
    """
    Create a snapshot of current PALACE.md in archive/ directory if it exists.

    Args:
        memory_dir: Path to memory directory
        verbose: Print detailed output

    Returns:
        Tuple: (created: bool, snapshot_path: str or None, tokens_saved: int)
    """
    palace_file = Path(memory_dir) / 'PALACE.md'

    if not palace_file.exists():
        return False, None, 0

    # Create archive directory structure
    archive_dir = Path(memory_dir) / 'archive'
    archive_dir.mkdir(exist_ok=True)

    # Create snapshot with current timestamp
    snapshot_name = f"{datetime.now().strftime('%Y-%m-%d_%H%M%S')}_palace_snapshot.md"
    snapshot_path = archive_dir / snapshot_name

    try:
        with open(palace_file, 'r', encoding='utf-8') as f:
            content = f.read()

        tokens = estimate_tokens(content)

        # Copy PALACE.md to snapshot
        with open(snapshot_path, 'w', encoding='utf-8') as f:
            f.write(content)

        if verbose:
            print(f"  Created snapshot: {snapshot_path}")
            print(f"    Tokens archived: {format_tokens(tokens)}")

        return True, str(snapshot_path), tokens

    except Exception as e:
        print(f"Error creating snapshot: {e}", file=sys.stderr)
        return False, None, 0


def get_notes_in_wing(wing_path):
    """
    Get all .md note files in a wing directory, sorted by date (newest first).

    Returns:
        List of tuples: (filename, path, date)
    """
    notes = []

    for md_file in sorted(wing_path.glob('*.md')):
        if md_file.name == '_archived.txt':
            continue

        date = extract_date_from_filename(md_file.name)
        notes.append((md_file.name, md_file, date))

    # Sort by date, newest first
    notes.sort(key=lambda x: x[2] if x[2] else datetime.min, reverse=True)

    return notes


def archive_old_wing_notes(memory_dir, max_notes_per_wing, archive_age_days, dry_run=False, verbose=False):
    """
    Archive old notes from each wing based on age and count limits.

    Args:
        memory_dir: Path to memory directory
        max_notes_per_wing: Max notes to keep in each wing
        archive_age_days: Archive notes older than this many days
        dry_run: Don't actually move files
        verbose: Print detailed output

    Returns:
        Tuple: (total_files_archived: int, total_tokens_saved: int)
    """
    wings_dir = Path(memory_dir) / 'wings'

    if not wings_dir.exists():
        return 0, 0

    cutoff_date = datetime.now() - timedelta(days=archive_age_days)
    total_archived = 0
    total_tokens = 0

    for wing_path in sorted(wings_dir.iterdir()):
        if not wing_path.is_dir():
            continue

        wing_name = wing_path.name
        notes = get_notes_in_wing(wing_path)

        if not notes:
            continue

        # Determine which notes to archive
        to_archive = []

        # Archive by count: keep newest max_notes_per_wing
        if len(notes) > max_notes_per_wing:
            to_archive.extend(notes[max_notes_per_wing:])

        # Archive by age: keep notes newer than cutoff_date
        for filename, path, date in notes:
            if date and date < cutoff_date:
                if (filename, path, date) not in to_archive:
                    to_archive.append((filename, path, date))

        # Remove duplicates while preserving order
        seen = set()
        to_archive_unique = []
        for item in to_archive:
            if item[0] not in seen:
                to_archive_unique.append(item)
                seen.add(item[0])

        to_archive = to_archive_unique

        if not to_archive:
            continue

        # Create wing archive directory
        wing_archive_dir = Path(memory_dir) / 'archive' / 'wings' / wing_name

        if verbose:
            print(f"\n  Wing: {wing_name}")
            print(f"    Current notes: {len(notes)}, to archive: {len(to_archive)}")

        # Move files to archive (unless dry-run)
        archived_manifest = []

        for filename, path, date in to_archive:
            tokens = 0
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                tokens = estimate_tokens(content)

                if not dry_run:
                    wing_archive_dir.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(path), str(wing_archive_dir / filename))

                archived_manifest.append({
                    'filename': filename,
                    'date': date.isoformat() if date else '(no date)',
                    'tokens': tokens
                })

                total_archived += 1
                total_tokens += tokens

                if verbose:
                    print(f"      • {filename} ({format_tokens(tokens)} tokens)")

            except Exception as e:
                print(f"    Error archiving {filename}: {e}", file=sys.stderr)

        # Write manifest file if not dry-run
        if not dry_run and archived_manifest:
            manifest_path = wing_path / '_archived.txt'
            manifest_content = f"""# Archived Notes Manifest — {wing_name}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Archive location: memory/archive/wings/{wing_name}/

## Archived Notes

"""
            for item in archived_manifest:
                manifest_content += f"- {item['filename']} (date: {item['date']}, tokens: {format_tokens(item['tokens'])})\n"

            try:
                with open(manifest_path, 'a', encoding='utf-8') as f:
                    f.write(manifest_content)

                if verbose:
                    print(f"    Created/updated manifest: {manifest_path}")

            except Exception as e:
                print(f"    Error writing manifest: {e}", file=sys.stderr)

    return total_archived, total_tokens


def should_archive_palace(palace_file_path, max_lines):
    """Check if PALACE.md exceeds line limit."""
    if not palace_file_path.exists():
        return False

    with open(palace_file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = count_lines(content)
    return lines > max_lines


def analyze_palace(memory_dir, max_lines, max_notes_per_wing, archive_age_days, dry_run=False, verbose=False):
    """
    Analyze what would be archived without making changes.

    Returns:
        Dict with analysis results
    """
    palace_file = Path(memory_dir) / 'PALACE.md'

    analysis = {
        'palace_snapshot': {
            'needed': False,
            'lines': 0,
            'tokens': 0
        },
        'wing_notes': {
            'total_to_archive': 0,
            'wings_affected': {}
        }
    }

    # Check PALACE.md
    if palace_file.exists():
        with open(palace_file, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = count_lines(content)
        tokens = estimate_tokens(content)

        analysis['palace_snapshot']['lines'] = lines
        analysis['palace_snapshot']['tokens'] = tokens
        analysis['palace_snapshot']['needed'] = lines > max_lines

    # Analyze wings
    wings_dir = Path(memory_dir) / 'wings'

    if wings_dir.exists():
        cutoff_date = datetime.now() - timedelta(days=archive_age_days)

        for wing_path in sorted(wings_dir.iterdir()):
            if not wing_path.is_dir():
                continue

            wing_name = wing_path.name
            notes = get_notes_in_wing(wing_path)

            if not notes:
                continue

            # Determine which notes to archive
            to_archive = []

            # By count
            if len(notes) > max_notes_per_wing:
                to_archive.extend(notes[max_notes_per_wing:])

            # By age
            for filename, path, date in notes:
                if date and date < cutoff_date:
                    if (filename, path, date) not in to_archive:
                        to_archive.append((filename, path, date))

            # Remove duplicates
            seen = set()
            to_archive_unique = []
            for item in to_archive:
                if item[0] not in seen:
                    to_archive_unique.append(item)
                    seen.add(item[0])

            to_archive = to_archive_unique

            if to_archive:
                tokens = 0
                for filename, path, date in to_archive:
                    try:
                        with open(path, 'r', encoding='utf-8') as f:
                            tokens += estimate_tokens(f.read())
                    except:
                        pass

                analysis['wing_notes']['wings_affected'][wing_name] = {
                    'count': len(to_archive),
                    'tokens': tokens
                }
                analysis['wing_notes']['total_to_archive'] += len(to_archive)

    return analysis


def print_analysis(analysis, max_lines, max_notes_per_wing, archive_age_days):
    """Print analysis report."""
    print("\n" + "┌" + "─" * 78 + "┐")
    print("│" + " " * 78 + "│")
    print("│" + "PALACE ARCHIVE ANALYSIS".center(78) + "│")
    print("│" + " " * 78 + "│")
    print("└" + "─" * 78 + "┘")
    print()

    palace_analysis = analysis['palace_snapshot']
    wing_analysis = analysis['wing_notes']

    print("╔" + "═" * 78 + "╗")
    print("║" + "PALACE.md STATUS".ljust(78) + "║")
    print("╠" + "═" * 78 + "╣")

    if palace_analysis['needed']:
        status_line = f"  EXCEEDS LIMIT: {palace_analysis['lines']} lines (max: {max_lines})"
        print("║ " + status_line.ljust(76) + " ║")
        print("║ " + f"  Tokens: {format_tokens(palace_analysis['tokens'])}".ljust(76) + " ║")
        print("║ " + f"  ✓ Snapshot will be created in archive/".ljust(76) + " ║")
    else:
        status_line = f"  OK: {palace_analysis['lines']} lines (max: {max_lines})"
        print("║ " + status_line.ljust(76) + " ║")
        print("║ " + f"  Tokens: {format_tokens(palace_analysis['tokens'])}".ljust(76) + " ║")

    print("╚" + "═" * 78 + "╝")
    print()

    print("╔" + "═" * 78 + "╗")
    print("║" + "WING NOTES STATUS".ljust(78) + "║")
    print("╠" + "═" * 78 + "╣")

    if wing_analysis['total_to_archive'] == 0:
        print("║ " + "All wings within limits (no archiving needed)".ljust(76) + " ║")
    else:
        summary_line = f"  Total notes to archive: {wing_analysis['total_to_archive']}"
        print("║ " + summary_line.ljust(76) + " ║")
        print("║ " + f"  Archive age limit: {archive_age_days} days".ljust(76) + " ║")
        print("║ " + f"  Notes per wing limit: {max_notes_per_wing}".ljust(76) + " ║")
        print("║" + " " * 78 + "║")

        for wing_name, wing_data in sorted(wing_analysis['wings_affected'].items()):
            wing_line = f"  • {wing_name}: {wing_data['count']} notes ({format_tokens(wing_data['tokens'])} tokens)"
            print("║ " + wing_line.ljust(76) + " ║")

    print("╚" + "═" * 78 + "╝")
    print()


def main():
    parser = argparse.ArgumentParser(
        description='Archive and age Memory Palace notes to keep it lean.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python palace_archive.py ./memory
  python palace_archive.py ./memory --max-lines 150 --archive-age 60 -v
  python palace_archive.py ./memory --dry-run
        '''
    )

    parser.add_argument(
        'memory_dir',
        help='Path to memory directory'
    )

    parser.add_argument(
        '--max-lines',
        type=int,
        default=200,
        help='Max lines for PALACE.md before archiving (default: 200)'
    )

    parser.add_argument(
        '--max-notes-per-wing',
        type=int,
        default=20,
        help='Max notes to keep per wing before archiving (default: 20)'
    )

    parser.add_argument(
        '--archive-age',
        type=int,
        default=90,
        help='Archive notes older than N days (default: 90)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview changes without making them'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print detailed output'
    )

    args = parser.parse_args()

    # Validate paths
    memory_dir = Path(args.memory_dir)
    if not memory_dir.exists():
        print(f"Error: Memory directory does not exist: {memory_dir}", file=sys.stderr)
        sys.exit(1)

    if not memory_dir.is_dir():
        print(f"Error: Path is not a directory: {memory_dir}", file=sys.stderr)
        sys.exit(1)

    if args.verbose:
        print(f"Memory Palace Archive Manager")
        print(f"Memory dir: {memory_dir}")
        print(f"Max lines: {args.max_lines}")
        print(f"Max notes/wing: {args.max_notes_per_wing}")
        print(f"Archive age: {args.archive_age} days")
        if args.dry_run:
            print(f"Mode: DRY RUN (no changes)")
        print()

    # Analyze what would be archived
    analysis = analyze_palace(
        memory_dir,
        args.max_lines,
        args.max_notes_per_wing,
        args.archive_age,
        dry_run=args.dry_run,
        verbose=args.verbose
    )

    # Print analysis
    print_analysis(analysis, args.max_lines, args.max_notes_per_wing, args.archive_age)

    # If dry-run, stop here
    if args.dry_run:
        print("✓ Dry-run complete. No changes made.")
        return 0

    # Perform archiving
    print("Archiving in progress...\n")

    palace_file = memory_dir / 'PALACE.md'
    snapshot_created = False
    snapshot_tokens_saved = 0

    # Archive PALACE.md snapshot if needed
    if should_archive_palace(palace_file, args.max_lines):
        if args.verbose:
            print("Creating PALACE.md snapshot...")
        snapshot_created, snapshot_path, tokens = archive_palace_snapshot(memory_dir, args.verbose)
        snapshot_tokens_saved = tokens

    # Archive old wing notes
    if args.verbose:
        print("\nArchiving old wing notes...")

    notes_archived, notes_tokens_saved = archive_old_wing_notes(
        memory_dir,
        args.max_notes_per_wing,
        args.archive_age,
        dry_run=False,
        verbose=args.verbose
    )

    # Print summary
    print("\n" + "┌" + "─" * 78 + "┐")
    print("│" + " " * 78 + "│")
    print("│" + "ARCHIVING SUMMARY".center(78) + "│")
    print("│" + " " * 78 + "│")
    print("└" + "─" * 78 + "┘")
    print()

    print("╔" + "═" * 78 + "╗")
    print("║" + "RESULTS".ljust(78) + "║")
    print("╠" + "═" * 78 + "╣")

    if snapshot_created:
        print("║ " + f"PALACE.md snapshot created ({format_tokens(snapshot_tokens_saved)} tokens)".ljust(76) + " ║")

    if notes_archived > 0:
        print("║ " + f"Wing notes archived: {notes_archived} files ({format_tokens(notes_tokens_saved)} tokens)".ljust(76) + " ║")

    if snapshot_created or notes_archived > 0:
        total_tokens = snapshot_tokens_saved + notes_tokens_saved
        print("║ " + f"Total tokens freed: {format_tokens(total_tokens)}".ljust(76) + " ║")
        print("║ " + "Archive location: memory/archive/".ljust(76) + " ║")
    else:
        print("║ " + "No archiving needed".ljust(76) + " ║")

    print("╚" + "═" * 78 + "╝")
    print()

    return 0


if __name__ == '__main__':
    sys.exit(main())
