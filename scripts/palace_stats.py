#!/usr/bin/env python3
"""
Memory Palace Statistics Analyzer

Analyzes a Memory Palace directory structure and outputs comprehensive statistics
about wings, notes, tunnels, and storage usage.

Usage:
    python palace_stats.py /path/to/memory
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import re


def extract_date_from_filename(filename):
    """Extract date (YYYY-MM-DD) from filename if present."""
    match = re.match(r'(\d{4})-(\d{2})-(\d{2})', filename)
    if match:
        try:
            return datetime.strptime(match.group(0), '%Y-%m-%d')
        except ValueError:
            return None
    return None


def estimate_tokens(text):
    """Rough token estimation: ~4 chars per token for English, ~2 for CJK."""
    english_chars = len([c for c in text if ord(c) < 128])
    cjk_chars = len([c for c in text if ord(c) >= 0x4E00 and ord(c) <= 0x9FFF])

    english_tokens = english_chars / 4
    cjk_tokens = cjk_chars / 2
    return int(english_tokens + cjk_tokens)


def analyze_palace(palace_path):
    """Analyze the Memory Palace directory structure."""
    palace_path = Path(palace_path)

    if not palace_path.exists():
        print(f"Error: Path does not exist: {palace_path}")
        sys.exit(1)

    if not palace_path.is_dir():
        print(f"Error: Path is not a directory: {palace_path}")
        sys.exit(1)

    stats = {
        'palace_path': str(palace_path),
        'scan_time': datetime.now().isoformat(),
        'wings': {},
        'tunnels': [],
        'palace_file': None,
        'summary': {}
    }

    # Scan PALACE.md
    palace_file = palace_path / 'PALACE.md'
    if palace_file.exists():
        with open(palace_file, 'r', encoding='utf-8') as f:
            content = f.read()
        stats['palace_file'] = {
            'path': str(palace_file),
            'size': os.path.getsize(palace_file),
            'token_estimate': estimate_tokens(content)
        }

    # Scan wings directory
    wings_dir = palace_path / 'wings'
    if wings_dir.exists():
        for wing_path in sorted(wings_dir.iterdir()):
            if not wing_path.is_dir():
                continue

            wing_name = wing_path.name
            wing_stats = {
                'path': str(wing_path),
                'notes': [],
                'total_size': 0,
                'total_tokens': 0,
                'dates': []
            }

            # Scan .md files in wing
            for md_file in sorted(wing_path.glob('*.md')):
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                file_size = os.path.getsize(md_file)
                tokens = estimate_tokens(content)

                date = extract_date_from_filename(md_file.name)

                wing_stats['notes'].append({
                    'filename': md_file.name,
                    'size': file_size,
                    'tokens': tokens,
                    'date': date.isoformat() if date else None
                })

                wing_stats['total_size'] += file_size
                wing_stats['total_tokens'] += tokens
                if date:
                    wing_stats['dates'].append(date)

            # Calculate date ranges
            if wing_stats['dates']:
                wing_stats['oldest_date'] = min(wing_stats['dates']).isoformat()
                wing_stats['newest_date'] = max(wing_stats['dates']).isoformat()
            else:
                wing_stats['oldest_date'] = None
                wing_stats['newest_date'] = None

            wing_stats['note_count'] = len(wing_stats['notes'])
            stats['wings'][wing_name] = wing_stats

    # Scan tunnels directory
    tunnels_dir = palace_path / 'tunnels'
    if tunnels_dir.exists():
        for tunnel_file in sorted(tunnels_dir.glob('*.md')):
            with open(tunnel_file, 'r', encoding='utf-8') as f:
                content = f.read()

            file_size = os.path.getsize(tunnel_file)
            tokens = estimate_tokens(content)
            date = extract_date_from_filename(tunnel_file.name)

            stats['tunnels'].append({
                'filename': tunnel_file.name,
                'path': str(tunnel_file),
                'size': file_size,
                'tokens': tokens,
                'date': date.isoformat() if date else None
            })

    # Calculate summary statistics
    total_notes = sum(w['note_count'] for w in stats['wings'].values())
    total_wing_tokens = sum(w['total_tokens'] for w in stats['wings'].values())
    total_tunnel_tokens = sum(t['tokens'] for t in stats['tunnels'])
    palace_tokens = stats['palace_file']['token_estimate'] if stats['palace_file'] else 0

    total_all_tokens = total_wing_tokens + total_tunnel_tokens + palace_tokens
    hot_cache_tokens = palace_tokens

    stats['summary'] = {
        'total_wings': len(stats['wings']),
        'total_notes': total_notes,
        'total_tunnels': len(stats['tunnels']),
        'total_tokens_all': total_all_tokens,
        'total_tokens_wings': total_wing_tokens,
        'total_tokens_tunnels': total_tunnel_tokens,
        'palace_tokens': palace_tokens,
        'hot_cache_tokens': hot_cache_tokens,
        'most_active_wing': max(
            stats['wings'].items(),
            key=lambda x: x[1]['note_count']
        )[0] if stats['wings'] else None,
        'most_active_wing_count': max(
            (w['note_count'] for w in stats['wings'].values()),
            default=0
        )
    }

    return stats


def format_size(bytes_size):
    """Format bytes to human-readable size."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.1f}{unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f}TB"


