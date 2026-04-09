#!/usr/bin/env python3
"""
Shared Utility Functions for Memory Palace Scripts

This module contains common utility functions used across multiple Memory Palace
scripts to avoid code duplication. Functions are grouped by category:

- Token & Size Formatting
  - estimate_tokens(text)
  - format_tokens(tokens)
  - format_size(bytes_size)

- Date Extraction
  - extract_date_from_filename(filename)

- Memory Structure Scanning
  - scan_memory_structure(memory_dir)

- Note Filename Parsing
  - parse_note_filename(filename)

Usage:
    from palace_utils import estimate_tokens, extract_date_from_filename
    tokens = estimate_tokens("Hello world")
    date = extract_date_from_filename("2026-04-01_topic.md")
"""

import re
import sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict


# ============================================================================
# Token & Size Formatting
# ============================================================================

def estimate_tokens(text):
    """
    Rough token estimation: approximately 4 chars per token for English,
    and about 2 characters per token for CJK (Chinese, Japanese, Korean).

    Args:
        text: String to estimate token count for

    Returns:
        int: Estimated token count
    """
    english_chars = len([c for c in text if ord(c) < 128])
    cjk_chars = len([c for c in text if ord(c) >= 0x4E00 and ord(c) <= 0x9FFF])

    english_tokens = english_chars / 4
    cjk_tokens = cjk_chars / 2
    return int(english_tokens + cjk_tokens)


def format_tokens(tokens):
    """
    Format token count with thousand separator for display.

    Args:
        tokens: Integer token count

    Returns:
        str: Formatted token string (e.g., "1,234")
    """
    return f"{tokens:,}"


def format_size(bytes_size):
    """
    Format bytes to human-readable size (B, KB, MB, GB, TB).

    Args:
        bytes_size: Size in bytes

    Returns:
        str: Human-readable size string (e.g., "1.5MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.1f}{unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f}TB"


# ============================================================================
# Date Extraction
# ============================================================================

def extract_date_from_filename(filename):
    """
    Extract date (YYYY-MM-DD) from filename if present.

    Looks for a date pattern at the beginning of the filename.
    Expected format: YYYY-MM-DD_topic.md

    Args:
        filename: Filename to parse

    Returns:
        datetime.datetime or datetime.date object if date is found, None otherwise
    """
    match = re.match(r'(\d{4})-(\d{2})-(\d{2})', filename)
    if match:
        try:
            return datetime.strptime(match.group(0), '%Y-%m-%d')
        except ValueError:
            return None
    return None


# ============================================================================
# Memory Structure Scanning
# ============================================================================

def scan_memory_structure(memory_dir):
    """
    Scan the memory directory and extract wings, notes, and tunnels.

    This is the more complete version from palace_map.py, suitable for
    full structural analysis. Returns detailed information about the
    Memory Palace organization.

    Args:
        memory_dir: Path to the memory directory

    Returns:
        dict with keys:
            - wings: {wing_name: [list of notes]}
            - notes: {(wing_name, filename): (date, title)}
            - tunnels: [{name, connects: [wing_a, wing_b, ...], content}]

    Raises:
        FileNotFoundError: If memory directory does not exist
    """
    memory_path = Path(memory_dir)

    if not memory_path.exists():
        raise FileNotFoundError(f"Memory directory not found: {memory_dir}")

    result = {
        'wings': {},
        'notes': {},
        'tunnels': []
    }

    # Scan wings
    wings_dir = memory_path / 'wings'
    if wings_dir.exists():
        for wing_dir in wings_dir.iterdir():
            if wing_dir.is_dir():
                wing_name = wing_dir.name
                result['wings'][wing_name] = []

                # Scan note files in this wing
                for note_file in sorted(wing_dir.glob('*.md')):
                    date, title = parse_note_filename(note_file.name)
                    if date and title:
                        result['notes'][(wing_name, note_file.name)] = (date, title)
                        result['wings'][wing_name].append((date, title, note_file.name))

    # Scan tunnels
    tunnels_dir = memory_path / 'tunnels'
    if tunnels_dir.exists():
        for tunnel_file in tunnels_dir.glob('*.md'):
            tunnel_name = tunnel_file.stem

            try:
                with open(tunnel_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Extract connects pattern: "連結的 Wings: wing-a ↔ wing-b" or similar
                connects = []
                # Try multiple patterns
                patterns = [
                    r'連結的 Wings[：:]\s*(.+?)(?:\n|$)',
                    r'Connects[：:]\s*(.+?)(?:\n|$)',
                    r'Wings[：:]\s*(.+?)(?:\n|$)',
                ]

                for pattern in patterns:
                    match = re.search(pattern, content)
                    if match:
                        connects_str = match.group(1)
                        # Split on ↔, <->, or <> (NOT bare -, which appears in wing names)
                        wings = re.split(r'\s*↔\s*|\s*<-?>\s*', connects_str)
                        connects = [w.strip() for w in wings if w.strip()]
                        break

                result['tunnels'].append({
                    'name': tunnel_name,
                    'connects': connects,
                    'content': content[:200]  # Store first 200 chars for reference
                })
            except Exception as e:
                print(f"Warning: Could not parse tunnel {tunnel_file.name}: {e}", file=sys.stderr)

    return result


# ============================================================================
# Note Filename Parsing
# ============================================================================

def parse_note_filename(filename):
    """
    Parse a note filename to extract date and title.

    Expected format: YYYY-MM-DD_title.md
    Converts underscores and hyphens in title to spaces.

    Args:
        filename: Filename to parse (e.g., "2026-04-01_my_topic.md")

    Returns:
        tuple: (date_str, title) where:
            - date_str is "YYYY-MM-DD" format
            - title is the topic with spaces (underscores/hyphens replaced)
            Returns (None, None) if parsing fails
    """
    if not filename.endswith('.md'):
        return None, None

    match = re.match(r'(\d{4}-\d{2}-\d{2})_(.+)\.md$', filename)
    if match:
        date, title = match.groups()
        # Convert underscores to spaces in title
        title = title.replace('_', ' ').replace('-', ' ')
        return date, title

    return None, None
