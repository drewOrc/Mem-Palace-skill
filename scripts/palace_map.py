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


def scan_agents(memory_dir):
    """Scan for agent prompt files in ../agents/ relative to memory dir."""
    agents_dir = Path(memory_dir).parent / 'agents'
    agents = []
    if agents_dir.exists():
        for f in sorted(agents_dir.glob('*.md')):
            if f.name.lower() == 'readme.md':
                continue
            name = f.stem.replace('-', ' ').replace('_', ' ').title()
            # Read first non-frontmatter line as description
            desc = ''
            try:
                in_frontmatter = False
                with open(f, 'r', encoding='utf-8') as fh:
                    for line in fh:
                        line = line.strip()
                        if line == '---':
                            in_frontmatter = not in_frontmatter
                            continue
                        if in_frontmatter or not line or line.startswith('#'):
                            continue
                        desc = line[:200]
                        break
            except Exception:
                pass
            agents.append({'name': name, 'desc': desc or 'Specialized agent prompt.'})
    return agents


def generate_html(structure, mermaid_diagram, memory_dir):
    """Generate a self-contained HTML visualization with tabs, graph, and agent cards."""
    import json

    WING_COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#f43f5e',
                   '#06b6d4', '#a855f7', '#ec4899', '#64748b', '#eab308']
    WING_ICONS = ['\U0001F52C', '\U0001F9EA', '\U0001F3E2', '\U0001F393',
                  '\U0001F4D6', '\U0001F680', '\U0001F4CB', '\U0001F527',
                  '\U0001F4A1', '\U0001F30D']
    AGENT_ICONS = ['\u270D\uFE0F', '\U0001F3A8', '\U0001F50D', '\U0001F9EC',
                   '\U0001F454', '\U0001F4DA', '\U0001F4CA', '\u2699\uFE0F',
                   '\U0001F3AF', '\U0001F469\u200D\U0001F3EB']

    # Build wings data
    wings_dir = Path(memory_dir) / 'wings'
    wings_data = []
    for i, wing_name in enumerate(sorted(structure['wings'].keys())):
        notes = structure['wings'][wing_name]
        color = WING_COLORS[i % len(WING_COLORS)]
        icon = WING_ICONS[i % len(WING_ICONS)]
        display_name = wing_name.replace('-', ' ').replace('_', ' ').title()
        notes_data = [{'date': d, 'title': t} for d, t, _ in notes]
        # Build summary from note titles
        note_titles = [t for _, t, _ in notes[:5]]
        summary = f'{len(notes)} note{"s" if len(notes) != 1 else ""}. Topics: {", ".join(note_titles)}.' if note_titles else 'Empty wing.'
        wings_data.append({
            'id': wing_name,
            'name': display_name,
            'icon': icon,
            'color': color,
            'status': 'active',
            'statusClass': 'status-progress',
            'summary': summary,
            'notes': notes_data,
        })

    # Build tunnels data — read full tunnel files for insights
    tunnels_dir = Path(memory_dir) / 'tunnels'
    tunnels_data = []
    for tunnel in structure['tunnels']:
        name = tunnel['name'].replace('-', ' ').replace('_', ' ').title()
        # Read full tunnel file for insight
        insight = ''
        tunnel_file = tunnels_dir / (tunnel['name'] + '.md')
        if tunnel_file.exists():
            try:
                with open(tunnel_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith('#') or line.startswith('---') or line.startswith('>') or '|' in line:
                            continue
                        if any(k in line.lower() for k in ['wing', 'tunnel', 'connect', 'created', '建立']):
                            continue
                        insight = line[:300]
                        break
            except Exception:
                pass
        tunnels_data.append({
            'name': name,
            'wings': tunnel['connects'],
            'insight': insight or 'Cross-wing conceptual connection.',
        })

    # Build agents data
    agents_raw = scan_agents(memory_dir)
    agents_data = []
    for i, a in enumerate(agents_raw):
        agents_data.append({
            'name': a['name'],
            'icon': AGENT_ICONS[i % len(AGENT_ICONS)],
            'color': WING_COLORS[i % len(WING_COLORS)],
            'desc': a['desc'],
        })

    palace_json = json.dumps({
        'wings': wings_data,
        'tunnels': tunnels_data,
        'agents': agents_data,
    }, ensure_ascii=False, indent=2)

    html = f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Memory Palace</title>
<style>
:root {{
    --bg-deep: #0f172a; --bg-card: #1e293b; --bg-elevated: #334155;
    --text-primary: #f8fafc; --text-secondary: #94a3b8; --text-muted: #64748b;
    --accent-blue: #3b82f6; --accent-emerald: #10b981; --accent-amber: #f59e0b;
    --accent-rose: #f43f5e; --accent-violet: #8b5cf6;
    --border: #475569; --border-subtle: #334155;
    --radius: 14px; --shadow: 0 4px 24px rgba(0,0,0,0.3);
    --transition: 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    background: var(--bg-deep); color: var(--text-primary);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, sans-serif;
    min-height: 100vh; overflow-x: hidden;
}}
body::before {{
    content: ''; position: fixed; top: -50%; left: -50%; width: 200%; height: 200%;
    background: radial-gradient(ellipse at 30% 20%, rgba(59,130,246,0.06) 0%, transparent 50%),
                radial-gradient(ellipse at 70% 80%, rgba(139,92,246,0.05) 0%, transparent 50%),
                radial-gradient(ellipse at 50% 50%, rgba(16,185,129,0.03) 0%, transparent 60%);
    animation: ambientDrift 20s ease-in-out infinite alternate;
    pointer-events: none; z-index: 0;
}}
@keyframes ambientDrift {{ 0% {{ transform: translate(0,0) rotate(0deg); }} 100% {{ transform: translate(2%,-2%) rotate(3deg); }} }}
@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }}
}}
.app {{ position: relative; z-index: 1; }}
.header {{ text-align: center; padding: 48px 24px 32px; }}
.header h1 {{
    font-size: clamp(1.8rem, 4vw, 2.8rem); font-weight: 700; letter-spacing: -0.02em;
    background: linear-gradient(135deg, #f8fafc 0%, #94a3b8 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}}
.header p {{ color: var(--text-muted); margin-top: 8px; font-size: 0.95rem; }}
.stats-bar {{ display: flex; justify-content: center; gap: 12px; margin: 24px auto 36px; flex-wrap: wrap; padding: 0 24px; }}
.stat-chip {{
    display: flex; align-items: center; gap: 8px; background: var(--bg-card);
    border: 1px solid var(--border-subtle); border-radius: 100px; padding: 8px 20px;
    font-size: 0.85rem; transition: var(--transition);
}}
.stat-chip:hover {{ border-color: var(--border); transform: translateY(-1px); }}
.stat-chip .num {{ font-size: 1.2rem; font-weight: 700; }}
.stat-chip .label {{ color: var(--text-secondary); }}
.stat-chip.wings .num {{ color: var(--accent-blue); }}
.stat-chip.notes .num {{ color: var(--accent-emerald); }}
.stat-chip.tunnels .num {{ color: var(--accent-amber); }}
.stat-chip.agents .num {{ color: var(--accent-violet); }}
.main {{ max-width: 1200px; margin: 0 auto; padding: 0 24px 60px; }}
.tab-nav {{
    display: flex; gap: 4px; background: var(--bg-card); border-radius: 12px;
    padding: 4px; margin-bottom: 28px; width: fit-content;
}}
.tab-btn {{
    background: none; border: none; color: var(--text-muted); padding: 10px 24px;
    border-radius: 8px; cursor: pointer; font-size: 0.9rem; font-weight: 500; transition: var(--transition);
}}
.tab-btn:hover {{ color: var(--text-secondary); }}
.tab-btn.active {{ background: var(--bg-elevated); color: var(--text-primary); }}
.tab-panel {{ display: none; }}
.tab-panel.active {{ display: block; animation: fadeIn 0.3s ease; }}
@keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
.wings-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 20px; }}
.wing-card {{
    background: var(--bg-card); border: 1px solid var(--border-subtle);
    border-radius: var(--radius); overflow: hidden; transition: var(--transition); cursor: pointer;
}}
.wing-card:hover {{ border-color: var(--border); transform: translateY(-2px); box-shadow: var(--shadow); }}
.wing-card.expanded {{ grid-column: 1 / -1; }}
.wing-header {{ display: flex; align-items: center; justify-content: space-between; padding: 20px 24px; }}
.wing-header-left {{ display: flex; align-items: center; gap: 14px; }}
.wing-icon {{ width: 42px; height: 42px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 1.2rem; flex-shrink: 0; }}
.wing-name {{ font-weight: 600; font-size: 1rem; }}
.wing-count {{ font-size: 0.8rem; color: var(--text-muted); margin-top: 2px; }}
.wing-status {{ font-size: 0.75rem; padding: 4px 10px; border-radius: 100px; font-weight: 500; }}
.status-ready {{ background: rgba(16,185,129,0.15); color: #34d399; }}
.status-progress {{ background: rgba(59,130,246,0.15); color: #60a5fa; }}
.status-planning {{ background: rgba(245,158,11,0.15); color: #fbbf24; }}
.wing-chevron {{ color: var(--text-muted); transition: var(--transition); font-size: 1.1rem; }}
.wing-card.expanded .wing-chevron {{ transform: rotate(180deg); }}
.wing-body {{ max-height: 0; overflow: hidden; transition: max-height 0.4s cubic-bezier(0.4, 0, 0.2, 1); }}
.wing-card.expanded .wing-body {{ max-height: 800px; overflow-y: auto; }}
.wing-body-inner {{ padding: 0 24px 20px; border-top: 1px solid var(--border-subtle); }}
.wing-summary {{ color: var(--text-secondary); font-size: 0.85rem; line-height: 1.6; padding: 16px 0 12px; }}
.note-list {{ list-style: none; }}
.note-item {{
    display: flex; align-items: flex-start; gap: 12px; padding: 12px 14px;
    margin: 4px 0; border-radius: 8px; transition: var(--transition); cursor: default;
}}
.note-item:hover {{ background: var(--bg-elevated); }}
.note-date {{ font-size: 0.75rem; color: var(--text-muted); white-space: nowrap; padding-top: 2px; min-width: 72px; }}
.note-title {{ font-size: 0.88rem; color: var(--text-secondary); line-height: 1.4; }}
.note-dot {{ width: 6px; height: 6px; border-radius: 50%; margin-top: 7px; flex-shrink: 0; }}
.tunnels-list {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }}
.tunnel-card {{
    background: var(--bg-card); border: 1px solid var(--border-subtle);
    border-radius: var(--radius); padding: 20px 24px; transition: var(--transition);
    position: relative; overflow: hidden;
}}
.tunnel-card::before {{
    content: ''; position: absolute; top: 0; left: 0; width: 4px; height: 100%;
    background: var(--accent-amber); border-radius: 4px 0 0 4px;
}}
.tunnel-card:hover {{ border-color: var(--border); transform: translateY(-2px); box-shadow: var(--shadow); }}
.tunnel-name {{ font-weight: 600; font-size: 0.95rem; margin-bottom: 8px; display: flex; align-items: center; gap: 8px; }}
.tunnel-name span {{ color: var(--accent-amber); }}
.tunnel-wings {{ display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 12px; }}
.tunnel-wing-tag {{
    font-size: 0.72rem; padding: 3px 10px; border-radius: 100px;
    background: var(--bg-elevated); color: var(--text-secondary); border: 1px solid var(--border-subtle);
}}
.tunnel-insight {{ font-size: 0.83rem; color: var(--text-muted); line-height: 1.5; }}
.graph-container {{
    background: var(--bg-card); border: 1px solid var(--border-subtle);
    border-radius: var(--radius); height: 520px; position: relative; overflow: hidden;
}}
.graph-canvas {{ width: 100%; height: 100%; }}
.graph-legend {{
    position: absolute; bottom: 16px; left: 16px; display: flex; gap: 16px;
    font-size: 0.75rem; color: var(--text-muted); background: rgba(15,23,42,0.8);
    backdrop-filter: blur(8px); padding: 8px 16px; border-radius: 8px;
}}
.legend-item {{ display: flex; align-items: center; gap: 6px; }}
.legend-dot {{ width: 10px; height: 10px; border-radius: 50%; }}
.tooltip {{
    position: fixed; background: var(--bg-elevated); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px 16px; max-width: 280px; font-size: 0.82rem;
    color: var(--text-secondary); line-height: 1.5; box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    pointer-events: none; opacity: 0; transition: opacity 0.15s ease; z-index: 100;
}}
.tooltip.visible {{ opacity: 1; }}
.tooltip-title {{ color: var(--text-primary); font-weight: 600; margin-bottom: 4px; }}
.agents-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }}
.agent-card {{
    background: var(--bg-card); border: 1px solid var(--border-subtle);
    border-radius: var(--radius); padding: 24px; transition: var(--transition);
}}
.agent-card:hover {{ border-color: var(--accent-violet); transform: translateY(-2px); box-shadow: var(--shadow); }}
.agent-icon {{ width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.4rem; margin-bottom: 16px; }}
.agent-name {{ font-weight: 600; font-size: 0.95rem; margin-bottom: 6px; }}
.agent-desc {{ font-size: 0.82rem; color: var(--text-muted); line-height: 1.5; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }}
.footer {{ text-align: center; padding: 32px 24px; color: var(--text-muted); font-size: 0.78rem; }}
.footer a {{ color: var(--accent-blue); text-decoration: none; }}
@media (max-width: 640px) {{
    .wings-grid {{ grid-template-columns: 1fr; }}
    .tunnels-list {{ grid-template-columns: 1fr; }}
    .agents-grid {{ grid-template-columns: 1fr; }}
    .tab-nav {{ width: 100%; overflow-x: auto; }}
    .tab-btn {{ padding: 10px 16px; font-size: 0.82rem; white-space: nowrap; }}
    .header {{ padding: 32px 16px 24px; }}
    .graph-container {{ height: 380px; }}
}}
::-webkit-scrollbar {{ width: 6px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: var(--bg-elevated); border-radius: 3px; }}
* {{ scrollbar-width: thin; scrollbar-color: var(--bg-elevated) transparent; }}
</style>
</head>
<body>
<div class="app">
    <header class="header">
        <h1>Memory Palace</h1>
        <p>Cross-conversation knowledge system</p>
    </header>
    <div class="stats-bar">
        <div class="stat-chip wings"><span class="num" id="stat-wings">0</span><span class="label">Wings</span></div>
        <div class="stat-chip notes"><span class="num" id="stat-notes">0</span><span class="label">Notes</span></div>
        <div class="stat-chip tunnels"><span class="num" id="stat-tunnels">0</span><span class="label">Tunnels</span></div>
        <div class="stat-chip agents"><span class="num" id="stat-agents">0</span><span class="label">Agents</span></div>
    </div>
    <main class="main">
        <nav class="tab-nav" role="tablist" aria-label="Palace sections">
            <button class="tab-btn active" data-tab="wings" role="tab" aria-selected="true" aria-controls="tab-wings">Wings</button>
            <button class="tab-btn" data-tab="graph" role="tab" aria-selected="false" aria-controls="tab-graph">Graph</button>
            <button class="tab-btn" data-tab="tunnels" role="tab" aria-selected="false" aria-controls="tab-tunnels">Tunnels</button>
            <button class="tab-btn" data-tab="agents" role="tab" aria-selected="false" aria-controls="tab-agents">Agents</button>
        </nav>
        <section class="tab-panel active" id="tab-wings" role="tabpanel"><div class="wings-grid" id="wings-grid"></div></section>
        <section class="tab-panel" id="tab-graph" role="tabpanel">
            <div class="graph-container">
                <canvas class="graph-canvas" id="graph-canvas"></canvas>
                <div class="graph-legend">
                    <div class="legend-item"><div class="legend-dot" style="background:var(--accent-blue)"></div> Wing</div>
                    <div class="legend-item"><div class="legend-dot" style="background:var(--accent-emerald)"></div> Note</div>
                    <div class="legend-item"><div class="legend-dot" style="background:var(--accent-amber)"></div> Tunnel</div>
                </div>
            </div>
        </section>
        <section class="tab-panel" id="tab-tunnels" role="tabpanel"><div class="tunnels-list" id="tunnels-list"></div></section>
        <section class="tab-panel" id="tab-agents" role="tabpanel"><div class="agents-grid" id="agents-grid"></div></section>
    </main>
    <footer class="footer">
        Generated on <span id="gen-date"></span> ·
        Powered by <a href="https://github.com/drewOrc/Mem-Palace-skill" target="_blank">Mem-Palace-skill</a>
    </footer>
</div>
<div class="tooltip" id="tooltip"><div class="tooltip-title" id="tooltip-title"></div><div id="tooltip-body"></div></div>
<script>
const PALACE = {palace_json};
const wingNameMap = {{}};
PALACE.wings.forEach(w => {{ wingNameMap[w.id] = w.name; }});

function renderWings() {{
    const grid = document.getElementById('wings-grid');
    grid.innerHTML = PALACE.wings.map(w => `
        <div class="wing-card" tabindex="0" onclick="toggleWing(this)">
            <div class="wing-header">
                <div class="wing-header-left">
                    <div class="wing-icon" style="background:${{w.color}}20; color:${{w.color}}">${{w.icon}}</div>
                    <div>
                        <div class="wing-name">${{w.name}}</div>
                        <div class="wing-count">${{w.notes.length}} note${{w.notes.length !== 1 ? 's' : ''}}</div>
                    </div>
                </div>
                <span class="wing-status ${{w.statusClass}}">${{w.status}}</span>
                <span class="wing-chevron">&#9662;</span>
            </div>
            <div class="wing-body">
                <div class="wing-body-inner">
                    <div class="wing-summary">${{w.summary}}</div>
                    <ul class="note-list">
                        ${{w.notes.map(n => `
                            <li class="note-item">
                                <div class="note-dot" style="background:${{w.color}}"></div>
                                <span class="note-date">${{n.date}}</span>
                                <span class="note-title">${{n.title}}</span>
                            </li>
                        `).join('')}}
                    </ul>
                </div>
            </div>
        </div>
    `).join('');
}}

function toggleWing(el) {{
    const was = el.classList.contains('expanded');
    document.querySelectorAll('.wing-card.expanded').forEach(c => c.classList.remove('expanded'));
    if (!was) el.classList.add('expanded');
}}

function renderTunnels() {{
    const list = document.getElementById('tunnels-list');
    list.innerHTML = PALACE.tunnels.map(t => `
        <div class="tunnel-card">
            <div class="tunnel-name"><span>&#127753;</span> ${{t.name}}</div>
            <div class="tunnel-wings">
                ${{t.wings.map(wid => `<span class="tunnel-wing-tag">${{wingNameMap[wid] || wid}}</span>`).join('')}}
            </div>
            <div class="tunnel-insight">${{t.insight}}</div>
        </div>
    `).join('');
}}

function renderAgents() {{
    const grid = document.getElementById('agents-grid');
    grid.innerHTML = PALACE.agents.map(a => `
        <div class="agent-card">
            <div class="agent-icon" style="background:${{a.color}}20; color:${{a.color}}">${{a.icon}}</div>
            <div class="agent-name">${{a.name}}</div>
            <div class="agent-desc">${{a.desc}}</div>
        </div>
    `).join('');
}}

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
        document.querySelectorAll('.tab-btn').forEach(b => {{ b.classList.remove('active'); b.setAttribute('aria-selected', 'false'); }});
        document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
        btn.classList.add('active');
        btn.setAttribute('aria-selected', 'true');
        document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
        if (btn.dataset.tab === 'graph') initGraph();
    }});
}});

