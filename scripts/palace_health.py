#!/usr/bin/env python3
"""
Memory Palace Health Check

Validates and checks the health of a Memory Palace directory structure.
Performs comprehensive checks on PALACE.md sync, note naming conventions,
tunnels, orphan detection, and more.

Usage:
    python palace_health.py <memory_dir> [options]

Options:
    --fix              Auto-fix safe issues (e.g., add missing wings to PALACE.md)
    --json             Output results as JSON
    -v, --verbose      Verbose output with detailed diagnostics
    --stale-days N     Flag notes older than N days (default: 30)

Example:
    python palace_health.py ./memory
    python palace_health.py ./memory --fix --verbose
    python palace_health.py ./memory --json > report.json
"""

import sys
import os
import json
import re
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

# Import shared utilities (with fallback for backward compatibility)
try:
    from palace_utils import extract_date_from_filename as _extract_date_util
except ImportError:
    # Fallback for backward compatibility if utils not available
    sys.path.insert(0, str(Path(__file__).parent))
    from palace_utils import extract_date_from_filename as _extract_date_util


def extract_date_from_filename(filename):
    """Extract date (YYYY-MM-DD) from filename if present, returning .date() object."""
    dt = _extract_date_util(filename)
    if dt:
        return dt.date() if hasattr(dt, 'date') else dt
    return None


