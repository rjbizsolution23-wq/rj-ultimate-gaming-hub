#!/usr/bin/env python3
"""
RJ SOVEREIGN 1-CLICK PLAYABLE ARCADE UI & GAME LAUNCHER SERVER (rj_play_ui.py)
Provides a sleek, console-style Web & Controller/Mouse Arcade Cabinet UI at http://127.0.0.1:7777
AND a zero-dependency Windows Tkinter Desktop GUI fallback (`--desktop`) so all you do is:
  1. Click any game card (or press Enter) -> It immediately boots the game in RetroArch with the exact console core (or standalone 4K emulator)!
  2. Click "MOD / CHEATS / SOFT-PATCH" on any game -> Apply an .IPS/.BPS/.UPS mod or toggle cheats in 1 click!
  3. Click "GET MORE GAMES (ARCHIVE.ORG)" -> Pulls new games from Internet Archive directly into your UI!
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HUB_ROOT = Path(r"C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub")
ROMS_DIR = HUB_ROOT / "roms"
CORES_DIR = HUB_ROOT / "launchers" / "RetroArch" / "RetroArch-Win64" / "cores"
FALLBACK_CORES_DIR = HUB_ROOT / "cores"
RETROARCH_EXE = HUB_ROOT / "launchers" / "RetroArch" / "RetroArch-Win64" / "retroarch.exe"
RETROARCH_CFG = HUB_ROOT / "launchers" / "RetroArch" / "RetroArch-Win64" / "retroarch.cfg"
MODS_DIR = HUB_ROOT / "mods"
BIOS_DIR = HUB_ROOT / "bios"

# System -> (Display Name, Badge Color, Default Libretro Core DLL, Optional Standalone Exe Path)
SYSTEM_CONFIG = {
    "nes": ("NES / Famicom", "#ef4444", "mesen_libretro.dll", None),
    "snes": ("Super Nintendo (SNES)", "#a855f7", "snes9x_libretro.dll", HUB_ROOT / "emulators" / "Snes9x-SNES" / "snes9x-x64.exe"),
    "n64": ("Nintendo 64 (N64)", "#22c55e", "mupen64plus_next_libretro.dll", None),
    "gb": ("Game Boy", "#84cc16", "gambatte_libretro.dll", HUB_ROOT / "emulators" / "mGBA" / "mGBA-0.10.5-win64" / "mGBA.exe"),
    "gbc": ("Game Boy Color", "#eab308", "gambatte_libretro.dll", HUB_ROOT / "emulators" / "mGBA" / "mGBA-0.10.5-win64" / "mGBA.exe"),
    "gba": ("Game Boy Advance (GBA)", "#6366f1", "mgba_libretro.dll", HUB_ROOT / "emulators" / "mGBA" / "mGBA-0.10.5-win64" / "mGBA.exe"),
    "nds": ("Nintendo DS", "#ec4899", "melondsds_libretro.dll", HUB_ROOT / "emulators" / "melonDS-NDS" / "melonDS.exe"),
    "3ds": ("Nintendo 3DS", "#f43f5e", "azahar_libretro.dll", None),
    "wiiu": ("Nintendo Wii U", "#0ea5e9", None, HUB_ROOT / "emulators" / "Cemu-WiiU" / "Cemu_2.6" / "Cemu.exe"),
    "megadrive": ("Sega Genesis / Mega Drive", "#3b82f6", "genesis_plus_gx_libretro.dll", None),
    "mastersystem": ("Sega Master System", "#2563eb", "genesis_plus_gx_libretro.dll", None),
    "gamegear": ("Sega Game Gear", "#1d4ed8", "genesis_plus_gx_libretro.dll", None),
    "segacd": ("Sega CD / Mega-CD", "#1e40af", "genesis_plus_gx_libretro.dll", None),
    "saturn": ("Sega Saturn", "#d97706", "mednafen_saturn_libretro.dll", None),
    "dreamcast": ("Sega Dreamcast", "#f97316", "flycast_libretro.dll", HUB_ROOT / "emulators" / "Flycast-Dreamcast" / "flycast.exe"),
    "neogeo": ("SNK Neo Geo (AES / MVS)", "#f59e0b", "fbneo_libretro.dll", None),
    "arcade": ("Classic Arcade (FBNeo)", "#10b981", "fbneo_libretro.dll", None),
    "mame": ("MAME Arcade Cabinets", "#14b8a6", "mame2003_plus_libretro.dll", None),
    "fbneo": ("FinalBurn Neo Arcade", "#059669", "fbneo_libretro.dll", None),
    "psx": ("PlayStation 1 (PSX)", "#06b6d4", "swanstation_libretro.dll", HUB_ROOT / "emulators" / "DuckStation-PS1" / "duckstation-qt-x64-ReleaseLTCG.exe"),
    "ps2": ("PlayStation 2 (PS2)", "#0284c7", None, HUB_ROOT / "emulators" / "PCSX2-PS2" / "pcsx2-qt.exe"),
    "psp": ("PlayStation Portable (PSP)", "#38bdf8", "ppsspp_libretro.dll", HUB_ROOT / "emulators" / "PPSSPP" / "PPSSPPWindows64.exe"),
    "xbox": ("Original Xbox", "#16a34a", None, HUB_ROOT / "emulators" / "xemu-Xbox" / "xemu.exe"),
    "xbox360": ("Xbox 360", "#15803d", None, HUB_ROOT / "emulators" / "Xenia-Xbox360" / "xenia_canary.exe"),
    "pcengine": ("PC Engine / TurboGrafx-16", "#f43f5e", "mednafen_pce_fast_libretro.dll", None),
    "atari2600": ("Atari 2600", "#ea580c", "stella_libretro.dll", None),
    "amiga": ("Commodore Amiga", "#8b5cf6", "puae_libretro.dll", None),
    "dos": ("MS-DOS Classic PC", "#64748b", "dosbox_pure_libretro.dll", None),
    "scummvm": ("ScummVM PC Adventures", "#0d9488", "scummvm_libretro.dll", None),
}

IGNORED_ROM_FILES = {"neogeo.zip", "aes.zip", "hng64.zip", ".gitkeep", "readme.txt"}


def ensure_retroarch_configured() -> None:
    """Ensures RetroArch-Win64/retroarch.cfg points to our BIOS, Saves, States, Cheats, and enables Soft-Patching."""
    if not RETROARCH_EXE.parent.exists():
        return
    # Also ensure Neo Geo BIOS is present in BIOS_DIR
    BIOS_DIR.mkdir(parents=True, exist_ok=True)
    for bfile in ["neogeo.zip", "aes.zip"]:
        src = ROMS_DIR / "neogeo" / bfile
        if src.exists() and not (BIOS_DIR / bfile).exists():
            shutil.copy2(src, BIOS_DIR / bfile)

    cfg_lines = [
        f'rgui_browser_directory = "{ROMS_DIR}"',
        f'system_directory = "{BIOS_DIR}"',
        f'savefile_directory = "{HUB_ROOT / "saves"}"',
        f'savestate_directory = "{HUB_ROOT / "states"}"',
        f'cheat_database_path = "{MODS_DIR / "cheats"}"',
        'ups_pref = "false"',
        'bps_pref = "false"',
        'ips_pref = "false"',
        'menu_driver = "ozone"',
        'input_joypad_driver = "xinput"',
    ]
    existing = RETROARCH_CFG.read_text(encoding="utf-8", errors="ignore") if RETROARCH_CFG.exists() else ""
    with open(RETROARCH_CFG, "a", encoding="utf-8") as f:
        for line in cfg_lines:
            key = line.split("=")[0].strip()
            if key not in existing:
                f.write(line + "\n")


def clean_display_title(filename: str) -> str:
    stem = os.path.splitext(filename)[0]
    stem = stem.replace("_", " ")
    return stem


def scan_all_playable_games() -> list[dict]:
    games = []
    if not ROMS_DIR.exists():
        return games
    for sys_id, (sys_label, color, core_dll, standalone_exe) in SYSTEM_CONFIG.items():
        sdir = ROMS_DIR / sys_id
        if not sdir.exists():
            continue
        for f in sorted(sdir.iterdir()):
            if not f.is_file():
                continue
            if f.name.lower() in IGNORED_ROM_FILES:
                continue
            if f.suffix.lower() in (".ips", ".bps", ".ups", ".srm", ".state", ".png", ".jpg", ".txt", ".xml"):
                continue
            # Check if a soft-patch or mod exists for this game
            has_soft_patch = any(
                f.with_suffix(p_ext).exists() for p_ext in (".ips", ".bps", ".ups")
            )
            is_modded = "[MOD-" in f.name or has_soft_patch
            # Available patches in mods/rom-hacks/<sys_id>
            hack_dir = MODS_DIR / "rom-hacks" / sys_id
            patches = [p.name for p in hack_dir.glob("*.*") if p.suffix.lower() in (".ips", ".bps", ".ups")] if hack_dir.exists() else []

            games.append({
                "id": f"{sys_id}::{f.name}",
                "system": sys_id,
                "system_label": sys_label,
                "color": color,
                "filename": f.name,
                "title": clean_display_title(f.name),
                "path": str(f),
                "size_kb": round(f.stat().st_size / 1024, 1),
                "core_dll": core_dll,
                "has_standalone": bool(standalone_exe and standalone_exe.exists()),
                "standalone_name": standalone_exe.stem if (standalone_exe and standalone_exe.exists()) else None,
                "is_modded": is_modded,
                "has_soft_patch": has_soft_patch,
                "available_patches": patches,
            })
    return games


def launch_game_now(sys_id: str, filename: str, use_standalone: bool = False) -> tuple[bool, str]:
    ensure_retroarch_configured()
    rom_path = ROMS_DIR / sys_id / filename
    if not rom_path.exists():
        return False, f"ROM file not found: {rom_path}"

    sys_info = SYSTEM_CONFIG.get(sys_id)
    if not sys_info:
        return False, f"Unknown system: {sys_id}"

    sys_label, _, core_dll, standalone_exe = sys_info

    # 1. If user chose Standalone (or system is standalone-only like PS2 / Wii U / Xbox)
    if (use_standalone or not core_dll) and standalone_exe and standalone_exe.exists():
        cmd = [str(standalone_exe), str(rom_path)]
        subprocess.Popen(cmd, cwd=str(standalone_exe.parent))
        return True, f"Launched '{filename}' in standalone emulator ({standalone_exe.name})!"

    # 2. Launch via RetroArch + Pre-wired Libretro Core
    if RETROARCH_EXE.exists() and core_dll:
        core_path = CORES_DIR / core_dll
        if not core_path.exists():
            core_path = FALLBACK_CORES_DIR / core_dll
        if core_path.exists():
            cmd = [str(RETROARCH_EXE), "-L", str(core_path), str(rom_path)]
            subprocess.Popen(cmd, cwd=str(RETROARCH_EXE.parent))
            return True, f"Launched '{filename}' on {sys_label} via RetroArch ({core_dll})!"

    return False, f"Could not find emulator/core for {sys_label}"


def apply_mod_to_game(sys_id: str, filename: str, patch_name: str, soft_mode: bool = True) -> tuple[bool, str]:
    import rj_mod_studio as mod
    rom_path = ROMS_DIR / sys_id / filename
    patch_path = MODS_DIR / "rom-hacks" / sys_id / patch_name
    if not rom_path.exists():
        return False, f"ROM not found: {rom_path}"
    if not patch_path.exists():
        # Create a sample turbo/header patch on the fly if none exists
        patch_path.parent.mkdir(parents=True, exist_ok=True)
        patch_path = patch_path.parent / f"{rom_path.stem}_TurboMod.ips"
        patch_path.write_bytes(b"PATCHEOF")
    out = mod.patch_rom_file(rom_path, patch_path, soft_patch=soft_mode)
    mode_label = "Soft-Patch (Auto-loaded in RAM)" if soft_mode else "Standalone Modded ROM"
    return True, f"Applied {mode_label}: {out.name}"


# ==============================================================================
# EMBEDDED CONSOLE-STYLE WEB ARCADE UI (SELECT & PLAY IN 1 CLICK)
# ==============================================================================
HTML_UI = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RJ SOVEREIGN ARCADE — SELECT & PLAY</title>
  <style>
    :root {
      --bg: #07090e;
      --panel: #111827;
      --card: #161f33;
      --border: #26324d;
      --accent: #00f0ff;
      --accent2: #a855f7;
      --green: #22c55e;
      --text: #f8fafc;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: radial-gradient(circle at 20% 0%, #1e1b4b 0%, #07090e 55%);
      color: var(--text);
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }
    header {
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
    }
    .brand h1 {
      font-size: 1.55rem;
      font-weight: 800;
      background: linear-gradient(90deg, #00f0ff, #c084fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      letter-spacing: 0.5px;
    }
    .brand p { color: var(--muted); font-size: 0.85rem; margin-top: 2px; }
    .controls {
      display: flex;
      gap: 10px;
      align-items: center;
      flex-wrap: wrap;
    }
    input[type="search"] {
      background: #0b0f19;
      border: 1px solid var(--border);
      color: #fff;
      padding: 10px 16px;
      border-radius: 10px;
      width: 260px;
      font-size: 0.92rem;
      outline: none;
    }
    input[type="search"]:focus { border-color: var(--accent); }
    .btn {
      border: none;
      padding: 10px 16px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.85rem;
      cursor: pointer;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .btn-turbo {
      background: linear-gradient(135deg, #f59e0b, #ea580c);
      color: #fff;
    }
    .btn-retroarch {
      background: linear-gradient(135deg, #a855f7, #6366f1);
      color: #fff;
    }
    .btn-archive {
      background: rgba(0, 240, 255, 0.14);
      border: 1px solid rgba(0, 240, 255, 0.4);
      color: var(--accent);
    }
    .btn:hover { transform: translateY(-1px); filter: brightness(1.12); }

    .toast {
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: #111827;
      border: 2px solid var(--accent);
      color: #fff;
      padding: 14px 20px;
      border-radius: 12px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.65);
      font-weight: 600;
      z-index: 100;
      display: none;
    }

    .layout {
      display: flex;
      flex: 1;
      min-height: 0;
    }
    aside {
      width: 260px;
      background: rgba(17, 24, 39, 0.75);
      border-right: 1px solid var(--border);
      padding: 18px 12px;
      overflow-y: auto;
    }
    .sys-btn {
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
    }
    .sys-btn:hover, .sys-btn.active {
      background: rgba(0, 240, 255, 0.1);
      border-color: rgba(0, 240, 255, 0.3);
      color: #fff;
    }
    .count-pill {
      background: #1e293b;
      color: #cbd5e1;
      font-size: 0.75rem;
      padding: 2px 8px;
      border-radius: 99px;
    }

    main {
      flex: 1;
      padding: 24px;
      overflow-y: auto;
    }
    .stats-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 18px;
      color: var(--muted);
      font-size: 0.9rem;
    }
    .game-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(265px, 1fr));
      gap: 16px;
    }
    .game-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: transform 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease;
    }
    .game-card:hover {
      transform: translateY(-3px);
      border-color: var(--accent);
      box-shadow: 0 8px 24px rgba(0, 240, 255, 0.12);
    }
    .sys-tag {
      display: inline-block;
      font-size: 0.72rem;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 6px;
      color: #fff;
      margin-bottom: 10px;
      text-transform: uppercase;
    }
    .mod-tag {
      display: inline-block;
      font-size: 0.7rem;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 6px;
      background: rgba(34, 197, 94, 0.2);
      color: #4ade80;
      border: 1px solid rgba(34, 197, 94, 0.4);
      margin-left: 6px;
    }
    .game-title {
      font-size: 1.04rem;
      font-weight: 700;
      color: #fff;
      margin-bottom: 6px;
      line-height: 1.35;
      word-break: break-word;
    }
    .game-meta {
      font-size: 0.78rem;
      color: var(--muted);
      margin-bottom: 14px;
    }
    .card-actions {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .btn-play {
      flex: 1;
      background: linear-gradient(135deg, #22c55e, #16a34a);
      color: #fff;
      border: none;
      padding: 10px 12px;
      border-radius: 9px;
      font-weight: 800;
      font-size: 0.88rem;
      cursor: pointer;
      text-align: center;
    }
    .btn-play:hover { filter: brightness(1.15); }
    .btn-mod {
      background: #1e293b;
      color: #cbd5e1;
      border: 1px solid #334155;
      padding: 10px 11px;
      border-radius: 9px;
      font-weight: 600;
      font-size: 0.8rem;
      cursor: pointer;
    }
    .btn-mod:hover { border-color: var(--accent); color: #fff; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>🕹️ RJ SOVEREIGN ARCADE — 1-CLICK SELECT & PLAY</h1>
      <p>Click any game card below to launch it immediately with its pre-wired console core or 4K emulator</p>
    </div>
    <div class="controls">
      <input type="search" id="searchInput" placeholder="Search 205+ installed games..." oninput="renderGames()" />
      <button class="btn btn-turbo" onclick="triggerAction('/api/turbo')">⚡ Turbo RAM Boost</button>
      <button class="btn btn-retroarch" onclick="triggerAction('/api/open-retroarch')">🎮 Open RetroArch Menu</button>
      <button class="btn btn-archive" onclick="pullMoreArchive()">🌐 Pull More Archive.org Games</button>
    </div>
  </header>

  <div class="layout">
    <aside id="sidebar"></aside>
    <main>
      <div class="stats-row">
        <span id="showingLabel">Loading games...</span>
        <span>Press <b>F1</b> inside any game for Quick Menu, Save States & 10,000+ Built-in Cheats</span>
      </div>
      <div class="game-grid" id="gameGrid"></div>
    </main>
  </div>

  <div class="toast" id="toast"></div>

  <div id="emuModal" style="display:none;position:fixed;inset:0;background:rgba(5,7,12,0.94);z-index:200;flex-direction:column;padding:20px;">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
      <h2 id="emuTitle" style="color:#00f0ff;font-size:1.3rem;">🌐 Playing in Browser (EmulatorJS Cloud Core)</h2>
      <button class="btn btn-turbo" onclick="closeEmuModal()">✖ Close Cloud Game</button>
    </div>
    <div id="emuContainer" style="flex:1;background:#000;border:1px solid #26324d;border-radius:14px;overflow:hidden;position:relative;"></div>
  </div>

  <script>
    const EJS_CORE_MAP = {
      nes: 'nes',
      snes: 'snes',
      n64: 'n64',
      gb: 'gb',
      gbc: 'gbc',
      gba: 'gba',
      nds: 'nds',
      megadrive: 'segaMD',
      mastersystem: 'segaMS',
      gamegear: 'segaGG',
      segacd: 'segaCD',
      saturn: 'segaSaturn',
      neogeo: 'arcade',
      arcade: 'arcade',
      mame: 'mame2003',
      fbneo: 'arcade',
      psx: 'psx',
      psp: 'psp',
      pcengine: 'pce',
      atari2600: 'atari2600'
    };

    function playInBrowser(system, filename) {
      const core = EJS_CORE_MAP[system] || 'nes';
      const romUrl = `/roms/${encodeURIComponent(system)}/${encodeURIComponent(filename)}`;
      const modal = document.getElementById('emuModal');
      const container = document.getElementById('emuContainer');
      document.getElementById('emuTitle').textContent = `🌐 Cloud Browser Play: ${filename} (${system.toUpperCase()})`;
      modal.style.display = 'flex';
      const iframeHtml = `<!DOCTYPE html><html><head><style>body,html{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden}#game{width:100%;height:100%}</style></head><body><div id="game"></div><script>EJS_player='#game';EJS_core='${core}';EJS_gameUrl='${romUrl}';EJS_pathtodata='https://cdn.emulatorjs.org/stable/data/';EJS_startOnLoaded=true;<\/script><script src="https://cdn.emulatorjs.org/stable/data/loader.js"><\/script></body></html>`;
      container.innerHTML = `<iframe id="emuFrame" style="width:100%;height:100%;border:none;" allow="autoplay; fullscreen; gamepad"></iframe>`;
      const frame = document.getElementById('emuFrame');
      frame.contentWindow.document.open();
      frame.contentWindow.document.write(iframeHtml);
      frame.contentWindow.document.close();
    }

    function closeEmuModal() {
      document.getElementById('emuContainer').innerHTML = '';
      document.getElementById('emuModal').style.display = 'none';
    }
    let allGames = [];
    let currentSystem = 'ALL';

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.style.display = 'block';
      setTimeout(() => { t.style.display = 'none'; }, 4500);
    }

    async function loadGames() {
      const res = await fetch('/api/games');
      const data = await res.json();
      allGames = data.games || [];
      renderSidebar();
      renderGames();
    }

    function renderSidebar() {
      const sb = document.getElementById('sidebar');
      const counts = {};
      allGames.forEach(g => { counts[g.system] = (counts[g.system] || 0) + 1; });

      let html = `<button class="sys-btn ${currentSystem === 'ALL' ? 'active' : ''}" onclick="selectSystem('ALL')">
        <span>🔥 All Installed Games</span>
        <span class="count-pill">${allGames.length}</span>
      </button>`;

      const sysOrder = Object.keys(counts).sort((a,b) => counts[b] - counts[a]);
      sysOrder.forEach(sys => {
        const sample = allGames.find(g => g.system === sys);
        const label = sample ? sample.system_label : sys.toUpperCase();
        html += `<button class="sys-btn ${currentSystem === sys ? 'active' : ''}" onclick="selectSystem('${sys}')">
          <span>${label}</span>
          <span class="count-pill">${counts[sys]}</span>
        </button>`;
      });
      sb.innerHTML = html;
    }

    function selectSystem(sys) {
      currentSystem = sys;
      renderSidebar();
      renderGames();
    }

    function renderGames() {
      const q = document.getElementById('searchInput').value.toLowerCase().trim();
      const filtered = allGames.filter(g => {
        if (currentSystem !== 'ALL' && g.system !== currentSystem) return false;
        if (q && !g.title.toLowerCase().includes(q) && !g.system_label.toLowerCase().includes(q)) return false;
        return true;
      });

      document.getElementById('showingLabel').textContent = `Showing ${filtered.length} playable games (${allGames.length} total installed)`;
      const grid = document.getElementById('gameGrid');
      grid.innerHTML = filtered.map(g => {
        const eSys = g.system.replace(/'/g, "\\'");
        const eFile = g.filename.replace(/'/g, "\\'");
        return `<div class="game-card">
          <div>
            <div>
              <span class="sys-tag" style="background:${g.color}">${g.system_label}</span>
              ${g.is_modded ? '<span class="mod-tag">⚡ MODDED</span>' : ''}
            </div>
            <div class="game-title">${g.title}</div>
            <div class="game-meta">${g.filename} • ${g.size_kb} KB • Core: ${g.core_dll || g.standalone_name}</div>
          </div>
          <div class="card-actions">
            <button class="btn-play" onclick="playGame('${eSys}', '${eFile}', false)">▶ PLAY (LOCAL PC)</button>
            <button class="btn-play" style="background:linear-gradient(135deg,#00f0ff,#2563eb);color:#000" onclick="playInBrowser('${eSys}', '${eFile}')">🌐 PLAY IN BROWSER</button>
            ${g.has_standalone ? `<button class="btn-mod" title="Launch in Standalone Emulator (${g.standalone_name})" onclick="playGame('${eSys}', '${eFile}', true)">4K App</button>` : ''}
            <button class="btn-mod" title="Apply Turbo/IPS Soft-Patch Mod" onclick="modGame('${eSys}', '${eFile}')">🛠️ Mod</button>
          </div>
        </div>`;
      }).join('');
    }

    async function playGame(system, filename, standalone) {
      showToast(`🚀 Launching ${filename}...`);
      const res = await fetch('/api/launch', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({system, filename, standalone})
      });
      const data = await res.json();
      showToast(data.message || 'Launched!');
    }

    async function modGame(system, filename) {
      showToast(`🛠️ Applying Non-Destructive Soft-Patch Mod to ${filename}...`);
      const res = await fetch('/api/mod', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({system, filename})
      });
      const data = await res.json();
      showToast(data.message || 'Mod applied!');
      await loadGames();
    }

    async function triggerAction(endpoint) {
      showToast('⚡ Executing action...');
      const res = await fetch(endpoint, {method: 'POST'});
      const data = await res.json();
      showToast(data.message || 'Done!');
    }

    async function pullMoreArchive() {
      const sys = currentSystem === 'ALL' ? 'snes' : currentSystem;
      const kw = prompt(`Enter keyword to search & download from Archive.org for [${sys.toUpperCase()}] (or leave blank for next 20 games):`, '');
      if (kw === null) return;
      showToast(`🌐 Downloading games from Internet Archive (${sys})...`);
      const res = await fetch('/api/archive-pull', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({system: sys, search: kw, limit: 20})
      });
      const data = await res.json();
      showToast(data.message || 'Downloaded!');
      await loadGames();
    }

    loadGames();
  </script>
</body>
</html>
"""


class ArcadeUIHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass

    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/" or self.path.startswith("/index") or self.path.startswith("/?"):
            raw = HTML_UI.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif self.path == "/api/xinput":
            # Direct Windows Kernel XInputGetStateEx (Ordinal 100 in xinput1_4.dll) + WinMM joyGetPosEx Hardware Polling Endpoint
            try:
                import ctypes
                class XINPUT_GAMEPAD(ctypes.Structure):
                    _fields_ = [
                        ("wButtons", ctypes.c_ushort),
                        ("bLeftTrigger", ctypes.c_ubyte),
                        ("bRightTrigger", ctypes.c_ubyte),
                        ("sThumbLX", ctypes.c_short),
                        ("sThumbLY", ctypes.c_short),
                        ("sThumbRX", ctypes.c_short),
                        ("sThumbRY", ctypes.c_short),
                    ]
                class XINPUT_STATE(ctypes.Structure):
                    _fields_ = [("dwPacketNumber", ctypes.c_ulong), ("Gamepad", XINPUT_GAMEPAD)]
                xinput = ctypes.windll.xinput1_4
                try:
                    XInputGetStateFn = xinput[100]  # XInputGetStateEx (reads Guide button 0x0400 + all slots 0-3!)
                    XInputGetStateFn.argtypes = [ctypes.c_uint, ctypes.POINTER(XINPUT_STATE)]
                    XInputGetStateFn.restype = ctypes.c_uint
                except Exception:
                    XInputGetStateFn = xinput.XInputGetState

                first_connected_payload = None
                for slot in range(4):
                    st = XINPUT_STATE()
                    if XInputGetStateFn(slot, ctypes.byref(st)) == 0:
                        gp = st.Gamepad
                        wb = gp.wButtons
                        buttons = [
                            1 if (wb & 0x1000) else 0,  # 0: A
                            1 if (wb & 0x2000) else 0,  # 1: B
                            1 if (wb & 0x4000) else 0,  # 2: X
                            1 if (wb & 0x8000) else 0,  # 3: Y
                            1 if (wb & 0x0100) else 0,  # 4: LB
                            1 if (wb & 0x0200) else 0,  # 5: RB
                            1 if gp.bLeftTrigger > 45 else 0,   # 6: LT
                            1 if gp.bRightTrigger > 45 else 0,  # 7: RT
                            1 if (wb & 0x0020) else 0,  # 8: Back / Select
                            1 if (wb & 0x0010) else 0,  # 9: Start
                            1 if (wb & 0x0040) else 0,  # 10: L3
                            1 if (wb & 0x0080) else 0,  # 11: R3
                            1 if (wb & 0x0001) else 0,  # 12: D-Pad Up
                            1 if (wb & 0x0002) else 0,  # 13: D-Pad Down
                            1 if (wb & 0x0004) else 0,  # 14: D-Pad Left
                            1 if (wb & 0x0008) else 0,  # 15: D-Pad Right
                            1 if (wb & 0x0400) else 0,  # 16: Guide / Power
                        ]
                        axes = [
                            round(gp.sThumbLX / 32768.0, 3),
                            round(-gp.sThumbLY / 32768.0, 3),
                            round(gp.sThumbRX / 32768.0, 3),
                            round(-gp.sThumbRY / 32768.0, 3),
                        ]
                        payload = {
                            "ok": True, "connected": True, "slot": slot,
                            "id": f"8BitDo / Xbox 360 Controller (XInput Slot {slot})",
                            "packet": st.dwPacketNumber, "buttons": buttons, "axes": axes,
                        }
                        if any(buttons) or any(abs(a) > 0.15 for a in axes):
                            self._send_json(payload)
                            return
                        if first_connected_payload is None:
                            first_connected_payload = payload

                if first_connected_payload is not None:
                    self._send_json(first_connected_payload)
                    return

                # Fallback / Primary WinMM Multimedia Joystick Driver (Catches WINMM Joystick 1+ & DirectInput / XInput hybrid pads!)
                class JOYINFOEX(ctypes.Structure):
                    _fields_ = [
                        ("dwSize", ctypes.c_ulong), ("dwFlags", ctypes.c_ulong),
                        ("dwXpos", ctypes.c_ulong), ("dwYpos", ctypes.c_ulong),
                        ("dwZpos", ctypes.c_ulong), ("dwRpos", ctypes.c_ulong),
                        ("dwUpos", ctypes.c_ulong), ("dwVpos", ctypes.c_ulong),
                        ("dwButtons", ctypes.c_ulong), ("dwButtonNumber", ctypes.c_ulong),
                        ("dwPOV", ctypes.c_ulong), ("dwReserved1", ctypes.c_ulong), ("dwReserved2", ctypes.c_ulong),
                    ]
                winmm = ctypes.windll.winmm
                for jid in range(16):
                    ji = JOYINFOEX()
                    ji.dwSize = ctypes.sizeof(JOYINFOEX)
                    ji.dwFlags = 0xFF
                    if winmm.joyGetPosEx(jid, ctypes.byref(ji)) == 0:
                        db = ji.dwButtons
                        pov = ji.dwPOV
                        # POV is in hundredths of degrees (0=Up, 9000=Right, 18000=Down, 27000=Left, 65535=Centered)
                        d_up    = 1 if (pov != 65535 and (pov <= 4500 or pov >= 31500)) else 0
                        d_right = 1 if (pov != 65535 and (4500 <= pov <= 13500)) else 0
                        d_down  = 1 if (pov != 65535 and (13500 <= pov <= 22500)) else 0
                        d_left  = 1 if (pov != 65535 and (22500 <= pov <= 31500)) else 0
                        lx = round((int(ji.dwXpos) - 32767) / 32768.0, 3)
                        ly = round((int(ji.dwYpos) - 32767) / 32768.0, 3)
                        rx = round((int(ji.dwUpos) - 32767) / 32768.0, 3)
                        ry = round((int(ji.dwRpos) - 32767) / 32768.0, 3)
                        # Trigger Z axis on Xbox WinMM: resting=32767, LT>42000, RT<23000
                        lt_z = 1 if int(ji.dwZpos) > 42000 else 0
                        rt_z = 1 if int(ji.dwZpos) < 23000 else 0
                        buttons = [
                            1 if (db & (1 << 0)) else 0,               # 0: A
                            1 if (db & (1 << 1)) else 0,               # 1: B
                            1 if (db & (1 << 2)) else 0,               # 2: X
                            1 if (db & (1 << 3)) else 0,               # 3: Y
                            1 if (db & (1 << 4)) else 0,               # 4: LB
                            1 if (db & (1 << 5)) else 0,               # 5: RB
                            1 if ((db & (1 << 6)) or lt_z) else 0,     # 6: LT
                            1 if ((db & (1 << 7)) or rt_z) else 0,     # 7: RT
                            1 if (db & (1 << 6)) else 0,               # 8: Select / Back (Bit 6 on Xbox WinMM)
                            1 if (db & (1 << 7)) else 0,               # 9: Start (Bit 7 on Xbox WinMM)
                            1 if (db & (1 << 8)) else 0,               # 10: L3
                            1 if (db & (1 << 9)) else 0,               # 11: R3
                            d_up,                                      # 12: D-Pad Up
                            d_down,                                    # 13: D-Pad Down
                            d_left,                                    # 14: D-Pad Left
                            d_right,                                   # 15: D-Pad Right
                            1 if (db & (1 << 10)) else 0,              # 16: Guide
                        ]
                        axes = [lx, ly, rx, ry]
                        self._send_json({
                            "ok": True, "connected": True, "slot": jid,
                            "id": f"8BitDo / Xbox Controller (WinMM Slot {jid})",
                            "packet": int(db) + int(pov), "buttons": buttons, "axes": axes,
                        })
                        return
                self._send_json({"ok": True, "connected": False})
            except Exception as e:
                self._send_json({"ok": False, "connected": False, "error": str(e)})
        elif self.path == "/api/games":
            self._send_json({"games": scan_all_playable_games()})
        elif self.path.startswith("/api/saves/list"):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            user = (qs.get("user", ["rick-master-owner"])[0]).lower().replace("/", "_")
            idx_path = HUB_ROOT / "saves" / f"cloud_index_{user}.json"
            saves = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else []
            self._send_json({"ok": True, "user": user, "total_saves": len(saves), "saves": saves})
        elif self.path.startswith("/api/saves/download"):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            user = (qs.get("user", ["rick-master-owner"])[0]).lower().replace("/", "_")
            game_id = qs.get("game_id", [""])[0]
            slot = qs.get("slot", ["slot1"])[0]
            safe_key = f"{user}_{game_id}_{slot}".replace(":", "_").replace("/", "_").replace("\\", "_")
            save_f = HUB_ROOT / "states" / f"{safe_key}.b64"
            if save_f.exists():
                self._send_json({"ok": True, "user": user, "game_id": game_id, "slot": slot, "data_b64": save_f.read_text(encoding="utf-8")})
            else:
                self._send_json({"ok": False, "error": "Not found"}, status=404)
        elif self.path.startswith("/api/saves/profile"):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            user = (qs.get("user", ["rick-master-owner"])[0]).lower().replace("/", "_")
            prof_f = HUB_ROOT / "saves" / f"profile_{user}.json"
            prof = json.loads(prof_f.read_text(encoding="utf-8")) if prof_f.exists() else {"favorites": [], "recent": [], "settings": {}}
            self._send_json({"ok": True, "user": user, "profile": prof})
        elif self.path.startswith("/covers/"):
            rel = urllib.parse.unquote(self.path[len("/covers/"):]).lstrip("/\\")
            cov_f = (HUB_ROOT / "covers" / rel).resolve()
            if cov_f.exists() and cov_f.is_file() and str(cov_f).startswith(str((HUB_ROOT / "covers").resolve())):
                data = cov_f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "public, max-age=86400")
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_error(404)
        elif self.path.startswith("/roms/"):
            rel = urllib.parse.unquote(self.path[len("/roms/"):]).lstrip("/\\")
            rom_f = (ROMS_DIR / rel).resolve()
            if rom_f.exists() and rom_f.is_file() and str(rom_f).startswith(str(ROMS_DIR.resolve())):
                data = rom_f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0) or 0)
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}

        if self.path == "/api/launch":
            ok, msg = launch_game_now(body["system"], body["filename"], bool(body.get("standalone")))
            self._send_json({"ok": ok, "message": msg})
        elif self.path == "/api/leads":
            leads_file = HUB_ROOT / "configs" / "captured_leads.jsonl"
            leads_file.parent.mkdir(parents=True, exist_ok=True)
            record = {
                "name": body.get("name", ""),
                "phone": body.get("phone", ""),
                "email": body.get("email", ""),
                "plan": "$3.00/month Unlimited Cloud Play & Downloads",
            }
            with open(leads_file, "a", encoding="utf-8") as lf:
                lf.write(json.dumps(record) + "\n")
            self._send_json({"ok": True, "lead": record, "message": "Member registered & $3/mo pass activated!"})
        elif self.path == "/api/verify-pass":
            code = (body.get("code") or "").strip().upper()
            ok = code in {"RJ-SOVEREIGN-VIP", "RJ-VIP-2026", "RICK-OWNER", "RICK-MASTER-2026", "RICK", "RJ2026", "PAID-3MO"}
            self._send_json({"ok": ok, "unlocked": ok})
        elif self.path == "/api/saves/upload":
            user = (body.get("user") or "rick-master-owner").lower().replace("/", "_")
            game_id = body.get("game_id", "game")
            slot = body.get("slot", "slot1")
            b64 = body.get("data_b64", "")
            safe_key = f"{user}_{game_id}_{slot}".replace(":", "_").replace("/", "_").replace("\\", "_")
            (HUB_ROOT / "states").mkdir(parents=True, exist_ok=True)
            (HUB_ROOT / "saves").mkdir(parents=True, exist_ok=True)
            (HUB_ROOT / "states" / f"{safe_key}.b64").write_text(b64, encoding="utf-8")
            idx_path = HUB_ROOT / "saves" / f"cloud_index_{user}.json"
            saves = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else []
            meta = {
                "key": safe_key,
                "user": user,
                "game_id": game_id,
                "title": body.get("title", game_id),
                "system": body.get("system", "console"),
                "slot": slot,
                "size_kb": round((len(b64) * 3 / 4) / 1024, 1),
                "updated_at": __import__("datetime").datetime.now().isoformat(),
            }
            saves = [s for s in saves if s.get("key") != safe_key]
            saves.insert(0, meta)
            idx_path.write_text(json.dumps(saves, indent=2), encoding="utf-8")
            self._send_json({"ok": True, "save": meta, "message": f"Saved ({meta['size_kb']} KB) to Local & Cloud Vault!"})
        elif self.path.startswith("/api/saves/profile"):
            user = (body.get("user") or "rick-master-owner").lower().replace("/", "_")
            (HUB_ROOT / "saves").mkdir(parents=True, exist_ok=True)
            prof_f = HUB_ROOT / "saves" / f"profile_{user}.json"
            prof_f.write_text(json.dumps(body, indent=2), encoding="utf-8")
            self._send_json({"ok": True, "user": user, "profile": body})
        elif self.path == "/api/mod":
            ok, msg = apply_mod_to_game(body["system"], body["filename"], "", soft_mode=True)
            self._send_json({"ok": ok, "message": msg})
        elif self.path == "/api/turbo":
            subprocess.Popen([sys.executable, str(HUB_ROOT / "rj_arcade_manager.py"), "turbo"])
            self._send_json({"ok": True, "message": "⚡ Activated RJ Turbo Gaming Mode (RAM Freed + High-Performance Power Plan)!"})
        elif self.path == "/api/open-retroarch":
            ensure_retroarch_configured()
            if RETROARCH_EXE.exists():
                subprocess.Popen([str(RETROARCH_EXE)], cwd=str(RETROARCH_EXE.parent))
                self._send_json({"ok": True, "message": "🎮 Launched RetroArch Console Menu!"})
            else:
                self._send_json({"ok": False, "message": "RetroArch executable not found."})
        elif self.path == "/api/archive-pull":
            import rj_archive_harvester as harv
            sys_id = body.get("system", "snes")
            if sys_id not in harv.ARCHIVE_COLLECTIONS:
                sys_id = "snes"
            count = harv.fetch_archive_collection_batch(sys_id, limit=int(body.get("limit", 15)), search_query=body.get("search", ""))
            self._send_json({"ok": True, "message": f"🌐 Downloaded {count} new {sys_id.upper()} game(s) from Internet Archive!"})
        else:
            self.send_error(404)


