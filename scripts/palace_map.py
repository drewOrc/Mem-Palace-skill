#!/usr/bin/env python3
"""
Memory Palace Map Generator

Generates a Mermaid diagram and HTML visualization of a Memory Palace structure.
Scans the memory/ directory to extract wings, notes, and tunnels, then creates
a visual representation showing the relationships between them.

Usage:
    python palace_map.py <path_to_memory_directory>

Example:
    python palace_map.py ./memory
    python palace_map.py /home/user/project/memory
"""

import os
import sys
import re
import argparse
from datetime import datetime
from pathlib import Path

# Import shared utilities (with fallback for backward compatibility)
try:
    from palace_utils import parse_note_filename, scan_memory_structure
except ImportError:
    # Fallback for backward compatibility if utils not available
    sys.path.insert(0, str(Path(__file__).parent))
    from palace_utils import parse_note_filename, scan_memory_structure


def sanitize_mermaid_id(text):
    """Convert text to safe Mermaid identifier."""
    # Replace spaces and special chars with underscores
    text = re.sub(r'[^a-zA-Z0-9_-]', '_', text)
    # Remove leading digits
    if text and text[0].isdigit():
        text = '_' + text
    return text


def generate_mermaid_diagram(structure):
    """Generate a Mermaid diagram from the memory structure."""
    lines = [
        'graph TD',
        '    classDef wing fill:#4a5568,stroke:#2d3748,color:#fff',
        '    classDef note fill:#2d3748,stroke:#1a202c,color:#fff',
        '    classDef tunnel fill:#d69e2e,stroke:#b7791d,color:#000',
        '    classDef palace fill:#38a169,stroke:#22543d,color:#fff',
    ]

    # Add PALACE as central node
    palace_id = 'PALACE'
    lines.append(f'    {palace_id}["📚 Memory Palace"]')
    lines.append(f'    class {palace_id} palace')

    wing_ids = {}

    # Add wings and their notes
    for wing_name in sorted(structure['wings'].keys()):
        wing_id = sanitize_mermaid_id(wing_name)
        wing_ids[wing_name] = wing_id

        notes = structure['wings'][wing_name]
        note_count = len(notes)

        # Create wing subgraph
        lines.append(f'    subgraph {wing_id}["{wing_name} ({note_count})"]')

        # Add notes to this wing
        for date, title, filename in notes:
            note_id = sanitize_mermaid_id(f"{wing_name}_{date}_{title}")
            note_label = f"{date}<br/>{title}"
            lines.append(f'        {note_id}["{note_label}"]')
            lines.append(f'        class {note_id} note')

        lines.append('    end')

        # Connect wing to PALACE
        lines.append(f'    {palace_id} --> {wing_id}')
        lines.append(f'    class {wing_id} wing')

    # Add tunnels as dashed connections between wings
    tunnel_ids = {}
    for i, tunnel in enumerate(structure['tunnels']):
        tunnel_name = tunnel['name']
        tunnel_id = f'tunnel_{i}'
        tunnel_ids[tunnel_name] = tunnel_id

        # Create tunnel node
        lines.append(f'    {tunnel_id}["🌉 {tunnel_name}"]')
        lines.append(f'    class {tunnel_id} tunnel')

        # Connect tunnel to its wings
        for wing in tunnel['connects']:
            if wing in wing_ids:
                wing_id = wing_ids[wing]
                lines.append(f'    {wing_id} -.->|tunnel| {tunnel_id}')

    return '\n'.join(lines)


