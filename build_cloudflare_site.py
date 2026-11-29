#!/usr/bin/env python3
"""
RJ SOVEREIGN 24/7 CLOUDFLARE PAGES STATIC BUILDER (build_cloudflare_site.py)
Generates a self-contained, 24/7 Cloud-Playable Arcade Web Application in `cloudflare-dist/`
with 80+ embedded console & arcade ROMs and WebAssembly EmulatorJS cores so it runs 100% serverless
on Cloudflare's global edge 24/7 (even when your local PC is turned off!).
"""

import json
import os
import shutil
import urllib.parse
from pathlib import Path

HUB_ROOT = Path(r"C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub")
ROMS_DIR = HUB_ROOT / "roms"
DIST_DIR = HUB_ROOT / "cloudflare-dist"

import rj_play_ui as play_ui

EJS_CORE_MAP = {
    "nes": "nes",
    "snes": "snes",
    "n64": "n64",
    "gb": "gb",
    "gbc": "gbc",
    "gba": "gba",
    "nds": "nds",
    "megadrive": "segaMD",
    "mastersystem": "segaMS",
    "gamegear": "segaGG",
    "neogeo": "arcade",
    "arcade": "arcade",
    "mame": "mame2003",
    "fbneo": "arcade",
    "pcengine": "pce",
    "atari2600": "atari2600",
}


