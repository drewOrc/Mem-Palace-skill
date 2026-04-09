#!/usr/bin/env python3
"""
Memory Palace Search Tool

Searches across all notes in a Memory Palace for text patterns.
Scans wing notes and tunnel files, displaying matches with context and line numbers.

Usage:
    python palace_search.py <memory_dir> <query> [options]

Examples:
    python palace_search.py ./memory "experiment"
    python palace_search.py ./memory "cost-aware" --wing paper1-cost-router
    python palace_search.py ./memory "TODO" --case-sensitive --context 3
    python palace_search.py ./memory "baseline" -v --context 2
"""

# Note: palace_search.scan_memory_structure is intentionally NOT imported from
# palace_utils because it has a different return format optimized for searching.
# palace_search returns (wings_dict, tunnels_list) with file paths,
# while palace_utils returns a full structure dict.

import os
import sys
import re
import argparse
from pathlib import Path
from collections import defaultdict


# ANSI color codes for terminal output
class Colors:
    """ANSI color codes for terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'

    # Colors
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

    # Light variants
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'

    @staticmethod
    def disable():
        """Disable all colors."""
        for attr in dir(Colors):
            if not attr.startswith('_') and attr != 'disable':
                setattr(Colors, attr, '')


def supports_color():
    """Check if the terminal supports color output."""
    return sys.stdout.isatty() and os.environ.get('TERM') != 'dumb'


def highlight_match(line, query, case_sensitive=False):
    """Highlight the matched text in a line with color."""
    if not supports_color():
        return line

    flags = 0 if case_sensitive else re.IGNORECASE
    pattern = re.escape(query)

    # Replace matches with highlighted version
    highlighted = re.sub(
        f'({pattern})',
        f'{Colors.BRIGHT_YELLOW}{Colors.BOLD}\\1{Colors.RESET}',
        line,
        flags=flags
    )
    return highlighted


def scan_memory_structure(memory_dir):
    """
    Scan the memory directory and return lists of wing and tunnel files.

    This maintains the palace_search-specific format: returns (wings_dict, tunnels_list)
    where wings_dict maps wing names to file paths, for compatibility with existing code.

    Returns:
        tuple: (wings_dict, tunnels_list)
            - wings_dict: {wing_name: [list of note file paths]}
            - tunnels_list: [list of tunnel file paths]
    """
    memory_path = Path(memory_dir)

    if not memory_path.exists():
        raise FileNotFoundError(f"Memory directory not found: {memory_dir}")

    wings_dict = defaultdict(list)
    tunnels_list = []

    # Scan wings
    wings_dir = memory_path / 'wings'
    if wings_dir.exists():
        for wing_dir in wings_dir.iterdir():
            if wing_dir.is_dir():
                wing_name = wing_dir.name
                # Collect all .md files in this wing
                for note_file in sorted(wing_dir.glob('*.md')):
                    wings_dict[wing_name].append(note_file)

    # Scan tunnels
    tunnels_dir = memory_path / 'tunnels'
    if tunnels_dir.exists():
        for tunnel_file in tunnels_dir.glob('*.md'):
            tunnels_list.append(tunnel_file)

    return dict(wings_dict), tunnels_list


def search_file(filepath, query, case_sensitive=False, context=2, verbose=False):
    """
    Search a single file for matches.

    Returns:
        list of dicts: [{line_num, line, context_before, context_after}, ...]
    """
    matches = []

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        if verbose:
            print(f"Warning: Could not read {filepath}: {e}", file=sys.stderr)
        return matches

    flags = 0 if case_sensitive else re.IGNORECASE

    for line_num, line in enumerate(lines, 1):
        if re.search(re.escape(query), line, flags=flags):
            # Collect context lines
            start_idx = max(0, line_num - context - 1)
            end_idx = min(len(lines), line_num + context)

            context_before = lines[start_idx:line_num - 1]
            context_after = lines[line_num:end_idx]

            matches.append({
                'line_num': line_num,
                'line': line.rstrip('\n'),
                'context_before': [l.rstrip('\n') for l in context_before],
                'context_after': [l.rstrip('\n') for l in context_after],
            })

    return matches


def search_palace(memory_dir, query, wing_filter=None, case_sensitive=False,
                 context=2, verbose=False):
    """
    Search the entire Memory Palace for a query.

    Returns:
        dict: {filepath: [list of matches]}
    """
    try:
        wings_dict, tunnels_list = scan_memory_structure(memory_dir)
    except FileNotFoundError as e:
        raise e

    results = {}

    # Search wings
    if wing_filter:
        # Search only specified wing
        if wing_filter in wings_dict:
            files_to_search = wings_dict[wing_filter]
        else:
            if verbose:
                print(f"Warning: Wing '{wing_filter}' not found", file=sys.stderr)
            files_to_search = []
    else:
        # Search all wings
        files_to_search = []
        for wing_files in wings_dict.values():
            files_to_search.extend(wing_files)

    # If no wing filter, also search tunnels
    if not wing_filter:
        files_to_search.extend(tunnels_list)

    # Search each file
    for filepath in files_to_search:
        matches = search_file(filepath, query, case_sensitive, context, verbose)
        if matches:
            results[filepath] = matches

    return results


def format_match(filepath, match, query, case_sensitive=False, verbose=False):
    """Format a single match for display."""
    output = []

    # File header
    if supports_color():
        file_str = f"{Colors.BOLD}{Colors.CYAN}{filepath}{Colors.RESET}"
    else:
        file_str = str(filepath)

    output.append(file_str)

    # Line number and content
    line_num = match['line_num']
    line = match['line']

    if supports_color():
        line_str = f"{Colors.DIM}{line_num:5d}{Colors.RESET} | {highlight_match(line, query, case_sensitive)}"
    else:
        line_str = f"{line_num:5d} | {line}"

    output.append(line_str)

    # Context before
    if match['context_before']:
        for ctx_line in match['context_before']:
            if supports_color():
                output.append(f"{Colors.DIM}      | {ctx_line}{Colors.RESET}")
            else:
                output.append(f"      | {ctx_line}")

    # Context after
    if match['context_after']:
        for ctx_line in match['context_after']:
            if supports_color():
                output.append(f"{Colors.DIM}      | {ctx_line}{Colors.RESET}")
            else:
                output.append(f"      | {ctx_line}")

    return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(
        description='Search across all notes in a Memory Palace.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python palace_search.py ./memory "experiment"
  python palace_search.py ./memory "cost-aware" --wing paper1-cost-router
  python palace_search.py ./memory "TODO" --case-sensitive --context 3
  python palace_search.py ./memory "baseline" -v --context 2
        '''
    )

    parser.add_argument(
        'memory_dir',
        help='Path to the memory/ directory to search'
    )

    parser.add_argument(
        'query',
        help='Text to search for'
    )

    parser.add_argument(
        '--wing',
        type=str,
        default=None,
        help='Limit search to a specific wing (e.g., paper1-cost-router)'
    )

    parser.add_argument(
        '--case-sensitive',
        action='store_true',
        help='Perform case-sensitive search (default: case-insensitive)'
    )

    parser.add_argument(
        '--context',
        type=int,
        default=2,
        help='Number of context lines to show around matches (default: 2)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print detailed output during search'
    )

    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )

    args = parser.parse_args()

    # Disable color if requested
    if args.no_color:
        Colors.disable()

    # Resolve memory directory path
    memory_dir = os.path.abspath(args.memory_dir)

    if args.verbose:
        print(f"Memory directory: {memory_dir}")
        print(f"Query: '{args.query}'")
        if args.wing:
            print(f"Wing filter: {args.wing}")
        print(f"Case-sensitive: {args.case_sensitive}")
        print(f"Context lines: {args.context}")
        print()

    try:
        # Perform search
        results = search_palace(
            memory_dir,
            args.query,
            wing_filter=args.wing,
            case_sensitive=args.case_sensitive,
            context=args.context,
            verbose=args.verbose
        )

        if not results:
            if supports_color():
                print(f"{Colors.DIM}No matches found for '{args.query}'{Colors.RESET}")
            else:
                print(f"No matches found for '{args.query}'")
            return 0

        # Count total matches
        total_matches = sum(len(matches) for matches in results.values())

        # Display results
        for filepath in sorted(results.keys()):
            matches = results[filepath]

            # File header with match count
            if supports_color():
                print(f"\n{Colors.BOLD}{Colors.GREEN}✓ {filepath}{Colors.RESET} ({len(matches)} match{'es' if len(matches) != 1 else ''})")
            else:
                print(f"\n{filepath} ({len(matches)} match{'es' if len(matches) != 1 else ''})")

            print("-" * 80)

            # Display each match
            for i, match in enumerate(matches, 1):
                if i > 1:
                    print()  # Blank line between matches

                formatted = format_match(filepath, match, args.query, args.case_sensitive, args.verbose)
                print(formatted)

        # Summary
        print("\n" + "=" * 80)
        if supports_color():
            summary = f"{Colors.BOLD}{Colors.BRIGHT_GREEN}Summary:{Colors.RESET} {total_matches} match{'es' if total_matches != 1 else ''} in {len(results)} file{'s' if len(results) != 1 else ''}"
        else:
            summary = f"Summary: {total_matches} match{'es' if total_matches != 1 else ''} in {len(results)} file{'s' if len(results) != 1 else ''}"
        print(summary)

        return 0

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
