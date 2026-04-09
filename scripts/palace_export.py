#!/usr/bin/env python3
"""
Memory Palace Export Tool

Exports a Memory Palace to different formats (markdown or obsidian).
Supports reading from a standard Memory Palace directory structure.

Usage:
  python palace_export.py /path/to/memory --format markdown --output export.md
  python palace_export.py /path/to/memory --format obsidian --output ./obsidian-vault
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def load_memory_palace(memory_dir: Path) -> Tuple[Dict, Dict, str]:
    """
    Load Memory Palace structure from disk.

    Returns:
        (palace_content, wings_dict, tunnels_dict)
        where wings_dict = {wing_name: {note_name: content}}
              tunnels_dict = {tunnel_name: content}
    """
    palace_path = memory_dir / "PALACE.md"
    if not palace_path.exists():
        print(f"Warning: PALACE.md not found at {memory_dir}. Proceeding with empty palace content.", file=sys.stderr)
        palace_content = ""
    else:
        with open(palace_path, "r", encoding="utf-8") as f:
            palace_content = f.read()

    # Load wings
    wings = {}
    wings_dir = memory_dir / "wings"
    if wings_dir.exists():
        for wing_folder in wings_dir.iterdir():
            if wing_folder.is_dir():
                wing_name = wing_folder.name
                notes = {}
                for note_file in wing_folder.glob("*.md"):
                    # Skip PALACE-like files in wings
                    if note_file.name.startswith("."):
                        continue
                    with open(note_file, "r", encoding="utf-8") as f:
                        notes[note_file.name] = f.read()
                if notes:
                    wings[wing_name] = notes

    # Load tunnels
    tunnels = {}
    tunnels_dir = memory_dir / "tunnels"
    if tunnels_dir.exists():
        for tunnel_file in tunnels_dir.glob("*.md"):
            if not tunnel_file.name.startswith("."):
                with open(tunnel_file, "r", encoding="utf-8") as f:
                    tunnels[tunnel_file.stem] = f.read()

    return palace_content, wings, tunnels


def extract_title_from_content(content: str, filename: str) -> str:
    """Extract first H1 title from markdown content, or use filename as fallback."""
    lines = content.split("\n")
    for line in lines:
        if line.startswith("# "):
            return line[2:].strip()
    return filename.replace(".md", "").replace("_", " ").title()


def export_markdown(palace_content: str, wings: Dict, tunnels: Dict, output_path: Path) -> None:
    """Export Memory Palace as a single markdown file with table of contents."""
    output_lines = ["# Memory Palace Export\n"]

    # Build table of contents
    toc_lines = ["## Table of Contents\n"]
    toc_lines.append("- [Wings](#wings)\n")

    wing_list = sorted(wings.keys())
    for wing_name in wing_list:
        wing_safe = wing_name.lower().replace(" ", "-")
        toc_lines.append(f"  - [{wing_name}](#{wing_safe})\n")

    if tunnels:
        toc_lines.append("- [Tunnels](#tunnels)\n")
        for tunnel_name in sorted(tunnels.keys()):
            tunnel_safe = tunnel_name.lower().replace(" ", "-")
            toc_lines.append(f"  - [{tunnel_name}](#{tunnel_safe})\n")

    output_lines.extend(toc_lines)
    output_lines.append("\n---\n\n")

    # Add PALACE.md content if it has useful info
    if palace_content.strip():
        output_lines.append("## Palace Overview\n\n")
        output_lines.append(palace_content)
        output_lines.append("\n\n---\n\n")

    # Add wings
    output_lines.append("## Wings\n\n")
    for wing_name in wing_list:
        wing_safe = wing_name.lower().replace(" ", "-")
        output_lines.append(f"### Wing: {wing_name}\n")
        output_lines.append(f"{{#{wing_safe}}}\n\n")

        for note_name in sorted(wings[wing_name].keys()):
            note_content = wings[wing_name][note_name]
            title = extract_title_from_content(note_content, note_name)

            output_lines.append(f"#### {title}\n\n")
            output_lines.append(note_content)
            output_lines.append("\n\n")

    # Add tunnels
    if tunnels:
        output_lines.append("---\n\n## Tunnels\n\n")
        for tunnel_name in sorted(tunnels.keys()):
            tunnel_safe = tunnel_name.lower().replace(" ", "-")
            tunnel_content = tunnels[tunnel_name]
            title = extract_title_from_content(tunnel_content, tunnel_name)

            output_lines.append(f"### {title}\n")
            output_lines.append(f"{{#{tunnel_safe}}}\n\n")
            output_lines.append(tunnel_content)
            output_lines.append("\n\n")

    # Write to file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.writelines(output_lines)

    print(f"✓ Markdown export written to {output_path}")


def export_obsidian(palace_content: str, wings: Dict, tunnels: Dict, output_dir: Path) -> None:
    """
    Export Memory Palace as an Obsidian-compatible vault structure.

    Structure:
    - output_dir/
      - _MOC.md (Map of Contents from PALACE.md)
      - wings/
        - <wing-name>/
          - <note>.md
      - tunnels/
        - <tunnel>.md
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Create MOC from PALACE.md
    moc_path = output_dir / "_MOC.md"
    with open(moc_path, "w", encoding="utf-8") as f:
        f.write("# Memory Palace Map of Contents\n\n")
        f.write(palace_content)
        f.write("\n\n---\n\n## Navigation\n\n")

        # Add wing links
        if wings:
            f.write("### Wings\n\n")
            for wing_name in sorted(wings.keys()):
                f.write(f"- [[{wing_name}/index|{wing_name}]]\n")

        # Add tunnel links
        if tunnels:
            f.write("\n### Tunnels\n\n")
            for tunnel_name in sorted(tunnels.keys()):
                f.write(f"- [[tunnels/{tunnel_name}|{tunnel_name}]]\n")

    # Create wing directories and files
    wings_dir = output_dir / "wings"
    for wing_name in wings.keys():
        wing_path = wings_dir / wing_name
        wing_path.mkdir(parents=True, exist_ok=True)

        # Create index for wing
        index_path = wing_path / "index.md"
        with open(index_path, "w", encoding="utf-8") as f:
            f.write(f"# {wing_name}\n\n")
            f.write(f"Wing index for {wing_name}.\n\n")
            f.write("## Notes\n\n")
            for note_name in sorted(wings[wing_name].keys()):
                note_base = note_name.replace(".md", "")
                f.write(f"- [[{note_base}|{note_base}]]\n")

        # Copy notes, adding wiki-links if needed
        for note_name, note_content in wings[wing_name].items():
            note_path = wing_path / note_name
            with open(note_path, "w", encoding="utf-8") as f:
                f.write(note_content)

    # Create tunnel directory and files
    if tunnels:
        tunnels_dir = output_dir / "tunnels"
        tunnels_dir.mkdir(parents=True, exist_ok=True)

        # Create tunnels index
        tunnels_index = tunnels_dir / "index.md"
        with open(tunnels_index, "w", encoding="utf-8") as f:
            f.write("# Tunnels\n\n")
            f.write("Cross-wing concept connections.\n\n")
            for tunnel_name in sorted(tunnels.keys()):
                f.write(f"- [[{tunnel_name}|{tunnel_name}]]\n")

        # Copy tunnel files
        for tunnel_name, tunnel_content in tunnels.items():
            tunnel_path = tunnels_dir / f"{tunnel_name}.md"
            with open(tunnel_path, "w", encoding="utf-8") as f:
                f.write(tunnel_content)

    print(f"✓ Obsidian vault structure created at {output_dir}")
    print(f"  - _MOC.md (start here)")
    print(f"  - wings/ (wing folders with notes)")
    print(f"  - tunnels/ (cross-wing connections)")