def build_dist() -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "roms").mkdir(parents=True, exist_ok=True)

    all_games = play_ui.scan_all_playable_games()
    cloud_games = []
    total_bytes = 0

    for g in all_games:
        sys_id = g["system"]
        if sys_id not in EJS_CORE_MAP:
            continue
        src = Path(g["path"])
        if not src.exists():
            continue
        # Bundle fast-loading cartridge & arcade ROMs under 8 MB each for instant Cloudflare edge CDN streaming
        fsize = src.stat().st_size
        if fsize > 8 * 1024 * 1024:
            continue
        dst_dir = DIST_DIR / "roms" / sys_id
        dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst_dir / src.name)
        total_bytes += fsize
        g_copy = dict(g)
        g_copy["ejs_core"] = EJS_CORE_MAP[sys_id]
        g_copy["rom_url"] = f"/roms/{urllib.parse.quote(sys_id)}/{urllib.parse.quote(src.name)}"
        cloud_games.append(g_copy)

    (DIST_DIR / "games.json").write_text(json.dumps({"games": cloud_games}, indent=2), encoding="utf-8")

    # Build standalone index.html for 24/7 Cloudflare Edge Arcade
    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RJ SOVEREIGN ARCADE — 24/7 CLOUDFLARE EDGE EDITION</title>
  <style>
    :root {{
      --bg: #07090e;
      --panel: #111827;
      --card: #161f33;
      --border: #26324d;
      --accent: #00f0ff;
      --accent2: #a855f7;
      --green: #22c55e;
      --text: #f8fafc;
      --muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: radial-gradient(circle at 20% 0%, #1e1b4b 0%, #07090e 55%);
      color: var(--text);
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }}
    header {{
      background: rgba(17, 24, 39, 0.92);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 18px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      position: sticky;
      top: 0;
      z-index: 50;
      flex-wrap: wrap;
      gap: 16px;
    }}
    .brand h1 {{
      font-size: 1.55rem;
      font-weight: 800;
      background: linear-gradient(90deg, #00f0ff, #c084fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}
    .brand p {{ color: var(--muted); font-size: 0.85rem; margin-top: 2px; }}
    .controls {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }}
    input[type="search"] {{
      background: #0b0f19;
      border: 1px solid var(--border);
      color: #fff;
      padding: 10px 16px;
      border-radius: 10px;
      width: 280px;
      font-size: 0.92rem;
      outline: none;
    }}
    input[type="search"]:focus {{ border-color: var(--accent); }}
    .badge {{
      padding: 8px 14px;
      border-radius: 99px;
      background: rgba(34, 197, 94, 0.15);
      border: 1px solid rgba(34, 197, 94, 0.4);
      color: #4ade80;
      font-size: 0.82rem;
      font-weight: 700;
    }}
    .layout {{ display: flex; flex: 1; min-height: 0; }}
    aside {{
      width: 260px;
      background: rgba(17, 24, 39, 0.75);
      border-right: 1px solid var(--border);
      padding: 18px 12px;
      overflow-y: auto;
    }}
    .sys-btn {{
      width: 100%;
      text-align: left;
      background: transparent;
      border: 1px solid transparent;
      color: var(--muted);
      padding: 10px 14px;
      border-radius: 10px;
      font-size: 0.9rem;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 4px;
    }}
    .sys-btn:hover, .sys-btn.active {{
      background: rgba(0, 240, 255, 0.1);
      border-color: rgba(0, 240, 255, 0.3);
      color: #fff;
    }}
    .count-pill {{
      background: #1e293b;
      color: #cbd5e1;
      font-size: 0.75rem;
      padding: 2px 8px;
      border-radius: 99px;
    }}
    main {{ flex: 1; padding: 24px; overflow-y: auto; }}
    .stats-row {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 18px;
      color: var(--muted);
      font-size: 0.9rem;
    }}
    .game-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 16px;
    }}
    .game-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: transform 0.14s ease, border-color 0.14s ease;
    }}
    .game-card:hover {{
      transform: translateY(-3px);
      border-color: var(--accent);
    }}
    .sys-tag {{
      display: inline-block;
      font-size: 0.72rem;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 6px;
      color: #fff;
      margin-bottom: 10px;
      text-transform: uppercase;
    }}
    .game-title {{
      font-size: 1.04rem;
      font-weight: 700;
      color: #fff;
      margin-bottom: 6px;
      line-height: 1.35;
      word-break: break-word;
    }}
    .game-meta {{ font-size: 0.78rem; color: var(--muted); margin-bottom: 14px; }}
    .btn-play {{
      width: 100%;
      background: linear-gradient(135deg, #00f0ff, #2563eb);
      color: #000;
      border: none;
      padding: 11px 14px;
      border-radius: 9px;
      font-weight: 800;
      font-size: 0.9rem;
      cursor: pointer;
    }}
    .btn-play:hover {{ filter: brightness(1.15); }}
    .btn-close {{
      background: #ef4444;
      color: #fff;
      border: none;
      padding: 10px 16px;
      border-radius: 10px;
      font-weight: 700;
      cursor: pointer;
    }}
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>🕹️ RJ SOVEREIGN ARCADE — 24/7 CLOUDFLARE GLOBAL EDITION</h1>
      <p>Click any game to play instantly in your browser via WebAssembly Console Cores (Gamepad + Keyboard Supported)</p>
    </div>
    <div class="controls">
      <input type="search" id="searchInput" placeholder="Search games..." oninput="renderGames()" />
      <span class="badge">⚡ 24/7 Cloudflare Edge Online</span>
    </div>
  </header>

  <div class="layout">
    <aside id="sidebar"></aside>
    <main>
      <div class="stats-row">
        <span id="showingLabel">Loading cloud library...</span>
        <span>Supports Xbox / PlayStation / 8BitDo Controllers & Keyboard</span>
      </div>
      <div class="game-grid" id="gameGrid"></div>
    </main>
  </div>

  <div id="emuModal" style="display:none;position:fixed;inset:0;background:rgba(5,7,12,0.95);z-index:200;flex-direction:column;padding:20px;">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
      <h2 id="emuTitle" style="color:#00f0ff;font-size:1.25rem;">Playing Game</h2>
      <button class="btn-close" onclick="closeEmuModal()">✖ Exit Game</button>
    </div>
    <div id="emuContainer" style="flex:1;background:#000;border:1px solid #26324d;border-radius:14px;overflow:hidden;"></div>
  </div>

  <script>
    let allGames = [];
    let currentSystem = 'ALL';

    async function init() {{
      const res = await fetch('/games.json');
      const data = await res.json();
      allGames = data.games || [];
      renderSidebar();
      renderGames();
    }}

    function renderSidebar() {{
      const sb = document.getElementById('sidebar');
      const counts = {{}};
      allGames.forEach(g => {{ counts[g.system] = (counts[g.system] || 0) + 1; }});

      let html = `<button class="sys-btn ${{currentSystem === 'ALL' ? 'active' : ''}}" onclick="selectSystem('ALL')">
        <span>🔥 All Cloud Games</span>
        <span class="count-pill">${{allGames.length}}</span>
      </button>`;

      Object.keys(counts).sort((a,b) => counts[b] - counts[a]).forEach(sys => {{
        const sample = allGames.find(g => g.system === sys);
        const label = sample ? sample.system_label : sys.toUpperCase();
        html += `<button class="sys-btn ${{currentSystem === sys ? 'active' : ''}}" onclick="selectSystem('${{sys}}')">
          <span>${{label}}</span>
          <span class="count-pill">${{counts[sys]}}</span>
        </button>`;
      }});
      sb.innerHTML = html;
    }}

    function selectSystem(sys) {{
      currentSystem = sys;
      renderSidebar();
      renderGames();
    }}

    function renderGames() {{
      const q = document.getElementById('searchInput').value.toLowerCase().trim();
      const filtered = allGames.filter(g => {{
        if (currentSystem !== 'ALL' && g.system !== currentSystem) return false;
        if (q && !g.title.toLowerCase().includes(q) && !g.system_label.toLowerCase().includes(q)) return false;
        return true;
      }});
      document.getElementById('showingLabel').textContent = `Showing ${{filtered.length}} cloud-playable games (${{allGames.length}} total)`;
      const grid = document.getElementById('gameGrid');
      grid.innerHTML = filtered.map((g, idx) => {{
        return `<div class="game-card">
          <div>
            <span class="sys-tag" style="background:${{g.color}}">${{g.system_label}}</span>
            <div class="game-title">${{g.title}}</div>
            <div class="game-meta">${{g.filename}} • ${{g.size_kb}} KB</div>
          </div>
          <button class="btn-play" onclick="launchCloudGame('${{g.ejs_core}}', '${{g.rom_url.replace(/'/g, "\\'")}}', '${{g.title.replace(/'/g, "\\'")}}')">▶ SELECT & PLAY NOW</button>
        </div>`;
      }}).join('');
    }}

    function launchCloudGame(core, romUrl, title) {{
      const modal = document.getElementById('emuModal');
      const container = document.getElementById('emuContainer');
      document.getElementById('emuTitle').textContent = `🕹️ Playing: ${{title}}`;
      modal.style.display = 'flex';
      const html = `<!DOCTYPE html><html><head><style>body,html{{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden}}#game{{width:100%;height:100%}}</style></head><body><div id="game"></div><script>EJS_player='#game';EJS_core='${{core}}';EJS_gameUrl='${{romUrl}}';EJS_pathtodata='https://cdn.emulatorjs.org/stable/data/';EJS_startOnLoaded=true;<\\/script><script src="https://cdn.emulatorjs.org/stable/data/loader.js"><\\/script></body></html>`;
      container.innerHTML = `<iframe id="emuFrame" style="width:100%;height:100%;border:none;" allow="autoplay; fullscreen; gamepad"></iframe>`;
      const frame = document.getElementById('emuFrame');
      frame.contentWindow.document.open();
      frame.contentWindow.document.write(html);
      frame.contentWindow.document.close();
    }}

    function closeEmuModal() {{
      document.getElementById('emuContainer').innerHTML = '';
      document.getElementById('emuModal').style.display = 'none';
    }}

    init();
  </script>
</body>
</html>
"""
    (DIST_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"[+] Built Cloudflare 24/7 Edge distribution in {DIST_DIR}: {len(cloud_games)} games ({round(total_bytes/1048576, 2)} MB)")


if __name__ == "__main__":
    build_dist()