def format_tokens(tokens):
    """Format token count with thousand separator."""
    return f"{tokens:,}"


def print_report(stats):
    """Print formatted statistics report."""
    summary = stats['summary']

    # Header box
    print("┌" + "─" * 78 + "┐")
    print("│" + " " * 78 + "│")
    print("│" + "MEMORY PALACE STATISTICS".center(78) + "│")
    print("│" + f"Scanned: {stats['scan_time']}".center(78) + "│")
    print("│" + " " * 78 + "│")
    print("└" + "─" * 78 + "┘")
    print()

    # Summary section
    print("╔" + "═" * 78 + "╗")
    print("║" + "SUMMARY".ljust(78) + "║")
    print("╠" + "═" * 78 + "╣")

    summary_lines = [
        f"Total Wings:              {summary['total_wings']}",
        f"Total Notes:              {summary['total_notes']}",
        f"Total Tunnels:            {summary['total_tunnels']}",
        f"",
        f"Hot Cache (PALACE.md):    {format_tokens(summary['palace_tokens'])} tokens",
        f"Wings Storage:            {format_tokens(summary['total_tokens_wings'])} tokens",
        f"Tunnels Storage:          {format_tokens(summary['total_tokens_tunnels'])} tokens",
        f"Full Load:                {format_tokens(summary['total_tokens_all'])} tokens",
        f"",
        f"Most Active Wing:         {summary['most_active_wing']} ({summary['most_active_wing_count']} notes)",
    ]

    for line in summary_lines:
        if line:
            print("║ " + line.ljust(76) + " ║")
        else:
            print("║" + " " * 78 + "║")

    print("╚" + "═" * 78 + "╝")
    print()

    # Wings breakdown
    if stats['wings']:
        print("╔" + "═" * 78 + "╗")
        print("║" + "WINGS BREAKDOWN".ljust(78) + "║")
        print("╠" + "═" * 78 + "╣")

        for wing_name in sorted(stats['wings'].keys()):
            wing = stats['wings'][wing_name]
            print("║" + " " * 78 + "║")

            wing_header = f"  {wing_name}"
            print("║ " + wing_header.ljust(76) + " ║")

            notes_line = f"    Notes: {wing['note_count']} | Tokens: {format_tokens(wing['total_tokens'])} | Size: {format_size(wing['total_size'])}"
            print("║ " + notes_line.ljust(76) + " ║")

            if wing['newest_date'] and wing['oldest_date']:
                date_line = f"    Period: {wing['oldest_date']} to {wing['newest_date']}"
                print("║ " + date_line.ljust(76) + " ║")

            if wing['notes']:
                print("║ " + "    Recent notes:".ljust(76) + " ║")
                recent = sorted(
                    wing['notes'],
                    key=lambda x: x['date'] if x['date'] else '0000-00-00',
                    reverse=True
                )[:3]
                for note in recent:
                    note_name = note['filename']
                    note_line = f"      • {note_name}"
                    print("║ " + note_line.ljust(76) + " ║")

        print("║" + " " * 78 + "║")
        print("╚" + "═" * 78 + "╝")
        print()

    # Tunnels section
    if stats['tunnels']:
        print("╔" + "═" * 78 + "╗")
        print("║" + "TUNNELS (Cross-Wing Connectors)".ljust(78) + "║")
        print("╠" + "═" * 78 + "╣")

        for tunnel in sorted(stats['tunnels'], key=lambda x: x['filename']):
            tunnel_line = f"  • {tunnel['filename']} ({format_tokens(tunnel['tokens'])} tokens)"
            print("║ " + tunnel_line.ljust(76) + " ║")

        print("╚" + "═" * 78 + "╝")
        print()

    # Token summary
    print("╔" + "═" * 78 + "╗")
    print("║" + "TOKEN ESTIMATION GUIDE".ljust(78) + "║")
    print("╠" + "═" * 78 + "╣")
    print("║ " + "English: ~4 characters per token | CJK: ~2 characters per token".ljust(76) + " ║")
    print("║ " + "Hot Cache: Only PALACE.md (quick reference)".ljust(76) + " ║")
    print("║ " + "Full Load: All wings + tunnels + PALACE.md (complete context)".ljust(76) + " ║")
    print("╚" + "═" * 78 + "╝")
    print()


def main():
    if len(sys.argv) != 2:
        print("Usage: python palace_stats.py /path/to/memory")
        sys.exit(1)

    palace_path = sys.argv[1]

    print(f"Analyzing Memory Palace at: {palace_path}")
    print()

    stats = analyze_palace(palace_path)

    print_report(stats)

    # Save JSON stats
    json_output_path = Path(palace_path) / 'palace_stats.json'

    # Convert dates to strings for JSON serialization
    stats_serializable = json.loads(json.dumps(stats, default=str))

    with open(json_output_path, 'w', encoding='utf-8') as f:
        json.dump(stats_serializable, f, indent=2, ensure_ascii=False)

    print(f"✓ Statistics saved to: {json_output_path}")
    print()


if __name__ == '__main__':
    main()