def generate_html(structure, mermaid_diagram, memory_dir):
    """Generate a self-contained HTML visualization."""

    # Calculate stats
    total_wings = len(structure['wings'])
    total_notes = len(structure['notes'])
    total_tunnels = len(structure['tunnels'])

    # Prepare stats for display
    wing_details = []
    for wing_name in sorted(structure['wings'].keys()):
        note_count = len(structure['wings'][wing_name])
        wing_details.append(f'<li><strong>{wing_name}</strong>: {note_count} note(s)</li>')

    tunnel_details = []
    for tunnel in structure['tunnels']:
        connects = ', '.join(tunnel['connects']) if tunnel['connects'] else 'unknown'
        tunnel_details.append(f'<li><strong>{tunnel["name"]}</strong>: {connects}</li>')

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Memory Palace Map</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            background: linear-gradient(135deg, #1a202c 0%, #2d3748 100%);
            color: #e2e8f0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            min-height: 100vh;
            padding: 40px 20px;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        .header {{
            text-align: center;
            margin-bottom: 40px;
        }}

        h1 {{
            font-size: 2.5rem;
            margin-bottom: 8px;
            color: #fff;
            text-shadow: 0 2px 4px rgba(0,0,0,0.3);
        }}

        .subtitle {{
            font-size: 1.1rem;
            color: #cbd5e0;
            margin-bottom: 8px;
        }}

        .stats {{
            display: flex;
            justify-content: center;
            gap: 40px;
            margin-top: 20px;
            flex-wrap: wrap;
        }}

        .stat-item {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .stat-number {{
            font-size: 1.8rem;
            font-weight: bold;
            color: #f6ad55;
        }}

        .stat-label {{
            color: #a0aec0;
        }}

        .content {{
            display: grid;
            grid-template-columns: 1fr 300px;
            gap: 30px;
            margin-bottom: 40px;
        }}

        .mermaid-wrapper {{
            background: #2d3748;
            border: 2px solid #4a5568;
            border-radius: 12px;
            padding: 30px;
            overflow: auto;
            max-height: 800px;
        }}

        .sidebar {{
            display: flex;
            flex-direction: column;
            gap: 20px;
        }}

        .sidebar-section {{
            background: #2d3748;
            border: 2px solid #4a5568;
            border-radius: 12px;
            padding: 20px;
            max-height: 400px;
            overflow-y: auto;
        }}

        .sidebar-section h3 {{
            font-size: 0.95rem;
            color: #f6ad55;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .sidebar-section ul {{
            list-style: none;
        }}

        .sidebar-section li {{
            font-size: 0.85rem;
            color: #cbd5e0;
            margin-bottom: 8px;
            padding-left: 0;
        }}

        .sidebar-section li strong {{
            color: #e2e8f0;
        }}

        .mermaid {{
            display: flex;
            justify-content: center;
        }}

        .mermaid svg {{
            max-width: 100%;
            height: auto;
        }}

        .footer {{
            text-align: center;
            color: #718096;
            font-size: 0.85rem;
            border-top: 1px solid #4a5568;
            padding-top: 20px;
        }}

        @media (max-width: 768px) {{
            .content {{
                grid-template-columns: 1fr;
            }}

            .mermaid-wrapper {{
                max-height: 600px;
            }}

            h1 {{
                font-size: 1.8rem;
            }}

            .stats {{
                gap: 20px;
            }}
        }}

        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}

        ::-webkit-scrollbar-track {{
            background: #1a202c;
        }}

        ::-webkit-scrollbar-thumb {{
            background: #4a5568;
            border-radius: 4px;
        }}

        ::-webkit-scrollbar-thumb:hover {{
            background: #718096;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 Memory Palace Map</h1>
            <p class="subtitle">Visual structure of your research memory system</p>
            <div class="stats">
                <div class="stat-item">
                    <span class="stat-number">{total_wings}</span>
                    <span class="stat-label">Wings</span>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{total_notes}</span>
                    <span class="stat-label">Notes</span>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{total_tunnels}</span>
                    <span class="stat-label">Tunnels</span>
                </div>
            </div>
        </div>

        <div class="content">
            <div class="mermaid-wrapper">
                <div class="mermaid">
{mermaid_diagram}
                </div>
            </div>

            <div class="sidebar">
                <div class="sidebar-section">
                    <h3>Wings</h3>
                    <ul>
                        {chr(10).join(wing_details)}
                    </ul>
                </div>

                <div class="sidebar-section">
                    <h3>Tunnels</h3>
                    <ul>
                        {chr(10).join(tunnel_details) if tunnel_details else '<li><em>No tunnels yet</em></li>'}
                    </ul>
                </div>
            </div>
        </div>

        <div class="footer">
            <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>Memory directory: {memory_dir}</p>
        </div>
    </div>

    <script>
        mermaid.initialize({{
            startOnLoad: true,
            theme: 'dark',
            securityLevel: 'loose',
            flowchart: {{
                useMaxWidth: true,
                padding: '20'
            }}
        }});
        mermaid.contentLoaded();
    </script>
</body>
</html>
"""

    return html


def main():
    parser = argparse.ArgumentParser(
        description='Generate a Mermaid diagram and HTML visualization of a Memory Palace structure.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python palace_map.py ./memory
  python palace_map.py /home/user/project/memory
  python palace_map.py ~/Documents/research/memory
        '''
    )

    parser.add_argument(
        'memory_dir',
        help='Path to the memory/ directory to scan'
    )

    parser.add_argument(
        '-o', '--output-dir',
        default=None,
        help='Output directory for generated files (defaults to the memory directory)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print detailed output during scanning'
    )

    args = parser.parse_args()

    # Resolve paths
    memory_dir = os.path.abspath(args.memory_dir)
    output_dir = os.path.abspath(args.output_dir) if args.output_dir else memory_dir

    if args.verbose:
        print(f"Memory directory: {memory_dir}")
        print(f"Output directory: {output_dir}")

    try:
        # Scan the memory structure
        if args.verbose:
            print("Scanning memory structure...")
        structure = scan_memory_structure(memory_dir)

        if args.verbose:
            print(f"  Found {len(structure['wings'])} wings")
            print(f"  Found {len(structure['notes'])} notes")
            print(f"  Found {len(structure['tunnels'])} tunnels")

        # Generate Mermaid diagram
        if args.verbose:
            print("Generating Mermaid diagram...")
        mermaid_diagram = generate_mermaid_diagram(structure)

        # Write Mermaid file
        mermaid_path = os.path.join(output_dir, 'palace_map.mermaid')
        os.makedirs(output_dir, exist_ok=True)
        with open(mermaid_path, 'w', encoding='utf-8') as f:
            f.write(mermaid_diagram)
        if args.verbose:
            print(f"  Wrote: {mermaid_path}")

        # Generate HTML visualization
        if args.verbose:
            print("Generating HTML visualization...")
        html_content = generate_html(structure, mermaid_diagram, memory_dir)

        # Write HTML file
        html_path = os.path.join(output_dir, 'palace_map.html')
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        if args.verbose:
            print(f"  Wrote: {html_path}")

        # Print summary
        print(f"✓ Memory Palace map generated successfully")
        print(f"  Wings: {len(structure['wings'])}")
        print(f"  Notes: {len(structure['notes'])}")
        print(f"  Tunnels: {len(structure['tunnels'])}")
        print(f"\nOutput files:")
        print(f"  Mermaid: {mermaid_path}")
        print(f"  HTML:    {html_path}")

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