// Keyboard accessibility for wing cards
document.addEventListener('keydown', e => {{
    if (e.key === 'Enter' || e.key === ' ') {{
        const card = e.target.closest('.wing-card');
        if (card) {{ e.preventDefault(); toggleWing(card); }}
    }}
}});

// Force-directed graph (singleton)
let graphInitialized = false;
let graphAnimId = null;

function initGraph() {{
    if (graphInitialized) return;
    graphInitialized = true;
    drawGraph();
}}

function drawGraph() {{
    const canvas = document.getElementById('graph-canvas');
    const ctx = canvas.getContext('2d');

    function sizeCanvas() {{
        const rect = canvas.parentElement.getBoundingClientRect();
        const dpr = window.devicePixelRatio || 1;
        canvas.width = rect.width * dpr; canvas.height = rect.height * dpr;
        canvas.style.width = rect.width + 'px'; canvas.style.height = rect.height + 'px';
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        return {{ W: rect.width, H: rect.height }};
    }}

    let {{ W, H }} = sizeCanvas();
    const nodes = [], edges = [], nodeMap = {{}};
    const palace = {{ id:'palace', label:'Memory Palace', type:'palace', x:W/2, y:H/2, vx:0, vy:0, r:22, color:'#f59e0b' }};
    nodes.push(palace); nodeMap['palace'] = palace;

    PALACE.wings.forEach((w, i) => {{
        const angle = (i / PALACE.wings.length) * Math.PI * 2 - Math.PI / 2;
        const node = {{
            id: w.id, label: w.icon + ' ' + w.name.split(':').pop().trim().substring(0, 20),
            type: 'wing', x: W/2 + Math.cos(angle)*140 + (Math.random()-0.5)*30,
            y: H/2 + Math.sin(angle)*140 + (Math.random()-0.5)*30,
            vx:0, vy:0, r:16, color: w.color, notes: w.notes.length
        }};
        nodes.push(node); nodeMap[w.id] = node;
        edges.push({{ from:'palace', to:w.id, type:'parent' }});
        w.notes.forEach((n, ni) => {{
            const spread = Math.min(0.25, Math.PI / Math.max(w.notes.length, 1));
            const na = angle + ((ni - (w.notes.length-1)/2) * spread);
            const nn = {{
                id: w.id+'_n_'+ni, label: n.title.substring(0,18), type:'note',
                x: node.x + Math.cos(na)*60 + (Math.random()-0.5)*20,
                y: node.y + Math.sin(na)*60 + (Math.random()-0.5)*20,
                vx:0, vy:0, r:5, color: w.color+'88'
            }};
            nodes.push(nn); nodeMap[nn.id] = nn;
            edges.push({{ from:w.id, to:nn.id, type:'note' }});
        }});
    }});

    PALACE.tunnels.forEach(t => {{
        for (let i = 0; i < t.wings.length - 1; i++)
            edges.push({{ from:t.wings[i], to:t.wings[i+1], type:'tunnel' }});
    }});

    let hoveredNode = null, dirty = true;
    const tooltip = document.getElementById('tooltip');
    const ttTitle = document.getElementById('tooltip-title');
    const ttBody = document.getElementById('tooltip-body');

    function simulate() {{
        for (let i = 0; i < nodes.length; i++) for (let j = i+1; j < nodes.length; j++) {{
            const dx = nodes[j].x-nodes[i].x, dy = nodes[j].y-nodes[i].y;
            const dist = Math.sqrt(dx*dx+dy*dy)||1, force = 800/(dist*dist);
            const fx = (dx/dist)*force, fy = (dy/dist)*force;
            nodes[i].vx -= fx; nodes[i].vy -= fy;
            nodes[j].vx += fx; nodes[j].vy += fy;
        }}
        edges.forEach(e => {{
            const a = nodeMap[e.from], b = nodeMap[e.to];
            if (!a||!b) return;
            const dx = b.x-a.x, dy = b.y-a.y, dist = Math.sqrt(dx*dx+dy*dy)||1;
            const target = e.type==='note'?55:e.type==='tunnel'?180:120;
            const force = (dist-target)*0.008;
            const fx = (dx/dist)*force, fy = (dy/dist)*force;
            a.vx += fx; a.vy += fy; b.vx -= fx; b.vy -= fy;
        }});
        nodes.forEach(n => {{ n.vx += (W/2-n.x)*0.001; n.vy += (H/2-n.y)*0.001; }});
        nodes.forEach(n => {{
            if (n.dragging) return;
            n.vx *= 0.88; n.vy *= 0.88; n.x += n.vx; n.y += n.vy;
            n.x = Math.max(n.r+10, Math.min(W-n.r-10, n.x));
            n.y = Math.max(n.r+10, Math.min(H-n.r-10, n.y));
        }});
    }}

    function draw() {{
        ctx.clearRect(0,0,W,H);
        edges.forEach(e => {{
            const a = nodeMap[e.from], b = nodeMap[e.to];
            if (!a||!b) return;
            ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y);
            if (e.type==='tunnel') {{ ctx.strokeStyle='rgba(245,158,11,0.25)'; ctx.lineWidth=2; ctx.setLineDash([6,4]); }}
            else if (e.type==='note') {{ ctx.strokeStyle='rgba(148,163,184,0.12)'; ctx.lineWidth=1; ctx.setLineDash([]); }}
            else {{ ctx.strokeStyle='rgba(148,163,184,0.2)'; ctx.lineWidth=1.5; ctx.setLineDash([]); }}
            ctx.stroke(); ctx.setLineDash([]);
        }});
        nodes.forEach(n => {{
            ctx.beginPath(); ctx.arc(n.x,n.y,n.r,0,Math.PI*2);
            if (n===hoveredNode) {{ ctx.shadowColor=n.color; ctx.shadowBlur=16; }}
            if (n.type==='palace') {{
                const g = ctx.createRadialGradient(n.x,n.y,0,n.x,n.y,n.r);
                g.addColorStop(0,'#fbbf24'); g.addColorStop(1,'#d97706'); ctx.fillStyle=g;
            }} else ctx.fillStyle=n.color;
            ctx.fill(); ctx.shadowBlur=0;
            if (n.type!=='note') {{
                ctx.font = n.type==='palace'?'bold 11px system-ui':'10px system-ui';
                ctx.fillStyle='rgba(248,250,252,0.85)'; ctx.textAlign='center';
                ctx.fillText(n.label, n.x, n.y+n.r+14);
            }}
        }});
    }}

    let dragNode = null;
    canvas.addEventListener('mousemove', e => {{
        const cr = canvas.getBoundingClientRect(), mx = e.clientX-cr.left, my = e.clientY-cr.top;
        if (dragNode) {{ dragNode.x=mx; dragNode.y=my; dragNode.vx=0; dragNode.vy=0; dirty=true; return; }}
        hoveredNode = null;
        for (const n of nodes) {{ const dx=mx-n.x,dy=my-n.y; if (dx*dx+dy*dy<(n.r+4)*(n.r+4)) {{ hoveredNode=n; canvas.style.cursor='pointer'; break; }} }}
        if (hoveredNode) {{
            ttTitle.textContent = hoveredNode.label;
            ttBody.textContent = hoveredNode.type==='wing' ? hoveredNode.notes+' note(s)' : hoveredNode.type==='palace' ? PALACE.wings.length+' wings, '+PALACE.tunnels.length+' tunnels' : '';
            tooltip.style.left=(e.clientX+14)+'px'; tooltip.style.top=(e.clientY-10)+'px';
            tooltip.classList.add('visible');
        }} else {{ tooltip.classList.remove('visible'); canvas.style.cursor='default'; }}
        dirty = true;
    }});
    canvas.addEventListener('mousedown', () => {{ if (hoveredNode) {{ dragNode=hoveredNode; dragNode.dragging=true; dirty=true; }} }});
    canvas.addEventListener('mouseup', () => {{ if (dragNode) dragNode.dragging=false; dragNode=null; }});
    canvas.addEventListener('mouseleave', () => {{ tooltip.classList.remove('visible'); if (dragNode) dragNode.dragging=false; dragNode=null; }});

    // Handle window resize
    let resizeTimer;
    window.addEventListener('resize', () => {{
        cancelAnimationFrame(resizeTimer);
        resizeTimer = requestAnimationFrame(() => {{ ({{ W, H }} = sizeCanvas()); dirty = true; }});
    }});

    // Animation: simulate for 300 frames, then only redraw on interaction
    let frame = 0;
    function loop() {{
        simulate(); draw(); frame++;
        if (frame < 300) graphAnimId = requestAnimationFrame(loop);
        else {{ draw(); dirty = false; }}
    }}
    function interactionLoop() {{
        if (dirty) {{ draw(); dirty = false; }}
        graphAnimId = requestAnimationFrame(interactionLoop);
    }}
    loop();
    setTimeout(() => interactionLoop(), 300 * 16.7);
}}

document.getElementById('gen-date').textContent = new Date().toISOString().split('T')[0];
document.getElementById('stat-wings').textContent = PALACE.wings.length;
document.getElementById('stat-notes').textContent = PALACE.wings.reduce((s,w) => s+w.notes.length, 0);
document.getElementById('stat-tunnels').textContent = PALACE.tunnels.length;
document.getElementById('stat-agents').textContent = PALACE.agents.length;
renderWings(); renderTunnels(); renderAgents();
</script>
</body></html>"""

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
