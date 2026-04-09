#!/usr/bin/env python3
"""
Memory Palace Initializer

Initializes a new Memory Palace directory structure with PALACE.md,
wings/, and tunnels/ directories. Optionally pre-creates wing subdirectories
and populates the Hot Cache table.

Usage:
    python palace_init.py <target_dir> [options]

Examples:
    python palace_init.py ./my_palace
    python palace_init.py ~/projects/research --name "Research Notes" --wings paper1 paper2 experiments
    python palace_init.py ./palace --wings learning references --force -v
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path


def generate_palace_md(project_name, wings=None):
    """
    Generate the PALACE.md content with Hot Cache and Tunnels tables.

    Args:
        project_name: Name of the Memory Palace project
        wings: List of wing names to pre-populate, or None

    Returns:
        String containing the PALACE.md content
    """
    wings = wings or []

    # Build Hot Cache table header and rows
    cache_header = "| Wing | 狀態 | 最近活動 | 關鍵數字/結論 |"
    cache_divider = "|------|------|---------|-------------|"
    cache_rows = []

    for wing in wings:
        cache_rows.append(f"| {wing} | new | (無) | (無) |")

    cache_table = "\n".join([cache_header, cache_divider] + cache_rows) if wings else cache_header + "\n" + cache_divider + "\n| (空) | (無) | (無) | (無) |"

    # Build Tunnels table
    tunnels_header = "| Tunnel | 連結的 Wings | 核心洞察 |"
    tunnels_divider = "|--------|-------------|---------|"
    tunnels_table = "\n".join([tunnels_header, tunnels_divider, "| (無) | (無) | (無) |"])

    # Generate the full PALACE.md
    content = f"""# Memory Palace — {project_name}

> 跨對話的長期記憶系統。每次新對話開始時，Claude 應讀取此檔 + 相關 wing。

## 架構

```
memory/
├── PALACE.md              ← 你在這裡（索引 + 指引）
├── palace_map.html        ← 互動式視覺化地圖（Wings/Graph/Tunnels/Agents 四個 tab）
├── wings/
│   {"".join([f"├── {wing}/" + (" " * max(0, 24 - len(wing) - 4)) + f"← {wing} wing" + chr(10) for wing in wings[:-1]])}{"└── " + wings[-1] + "/" if wings else "└── (empty)"}
└── tunnels/                   ← 跨 wing 的概念連結

agents/                        ← Agent system prompts（在根目錄，不在 memory/ 內）
├── research-writer.md
├── ui-ux-designer.md
├── hr-manager.md
├── code-reviewer.md
└── experiment-runner.md
```

## Wings 摘要（Hot Cache）

{cache_table}

## Tunnels（跨 Wing 連結）

{tunnels_table}

## 使用指南（給 Claude）

1. **每次新對話**: 讀 PALACE.md 了解全局，再根據使用者問題讀對應 wing
2. **對話結束前**: 把本次的重要發現/決策/數據寫回對應 wing
3. **發現跨主題連結時**: 寫一個 tunnel 檔案
4. **更新 Hot Cache**: 如果 wing 的狀態/關鍵數字有變，更新上面的表格
5. **數字要精確**: Hot Cache 的數字必須和 wing notes 裡的一致

---

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

    return content


def create_directory_structure(target_dir, wings=None, verbose=False, force=False):
    """
    Create the Memory Palace directory structure.

    Args:
        target_dir: Path to create the palace in
        wings: List of wing names to pre-create, or None
        verbose: Print detailed output
        force: Overwrite if palace already exists

    Returns:
        Tuple: (success: bool, message: str)
    """
    target_path = Path(target_dir)

    # Check if palace already exists
    palace_file = target_path / "PALACE.md"
    if palace_file.exists() and not force:
        return False, f"Memory Palace already exists at {target_dir}/PALACE.md"

    try:
        # Create root directory if it doesn't exist
        target_path.mkdir(parents=True, exist_ok=True)
        if verbose:
            print(f"Created target directory: {target_path}")

        # Create wings directory
        wings_dir = target_path / "wings"
        wings_dir.mkdir(exist_ok=True)
        if verbose:
            print(f"Created wings directory: {wings_dir}")

        # Create individual wing subdirectories
        if wings:
            for wing in wings:
                wing_path = wings_dir / wing
                wing_path.mkdir(exist_ok=True)
                if verbose:
                    print(f"  Created wing: {wing_path}")

        # Create tunnels directory
        tunnels_dir = target_path / "tunnels"
        tunnels_dir.mkdir(exist_ok=True)
        if verbose:
            print(f"Created tunnels directory: {tunnels_dir}")

        # Generate and write PALACE.md
        project_name = Path(target_dir).name
        palace_content = generate_palace_md(project_name, wings)

        with open(palace_file, 'w', encoding='utf-8') as f:
            f.write(palace_content)

        if verbose:
            print(f"Created PALACE.md: {palace_file}")

        return True, "Memory Palace initialized successfully"

    except Exception as e:
        return False, f"Error creating structure: {e}"


def main():
    parser = argparse.ArgumentParser(
        description='Initialize a new Memory Palace directory structure.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python palace_init.py ./my_palace
  python palace_init.py ~/projects/research --name "Research Notes" --wings paper1 paper2 experiments
  python palace_init.py ./palace --wings learning references --force -v
        '''
    )

    parser.add_argument(
        'target_dir',
        help='Target directory to initialize the Memory Palace in'
    )

    parser.add_argument(
        '--wings',
        nargs='+',
        default=None,
        help='List of wing names to pre-create (space-separated)'
    )

    parser.add_argument(
        '--name',
        default=None,
        help='Project name for the Memory Palace (defaults to directory name)'
    )

    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite if palace already exists'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print detailed output'
    )

    args = parser.parse_args()

    # Resolve target path
    target_dir = os.path.abspath(args.target_dir)
    palace_file = Path(target_dir) / "PALACE.md"

    if args.verbose:
        print(f"Target directory: {target_dir}")
        if args.name:
            print(f"Project name: {args.name}")
        if args.wings:
            print(f"Wings to create: {', '.join(args.wings)}")

    # Create structure
    success, message = create_directory_structure(target_dir, args.wings, args.verbose, args.force)

    if not success:
        print(f"Error: {message}", file=sys.stderr)
        if not args.force:
            print(f"Use --force to overwrite.", file=sys.stderr)
        return 1

    # Print summary
    print(f"✓ {message}")
    print(f"\nMemory Palace structure:")
    print(f"  Location: {target_dir}")
    print(f"  PALACE.md: {palace_file}")
    print(f"  Wings: {len(args.wings or [])} {'created' if args.wings else 'ready to add'}")
    print(f"  Tunnels: ready to add")

    if args.wings:
        print(f"\nWings created:")
        for wing in args.wings:
            print(f"  - {wing}")

    print(f"\nNext steps:")
    print(f"  1. Read PALACE.md to understand the structure")
    print(f"  2. Create note files in wings/ directories (YYYY-MM-DD_title.md)")
    print(f"  3. Create tunnel files in tunnels/ directory")
    print(f"  4. Update Hot Cache table as wings evolve")

    return 0


if __name__ == '__main__':
    sys.exit(main())