def parse_palace_md(palace_file):
    """
    Parse PALACE.md and extract wings and tunnels from Hot Cache table.

    Returns:
        tuple: (wings_in_table, tunnels_in_file)
    """
    wings_in_table = set()
    tunnels_in_file = set()

    try:
        with open(palace_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Find Hot Cache table (## Wings 摘要（Hot Cache）)
        palace_match = re.search(
            r'## Wings 摘要.*?\n\n\| Wing \|.*?\n\|.*?\n((?:\|.*?\n)*)',
            content
        )

        if palace_match:
            table_section = palace_match.group(1)
            # Extract wing names from first column
            for line in table_section.split('\n'):
                if line.strip().startswith('|'):
                    cells = [c.strip() for c in line.split('|')[1:-1]]
                    if cells:
                        wing_name = cells[0].strip()
                        if wing_name and wing_name != '---':
                            wings_in_table.add(wing_name)

        # Find Tunnels section
        tunnels_match = re.search(
            r'## Tunnels.*?\n\n\| Tunnel \|.*?\n\|.*?\n((?:\|.*?\n)*)',
            content
        )

        if tunnels_match:
            table_section = tunnels_match.group(1)
            for line in table_section.split('\n'):
                if line.strip().startswith('|'):
                    cells = [c.strip() for c in line.split('|')[1:-1]]
                    if cells and len(cells) > 0:
                        tunnel_name = cells[0].strip()
                        # Extract tunnel name from markdown link [name](path)
                        link_match = re.search(r'\[(.*?)\]', tunnel_name)
                        if link_match:
                            tunnel_name = link_match.group(1)
                        if tunnel_name and tunnel_name != '---':
                            tunnels_in_file.add(tunnel_name)

        return wings_in_table, tunnels_in_file, content
    except Exception as e:
        return set(), set(), ""


def scan_wings_directory(wings_dir):
    """
    Scan the wings/ directory and extract actual wings.

    Returns:
        dict: {wing_name: [list of note files]}
    """
    wings_on_disk = {}

    if not wings_dir.exists():
        return wings_on_disk

    for wing_path in sorted(wings_dir.iterdir()):
        if not wing_path.is_dir():
            continue

        wing_name = wing_path.name
        notes = []

        for md_file in sorted(wing_path.glob('*.md')):
            notes.append(md_file.name)

        wings_on_disk[wing_name] = notes

    return wings_on_disk


def scan_tunnels_directory(tunnels_dir):
    """
    Scan the tunnels/ directory and extract tunnel definitions.

    Returns:
        dict: {tunnel_name: {connects: [wings], content: str}}
    """
    tunnels_on_disk = {}

    if not tunnels_dir.exists():
        return tunnels_on_disk

    for tunnel_file in sorted(tunnels_dir.glob('*.md')):
        tunnel_name = tunnel_file.stem

        try:
            with open(tunnel_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract wings that this tunnel connects
            connects = []
            patterns = [
                r'連結的 Wings[：:]\s*(.+?)(?:\n|$)',
                r'Connects[：:]\s*(.+?)(?:\n|$)',
                r'Wings[：:]\s*(.+?)(?:\n|$)',
            ]

            for pattern in patterns:
                match = re.search(pattern, content)
                if match:
                    connects_str = match.group(1)
                    # Split by <>, ↔, or multiple spaces/hyphens in separator context
                    # Don't split on hyphens within wing names (e.g. paper1-cost-router)
                    wings = re.split(r'\s*[<>↔]+\s*', connects_str)
                    connects = [w.strip() for w in wings if w.strip()]
                    break

            tunnels_on_disk[tunnel_name] = {
                'connects': connects,
                'content': content
            }
        except Exception as e:
            tunnels_on_disk[tunnel_name] = {
                'connects': [],
                'error': str(e)
            }

    return tunnels_on_disk


def check_palace_md_sync(palace_md_path, wings_on_disk, results, fix=False):
    """Check if PALACE.md Hot Cache table matches actual wings directory."""
    wings_in_table, tunnels_in_file, palace_content = parse_palace_md(palace_md_path)

    # Find discrepancies
    missing_from_table = set(wings_on_disk.keys()) - wings_in_table
    missing_from_disk = wings_in_table - set(wings_on_disk.keys())

    check_result = {
        'passed': len(missing_from_table) == 0 and len(missing_from_disk) == 0,
        'missing_from_table': list(missing_from_table),
        'missing_from_disk': list(missing_from_disk)
    }

    if check_result['passed']:
        results['checks'].append({
            'name': 'PALACE.md sync check',
            'status': 'pass',
            'message': f'All {len(wings_in_table)} wings are in sync'
        })
    else:
        messages = []
        if missing_from_table:
            messages.append(f"{len(missing_from_table)} wings on disk but not in table: {', '.join(sorted(missing_from_table))}")
        if missing_from_disk:
            messages.append(f"{len(missing_from_disk)} wings in table but not on disk: {', '.join(sorted(missing_from_disk))}")

        results['checks'].append({
            'name': 'PALACE.md sync check',
            'status': 'warning' if len(missing_from_disk) == 0 else 'fail',
            'message': '; '.join(messages),
            'details': check_result
        })

        # Auto-fix: add missing wings to PALACE.md table
        if fix and missing_from_table:
            try:
                # Find the Hot Cache table and add missing wings
                new_content = palace_content

                # Find the end of the wings table (before ## Tunnels)
                table_end = re.search(r'\n## Tunnels', new_content)
                if table_end:
                    insert_pos = table_end.start()

                    # Create new rows for missing wings
                    new_rows = []
                    for wing in sorted(missing_from_table):
                        new_rows.append(f"| {wing} | (to be filled) | (to be filled) | (to be filled) |")

                    new_rows_text = '\n'.join(new_rows) + '\n'
                    new_content = new_content[:insert_pos] + new_rows_text + new_content[insert_pos:]

                    with open(palace_md_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)

                    results['fixes_applied'].append(f"Added {len(missing_from_table)} missing wings to PALACE.md table")
            except Exception as e:
                results['checks'][-1]['fix_error'] = str(e)


def check_note_naming_convention(wings_on_disk, results):
    """Check if all notes follow YYYY-MM-DD_topic.md naming convention."""
    malformed_notes = defaultdict(list)
    valid_count = 0

    for wing_name, notes in wings_on_disk.items():
        for note_file in notes:
            if not re.match(r'\d{4}-\d{2}-\d{2}_.+\.md$', note_file):
                malformed_notes[wing_name].append(note_file)
            else:
                valid_count += 1

    if not malformed_notes:
        results['checks'].append({
            'name': 'Note naming convention check',
            'status': 'pass',
            'message': f'All {valid_count} notes follow YYYY-MM-DD_topic.md format'
        })
    else:
        total_malformed = sum(len(v) for v in malformed_notes.values())
        results['checks'].append({
            'name': 'Note naming convention check',
            'status': 'fail',
            'message': f'{total_malformed} notes do not follow naming convention',
            'details': dict(malformed_notes)
        })


def check_orphan_tunnels(tunnels_on_disk, wings_on_disk, results):
    """Check if all tunnels reference existing wings."""
    orphaned_tunnels = []
    invalid_references = defaultdict(list)
    valid_count = 0

    for tunnel_name, tunnel_info in tunnels_on_disk.items():
        if 'error' in tunnel_info:
            orphaned_tunnels.append(tunnel_name)
            continue

        connects = tunnel_info.get('connects', [])
        if not connects:
            orphaned_tunnels.append(tunnel_name)
            continue

        has_invalid = False
        for wing in connects:
            if wing not in wings_on_disk:
                invalid_references[tunnel_name].append(wing)
                has_invalid = True

        if not has_invalid:
            valid_count += 1

    if not orphaned_tunnels and not invalid_references:
        results['checks'].append({
            'name': 'Orphan tunnel check',
            'status': 'pass',
            'message': f'All {valid_count} tunnels reference existing wings'
        })
    else:
        messages = []
        if orphaned_tunnels:
            messages.append(f"{len(orphaned_tunnels)} orphaned tunnels (no valid wing references)")
        if invalid_references:
            messages.append(f"{len(invalid_references)} tunnels reference non-existent wings")

        results['checks'].append({
            'name': 'Orphan tunnel check',
            'status': 'warning' if not orphaned_tunnels else 'fail',
            'message': '; '.join(messages),
            'details': {
                'orphaned': orphaned_tunnels,
                'invalid_references': dict(invalid_references)
            }
        })


def check_stale_notes(wings_on_disk, wings_dir, stale_days, results):
    """Flag notes older than stale_days."""
    stale_threshold = datetime.now().date() - timedelta(days=stale_days)
    stale_notes = defaultdict(list)

    for wing_name, notes in wings_on_disk.items():
        for note_file in notes:
            date = extract_date_from_filename(note_file)
            if date and date < stale_threshold:
                stale_notes[wing_name].append({
                    'file': note_file,
                    'date': date.isoformat(),
                    'days_old': (datetime.now().date() - date).days
                })

    if not stale_notes:
        results['checks'].append({
            'name': f'Stale note detection (>{stale_days} days)',
            'status': 'pass',
            'message': f'No stale notes found'
        })
    else:
        total_stale = sum(len(v) for v in stale_notes.values())
        results['checks'].append({
            'name': f'Stale note detection (>{stale_days} days)',
            'status': 'warning',
            'message': f'{total_stale} stale notes found',
            'details': dict(stale_notes)
        })


def check_empty_wings(wings_on_disk, results):
    """Flag wings with 0 notes."""
    empty_wings = [wing for wing, notes in wings_on_disk.items() if len(notes) == 0]

    if not empty_wings:
        results['checks'].append({
            'name': 'Empty wing check',
            'status': 'pass',
            'message': f'All {len(wings_on_disk)} wings have at least one note'
        })
    else:
        results['checks'].append({
            'name': 'Empty wing check',
            'status': 'warning',
            'message': f'{len(empty_wings)} empty wings detected: {", ".join(empty_wings)}',
            'details': empty_wings
        })


def check_duplicate_dates(wings_on_disk, results):
    """Flag multiple notes in the same wing with the same date prefix."""
    duplicate_dates = defaultdict(lambda: defaultdict(list))

    for wing_name, notes in wings_on_disk.items():
        date_map = defaultdict(list)
        for note_file in notes:
            date = extract_date_from_filename(note_file)
            if date:
                date_str = date.isoformat()
                date_map[date_str].append(note_file)

        for date_str, files in date_map.items():
            if len(files) > 1:
                duplicate_dates[wing_name][date_str] = files

    if not duplicate_dates:
        results['checks'].append({
            'name': 'Duplicate date check',
            'status': 'pass',
            'message': 'No duplicate dates found in wings'
        })
    else:
        total_dups = sum(len(v) for v in duplicate_dates.values())
        results['checks'].append({
            'name': 'Duplicate date check',
            'status': 'warning',
            'message': f'{total_dups} duplicate date(s) detected across wings',
            'details': dict(duplicate_dates)
        })


def generate_summary(results):
    """Generate a summary count of checks."""
    passed = sum(1 for c in results['checks'] if c['status'] == 'pass')
    warnings = sum(1 for c in results['checks'] if c['status'] == 'warning')
    failures = sum(1 for c in results['checks'] if c['status'] == 'fail')

    return {
        'total_checks': len(results['checks']),
        'passed': passed,
        'warnings': warnings,
        'failures': failures
    }


def print_report(results):
    """Print formatted health check report."""
    summary = generate_summary(results)

    # Header
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 78 + "│")
    print("│" + "MEMORY PALACE HEALTH CHECK".center(78) + "│")
    print("│" + f"Scanned: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(78) + "│")
    print("│" + " " * 78 + "│")
    print("└" + "─" * 78 + "┘")
    print()

    # Summary
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")

    summary_text = f"  {summary['passed']} passed  |  {summary['warnings']} warnings  |  {summary['failures']} failures"
    print("║" + summary_text.ljust(78) + "║")

    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝")
    print()

    # Individual checks
    print("CHECKS DETAIL:")
    print()

    for check in results['checks']:
        status_icon = {
            'pass': '✓',
            'warning': '⚠',
            'fail': '✗'
        }.get(check['status'], '?')

        status_display = {
            'pass': f'{status_icon} pass',
            'warning': f'{status_icon} warning',
            'fail': f'{status_icon} fail'
        }.get(check['status'], '?')

        print(f"{status_display}  {check['name']}")
        print(f"      {check['message']}")

        if 'details' in check:
            details = check['details']
            if isinstance(details, dict):
                for key, value in details.items():
                    if isinstance(value, list) and len(value) > 0:
                        print(f"        • {key}: {value}")
                    elif isinstance(value, dict) and len(value) > 0:
                        for subkey, subval in value.items():
                            if isinstance(subval, list):
                                print(f"          • {subkey}: {', '.join(map(str, subval))}")
                            else:
                                print(f"          • {subkey}: {subval}")

        if 'fix_error' in check:
            print(f"      (Fix error: {check['fix_error']})")

        print()

    # Fixes applied
    if results['fixes_applied']:
        print("═" * 78)
        print("FIXES APPLIED:")
        print()
        for fix in results['fixes_applied']:
            print(f"  ✓ {fix}")
        print()


def main():
    parser = argparse.ArgumentParser(
        description='Validate and check the health of a Memory Palace directory.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python palace_health.py ./memory
  python palace_health.py ./memory --fix -v
  python palace_health.py ./memory --json > report.json
  python palace_health.py ./memory --stale-days 60
        '''
    )

    parser.add_argument(
        'memory_dir',
        help='Path to the memory/ directory to check'
    )

    parser.add_argument(
        '--fix',
        action='store_true',
        help='Auto-fix safe issues where possible'
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='Output results as JSON'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output with detailed diagnostics'
    )

    parser.add_argument(
        '--stale-days',
        type=int,
        default=30,
        help='Flag notes older than N days (default: 30)'
    )

    args = parser.parse_args()

    # Resolve paths
    memory_path = Path(args.memory_dir).resolve()

    if not memory_path.exists():
        print(f"✗ Error: Memory directory not found: {memory_path}", file=sys.stderr)
        sys.exit(1)

    if not memory_path.is_dir():
        print(f"✗ Error: Path is not a directory: {memory_path}", file=sys.stderr)
        sys.exit(1)

    if args.verbose:
        print(f"Memory directory: {memory_path}")
        print()

    # Initialize results
    results = {
        'memory_path': str(memory_path),
        'scan_time': datetime.now().isoformat(),
        'checks': [],
        'fixes_applied': []
    }

    # Scan directories
    palace_md_path = memory_path / 'PALACE.md'
    wings_dir = memory_path / 'wings'
    tunnels_dir = memory_path / 'tunnels'

    if args.verbose:
        print("Scanning directories...")

    wings_on_disk = scan_wings_directory(wings_dir)
    tunnels_on_disk = scan_tunnels_directory(tunnels_dir)

    if args.verbose:
        print(f"  Found {len(wings_on_disk)} wings with {sum(len(n) for n in wings_on_disk.values())} notes")
        print(f"  Found {len(tunnels_on_disk)} tunnels")
        print()

    # Run checks
    if args.verbose:
        print("Running health checks...")
        print()

    if palace_md_path.exists():
        check_palace_md_sync(palace_md_path, wings_on_disk, results, fix=args.fix)
    else:
        results['checks'].append({
            'name': 'PALACE.md sync check',
            'status': 'fail',
            'message': 'PALACE.md not found'
        })

    check_note_naming_convention(wings_on_disk, results)
    check_orphan_tunnels(tunnels_on_disk, wings_on_disk, results)
    check_stale_notes(wings_on_disk, wings_dir, args.stale_days, results)
    check_empty_wings(wings_on_disk, results)
    check_duplicate_dates(wings_on_disk, results)

    # Output results
    if args.json:
        # Convert sets to lists for JSON serialization
        results_json = json.loads(json.dumps(results, default=str))
        print(json.dumps(results_json, indent=2, ensure_ascii=False))
    else:
        print_report(results)

    # Exit code based on failures
    summary = generate_summary(results)
    if summary['failures'] > 0:
        sys.exit(1)
    elif summary['warnings'] > 0 and not args.fix:
        sys.exit(0)  # Warnings don't cause exit failure
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
