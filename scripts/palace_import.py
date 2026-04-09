#!/usr/bin/env python3
"""
Memory Palace Import Tool

Imports conversation transcripts (Claude or ChatGPT exports) into a Memory Palace.
Extracts key insights, decisions, and findings using heuristics.

Usage:
  python palace_import.py transcript.json /path/to/memory --wing paper1-cost-router
  python palace_import.py export.json /path/to/memory --wing grad-application --date 2026-04-08
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple


def parse_claude_format(data: dict | list) -> List[str]:
    """
    Parse Claude export format: array of {"role": "user"/"assistant", "content": "..."}
    Returns list of all messages (both user and assistant).
    """
    messages = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and "content" in item:
                content = item.get("content", "").strip()
                if content:
                    messages.append(content)
    return messages


def parse_chatgpt_format(data: dict) -> List[str]:
    """
    Parse ChatGPT export format with nested mapping structure.
    Returns list of all message contents.
    """
    messages = []

    if "mapping" not in data:
        return messages

    mapping = data.get("mapping", {})
    for node_id, node in mapping.items():
        if isinstance(node, dict):
            message = node.get("message", {})
            if isinstance(message, dict):
                content = message.get("content", {})
                # ChatGPT format: content can be array of parts
                if isinstance(content, list):
                    for part in content:
                        if isinstance(part, dict):
                            text = part.get("text", "").strip()
                            if text:
                                messages.append(text)
                elif isinstance(content, str):
                    text = content.strip()
                    if text:
                        messages.append(text)

    return messages


def detect_and_parse_transcript(transcript_file: Path) -> List[str]:
    """
    Detect transcript format and parse accordingly.
    Returns list of message strings.
    """
    with open(transcript_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Try Claude format first (array of objects with role/content)
    if isinstance(data, list):
        messages = parse_claude_format(data)
        if messages:
            return messages

    # Try ChatGPT format (dict with mapping)
    if isinstance(data, dict) and "mapping" in data:
        messages = parse_chatgpt_format(data)
        if messages:
            return messages

    # Fallback: if it's a dict with a "messages" or "content" key
    if isinstance(data, dict):
        if "messages" in data and isinstance(data["messages"], list):
            messages = parse_claude_format(data["messages"])
            if messages:
                return messages

    raise ValueError(
        "Could not parse transcript. Expected Claude format "
        "(array of objects with 'role'/'content') or ChatGPT format (dict with 'mapping')."
    )


EXTRACTION_KEYWORDS = {
    "decision": ["decided", "decision", "choosing", "choose to", "opted for"],
    "conclusion": ["conclusion", "conclude", "concluded", "in conclusion"],
    "finding": ["key finding", "finding that", "found that", "discovered"],
    "important": ["important", "critical", "crucial", "key insight"],
    "result": ["result", "resulted in", "outcome", "findings show"],
    "actionable": ["next step", "action item", "todo", "need to"],
    "data": ["%", "±", "accuracy", "score", "metric", "baseline"],
}


def is_likely_important_line(line: str) -> bool:
    """
    Heuristic: determine if a line contains important content.
    Returns True if line matches extraction patterns.
    """
    line_lower = line.lower().strip()

    # Skip empty or very short lines
    if len(line_lower) < 10:
        return False

    # Check for headers
    if line_lower.startswith("#"):
        return True

    # Check for keywords
    for category, keywords in EXTRACTION_KEYWORDS.items():
        for keyword in keywords:
            if keyword in line_lower:
                return True

    # Check for question marks (user inquiries)
    if "?" in line and len(line) > 15:
        return True

    return False


def extract_highlights(messages: List[str]) -> List[str]:
    """
    Extract important lines from all messages using heuristics.
    Returns list of important excerpts.
    """
    highlights = []

    for message in messages:
        lines = message.split("\n")
        current_block = []

        for line in lines:
            if is_likely_important_line(line):
                # Add line to current block
                current_block.append(line)
            else:
                # End current block if it has content
                if current_block and len(current_block) > 0:
                    block_text = "\n".join(current_block).strip()
                    if block_text:
                        highlights.append(block_text)
                    current_block = []

        # Don't forget last block
        if current_block:
            block_text = "\n".join(current_block).strip()
            if block_text:
                highlights.append(block_text)

    return highlights


def format_note_content(highlights: List[str], source_file: Path) -> str:
    """
    Format extracted highlights into a markdown note.
    """
    timestamp = datetime.now().isoformat()
    lines = [
        "# Imported from Transcript\n",
        f"**Source:** {source_file.name}  \n",
        f"**Imported:** {timestamp}\n",
        "\n---\n\n",
        "## Key Extractions\n\n",
    ]

    # Group highlights by category
    decisions = []
    findings = []
    actions = []
    other = []

    for highlight in highlights:
        highlight_lower = highlight.lower()

        if any(k in highlight_lower for k in EXTRACTION_KEYWORDS["decision"]):
            decisions.append(highlight)
        elif any(k in highlight_lower for k in EXTRACTION_KEYWORDS["finding"]):
            findings.append(highlight)
        elif any(k in highlight_lower for k in EXTRACTION_KEYWORDS["actionable"]):
            actions.append(highlight)
        else:
            other.append(highlight)

    # Write categorized sections
    if decisions:
        lines.append("### Decisions\n\n")
        for d in decisions:
            lines.append(f"- {d}\n\n")

    if findings:
        lines.append("### Findings\n\n")
        for f in findings:
            lines.append(f"- {f}\n\n")

    if actions:
        lines.append("### Action Items\n\n")
        for a in actions:
            lines.append(f"- [ ] {a}\n\n")

    if other:
        lines.append("### Other Highlights\n\n")
        for o in other:
            lines.append(f"- {o}\n\n")

    lines.append("---\n\n")
    lines.append("## Raw Transcript Summary\n\n")
    lines.append(f"**Total highlights extracted:** {len(highlights)}\n")
    lines.append(f"**Categories:** Decisions={len(decisions)}, Findings={len(findings)}, Actions={len(actions)}, Other={len(other)}\n")

    return "".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Import conversation transcript into Memory Palace",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Import Claude transcript
  python palace_import.py transcript.json /path/to/memory --wing paper1-cost-router

  # Specify date
  python palace_import.py export.json /path/to/memory --wing grad-application --date 2026-04-08

  # ChatGPT export
  python palace_import.py chatgpt_export.json /path/to/memory --wing research-learning

Supported formats:
  - Claude: array of {"role": "user"/"assistant", "content": "..."}
  - ChatGPT: {"mapping": {...}} with nested message structure

The script extracts important lines using heuristics:
  - Lines containing keywords (decided, finding, important, etc.)
  - Headers (starting with #)
  - Lines with numbers/percentages (data points)
  - Lines with question marks
        """
    )

    parser.add_argument(
        "transcript_file",
        type=str,
        help="Path to transcript JSON file (Claude or ChatGPT export)"
    )

    parser.add_argument(
        "memory_dir",
        type=str,
        help="Path to the memory/ directory"
    )

    parser.add_argument(
        "--wing",
        required=True,
        help="Target wing name (e.g. 'paper1-cost-router', 'grad-application')"
    )

    parser.add_argument(
        "--date",
        help="Override import date (format: YYYY-MM-DD, default: today)"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview note content without writing to disk"
    )

    args = parser.parse_args()

    # Validate inputs
    transcript_path = Path(args.transcript_file)
    if not transcript_path.exists():
        print(f"Error: Transcript file not found: {transcript_path}", file=sys.stderr)
        sys.exit(1)

    memory_path = Path(args.memory_dir)
    if not memory_path.exists():
        print(f"Error: Memory directory not found: {memory_path}", file=sys.stderr)
        sys.exit(1)

    # Determine date
    if args.date:
        try:
            date_obj = datetime.strptime(args.date, "%Y-%m-%d")
            date_str = args.date
        except ValueError:
            print(f"Error: Invalid date format. Use YYYY-MM-DD", file=sys.stderr)
            sys.exit(1)
    else:
        date_obj = datetime.now()
        date_str = date_obj.strftime("%Y-%m-%d")

    try:
        # Parse transcript
        print(f"Parsing transcript from {transcript_path}...")
        messages = detect_and_parse_transcript(transcript_path)
        print(f"  ✓ Parsed {len(messages)} messages")

        # Extract highlights
        print("Extracting highlights using heuristics...")
        highlights = extract_highlights(messages)
        print(f"  ✓ Extracted {len(highlights)} important highlights")

        # Format note
        note_content = format_note_content(highlights, transcript_path)

        if args.dry_run:
            # Preview mode: print content to stdout instead of writing
            print(f"[DRY-RUN] Preview for {args.wing}/{date_str}_imported.md:")
            print("=" * 80)
            print(note_content)
            print("=" * 80)
            print(f"\n[DRY-RUN] Would write to: {memory_path / 'wings' / args.wing / f'{date_str}_imported.md'}")
            print(f"  Wing: {args.wing}")
            print(f"  Date: {date_str}")
            print(f"  Highlights: {len(highlights)}")
        else:
            # Normal mode: write to disk
            wing_path = memory_path / "wings" / args.wing
            wing_path.mkdir(parents=True, exist_ok=True)

            # Generate filename: YYYY-MM-DD_imported.md
            note_filename = f"{date_str}_imported.md"
            note_path = wing_path / note_filename

            with open(note_path, "w", encoding="utf-8") as f:
                f.write(note_content)

            print(f"✓ Note written to {note_path}")
            print(f"  Wing: {args.wing}")
            print(f"  Date: {date_str}")
            print(f"  Highlights: {len(highlights)}")

    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in transcript file", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error during import: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