def main():
    parser = argparse.ArgumentParser(
        description="Export a Memory Palace to markdown or obsidian format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Export to single markdown file
  python palace_export.py /path/to/memory --format markdown --output export.md

  # Export to Obsidian vault structure
  python palace_export.py /path/to/memory --format obsidian --output ./my-vault
        """
    )

    parser.add_argument(
        "memory_dir",
        type=str,
        help="Path to the memory/ directory (should contain PALACE.md and wings/)"
    )

    parser.add_argument(
        "--format",
        choices=["markdown", "obsidian"],
        default="markdown",
        help="Export format (default: markdown)"
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output path (file for markdown, directory for obsidian)"
    )

    args = parser.parse_args()

    # Validate memory directory
    memory_path = Path(args.memory_dir)
    if not memory_path.exists():
        print(f"Error: Memory directory not found: {memory_path}", file=sys.stderr)
        sys.exit(1)

    try:
        print(f"Loading Memory Palace from {memory_path}...")
        palace_content, wings, tunnels = load_memory_palace(memory_path)

        print(f"  - Found {len(wings)} wings")
        print(f"  - Found {len(tunnels)} tunnels")

        output_path = Path(args.output)

        if args.format == "markdown":
            export_markdown(palace_content, wings, tunnels, output_path)
        else:  # obsidian
            export_obsidian(palace_content, wings, tunnels, output_path)

        print("Export complete!")

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error during export: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