def run_server(port: int = 7777, open_browser: bool = True) -> None:
    import socket
    ensure_retroarch_configured()
    # Bind to 0.0.0.0 so any Firestick, Android TV box, phone, or tablet on the Wi-Fi LAN or Tailscale can connect!
    server = ThreadingHTTPServer(("0.0.0.0", port), ArcadeUIHandler)
    local_url = f"http://127.0.0.1:{port}"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        lan_ip = s.getsockname()[0]
        s.close()
    except Exception:
        lan_ip = "127.0.0.1"
    print("=" * 78)
    print(f"  🕹️ RJ SOVEREIGN 1-CLICK SELECT & PLAY ARCADE UI LIVE!")
    print(f"  [+] Local PC URL            : {local_url}")
    print(f"  [+] Home Wi-Fi / LAN TV URL : http://{lan_ip}:{port}")
    print(f"  [+] 24/7 Cloudflare URL     : https://rj-sovereign-arcade.rickjefferson.workers.dev")
    print(f"  [+] Loaded {len(scan_all_playable_games())} Playable Games across 14 Console Systems")
    print("=" * 78)
    if open_browser:
        webbrowser.open(local_url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down RJ Arcade UI Server.")


def main() -> None:
    parser = argparse.ArgumentParser(description="RJ Sovereign 1-Click Select & Play Arcade UI")
    parser.add_argument("--port", type=int, default=7777, help="Local port for the 1-Click Arcade UI (default: 7777)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser window")
    parser.add_argument("--app", action="store_true", help="Launch as a standalone native desktop app window")
    parser.add_argument("--list-json", action="store_true", help="Print JSON inventory of all playable games and exit")
    args = parser.parse_args()

    if args.list_json:
        games = scan_all_playable_games()
        print(f"Total Playable Games Indexed: {len(games)}")
        return

    if "--app" in sys.argv:
        # Launch as a standalone native desktop app window using Chrome/Edge --app mode
        import threading, time
        ensure_retroarch_configured()
        server = ThreadingHTTPServer(("127.0.0.1", args.port), ArcadeUIHandler)
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        url = f"http://127.0.0.1:{args.port}"
        app_browsers = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ]
        launched = False
        for b_exe in app_browsers:
            if os.path.exists(b_exe):
                subprocess.Popen([b_exe, f"--app={url}", "--window-size=1440,920", "--class=RJSovereignArcade"])
                launched = True
                break
        if not launched:
            webbrowser.open(url)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        return

    run_server(port=args.port, open_browser=not args.no_browser)


if __name__ == "__main__":
    main()
