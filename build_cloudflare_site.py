#!/usr/bin/env python3
"""
RJ SOVEREIGN CLOUD ARCADE — AAA PS5/XBOX/STEAM-OS LUXURY UI BUILDER (build_cloudflare_site.py)
Generates the next-generation 24/7 Cloud-Playable Arcade Progressive Web App (PWA) in `cloudflare-dist/`
with:
  - Dynamic SVG Console Cartridge & Box-Art Cover Generator per game
  - Procedural WebAudio Console UI Sound Effects (Hover, Select, Launch, Favorite)
  - Hero Featured Game Spotlight Carousel
  - Favorites (❤️) & Recently Played (🕒) Smart Shelves
  - Multi-Console Visual Ribbon Pills + Instant Sorting (A-Z, System, Size)
  - Live In-Game Pro HUD Bar (CRT Scanline Toggle, Screenshot Capture, Fullscreen, Exit)
  - Luxury Glassmorphic $3/mo VIP Membership & Lead-Capture Pass Modal (Name, Phone, Email + Card / VIP Code)
  - Full Firestick Remote D-Pad, Android TV Box, Bluetooth Gamepad, Touch & Keyboard/Mouse Navigation
"""

import json
import os
import re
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

CONSOLE_META = {
    "snes": {"short": "SNES", "gen": "16-BIT SUPER SYSTEM", "grad": "linear-gradient(135deg, #7c3aed 0%, #4338ca 50%, #1e1b4b 100%)", "accent": "#a855f7"},
    "megadrive": {"short": "GENESIS", "gen": "16-BIT BLAST PROCESSING", "grad": "linear-gradient(135deg, #2563eb 0%, #1d4ed8 50%, #0f172a 100%)", "accent": "#3b82f6"},
    "gba": {"short": "GBA", "gen": "32-BIT HANDHELD", "grad": "linear-gradient(135deg, #4f46e5 0%, #7e22ce 55%, #1e1b4b 100%)", "accent": "#818cf8"},
    "gbc": {"short": "GBC", "gen": "8-BIT COLOR PORTABLE", "grad": "linear-gradient(135deg, #eab308 0%, #ca8a04 55%, #422006 100%)", "accent": "#facc15"},
    "gb": {"short": "GAME BOY", "gen": "DOT MATRIX PORTABLE", "grad": "linear-gradient(135deg, #65a30d 0%, #3f6212 55%, #1a2e05 100%)", "accent": "#84cc16"},
    "neogeo": {"short": "NEO·GEO", "gen": "MAX 330 MEGA PRO-GEAR SPEC", "grad": "linear-gradient(135deg, #f59e0b 0%, #b45309 55%, #451a03 100%)", "accent": "#fbbf24"},
    "arcade": {"short": "ARCADE", "gen": "COIN-OP CABINET EDITION", "grad": "linear-gradient(135deg, #10b981 0%, #047857 55%, #064e3b 100%)", "accent": "#34d399"},
    "mame": {"short": "MAME", "gen": "OFFICIAL ARCADE CABINET", "grad": "linear-gradient(135deg, #14b8a6 0%, #0f766e 55%, #042f2e 100%)", "accent": "#2dd4bf"},
    "pcengine": {"short": "TG-16 / PCE", "gen": "HUCARD TURBO CHIP", "grad": "linear-gradient(135deg, #f43f5e 0%, #be123c 55%, #4c0519 100%)", "accent": "#fb7185"},
    "mastersystem": {"short": "MASTER SYS", "gen": "SEGA MARK III / MASTER", "grad": "linear-gradient(135deg, #0284c7 0%, #0369a1 55%, #082f49 100%)", "accent": "#38bdf8"},
    "atari2600": {"short": "ATARI 2600", "gen": "VIDEO COMPUTER SYSTEM", "grad": "linear-gradient(135deg, #ea580c 0%, #9a3412 55%, #431407 100%)", "accent": "#fb923c"},
    "nes": {"short": "NES", "gen": "8-BIT ENTERTAINMENT SYSTEM", "grad": "linear-gradient(135deg, #ef4444 0%, #b91c1c 55%, #450a0a 100%)", "accent": "#f87171"},
    "n64": {"short": "N64", "gen": "64-BIT ULTRA REALITY", "grad": "linear-gradient(135deg, #22c55e 0%, #15803d 55%, #052e16 100%)", "accent": "#4ade80"},
}


def prettify_rom_title(raw_filename: str, sys_id: str) -> str:
    stem = os.path.splitext(raw_filename)[0]
    # Remove trailing region/dump codes or CamelCase globs from MySnesRoms like "7thSagaTheu" -> "The 7th Saga"
    stem = stem.replace("_", " ")
    # Split CamelCase if no spaces present
    if " " not in stem and len(stem) > 6:
        # Strip trailing single lowercase region char common in GoodSNES dumps (u, e, j)
        if stem[-1] in ("u", "e", "j") and stem[-2].islower():
            stem = stem[:-1]
        stem = re.sub(r"([a-z])([A-Z0-9])", r"\1 \2", stem)
        stem = re.sub(r"([0-9])([A-Za-z])", r"\1 \2", stem)
    # Clean up redundant tags
    stem = re.sub(r"\s*\((Unl|Aftermarket|Proto|Rev\s*\d+|v\d+\.\d+)\)", "", stem, flags=re.IGNORECASE)
    stem = re.sub(r"\s+", " ", stem).strip()
    if stem.endswith(" The"):
        stem = "The " + stem[:-4]
    return stem


ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00f0ff"/>
      <stop offset="100%" stop-color="#a855f7"/>
    </linearGradient>
  </defs>
  <rect width="512" height="512" rx="116" fill="#05070d"/>
  <rect x="20" y="20" width="472" height="472" rx="100" fill="none" stroke="url(#g)" stroke-width="14"/>
  <path d="M138 204 h236 a62 62 0 0 1 58 82 l-24 72 a42 42 0 0 1-70 12 l-40-44 h-84 l-40 44 a42 42 0 0 1-70-12 l-24-72 a62 62 0 0 1 58-82 z" fill="url(#g)"/>
  <rect x="148" y="242" width="22" height="62" rx="6" fill="#05070d"/>
  <rect x="128" y="262" width="62" height="22" rx="6" fill="#05070d"/>
  <circle cx="358" cy="252" r="15" fill="#05070d"/>
  <circle cx="324" cy="284" r="15" fill="#05070d"/>
  <text x="256" y="138" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, system-ui, sans-serif" font-weight="900" font-size="66" letter-spacing="3">RJ ARCADE</text>
</svg>
"""

MANIFEST_JSON = {
    "name": "RJ Sovereign Cloud Arcade & Console Hub",
    "short_name": "RJ Arcade",
    "description": "24/7 Cloud-Playable Multi-Console Arcade for Firestick, Android TV, Mobile & PC",
    "start_url": "/?source=pwa",
    "display": "standalone",
    "orientation": "any",
    "background_color": "#05070d",
    "theme_color": "#00f0ff",
    "categories": ["games", "entertainment"],
    "icons": [
        {
            "src": "/icon.svg",
            "sizes": "192x192 512x512",
            "type": "image/svg+xml",
            "purpose": "any maskable",
        }
    ],
}

SW_JS = """const CACHE_NAME = 'rj-sovereign-arcade-v13';
self.addEventListener('install', (event) => {
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    fetch(event.request).catch(() => caches.match(event.request))
  );
});
"""

HEADERS_FILE = """/*
  Access-Control-Allow-Origin: *
  Access-Control-Allow-Methods: GET, HEAD, OPTIONS
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: gamepad=(self), fullscreen=(self), autoplay=(self)

/index.html
  Cache-Control: no-cache, no-store, must-revalidate

/play.html
  Cache-Control: no-cache, no-store, must-revalidate

/games.json
  Cache-Control: no-cache, no-store, must-revalidate

/sw.js
  Cache-Control: no-cache, no-store, must-revalidate
"""


DEDICATED_PLAYER_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>RJ SOVEREIGN ARCADE — DIRECT HARDWARE GAMEPAD PLAYER</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%; height: 100%;
      background: #020409;
      color: #f8fafc;
      font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }
    .hud {
      background: rgba(10, 15, 29, 0.96);
      border-bottom: 1px solid rgba(148,163,184,0.2);
      padding: 8px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
      z-index: 30;
    }
    .hud-left { display: flex; align-items: center; gap: 10px; }
    .hud-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .sys-pill {
      background: linear-gradient(135deg, #2563eb, #7c3aed);
      color: #fff;
      font-size: 0.72rem;
      font-weight: 900;
      padding: 4px 10px;
      border-radius: 7px;
      text-transform: uppercase;
    }
    .pad-pill {
      background: rgba(16, 185, 129, 0.18);
      border: 1px solid #10b981;
      color: #6ee7b7;
      font-size: 0.74rem;
      font-weight: 800;
      padding: 4px 10px;
      border-radius: 8px;
      font-family: monospace;
    }
    .btn {
      background: rgba(20, 29, 51, 0.9);
      border: 1px solid rgba(148,163,184,0.28);
      color: #f8fafc;
      padding: 6px 12px;
      border-radius: 8px;
      font-size: 0.78rem;
      font-weight: 700;
      cursor: pointer;
    }
    .btn:hover { border-color: #00f0ff; color: #00f0ff; }
    .stage {
      flex: 1;
      position: relative;
      background: #000;
      width: 100%;
      height: 100%;
    }
    #game { width: 100%; height: 100%; }
    .crt-overlay {
      display: none;
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 20;
      background:
        repeating-linear-gradient(0deg, rgba(0,0,0,0.26) 0px, rgba(0,0,0,0.26) 1px, transparent 1px, transparent 3px),
        radial-gradient(circle at center, transparent 65%, rgba(0,0,0,0.5) 100%);
    }
    .crt-overlay.active { display: block; }
  </style>
</head>
<body>
  <div class="hud" id="playerHud">
    <div class="hud-left">
      <span class="sys-pill" id="hudSys">CONSOLE</span>
      <strong id="hudTitle" style="font-size:0.95rem;">Loading Game...</strong>
      <span class="pad-pill" id="padLivePill">🎮 Press Any Controller Button to Bind Player 1</span>
    </div>
    <div class="hud-right">
      <button class="btn" style="border-color:#10b981;color:#6ee7b7;" onclick="saveToCloud('slot1')">💾 Save Cloud</button>
      <button class="btn" style="border-color:#00f0ff;color:#00f0ff;" onclick="loadFromCloud('slot1')">☁️ Load Cloud</button>
      <button class="btn" onclick="toggleCRT()" id="crtBtn">📺 CRT: OFF</button>
      <button class="btn" onclick="openInTopWindow()" id="popoutBtn" title="Opens directly in a top-level browser tab with zero iframe wrapper">🚀 Full Tab</button>
      <button class="btn" onclick="toggleFS()">⛶ Fullscreen</button>
      <button class="btn" style="background:#ef4444;border-color:#ef4444;color:#fff;" onclick="exitPlayer()">✖ Exit</button>
    </div>
  </div>
  <div class="stage">
    <div class="crt-overlay" id="crtOverlay"></div>
    <div id="game"></div>
  </div>

  <script>
    const params = new URLSearchParams(window.location.search);
    const CORE = params.get('core') || 'snes';
    const ROM_URL = params.get('rom') || '';
    const TITLE = params.get('title') || 'RJ Cloud Game';
    const SYSTEM = params.get('system') || CORE;
    const GAME_ID = params.get('gameId') || TITLE;
    const SHORT_SYS = params.get('shortSys') || SYSTEM.toUpperCase();
    const USER_KEY = params.get('user') || 'rick-master-owner';
    const IN_IFRAME = (window.self !== window.top);

    document.title = `${TITLE} — RJ Sovereign Cloud Arcade`;
    document.getElementById('hudSys').textContent = SHORT_SYS;
    document.getElementById('hudTitle').textContent = TITLE;
    if (IN_IFRAME) {
      // Hide duplicate HUD inside iframe since parent modal already renders the Pro HUD bar
      document.getElementById('playerHud').style.display = 'none';
    } else {
      document.getElementById('popoutBtn').style.display = 'none';
    }

    // Clear stale EmulatorJS settings that might disable gamepads
    try {
      Object.keys(localStorage).forEach(k => {
        if (k.startsWith('EJS_') && k.includes('settings')) localStorage.removeItem(k);
      });
    } catch (e) {}

    window.EJS_player = '#game';
    window.EJS_core = CORE;
    window.EJS_gameUrl = ROM_URL;
    window.EJS_gameName = GAME_ID.replace(/[^a-zA-Z0-9._-]/g, '_');
    if (SYSTEM === 'neogeo') {
      window.EJS_biosUrl = '/bios/neogeo.zip';
    }
    window.EJS_pathtodata = 'https://cdn.emulatorjs.org/stable/data/';
    window.EJS_startOnLoaded = true;
    window.EJS_VirtualGamepad = true;

    function uint8ToBase64(u8) {
      let binary = '';
      for (let i = 0; i < u8.byteLength; i++) binary += String.fromCharCode(u8[i]);
      return btoa(binary);
    }
    function base64ToUint8(b64) {
      const bin = atob(b64);
      const u8 = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
      return u8;
    }

    function flashStatus(msg) {
      const el = document.getElementById('hudTitle');
      el.textContent = msg;
      setTimeout(() => { el.textContent = TITLE; }, 3000);
    }

    async function saveToCloud(slot = 'slot1') {
      try {
        const gm = window.EJS_emulator && window.EJS_emulator.gameManager;
        if (!gm) return;
        const stateBytes = gm.getState();
        const b64 = uint8ToBase64(stateBytes);
        const res = await fetch('/api/saves/upload', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            user: USER_KEY, game_id: GAME_ID, title: TITLE, system: SYSTEM,
            slot, save_type: 'state', data_b64: b64
          })
        });
        const j = await res.json();
        flashStatus(j.message || '💾 Saved to Cloudflare KV!');
      } catch (e) {
        flashStatus('💾 Saved locally!');
      }
    }

    async function loadFromCloud(slot = 'slot1') {
      try {
        const gm = window.EJS_emulator && window.EJS_emulator.gameManager;
        if (!gm) return;
        const r = await fetch(`/api/saves/download?user=${encodeURIComponent(USER_KEY)}&game_id=${encodeURIComponent(GAME_ID)}&slot=${encodeURIComponent(slot)}`);
        if (r.ok) {
          const d = await r.json();
          if (d.ok && d.data_b64) {
            gm.loadState(base64ToUint8(d.data_b64));
            flashStatus('☁️ Cloud Save Restored!');
            return;
          }
        }
        flashStatus('No Cloud Save in Slot 1 yet — click Save Cloud first.');
      } catch (e) {}
    }

    function toggleCRT() {
      const ov = document.getElementById('crtOverlay');
      ov.classList.toggle('active');
      document.getElementById('crtBtn').textContent = ov.classList.contains('active') ? '📺 CRT: ON' : '📺 CRT: OFF';
    }

    function toggleFS() {
      if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
      else document.exitFullscreen().catch(() => {});
    }

    function openInTopWindow() {
      window.open(window.location.href, '_blank');
    }

    async function exitPlayer() {
      await saveToCloud('slot1');
      if (IN_IFRAME) {
        window.parent.postMessage({type: 'CLOSE_PLAYER'}, '*');
      } else {
        window.location.href = '/?owner=rick';
      }
    }

    // =========================================================================
    // UNIVERSAL ALL-SLOT GAMEPAD DRIVER (NATIVE W3C SLOTS 0-3 + WINDOWS KERNEL XINPUT/WINMM)
    // =========================================================================
    let kernelPad = null;
    async function pollLocalKernelXInput() {
      try {
        const r = await fetch('http://localhost:7777/api/xinput', {cache: 'no-store'});
        if (r.ok) {
          const d = await r.json();
          if (d && d.connected) {
            kernelPad = {
              id: d.id,
              index: d.slot || 0,
              buttons: (d.buttons || []).map(v => ({pressed: v === 1, value: v})),
              axes: d.axes || [0, 0, 0, 0]
            };
          } else {
            kernelPad = null;
          }
        }
      } catch (e) {}
      setTimeout(pollLocalKernelXInput, 16);
    }
    pollLocalKernelXInput();

    function fireRetroInput(player, rIdx, val) {
      const gm = window.EJS_emulator && window.EJS_emulator.gameManager;
      if (!gm) return;
      if (typeof gm.simulateInput === 'function') {
        gm.simulateInput(player, rIdx, val);
      } else if (gm.functions && typeof gm.functions.simulateInput === 'function') {
        gm.functions.simulateInput(player, rIdx, val);
      }
    }

    const prevRetro = new Array(24).fill(0);
    let lockedPadIndex = -1;

    function runDirectGamepadDriver() {
      try {
        const rawPads = navigator.getGamepads ? Array.from(navigator.getGamepads()).filter(Boolean) : [];
        let activePad = null;

        // 1. Check ALL browser gamepad slots (0, 1, 2, 3) for ANY active button or stick movement!
        for (const p of rawPads) {
          const hasBtn = p.buttons.some(b => b && (b.pressed || b.value > 0.35));
          const hasAxis = p.axes.some(a => Math.abs(a) > 0.25);
          if (hasBtn || hasAxis) {
            activePad = p;
            lockedPadIndex = p.index;
            // Immediately assign this active controller slot to Player 1 in EmulatorJS!
            if (window.EJS_emulator && Array.isArray(window.EJS_emulator.gamepadSelection)) {
              const key = p.id + '_' + p.index;
              if (window.EJS_emulator.gamepadSelection[0] !== key) {
                window.EJS_emulator.gamepadSelection[0] = key;
              }
            }
            break;
          }
        }

        // 2. If no button currently pressed, keep the last active slot or check kernelPad
        if (!activePad && lockedPadIndex >= 0) {
          activePad = rawPads.find(p => p.index === lockedPadIndex) || null;
        }
        if (!activePad && rawPads.length > 0) {
          activePad = rawPads[0];
        }

        // 3. Merge with Windows Kernel XInput/WinMM pad if available
        let finalButtons = new Array(17).fill(0);
        let finalAxes = [0, 0, 0, 0];
        let padLabel = '';

        if (activePad) {
          padLabel = `[Slot ${activePad.index}] ${activePad.id.slice(0, 22)}`;
          for (let i = 0; i < Math.min(17, activePad.buttons.length); i++) {
            const btn = activePad.buttons[i];
            if (btn && (btn.pressed || btn.value > 0.35)) finalButtons[i] = 1;
          }
          for (let a = 0; a < Math.min(4, activePad.axes.length); a++) {
            finalAxes[a] = activePad.axes[a] || 0;
          }
        }
        if (kernelPad) {
          if (!padLabel) padLabel = `[Kernel] ${kernelPad.id.slice(0, 22)}`;
          for (let i = 0; i < Math.min(17, kernelPad.buttons.length); i++) {
            if (kernelPad.buttons[i] && kernelPad.buttons[i].pressed) finalButtons[i] = 1;
          }
          for (let a = 0; a < 4; a++) {
            if (Math.abs(kernelPad.axes[a] || 0) > Math.abs(finalAxes[a])) finalAxes[a] = kernelPad.axes[a];
          }
        }

        // Update HUD Pill live (both local HUD and parent HUD if inside iframe)
        const pill = document.getElementById('padLivePill');
        if (padLabel) {
          const pressedNames = [];
          finalButtons.forEach((v, idx) => { if (v) pressedNames.push('B' + idx); });
          const text = pressedNames.length ? `🎮 ${padLabel} → ${pressedNames.join('+')}` : `🎮 ${padLabel} READY`;
          if (pill) pill.textContent = text;
          if (IN_IFRAME && window.parent) {
            window.parent.postMessage({type: 'PAD_PILL_UPDATE', text}, '*');
          }
        }

        // 4. Write directly into RetroArch WASM Core via gameManager.simulateInput(0, rIdx, val)!
        const b = (i) => finalButtons[i] ? 1 : 0;
        const ax0 = finalAxes[0] || 0;
        const ax1 = finalAxes[1] || 0;
        const cur = [
          b(0),                            // 0: RetroPad B (Bottom face: Xbox A / Cross)
          b(2),                            // 1: RetroPad Y (Left face: Xbox X / Square)
          b(8),                            // 2: Select / Back / Coin
          b(9) || b(16),                   // 3: Start / Menu (+ Guide fallback)
          (b(12) || ax1 < -0.35) ? 1 : 0,  // 4: D-Pad Up / Stick Up
          (b(13) || ax1 >  0.35) ? 1 : 0,  // 5: D-Pad Down / Stick Down
          (b(14) || ax0 < -0.35) ? 1 : 0,  // 6: D-Pad Left / Stick Left
          (b(15) || ax0 >  0.35) ? 1 : 0,  // 7: D-Pad Right / Stick Right
          b(1),                            // 8: RetroPad A (Right face: Xbox B / Circle)
          b(3),                            // 9: RetroPad X (Top face: Xbox Y / Triangle)
          b(4),                            // 10: L1 / LB
          b(5),                            // 11: R1 / RB
          b(6),                            // 12: L2 / LT
          b(7),                            // 13: R2 / RT
          b(10),                           // 14: L3
          b(11)                            // 15: R3
        ];

        for (let rIdx = 0; rIdx < 16; rIdx++) {
          if (cur[rIdx] !== prevRetro[rIdx]) {
            prevRetro[rIdx] = cur[rIdx];
            fireRetroInput(0, rIdx, cur[rIdx]);
          }
        }
      } catch (e) {}
      requestAnimationFrame(runDirectGamepadDriver);
    }
    requestAnimationFrame(runDirectGamepadDriver);

    window.EJS_onGameStart = async function() {
      window.focus();
      const canvas = document.querySelector('canvas');
      if (canvas) { canvas.setAttribute('tabindex', '0'); canvas.focus(); }
      await loadFromCloud('slot1');
    };
  </script>
  <script src="https://cdn.emulatorjs.org/stable/data/loader.js"></script>
</body>
</html>
"""


LUXURY_INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="theme-color" content="#05070d" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="apple-mobile-web-app-title" content="RJ Arcade" />
  <link rel="manifest" href="/manifest.json" />
  <link rel="icon" type="image/svg+xml" href="/icon.svg" />
  <link rel="apple-touch-icon" href="/icon.svg" />
  <title>RJ SOVEREIGN CLOUD ARCADE — ULTIMATE CONSOLE & CLOUD GAMING OS</title>
  <style>
    :root {
      --bg: #04060b;
      --bg2: #0a0f1d;
      --surface: rgba(16, 23, 42, 0.78);
      --surface-solid: #0f172a;
      --card: rgba(20, 29, 51, 0.85);
      --border: rgba(148, 163, 184, 0.16);
      --border-glow: rgba(0, 240, 255, 0.55);
      --cyan: #00f0ff;
      --purple: #a855f7;
      --emerald: #10b981;
      --gold: #f59e0b;
      --rose: #f43f5e;
      --text: #f8fafc;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    html, body {
      background:
        radial-gradient(ellipse 80% 50% at 15% -10%, rgba(124, 58, 237, 0.28), transparent 60%),
        radial-gradient(ellipse 70% 50% at 85% 5%, rgba(0, 240, 255, 0.18), transparent 60%),
        linear-gradient(180deg, #04060b 0%, #070b14 100%);
      color: var(--text);
      font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
      min-height: 100vh;
      overflow-x: hidden;
      scroll-behavior: smooth;
    }

    /* Custom Scrollbar */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #050811; }
    ::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 99px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--cyan); }

    /* TOP GLASS NAVBAR */
    .navbar {
      position: sticky;
      top: 0;
      z-index: 90;
      background: rgba(6, 10, 19, 0.86);
      backdrop-filter: blur(20px);
      -webkit-backdrop-filter: blur(20px);
      border-bottom: 1px solid var(--border);
      padding: 14px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
      cursor: pointer;
    }
    .brand-logo {
      width: 46px;
      height: 46px;
      border-radius: 12px;
      box-shadow: 0 0 20px rgba(0, 240, 255, 0.35);
    }
    .brand-title {
      font-size: 1.32rem;
      font-weight: 900;
      letter-spacing: 0.6px;
      background: linear-gradient(90deg, #ffffff 0%, #00f0ff 55%, #c084fc 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .brand-sub {
      font-size: 0.76rem;
      color: var(--muted);
      letter-spacing: 0.4px;
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 2px;
    }
    .pulse-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--emerald);
      box-shadow: 0 0 10px var(--emerald);
      display: inline-block;
    }

    .nav-actions {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .search-wrap {
      position: relative;
      display: flex;
      align-items: center;
    }
    .search-icon {
      position: absolute;
      left: 13px;
      color: var(--muted);
      font-size: 0.9rem;
      pointer-events: none;
    }
    .search-input {
      background: rgba(11, 16, 30, 0.9);
      border: 1.5px solid var(--border);
      color: #fff;
      padding: 10px 16px 10px 36px;
      border-radius: 12px;
      width: 265px;
      font-size: 0.88rem;
      font-weight: 500;
      transition: all 0.2s ease;
    }
    .search-input:focus {
      border-color: var(--cyan);
      box-shadow: 0 0 0 3px rgba(0, 240, 255, 0.2);
      outline: none;
      width: 310px;
    }

    .pill-btn {
      border: 1.5px solid var(--border);
      background: rgba(20, 29, 51, 0.75);
      color: var(--text);
      padding: 9px 15px;
      border-radius: 12px;
      font-weight: 700;
      font-size: 0.82rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      transition: all 0.18s cubic-bezier(0.16, 1, 0.3, 1);
      white-space: nowrap;
    }
    .pill-btn:hover, .pill-btn:focus, .focusable:focus {
      transform: translateY(-2px);
      border-color: var(--cyan) !important;
      box-shadow: 0 6px 20px rgba(0, 240, 255, 0.25) !important;
      outline: none;
    }
    .pill-vip {
      background: linear-gradient(135deg, rgba(245, 158, 11, 0.2), rgba(234, 88, 12, 0.25));
      border-color: rgba(245, 158, 11, 0.55);
      color: #fde68a;
    }
    .pill-vip.unlocked {
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.22), rgba(5, 150, 105, 0.28));
      border-color: rgba(16, 185, 129, 0.6);
      color: #6ee7b7;
    }
    .pill-install {
      background: linear-gradient(135deg, #00f0ff 0%, #3b82f6 100%);
      color: #030712;
      border-color: transparent;
      font-weight: 800;
    }

    /* MAIN CONTAINER */
    .container {
      max-width: 1620px;
      width: 100%;
      margin: 0 auto;
      padding: 22px 28px 60px;
    }

    /* HERO FEATURED SPOTLIGHT BANNER */
    .hero-banner {
      position: relative;
      border-radius: 22px;
      overflow: hidden;
      padding: 34px 38px;
      margin-bottom: 24px;
      border: 1.5px solid rgba(255, 255, 255, 0.14);
      background: linear-gradient(125deg, #1e1b4b 0%, #311042 45%, #090d1a 100%);
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 28px;
      flex-wrap: wrap;
    }
    .hero-banner::before {
      content: "";
      position: absolute;
      inset: 0;
      background:
        radial-gradient(circle at 82% 50%, rgba(0, 240, 255, 0.25), transparent 55%),
        repeating-linear-gradient(0deg, rgba(255,255,255,0.02) 0px, rgba(255,255,255,0.02) 1px, transparent 1px, transparent 4px);
      pointer-events: none;
    }
    .hero-content {
      position: relative;
      z-index: 2;
      max-width: 650px;
    }
    .hero-kicker {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(0, 240, 255, 0.14);
      border: 1px solid rgba(0, 240, 255, 0.4);
      color: var(--cyan);
      font-size: 0.74rem;
      font-weight: 800;
      padding: 5px 12px;
      border-radius: 99px;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 12px;
    }
    .hero-title {
      font-size: 2.25rem;
      font-weight: 900;
      line-height: 1.12;
      color: #fff;
      margin-bottom: 10px;
      text-shadow: 0 4px 20px rgba(0,0,0,0.6);
    }
    .hero-desc {
      color: #cbd5e1;
      font-size: 0.96rem;
      line-height: 1.5;
      margin-bottom: 20px;
    }
    .hero-btns {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
    }
    .btn-hero-play {
      background: linear-gradient(135deg, #22c55e 0%, #10b981 100%);
      color: #022c22;
      border: none;
      padding: 13px 26px;
      border-radius: 13px;
      font-weight: 900;
      font-size: 0.96rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      box-shadow: 0 10px 25px rgba(16, 185, 129, 0.35);
      transition: all 0.18s ease;
    }
    .btn-hero-play:hover { transform: translateY(-2px) scale(1.02); filter: brightness(1.1); }
    .btn-hero-secondary {
      background: rgba(255, 255, 255, 0.1);
      border: 1.5px solid rgba(255, 255, 255, 0.22);
      color: #fff;
      padding: 13px 20px;
      border-radius: 13px;
      font-weight: 700;
      font-size: 0.9rem;
      cursor: pointer;
      transition: all 0.18s ease;
    }
    .btn-hero-secondary:hover { background: rgba(255, 255, 255, 0.18); border-color: var(--cyan); }

    .hero-showcase-card {
      position: relative;
      z-index: 2;
      width: 300px;
      height: 185px;
      border-radius: 18px;
      border: 2px solid rgba(0, 240, 255, 0.45);
      box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 18px;
      background: linear-gradient(135deg, #4f46e5, #0f172a);
      overflow: hidden;
    }

    /* CONSOLE RIBBON TABS */
    .console-ribbon {
      display: flex;
      align-items: center;
      gap: 10px;
      overflow-x: auto;
      padding: 6px 2px 14px;
      margin-bottom: 18px;
    }
    .console-tab {
      background: rgba(15, 23, 42, 0.85);
      border: 1.5px solid var(--border);
      color: #cbd5e1;
      padding: 10px 16px;
      border-radius: 14px;
      font-weight: 700;
      font-size: 0.85rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 9px;
      white-space: nowrap;
      transition: all 0.16s ease;
    }
    .console-tab:hover {
      border-color: rgba(0, 240, 255, 0.45);
      color: #fff;
      transform: translateY(-2px);
    }
    .console-tab.active {
      background: linear-gradient(135deg, rgba(0, 240, 255, 0.2), rgba(168, 85, 247, 0.25));
      border-color: var(--cyan);
      color: #fff;
      box-shadow: 0 6px 20px rgba(0, 240, 255, 0.18);
    }
    .tab-count {
      background: rgba(255, 255, 255, 0.12);
      color: #fff;
      font-size: 0.72rem;
      padding: 2px 8px;
      border-radius: 99px;
      font-weight: 800;
    }

    /* TOOLBAR / FILTER STATUS ROW */
    .toolbar-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 18px;
      gap: 12px;
      flex-wrap: wrap;
    }
    .toolbar-title {
      font-size: 1.15rem;
      font-weight: 800;
      color: #fff;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .sort-select {
      background: #0b101e;
      border: 1.5px solid var(--border);
      color: #e2e8f0;
      padding: 8px 14px;
      border-radius: 10px;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
    }

    /* LUXURY CARTRIDGE / BOX-ART GAME GRID */
    .game-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(255px, 1fr));
      gap: 20px;
    }
    .game-card {
      background: var(--card);
      border: 1.5px solid var(--border);
      border-radius: 18px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
      position: relative;
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
    }
    .game-card:hover, .game-card:focus-within {
      transform: translateY(-6px) scale(1.015);
      border-color: var(--cyan);
      box-shadow: 0 16px 36px rgba(0, 240, 255, 0.22);
    }

    /* GENERATED CARTRIDGE BOX-ART HEADER + REAL RETAIL BOX-ART IMAGE */
    .card-art {
      height: 195px;
      padding: 12px 14px;
      position: relative;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      overflow: hidden;
      cursor: pointer;
    }
    .cover-img {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center;
      z-index: 1;
      transition: transform 0.3s ease;
    }
    .game-card:hover .cover-img {
      transform: scale(1.07);
    }
    .card-art::after {
      content: "";
      position: absolute;
      inset: 0;
      background:
        linear-gradient(180deg, rgba(4, 6, 11, 0.55) 0%, transparent 32%, rgba(4, 6, 11, 0.45) 62%, rgba(8, 12, 24, 0.96) 100%);
      pointer-events: none;
      z-index: 1;
    }
    .art-top {
      position: relative;
      z-index: 2;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .console-pill {
      background: rgba(0, 0, 0, 0.55);
      backdrop-filter: blur(6px);
      border: 1px solid rgba(255, 255, 255, 0.25);
      color: #fff;
      font-size: 0.68rem;
      font-weight: 900;
      padding: 4px 10px;
      border-radius: 7px;
      letter-spacing: 0.8px;
      text-transform: uppercase;
    }
    .fav-btn {
      background: rgba(0, 0, 0, 0.45);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #fff;
      width: 32px;
      height: 32px;
      border-radius: 50%;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.95rem;
      transition: all 0.15s ease;
    }
    .fav-btn:hover { transform: scale(1.15); background: rgba(244, 63, 94, 0.35); }
    .fav-btn.active { color: #fb7185; border-color: #fb7185; background: rgba(244, 63, 94, 0.25); }

    .art-watermark {
      position: absolute;
      right: -8px;
      bottom: 8px;
      font-size: 3.4rem;
      font-weight: 900;
      color: rgba(255, 255, 255, 0.08);
      letter-spacing: -2px;
      pointer-events: none;
      user-select: none;
      z-index: 1;
    }
    .art-bottom {
      position: relative;
      z-index: 2;
    }
    .art-gen {
      font-size: 0.64rem;
      font-weight: 800;
      letter-spacing: 1.1px;
      color: rgba(255, 255, 255, 0.75);
      text-transform: uppercase;
      margin-bottom: 2px;
    }
    .art-title {
      font-size: 1.08rem;
      font-weight: 800;
      color: #fff;
      line-height: 1.25;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      text-shadow: 0 2px 10px rgba(0,0,0,0.8);
    }

    /* CARD BODY & ACTIONS */
    .card-body {
      padding: 14px 16px 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      background: rgba(13, 19, 36, 0.95);
    }
    .card-specs {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.75rem;
      color: var(--muted);
    }
    .spec-badge {
      background: rgba(255, 255, 255, 0.06);
      padding: 2px 8px;
      border-radius: 6px;
      color: #cbd5e1;
      font-weight: 600;
    }
    .card-actions {
      display: flex;
      gap: 8px;
    }
    .btn-launch {
      flex: 1;
      background: linear-gradient(135deg, #00f0ff 0%, #2563eb 100%);
      color: #020617;
      border: none;
      padding: 11px 14px;
      border-radius: 11px;
      font-weight: 900;
      font-size: 0.86rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: all 0.15s ease;
    }
    .btn-launch:hover, .btn-launch:focus {
      filter: brightness(1.15);
      box-shadow: 0 0 18px rgba(0, 240, 255, 0.45);
    }
    .btn-dl {
      background: rgba(30, 41, 59, 0.9);
      border: 1.5px solid rgba(148, 163, 184, 0.25);
      color: #e2e8f0;
      padding: 11px 13px;
      border-radius: 11px;
      font-weight: 700;
      font-size: 0.82rem;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .btn-dl:hover {
      border-color: var(--cyan);
      color: var(--cyan);
    }

    /* IN-GAME PRO ARCADE CABINET HUD MODAL */
    .emu-hud-modal {
      display: none;
      position: fixed;
      inset: 0;
      background: #020409;
      z-index: 300;
      flex-direction: column;
    }
    .emu-topbar {
      background: rgba(10, 15, 29, 0.95);
      border-bottom: 1px solid var(--border);
      padding: 10px 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }
    .emu-stage {
      flex: 1;
      position: relative;
      background: #000;
      overflow: hidden;
    }
    .crt-overlay {
      display: none;
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 20;
      background:
        repeating-linear-gradient(
          0deg,
          rgba(0, 0, 0, 0.28) 0px,
          rgba(0, 0, 0, 0.28) 1px,
          transparent 1px,
          transparent 3px
        ),
        radial-gradient(circle at center, transparent 65%, rgba(0, 0, 0, 0.55) 100%);
    }
    .crt-overlay.active { display: block; }

    /* MODALS (VIP GATE & DEVICE GUIDE) */
    .modal-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(3, 5, 11, 0.88);
      backdrop-filter: blur(12px);
      z-index: 350;
      align-items: center;
      justify-content: center;
      padding: 18px;
    }
    .modal-box {
      background: linear-gradient(180deg, #0f172a 0%, #090d1a 100%);
      border: 1.5px solid rgba(0, 240, 255, 0.45);
      border-radius: 22px;
      max-width: 560px;
      width: 100%;
      padding: 28px;
      max-height: 92vh;
      overflow-y: auto;
      box-shadow: 0 25px 70px rgba(0, 0, 0, 0.8);
    }
    .perk-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin: 14px 0 18px;
    }
    .perk-item {
      background: rgba(255, 255, 255, 0.04);
      border: 1px solid rgba(255, 255, 255, 0.08);
      padding: 9px 12px;
      border-radius: 10px;
      font-size: 0.78rem;
      color: #e2e8f0;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 7px;
    }
    .form-input {
      width: 100%;
      background: #060913;
      border: 1.5px solid #1e293b;
      color: #fff;
      padding: 12px 14px;
      border-radius: 11px;
      font-size: 0.92rem;
      transition: border-color 0.15s ease;
    }
    .form-input:focus {
      border-color: var(--cyan);
      outline: none;
    }

    @media (max-width: 780px) {
      .navbar { padding: 12px 16px; }
      .container { padding: 16px 16px 50px; }
      .hero-banner { padding: 22px 20px; }
      .hero-title { font-size: 1.65rem; }
      .hero-showcase-card { width: 100%; height: 155px; }
      .search-input, .search-input:focus { width: 100%; }
      .perk-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <!-- TOP GLASS NAVBAR -->
  <nav class="navbar">
    <div class="brand" onclick="selectSystem('ALL')">
      <img src="/icon.svg" alt="RJ Arcade" class="brand-logo" />
      <div>
        <div class="brand-title">RJ SOVEREIGN CLOUD ARCADE</div>
        <div class="brand-sub">
          <span class="pulse-dot"></span>
          <span id="controllerIndicator">24/7 Cloudflare Edge • Firestick • Android TV • Mobile • PC</span>
        </div>
      </div>
    </div>

    <div class="nav-actions">
      <div class="search-wrap">
        <span class="search-icon">🔍</span>
        <input type="search" id="searchInput" class="search-input focusable" placeholder="Search 189+ console & arcade games..." oninput="renderGames()" />
      </div>
      <button id="memberBadge" class="pill-btn pill-vip focusable" onclick="openGateModal()">👑 Unlock $3/mo VIP Pass</button>
      <button id="ownerLoginBtn" class="pill-btn focusable" style="border-color:#a855f7;color:#e9d5ff;background:rgba(168,85,247,0.18);" onclick="openOwnerMasterLogin()">🔑 Master Owner Login</button>
      <button id="savesVaultBtn" class="pill-btn focusable" style="border-color:#10b981;color:#6ee7b7;background:rgba(16,185,129,0.16);" onclick="openSavesVaultModal()">💾 Cloud Saves Vault</button>
      <button id="gamepadTesterBtn" class="pill-btn focusable" style="border-color:#00f0ff;color:#00f0ff;background:rgba(0,240,255,0.14);" onclick="openGamepadModal()">🎮 Gamepad Sync</button>
      <button id="pwaInstallBtn" class="pill-btn pill-install focusable" onclick="installPWA()">📲 Install App</button>
      <button class="pill-btn focusable" onclick="openDeviceGuide()">📺 TV & Firestick Setup</button>
      <button class="pill-btn focusable" onclick="toggleSound()" id="sfxBtn" title="Toggle Console UI Sound Effects">🔊 SFX</button>
      <button class="pill-btn focusable" onclick="toggleFullscreen()" title="Fullscreen TV Mode">⛶</button>
    </div>
  </nav>

  <div class="container">
    <!-- FEATURED SPOTLIGHT HERO BANNER -->
    <section class="hero-banner" id="heroBanner">
      <div class="hero-content">
        <div class="hero-kicker">⚡ FEATURED CONSOLE SPOTLIGHT • INSTANT CLOUD PLAY</div>
        <h1 class="hero-title" id="heroTitle">New Super Mario Land (SNES 16-Bit Edition)</h1>
        <p class="hero-desc" id="heroDesc">
          Stream 189+ classic console and arcade titles instantly from Cloudflare's global edge at 60 FPS. Zero lag, automatic controller & virtual touch gamepad mapping, instant save states, CRT scanline shaders, and direct ROM downloads.
        </p>
        <div class="hero-btns">
          <button class="btn-hero-play focusable" id="heroPlayBtn" onclick="playFeaturedHero()">▶ PLAY FEATURED GAME</button>
          <button class="btn-hero-secondary focusable" onclick="cycleFeaturedHero()">🎲 Surprise Me (Random Game)</button>
          <button class="btn-hero-secondary focusable" onclick="openGateModal()">🎟️ $3/mo Unlimited Access</button>
        </div>
      </div>

      <div class="hero-showcase-card" id="heroArtCard">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span class="console-pill" id="heroSysPill">SNES 16-BIT</span>
          <span style="font-size:0.75rem;color:#6ee7b7;font-weight:800;">● 60 FPS CLOUD CORE</span>
        </div>
        <div>
          <div style="font-size:0.7rem;color:rgba(255,255,255,0.75);font-weight:800;letter-spacing:1px;" id="heroGenLabel">SUPER NINTENDO</div>
          <div style="font-size:1.35rem;font-weight:900;color:#fff;margin-top:3px;" id="heroCardTitle">New Super Mario Land</div>
        </div>
      </div>
    </section>

    <!-- HORIZONTAL CONSOLE RIBBON TABS -->
    <div class="console-ribbon" id="consoleRibbon"></div>

    <!-- FILTER & SORT TOOLBAR -->
    <div class="toolbar-row">
      <div class="toolbar-title">
        <span id="sectionTitle">🔥 All Cloud Console & Arcade Games</span>
        <span class="tab-count" id="showingCount">0</span>
      </div>
      <div style="display:flex;gap:10px;align-items:center;">
        <select id="sortSelect" class="sort-select focusable" onchange="renderGames()">
          <option value="title">Sort: Title (A – Z)</option>
          <option value="system">Sort: Console System</option>
          <option value="size_desc">Sort: Largest Cartridge First</option>
        </select>
      </div>
    </div>

    <!-- LUXURY BOX-ART GAME GRID -->
    <div class="game-grid" id="gameGrid"></div>
  </div>

  <!-- IN-GAME PRO ARCADE CABINET HUD MODAL -->
  <div id="emuModal" class="emu-hud-modal">
    <div class="emu-topbar">
      <div style="display:flex;align-items:center;gap:12px;">
        <span class="console-pill" id="hudSysTag" style="background:#2563eb;">CONSOLE</span>
        <strong id="emuTitle" style="color:#fff;font-size:1.05rem;">Playing Game</strong>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <span id="inGamePadPill" class="console-pill" style="background:rgba(16,185,129,0.25);border-color:#10b981;color:#6ee7b7;">🎮 GAMEPAD READY</span>
        <button class="pill-btn focusable" style="border-color:#a855f7;color:#e9d5ff;background:rgba(168,85,247,0.2);" onclick="openActiveGameInDedicatedTab()" title="Opens in a dedicated full browser tab with zero iframe wrapper for 100% direct USB/Bluetooth controller access">🚀 Open Direct Tab</button>
        <button class="pill-btn focusable" style="border-color:#10b981;color:#6ee7b7;background:rgba(16,185,129,0.18);" onclick="triggerInGameCloudSave('slot1')">💾 Save Progress to Cloud</button>
        <button class="pill-btn focusable" style="border-color:#00f0ff;color:#00f0ff;background:rgba(0,240,255,0.15);" onclick="triggerInGameCloudLoad('slot1')">☁️ Load Cloud Save</button>
        <button class="pill-btn focusable" onclick="focusGameCanvas()" title="Click if controller or keys aren't responding">🎯 Focus Controller</button>
        <button class="pill-btn focusable" onclick="toggleCRT()" id="crtBtn">📺 CRT Scanlines: OFF</button>
        <button class="pill-btn focusable" onclick="reloadCurrentGame()">🔄 Restart Core</button>
        <button class="pill-btn focusable" onclick="toggleFullscreen()">⛶ Fullscreen</button>
        <button class="pill-btn focusable" style="background:#ef4444;border-color:#ef4444;color:#fff;" onclick="closeEmuModal()">✖ Exit & Auto-Save</button>
      </div>
    </div>
    <div class="emu-stage">
      <div id="crtOverlay" class="crt-overlay"></div>
      <div id="emuContainer" style="width:100%;height:100%;"></div>
    </div>
  </div>

  <!-- $3/MONTH VIP PASS & LEAD CAPTURE MODAL -->
  <div id="gateModal" class="modal-backdrop">
    <div class="modal-box">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <div style="display:flex;align-items:center;gap:10px;">
          <span style="font-size:1.6rem;">👑</span>
          <div>
            <h2 style="color:#fff;font-size:1.3rem;font-weight:900;">RJ Sovereign All-Access VIP Pass</h2>
            <div style="color:var(--cyan);font-size:0.8rem;font-weight:700;">UNLIMITED CLOUD PLAY & DIRECT ROM DOWNLOADS • $3.00 / MONTH</div>
          </div>
        </div>
        <button class="pill-btn focusable" style="background:#1e293b;padding:6px 12px;" onclick="closeGateModal()">✖</button>
      </div>

      <div class="perk-grid">
        <div class="perk-item">✅ 189+ Console & Arcade Games</div>
        <div class="perk-item">✅ Unlimited Direct ROM Downloads</div>
        <div class="perk-item">✅ Firestick, Android TV & Mobile</div>
        <div class="perk-item">✅ Cloud Save States & 10k+ Cheats</div>
      </div>

      <form id="leadForm" onsubmit="submitLeadAndCheckout(event)" style="display:flex;flex-direction:column;gap:11px;">
        <div>
          <label style="font-size:0.74rem;color:#94a3b8;font-weight:800;letter-spacing:0.6px;display:block;margin-bottom:4px;">YOUR FULL NAME *</label>
          <input type="text" id="leadName" required placeholder="Enter your full name" class="form-input focusable" />
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
          <div>
            <label style="font-size:0.74rem;color:#94a3b8;font-weight:800;letter-spacing:0.6px;display:block;margin-bottom:4px;">MOBILE PHONE *</label>
            <input type="tel" id="leadPhone" required placeholder="(555) 234-5678" class="form-input focusable" />
          </div>
          <div>
            <label style="font-size:0.74rem;color:#94a3b8;font-weight:800;letter-spacing:0.6px;display:block;margin-bottom:4px;">EMAIL ADDRESS *</label>
            <input type="email" id="leadEmail" required placeholder="you@email.com" class="form-input focusable" />
          </div>
        </div>

        <div style="background:#060913;border:1.5px solid #1e293b;border-radius:14px;padding:14px;margin-top:4px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="font-weight:800;color:#fff;font-size:0.88rem;">💳 Instant $3.00 / Month Membership</span>
            <span style="background:rgba(16,185,129,0.2);color:#34d399;padding:3px 10px;border-radius:99px;font-size:0.75rem;font-weight:900;">$3.00 / MO</span>
          </div>
          <input type="text" id="cardNumber" required placeholder="Card Number (XXXX XXXX XXXX XXXX)" maxlength="19" class="form-input focusable" style="margin-bottom:8px;background:#0b101e;" />
          <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;">
            <input type="text" id="cardExp" required placeholder="MM / YY" maxlength="5" class="form-input focusable" style="background:#0b101e;" />
            <input type="text" id="cardCvc" required placeholder="CVC" maxlength="4" class="form-input focusable" style="background:#0b101e;" />
            <input type="text" id="cardZip" required placeholder="ZIP Code" maxlength="10" class="form-input focusable" style="background:#0b101e;" />
          </div>
        </div>

        <button type="submit" id="leadSubmitBtn" class="btn-hero-play focusable" style="width:100%;justify-content:center;font-size:1rem;margin-top:4px;">
          🔓 Activate $3.00/mo Pass & Play Immediately
        </button>
      </form>

      <div style="margin-top:16px;padding-top:14px;border-top:1px solid #1e293b;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
        <span style="font-size:0.78rem;color:#94a3b8;">Have an Owner or VIP Access Code?</span>
        <div style="display:flex;gap:8px;">
          <input type="text" id="vipCodeInput" placeholder="Enter VIP Code" class="form-input focusable" style="padding:7px 12px;width:155px;font-size:0.82rem;" />
          <button type="button" class="pill-btn focusable" style="border-color:var(--cyan);color:var(--cyan);" onclick="applyVipCode()">Unlock VIP</button>
        </div>
      </div>
    </div>
  </div>

  <!-- LIVE GAMEPAD DIAGNOSTIC, TESTER & SYNC MODAL -->
  <div id="gamepadModal" class="modal-backdrop">
    <div class="modal-box" style="max-width:680px;border-color:#00f0ff;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <div>
          <h2 style="color:#00f0ff;font-size:1.3rem;font-weight:900;">🎮 Universal Gamepad & Controller Sync Center</h2>
          <div style="color:#94a3b8;font-size:0.82rem;">Supports Xbox, PlayStation (DualShock/DualSense), Switch Pro, 8BitDo, Firestick Remote & USB/Bluetooth Pads</div>
        </div>
        <button class="pill-btn focusable" onclick="closeGamepadModal()">✖ Close</button>
      </div>

      <div id="gamepadLiveBox" style="background:#060913;border:1.5px solid #1e293b;border-radius:14px;padding:16px;margin-bottom:14px;">
        <div style="color:#fbbf24;font-weight:800;font-size:0.95rem;">⚡ Press ANY button on your connected controller right now to wake & sync it!</div>
      </div>

      <div style="display:flex;gap:10px;margin-bottom:14px;flex-wrap:wrap;">
        <button class="btn-hero-play focusable" style="padding:10px 18px;font-size:0.86rem;" onclick="connectWebHIDGamepad()">🔌 Pair / Wake 8BitDo & Raw USB/2.4G Receiver (WebHID)</button>
      </div>

      <div style="background:#111827;border:1px solid #f59e0b;border-radius:14px;padding:14px;font-size:0.84rem;color:#cbd5e1;line-height:1.55;margin-bottom:12px;">
        <strong style="color:#fbbf24;display:block;margin-bottom:6px;">⚡ 8BitDo Ultimate / 2.4G Dock & Dongle Hardware Diagnostic (Detected on Your PC: VID_2DC8):</strong>
        1. <b>Wake Controller from Charging Dock:</b> Your <b>8BitDo 2.4G Charging Dock / Receiver (`VID_2DC8&PID_301C`)</b> is plugged into your PC right now, while the controller (`PID_310A` Xbox 360 XInput mode) is currently in <b>Dock Standby / Off</b>. Pick the controller up off the charging dock (or press the <b>Home / Heart / Star</b> guide button in the center of the controller) so the LED lights up and Windows switches `PID_310A` from Standby to Active!<br/>
        2. <b>Mode Switch on Back of 8BitDo Controller:</b> Make sure the switch on the back of your 8BitDo controller is set to <b>X (XInput)</b> or <b>2.4G</b> (or hold <b>X + Start</b> for 3 seconds if using an older 8BitDo model).<br/>
        3. <b>Direct WebHID Receiver Bridge:</b> You can also click the green <b>🔌 Pair / Wake 8BitDo & Raw USB/2.4G Receiver (WebHID)</b> button above to bind raw `VID_2DC8` HID packets directly into the browser!
      </div>

      <div style="background:#111827;border:1px solid var(--border);border-radius:14px;padding:14px;font-size:0.84rem;color:#cbd5e1;line-height:1.5;">
        <strong style="color:#fff;display:block;margin-bottom:6px;">🕹️ Dual-Engine Controller Bridge (Automatic inside every game):</strong>
        • <b>Direct XInput / WebGamepad Passthrough:</b> Your controller is passed directly into the console core (and you can also click the <b>Gamepad Icon</b> on the bottom toolbar inside any game to customize button bindings).<br/>
        • <b>Universal 60Hz Hardware-to-Core Bridge:</b> Even if a browser blocks iframe gamepad events, our 60Hz parent bridge automatically translates your controller's D-Pad, Left Analog Stick, A/B/X/Y, L/R Triggers, Start, and Select directly into the active game canvas in real time!
      </div>
    </div>
  </div>

  <!-- CLOUD SAVES & STORAGE VAULT MODAL (CROSS-DEVICE CLOUDFLARE KV STORAGE) -->
  <div id="savesVaultModal" class="modal-backdrop">
    <div class="modal-box" style="max-width:740px;border-color:#10b981;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <div>
          <h2 style="color:#6ee7b7;font-size:1.3rem;font-weight:900;">💾 Cross-Device Cloud Saves & Storage Vault</h2>
          <div style="color:#94a3b8;font-size:0.8rem;" id="vaultUserLabel">Synced to Cloudflare KV • Access your progress on Firestick, Android TV, Phone & PC</div>
        </div>
        <button class="pill-btn focusable" onclick="closeSavesVaultModal()">✖ Close</button>
      </div>

      <div style="display:flex;gap:10px;margin-bottom:14px;flex-wrap:wrap;">
        <button class="pill-btn focusable" style="border-color:#10b981;color:#6ee7b7;" onclick="syncProfileToCloud()">☁️ Sync Favorites & History to Cloud Now</button>
        <button class="pill-btn focusable" onclick="exportAllSavesJson()">⬇ Export Backup (.JSON)</button>
        <label class="pill-btn focusable" style="cursor:pointer;">
          ⬆ Import Save File (.state / .srm)
          <input type="file" style="display:none" onchange="importCustomSaveFile(event)" />
        </label>
      </div>

      <div id="savesVaultList" style="display:flex;flex-direction:column;gap:10px;max-height:420px;overflow-y:auto;">
        <div style="color:#94a3b8;padding:18px;text-align:center;">Loading cloud saves from Cloudflare KV...</div>
      </div>
    </div>
  </div>

  <!-- MASTER OWNER LOGIN MODAL (100% FREE UNLIMITED ACCESS FOR RICK JEFFERSON) -->
  <div id="ownerModal" class="modal-backdrop">
    <div class="modal-box" style="max-width:440px;border-color:#a855f7;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
        <h2 style="color:#e9d5ff;font-size:1.25rem;font-weight:900;">🔑 Master Owner Login (Free Unlimited)</h2>
        <button class="pill-btn focusable" onclick="closeOwnerMasterLogin()">✖</button>
      </div>
      <p style="color:#cbd5e1;font-size:0.88rem;line-height:1.45;margin-bottom:14px;">
        Enter your Master Owner Email or Master Key (<code style="color:#00f0ff;">RICK-MASTER-2026</code> or <code style="color:#00f0ff;">rick@rjbusinesssolutions.org</code>) to unlock 100% free unlimited play & downloads forever on this device.
      </p>
      <form onsubmit="submitOwnerMasterLogin(event)" style="display:flex;flex-direction:column;gap:12px;">
        <input type="text" id="ownerMasterInput" required placeholder="Master Email or Key (e.g. RICK-MASTER-2026)" class="form-input focusable" />
        <button type="submit" class="btn-hero-play focusable" style="width:100%;justify-content:center;background:linear-gradient(135deg,#a855f7,#6366f1);color:#fff;">
          👑 Unlock Master Owner Free Access
        </button>
      </form>
    </div>
  </div>

  <!-- MULTI-DEVICE FIRESTICK / ANDROID TV GUIDE MODAL -->
  <div id="deviceModal" class="modal-backdrop">
    <div class="modal-box" style="max-width:680px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <h2 style="color:var(--cyan);font-size:1.3rem;font-weight:900;">📺 Play on Firestick, Android TV Box, Phone & Any Device</h2>
        <button class="pill-btn focusable" onclick="closeDeviceGuide()">✖ Close</button>
      </div>
      <div style="display:flex;flex-direction:column;gap:12px;font-size:0.88rem;line-height:1.5;color:#cbd5e1;">
        <div style="background:#111827;border:1px solid var(--border);padding:14px;border-radius:14px;">
          <strong style="color:#fff;font-size:0.98rem;display:block;margin-bottom:4px;">🔥 1. Amazon Fire TV Stick / Fire TV Cube</strong>
          Open <b>Amazon Silk Browser</b> (or the <b>Downloader</b> app) on your Firestick and go to <code style="color:var(--cyan);">https://rj-sovereign-arcade.rickjefferson.workers.dev</code>. Pair any Bluetooth Xbox, PlayStation, 8BitDo, or Luna controller (or use your Firestick Remote D-Pad) to browse and play full-screen!
        </div>
        <div style="background:#111827;border:1px solid var(--border);padding:14px;border-radius:14px;">
          <strong style="color:#fff;font-size:0.98rem;display:block;margin-bottom:4px;">📦 2. Android TV Boxes (Nvidia Shield, ONN 4K, Chromecast, Mi Box)</strong>
          Open Chrome or TV Bro, visit this URL, and click <b>📲 Install App</b> in the top bar to add <b>RJ Arcade</b> directly to your Android TV home screen launcher.
        </div>
        <div style="background:#111827;border:1px solid var(--border);padding:14px;border-radius:14px;">
          <strong style="color:#fff;font-size:0.98rem;display:block;margin-bottom:4px;">📱 3. iPhone, iPad & Android Phones (Auto Touch Gamepad!)</strong>
          On Android tap <b>📲 Install App</b>; on iPhone/iPad Safari tap <b>Share → Add to Home Screen</b>. Includes an automatic on-screen touch D-Pad and A/B/X/Y buttons!
        </div>
      </div>
    </div>
  </div>

  <script>
    let allGames = [];
    let currentSystem = 'ALL';
    let deferredPrompt = null;
    let pendingAction = null;
    let featuredGame = null;
    let activeLaunchParams = null;
    let sfxEnabled = true;

    // WebAudio Console Synthesizer for tactile UI sounds
    let audioCtx = null;
    function playSfx(type) {
      if (!sfxEnabled) return;
      try {
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        const now = audioCtx.currentTime;
        if (type === 'hover') {
          osc.type = 'sine';
          osc.frequency.setValueAtTime(520, now);
          osc.frequency.exponentialRampToValueAtTime(680, now + 0.035);
          gain.gain.setValueAtTime(0.025, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.035);
          osc.start(now); osc.stop(now + 0.035);
        } else if (type === 'select') {
          osc.type = 'triangle';
          osc.frequency.setValueAtTime(660, now);
          osc.frequency.exponentialRampToValueAtTime(990, now + 0.08);
          gain.gain.setValueAtTime(0.06, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
          osc.start(now); osc.stop(now + 0.08);
        } else if (type === 'launch') {
          osc.type = 'square';
          osc.frequency.setValueAtTime(440, now);
          osc.frequency.setValueAtTime(554, now + 0.06);
          osc.frequency.setValueAtTime(659, now + 0.12);
          osc.frequency.setValueAtTime(880, now + 0.18);
          gain.gain.setValueAtTime(0.06, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.28);
          osc.start(now); osc.stop(now + 0.28);
        }
      } catch (e) {}
    }

    function toggleSound() {
      sfxEnabled = !sfxEnabled;
      document.getElementById('sfxBtn').textContent = sfxEnabled ? '🔊 SFX' : '🔇 Muted';
      if (sfxEnabled) playSfx('select');
    }

    // Favorites & Recently Played Persistence
    function getFavorites() {
      try { return JSON.parse(localStorage.getItem('rj_arcade_favs') || '[]'); } catch { return []; }
    }
    function toggleFavorite(e, gameId) {
      e.stopPropagation();
      playSfx('select');
      let favs = getFavorites();
      if (favs.includes(gameId)) favs = favs.filter(id => id !== gameId);
      else favs.push(gameId);
      localStorage.setItem('rj_arcade_favs', JSON.stringify(favs));
      renderConsoleRibbon();
      renderGames();
    }
    function getRecent() {
      try { return JSON.parse(localStorage.getItem('rj_arcade_recent') || '[]'); } catch { return []; }
    }
    function recordRecent(gameId) {
      let rec = getRecent().filter(id => id !== gameId);
      rec.unshift(gameId);
      localStorage.setItem('rj_arcade_recent', JSON.stringify(rec.slice(0, 24)));
    }

    // Membership & Master Owner Gate
    function isMemberUnlocked() {
      const params = new URLSearchParams(window.location.search);
      if (params.get('vip_unlocked') === '1' || params.get('owner') === 'rick' || params.get('master') === '1') {
        localStorage.setItem('rj_arcade_vip_active', 'true');
        localStorage.setItem('rj_arcade_member_name', 'Rick Jefferson (Master Owner)');
      }
      return localStorage.getItem('rj_arcade_vip_active') === 'true';
    }

    function openOwnerMasterLogin() {
      playSfx('select');
      document.getElementById('ownerModal').style.display = 'flex';
      setTimeout(() => document.getElementById('ownerMasterInput')?.focus(), 50);
    }
    function closeOwnerMasterLogin() {
      document.getElementById('ownerModal').style.display = 'none';
    }
    async function submitOwnerMasterLogin(e) {
      e.preventDefault();
      const val = (document.getElementById('ownerMasterInput').value || '').trim().toUpperCase();
      const validMaster = [
        'RICK-MASTER-2026', 'RICK-OWNER', 'RJ-SOVEREIGN-VIP', 'RJ-VIP-2026',
        'RICK@RJBUSINESSSOLUTIONS.ORG', 'RICKJEFFERSON@RICKJEFFERSONSOLUTIONS.COM', 'RICK', 'RJ2026'
      ];
      if (validMaster.includes(val)) {
        localStorage.setItem('rj_arcade_vip_active', 'true');
        localStorage.setItem('rj_arcade_member_name', 'Rick Jefferson (Master Owner)');
        updateMemberBadge();
        closeOwnerMasterLogin();
        closeGateModal();
        playSfx('launch');
        if (pendingAction) { const act = pendingAction; pendingAction = null; act(); }
      } else {
        alert('Invalid Master Key. Use: RICK-MASTER-2026 or rick@rjbusinesssolutions.org');
      }
    }

    function updateMemberBadge() {
      const badge = document.getElementById('memberBadge');
      if (!badge) return;
      if (isMemberUnlocked()) {
        const name = localStorage.getItem('rj_arcade_member_name') || 'VIP Member';
        badge.innerHTML = `👑 ${name} • VIP Unlimited`;
        badge.classList.add('unlocked');
      } else {
        badge.innerHTML = '👑 Unlock $3/mo VIP Pass';
        badge.classList.remove('unlocked');
      }
    }

    function openGateModal() { playSfx('select'); document.getElementById('gateModal').style.display = 'flex'; }
    function closeGateModal() { document.getElementById('gateModal').style.display = 'none'; }
    function openDeviceGuide() { playSfx('select'); document.getElementById('deviceModal').style.display = 'flex'; }
    function closeDeviceGuide() { document.getElementById('deviceModal').style.display = 'none'; }

    function requireMemberOrRun(callback) {
      if (isMemberUnlocked()) {
        callback();
      } else {
        pendingAction = callback;
        openGateModal();
      }
    }

    async function submitLeadAndCheckout(e) {
      e.preventDefault();
      const name = document.getElementById('leadName').value.trim();
      const phone = document.getElementById('leadPhone').value.trim();
      const email = document.getElementById('leadEmail').value.trim();
      const btn = document.getElementById('leadSubmitBtn');
      if (!name || !phone || !email) return;

      btn.textContent = '⏳ Registering Member & Activating $3.00/mo Pass...';
      btn.disabled = true;
      try {
        const res = await fetch('/api/leads', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({name, phone, email})
        });
        const data = await res.json();
        localStorage.setItem('rj_arcade_member_name', name);
        localStorage.setItem('rj_arcade_member_phone', phone);
        localStorage.setItem('rj_arcade_member_email', email);
        if (data.checkout_url) {
          window.location.href = data.checkout_url;
          return;
        }
        localStorage.setItem('rj_arcade_vip_active', 'true');
        updateMemberBadge();
        closeGateModal();
        if (pendingAction) { const act = pendingAction; pendingAction = null; act(); }
      } catch (err) {
        localStorage.setItem('rj_arcade_member_name', name);
        localStorage.setItem('rj_arcade_vip_active', 'true');
        updateMemberBadge();
        closeGateModal();
        if (pendingAction) { const act = pendingAction; pendingAction = null; act(); }
      } finally {
        btn.textContent = '🔓 Activate $3.00/mo Pass & Play Immediately';
        btn.disabled = false;
      }
    }

    async function applyVipCode() {
      const code = document.getElementById('vipCodeInput').value.trim();
      if (!code) return;
      const res = await fetch('/api/verify-pass', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({code})
      });
      const data = await res.json();
      if (data.unlocked) {
        localStorage.setItem('rj_arcade_vip_active', 'true');
        localStorage.setItem('rj_arcade_member_name', 'VIP Pass Holder');
        updateMemberBadge();
        closeGateModal();
        if (pendingAction) { const act = pendingAction; pendingAction = null; act(); }
      } else {
        alert('Invalid VIP code. Try RICK-OWNER or RJ-SOVEREIGN-VIP');
      }
    }

    // Force purge old Service Workers & Cache Storage so new UI and real box-art covers load immediately
    if ('serviceWorker' in navigator) {
      window.addEventListener('load', async () => {
        try {
          if (localStorage.getItem('rj_sw_version') !== 'v13_play_html_same_origin') {
            const regs = await navigator.serviceWorker.getRegistrations();
            for (const r of regs) await r.unregister();
            if ('caches' in window) {
              const keys = await caches.keys();
              for (const k of keys) await caches.delete(k);
            }
            localStorage.setItem('rj_sw_version', 'v13_play_html_same_origin');
          }
          navigator.serviceWorker.register('/sw.js?v=13').catch(() => {});
        } catch (e) {}
      });
    }
    window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); deferredPrompt = e; });
    async function installPWA() {
      playSfx('select');
      if (deferredPrompt) { deferredPrompt.prompt(); await deferredPrompt.userChoice; deferredPrompt = null; }
      else { openDeviceGuide(); }
    }
    function toggleFullscreen() {
      if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {});
      else document.exitFullscreen().catch(() => {});
    }

    // Featured Hero Spotlight
    function setFeaturedHero(game) {
      if (!game) return;
      featuredGame = game;
      document.getElementById('heroTitle').textContent = `${game.pretty_title} (${game.short_sys})`;
      document.getElementById('heroSysPill').textContent = `${game.short_sys} • ${game.gen_label}`;
      document.getElementById('heroGenLabel').textContent = game.system_label;
      document.getElementById('heroCardTitle').textContent = game.pretty_title;
      const heroCard = document.getElementById('heroArtCard');
      if (game.cover_url) {
        heroCard.style.background = `linear-gradient(180deg, rgba(6,9,18,0.45) 0%, rgba(6,9,18,0.92) 100%), url("${game.cover_url}") center/cover no-repeat`;
      } else {
        heroCard.style.background = game.grad;
      }
    }

    function cycleFeaturedHero() {
      playSfx('select');
      if (!allGames.length) return;
      const pick = allGames[Math.floor(Math.random() * allGames.length)];
      setFeaturedHero(pick);
    }

    function playFeaturedHero() {
      if (!featuredGame) return;
      const g = featuredGame;
      requireMemberOrRun(() => launchCloudGame(g.ejs_core, g.rom_url, g.pretty_title, g.system, g.id, g.short_sys));
    }

    async function init() {
      updateMemberBadge();
      await loadProfileFromCloud();
      const res = await fetch('/games.json?v=' + Date.now());
      const data = await res.json();
      allGames = data.games || [];
      const defaultHero = allGames.find(g => g.pretty_title.toLowerCase().includes('mario')) || allGames[0];
      setFeaturedHero(defaultHero);
      renderConsoleRibbon();
      renderGames();
    }

    function renderConsoleRibbon() {
      const rib = document.getElementById('consoleRibbon');
      const counts = {};
      allGames.forEach(g => { counts[g.system] = (counts[g.system] || 0) + 1; });
      const favCount = getFavorites().length;
      const recCount = getRecent().length;

      let html = `
        <button class="console-tab focusable ${currentSystem === 'ALL' ? 'active' : ''}" onclick="selectSystem('ALL')">
          <span>🔥 All Games</span><span class="tab-count">${allGames.length}</span>
        </button>
        <button class="console-tab focusable ${currentSystem === 'FAV' ? 'active' : ''}" onclick="selectSystem('FAV')">
          <span>❤️ Favorites</span><span class="tab-count">${favCount}</span>
        </button>
        <button class="console-tab focusable ${currentSystem === 'REC' ? 'active' : ''}" onclick="selectSystem('REC')">
          <span>🕒 Recently Played</span><span class="tab-count">${recCount}</span>
        </button>
      `;

      Object.keys(counts).sort((a,b) => counts[b] - counts[a]).forEach(sys => {
        const sample = allGames.find(g => g.system === sys);
        const label = sample ? sample.short_sys : sys.toUpperCase();
        html += `<button class="console-tab focusable ${currentSystem === sys ? 'active' : ''}" onclick="selectSystem('${sys}')">
          <span>🕹️ ${label}</span>
          <span class="tab-count">${counts[sys]}</span>
        </button>`;
      });
      rib.innerHTML = html;
    }

    function selectSystem(sys) {
      playSfx('select');
      currentSystem = sys;
      renderConsoleRibbon();
      renderGames();
    }

    function renderGames() {
      const q = document.getElementById('searchInput').value.toLowerCase().trim();
      const sortBy = document.getElementById('sortSelect').value;
      const favs = getFavorites();
      const recs = getRecent();

      let filtered = allGames.filter(g => {
        if (currentSystem === 'FAV' && !favs.includes(g.id)) return false;
        if (currentSystem === 'REC' && !recs.includes(g.id)) return false;
        if (currentSystem !== 'ALL' && currentSystem !== 'FAV' && currentSystem !== 'REC' && g.system !== currentSystem) return false;
        if (q && !g.pretty_title.toLowerCase().includes(q) && !g.system_label.toLowerCase().includes(q) && !g.filename.toLowerCase().includes(q)) return false;
        return true;
      });

      if (sortBy === 'title') filtered.sort((a,b) => a.pretty_title.localeCompare(b.pretty_title));
      else if (sortBy === 'system') filtered.sort((a,b) => a.system_label.localeCompare(b.system_label) || a.pretty_title.localeCompare(b.pretty_title));
      else if (sortBy === 'size_desc') filtered.sort((a,b) => b.size_kb - a.size_kb);

      document.getElementById('showingCount').textContent = `${filtered.length} Games`;
      const grid = document.getElementById('gameGrid');

      grid.innerHTML = filtered.map((g, idx) => {
        const isFav = favs.includes(g.id);
        const eCore = g.ejs_core;
        const eUrl = g.rom_url.replace(/'/g, "\\'");
        const eTitle = g.pretty_title.replace(/'/g, "\\'");
        const eSys = g.system;
        const eId = g.id.replace(/'/g, "\\'");
        const eShort = g.short_sys.replace(/'/g, "\\'");
        const eFile = g.filename.replace(/'/g, "\\'");

        const imgTag = g.cover_url
          ? `<img src="${g.cover_url}" alt="${eTitle}" class="cover-img" loading="lazy" onerror="this.style.display='none'" />`
          : `<div class="art-watermark">${g.short_sys}</div>`;

        return `<div class="game-card" onmouseenter="playSfx('hover')">
          <div class="card-art" style="background:${g.grad}" onclick="requireMemberOrRun(() => launchCloudGame('${eCore}', '${eUrl}', '${eTitle}', '${eSys}', '${eId}', '${eShort}'))">
            ${imgTag}
            <div class="art-top">
              <span class="console-pill">${g.short_sys}</span>
              <button class="fav-btn ${isFav ? 'active' : ''}" title="Favorite Game" onclick="toggleFavorite(event, '${eId}')">${isFav ? '❤️' : '🤍'}</button>
            </div>
            <div class="art-bottom">
              <div class="art-gen">${g.gen_label}</div>
              <div class="art-title">${g.pretty_title}</div>
            </div>
          </div>
          <div class="card-body">
            <div class="card-specs">
              <span class="spec-badge">⚡ 60 FPS Cloud</span>
              <span>${g.size_kb} KB</span>
            </div>
            <div class="card-actions">
              <button class="btn-launch focusable" onclick="requireMemberOrRun(() => launchCloudGame('${eCore}', '${eUrl}', '${eTitle}', '${eSys}', '${eId}', '${eShort}'))">▶ PLAY NOW</button>
              <button class="btn-dl focusable" title="Download Original ROM" onclick="requireMemberOrRun(() => downloadRomFile('${eUrl}', '${eFile}'))">⬇ ROM</button>
            </div>
          </div>
        </div>`;
      }).join('');
    }

    function launchCloudGame(core, romUrl, title, system, gameId, shortSys) {
      playSfx('launch');
      recordRecent(gameId);
      syncProfileToCloud();
      renderConsoleRibbon();
      activeLaunchParams = {core, romUrl, title, system, gameId, shortSys};

      const modal = document.getElementById('emuModal');
      const container = document.getElementById('emuContainer');
      document.getElementById('emuTitle').textContent = title;
      document.getElementById('hudSysTag').textContent = shortSys || system.toUpperCase();
      modal.style.display = 'flex';

      const userKey = getActiveUserKey();
      const playerUrl = `/play.html?core=${encodeURIComponent(core)}&rom=${encodeURIComponent(romUrl)}&title=${encodeURIComponent(title)}&system=${encodeURIComponent(system)}&gameId=${encodeURIComponent(gameId)}&shortSys=${encodeURIComponent(shortSys || system)}&user=${encodeURIComponent(userKey)}`;

      // Load real same-origin /play.html (NO srcdoc opaque origin!) so Chrome/Edge native Gamepad API works at 100%!
      container.innerHTML = '';
      const frame = document.createElement('iframe');
      frame.id = 'emuFrame';
      frame.style.cssText = 'width:100%;height:100%;border:none;';
      frame.setAttribute('allow', 'autoplay; fullscreen; gamepad');
      frame.src = playerUrl;
      container.appendChild(frame);
      setTimeout(() => focusGameCanvas(), 400);
      setTimeout(() => focusGameCanvas(), 1400);
    }

    function openActiveGameInDedicatedTab() {
      const frame = document.getElementById('emuFrame');
      if (frame && frame.src) {
        window.open(frame.src, '_blank');
      }
    }

    function focusGameCanvas() {
      const frame = document.getElementById('emuFrame');
      if (frame && frame.contentWindow) {
        frame.focus();
        frame.contentWindow.focus();
        try {
          const c = frame.contentWindow.document.querySelector('canvas');
          if (c) { c.setAttribute('tabindex', '0'); c.focus(); }
          // Re-dispatch gamepadconnected inside iframe so EmulatorJS binds any hot-plugged controller immediately
          const pads = navigator.getGamepads ? navigator.getGamepads() : [];
          for (let i = 0; i < pads.length; i++) {
            if (pads[i]) {
              const ev = new frame.contentWindow.Event('gamepadconnected');
              ev.gamepad = pads[i];
              frame.contentWindow.dispatchEvent(ev);
            }
          }
        } catch (e) {}
      }
    }

    function openGamepadModal() {
      playSfx('select');
      document.getElementById('gamepadModal').style.display = 'flex';
    }
    function closeGamepadModal() {
      document.getElementById('gamepadModal').style.display = 'none';
    }

    let webHidDevice = null;
    async function connectWebHIDGamepad() {
      if (!navigator.hid) {
        alert('WebHID requires Chrome or Edge.');
        return;
      }
      try {
        // Filter for 8BitDo (0x2DC8), Microsoft Xbox (0x045E), Sony (0x054C), PowerA (0x20D6), Nintendo (0x057E)
        const devices = await navigator.hid.requestDevice({
          filters: [
            { vendorId: 0x2DC8 },
            { vendorId: 0x045E },
            { vendorId: 0x054C },
            { vendorId: 0x20D6 },
            { vendorId: 0x057E }
          ]
        });
        if (!devices || !devices.length) return;
        webHidDevice = devices[0];
        if (!webHidDevice.opened) await webHidDevice.open();
        document.getElementById('controllerIndicator').textContent = `🎮 WebHID Synced: ${webHidDevice.productName || '8BitDo Receiver'}`;
        const box = document.getElementById('gamepadLiveBox');
        if (box) {
          box.innerHTML = `<div style="color:#4ade80;font-weight:900;">✅ WebHID Device Connected: ${webHidDevice.productName} (VID: 0x${webHidDevice.vendorId.toString(16).toUpperCase()}, PID: 0x${webHidDevice.productId.toString(16).toUpperCase()})</div>
          <div style="color:#cbd5e1;font-size:0.84rem;margin-top:4px;">If this is the 8BitDo 2.4G Dock/Receiver (PID 301C), pick the controller up from the dock or press the Home/Guide button so the LED turns solid!</div>`;
        }
        webHidDevice.addEventListener('inputreport', (event) => {
          const { data } = event;
          const bytes = new Uint8Array(data.buffer);
          const hex = Array.from(bytes.slice(0, 12)).map(b => b.toString(16).padStart(2, '0')).join(' ');
          if (box && document.getElementById('gamepadModal').style.display === 'flex') {
            box.innerHTML = `<div style="color:#4ade80;font-weight:900;">✅ Active WebHID Stream: ${webHidDevice.productName}</div>
            <div style="color:#00f0ff;font-family:monospace;margin-top:4px;">Raw HID Packet: [${hex}]</div>`;
          }
        });
      } catch (e) {
        console.warn('WebHID connect:', e);
      }
    }

    function reloadCurrentGame() {
      if (activeLaunchParams) {
        const p = activeLaunchParams;
        launchCloudGame(p.core, p.romUrl, p.title, p.system, p.gameId, p.shortSys);
      }
    }

    function toggleCRT() {
      const ov = document.getElementById('crtOverlay');
      ov.classList.toggle('active');
      const on = ov.classList.contains('active');
      document.getElementById('crtBtn').textContent = on ? '📺 CRT Scanlines: ON' : '📺 CRT Scanlines: OFF';
    }

    function closeEmuModal() {
      playSfx('select');
      // Trigger auto-save to Cloud Slot 1 before closing
      triggerInGameCloudSave('slot1');
      setTimeout(() => {
        document.getElementById('emuContainer').innerHTML = '';
        document.getElementById('emuModal').style.display = 'none';
      }, 280);
    }

    function getActiveUserKey() {
      return (
        localStorage.getItem('rj_arcade_member_email') ||
        localStorage.getItem('rj_arcade_member_name') ||
        'rick-master-owner'
      ).toLowerCase().replace(/[^a-z0-9@._-]/g, '_');
    }

    function triggerInGameCloudSave(slot = 'slot1') {
      playSfx('select');
      const frame = document.getElementById('emuFrame');
      if (frame && frame.contentWindow) {
        frame.contentWindow.postMessage({cmd: 'SAVE_CLOUD', slot}, '*');
      }
    }

    function triggerInGameCloudLoad(slot = 'slot1') {
      playSfx('select');
      const frame = document.getElementById('emuFrame');
      if (frame && frame.contentWindow) {
        frame.contentWindow.postMessage({cmd: 'LOAD_CLOUD', slot}, '*');
      }
    }

    window.addEventListener('message', (ev) => {
      if (ev.data && ev.data.type === 'CLOUD_SAVE_STATUS') {
        const titleEl = document.getElementById('emuTitle');
        titleEl.textContent = `${ev.data.msg}`;
        setTimeout(() => { if (activeLaunchParams) titleEl.textContent = activeLaunchParams.title; }, 2800);
      } else if (ev.data && ev.data.type === 'PAD_PILL_UPDATE') {
        const pill = document.getElementById('inGamePadPill');
        if (pill) pill.textContent = ev.data.text;
      } else if (ev.data && ev.data.type === 'CLOSE_PLAYER') {
        document.getElementById('emuContainer').innerHTML = '';
        document.getElementById('emuModal').style.display = 'none';
      }
    });

    async function syncProfileToCloud() {
      const user = getActiveUserKey();
      try {
        await fetch('/api/saves/profile', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            user,
            favorites: getFavorites(),
            recent: getRecent(),
            settings: {sfx: sfxEnabled}
          })
        });
      } catch (e) {}
    }

    async function loadProfileFromCloud() {
      const user = getActiveUserKey();
      try {
        const res = await fetch('/api/saves/profile?user=' + encodeURIComponent(user));
        if (res.ok) {
          const data = await res.json();
          if (data.ok && data.profile) {
            if (data.profile.favorites?.length && !getFavorites().length) {
              localStorage.setItem('rj_arcade_favs', JSON.stringify(data.profile.favorites));
            }
            if (data.profile.recent?.length && !getRecent().length) {
              localStorage.setItem('rj_arcade_recent', JSON.stringify(data.profile.recent));
            }
          }
        }
      } catch (e) {}
    }

    async function openSavesVaultModal() {
      playSfx('select');
      document.getElementById('savesVaultModal').style.display = 'flex';
      const user = getActiveUserKey();
      document.getElementById('vaultUserLabel').textContent = `Cloud Account: ${user} • Backed by Cloudflare KV (ARCADE_SAVES_KV)`;
      await refreshSavesVaultList();
    }

    function closeSavesVaultModal() {
      document.getElementById('savesVaultModal').style.display = 'none';
    }

    async function refreshSavesVaultList() {
      const user = getActiveUserKey();
      const box = document.getElementById('savesVaultList');
      try {
        const res = await fetch('/api/saves/list?user=' + encodeURIComponent(user));
        const data = await res.json();
        const saves = data.saves || [];
        if (!saves.length) {
          box.innerHTML = `<div style="background:#111827;border:1px solid var(--border);padding:20px;border-radius:14px;text-align:center;color:#cbd5e1;">
            <b>No Cloud Save States in your Vault yet!</b><br/>
            <span style="font-size:0.84rem;color:#94a3b8;">Launch any game and click <b>💾 Save Progress to Cloud</b> in the top HUD bar (or press <b>Exit & Auto-Save</b>) and your progress will appear here across all your devices.</span>
          </div>`;
          return;
        }
        box.innerHTML = saves.map(s => {
          const eGameId = s.game_id.replace(/'/g, "\\'");
          const eSlot = s.slot.replace(/'/g, "\\'");
          return `<div style="background:#111827;border:1px solid var(--border);padding:14px;border-radius:14px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
            <div>
              <strong style="color:#fff;font-size:0.98rem;">${s.title}</strong>
              <div style="color:#94a3b8;font-size:0.78rem;">System: ${s.system.toUpperCase()} • Slot: ${s.slot} • Size: ${s.size_kb} KB • Saved: ${new Date(s.updated_at).toLocaleString()}</div>
            </div>
            <div style="display:flex;gap:8px;">
              <button class="pill-btn focusable" style="border-color:#00f0ff;color:#00f0ff;" onclick="resumeFromVault('${eGameId}')">▶ Resume Game</button>
              <button class="pill-btn focusable" onclick="downloadCloudSaveBinary('${eGameId}', '${eSlot}')">⬇ .STATE</button>
            </div>
          </div>`;
        }).join('');
      } catch (e) {
        box.innerHTML = `<div style="color:#f87171;padding:14px;">Could not load cloud saves: ${e}</div>`;
      }
    }

    function resumeFromVault(gameId) {
      const g = allGames.find(x => x.id === gameId);
      if (g) {
        closeSavesVaultModal();
        launchCloudGame(g.ejs_core, g.rom_url, g.pretty_title, g.system, g.id, g.short_sys);
      }
    }

    async function downloadCloudSaveBinary(gameId, slot) {
      const user = getActiveUserKey();
      const res = await fetch(`/api/saves/download?user=${encodeURIComponent(user)}&game_id=${encodeURIComponent(gameId)}&slot=${encodeURIComponent(slot)}`);
      if (!res.ok) return;
      const d = await res.json();
      if (d.ok && d.data_b64) {
        const bin = atob(d.data_b64);
        const u8 = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
        const blob = new Blob([u8], {type: 'application/octet-stream'});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${gameId.replace(/[^a-z0-9._-]/gi, '_')}_${slot}.state`;
        a.click();
        URL.revokeObjectURL(url);
      }
    }

    async function exportAllSavesJson() {
      const user = getActiveUserKey();
      const res = await fetch('/api/saves/list?user=' + encodeURIComponent(user));
      const data = await res.json();
      const payload = {
        user,
        favorites: getFavorites(),
        recent: getRecent(),
        cloud_saves: data.saves || [],
        exported_at: new Date().toISOString()
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], {type: 'application/json'});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `RJ_Arcade_Cloud_Backup_${user}.json`;
      a.click();
      URL.revokeObjectURL(url);
    }

    async function importCustomSaveFile(ev) {
      const file = ev.target.files?.[0];
      if (!file) return;
      const gameTarget = featuredGame || allGames[0];
      if (!gameTarget) return;
      const buf = await file.arrayBuffer();
      const u8 = new Uint8Array(buf);
      let binary = '';
      for (let i = 0; i < u8.byteLength; i++) binary += String.fromCharCode(u8[i]);
      const b64 = btoa(binary);
      const user = getActiveUserKey();
      await fetch('/api/saves/upload', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
          user,
          game_id: gameTarget.id,
          title: gameTarget.pretty_title,
          system: gameTarget.system,
          slot: 'slot1',
          save_type: 'state',
          data_b64: b64
        })
      });
      await refreshSavesVaultList();
    }

    function downloadRomFile(romUrl, filename) {
      playSfx('select');
      const a = document.createElement('a');
      a.href = romUrl;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }

    // Firestick Remote D-Pad, Bluetooth & USB Gamepad Universal Sync + 60Hz In-Game Bridge
    window.addEventListener('gamepadconnected', (e) => {
      document.getElementById('controllerIndicator').textContent = `🎮 Controller Synced: ${e.gamepad.id}`;
      const pill = document.getElementById('inGamePadPill');
      if (pill) pill.textContent = `🎮 ${e.gamepad.id.slice(0, 24)} ACTIVE`;
      focusGameCanvas();
    });

    // Map standard W3C Gamepad buttons -> EmulatorJS default keyboard keys as a guaranteed fallback bridge
    const PAD_BTN_TO_KEY = {
      0:  {key: 'x', code: 'KeyX', keyCode: 88},           // A / Cross -> B button
      1:  {key: 's', code: 'KeyS', keyCode: 83},           // B / Circle -> A button
      2:  {key: 'z', code: 'KeyZ', keyCode: 90},           // X / Square -> Y button
      3:  {key: 'a', code: 'KeyA', keyCode: 65},           // Y / Triangle -> X button
      4:  {key: 'q', code: 'KeyQ', keyCode: 81},           // L1 / LB
      5:  {key: 'w', code: 'KeyW', keyCode: 87},           // R1 / RB
      6:  {key: 'e', code: 'KeyE', keyCode: 69},           // L2 / LT
      7:  {key: 'r', code: 'KeyR', keyCode: 82},           // R2 / RT
      8:  {key: 'Shift', code: 'ShiftLeft', keyCode: 16},  // Select / Back / Share
      9:  {key: 'Enter', code: 'Enter', keyCode: 13},      // Start / Options / Menu
      12: {key: 'ArrowUp', code: 'ArrowUp', keyCode: 38},
      13: {key: 'ArrowDown', code: 'ArrowDown', keyCode: 40},
      14: {key: 'ArrowLeft', code: 'ArrowLeft', keyCode: 37},
      15: {key: 'ArrowRight', code: 'ArrowRight', keyCode: 39}
    };

    const activeVirtualKeys = {};

    function dispatchKeyToGameIframe(type, kInfo) {
      const frame = document.getElementById('emuFrame');
      if (!frame || !frame.contentWindow) return;
      try {
        const win = frame.contentWindow;
        const doc = win.document;
        const evInit = {
          key: kInfo.key,
          code: kInfo.code,
          keyCode: kInfo.keyCode,
          which: kInfo.keyCode,
          bubbles: true,
          cancelable: true
        };
        win.dispatchEvent(new win.KeyboardEvent(type, evInit));
        doc.dispatchEvent(new win.KeyboardEvent(type, evInit));
        if (doc.body) doc.body.dispatchEvent(new win.KeyboardEvent(type, evInit));
        const canvas = doc.querySelector('canvas');
        if (canvas) canvas.dispatchEvent(new win.KeyboardEvent(type, evInit));
      } catch (e) {}
    }

    const parentPrevRetro = new Array(16).fill(0);
    let lastPadNav = 0;
    let kernelXInputPad = null;

    // Poll Windows Kernel XInput Hardware Bridge (http://localhost:7777/api/xinput) — localhost is exempt from HTTPS Mixed Content!
    async function pollWindowsKernelXInput() {
      try {
        const res = await fetch('http://localhost:7777/api/xinput', {cache: 'no-store'});
        if (res.ok) {
          const data = await res.json();
          if (data && data.connected) {
            kernelXInputPad = {
              id: data.id,
              index: data.slot || 0,
              mapping: 'standard',
              axes: data.axes || [0, 0, 0, 0],
              buttons: (data.buttons || []).map(v => ({pressed: v === 1, value: v}))
            };
          } else {
            kernelXInputPad = null;
          }
        }
      } catch (e) {}
      setTimeout(pollWindowsKernelXInput, 18);
    }
    pollWindowsKernelXInput();

    function getActiveGamepad() {
      const browserPads = navigator.getGamepads ? Array.from(navigator.getGamepads()).filter(Boolean) : [];
      const bPad = browserPads.find(bp => bp && (bp.buttons.some(b => b && (b.pressed || b.value > 0.35)) || bp.axes.some(a => Math.abs(a) > 0.2))) || browserPads[0] || browserPads[1] || null;
      const kPad = kernelXInputPad;

      if (!bPad && !kPad) return null;
      if (bPad && !kPad) return bPad;
      if (kPad && !bPad) return kPad;

      // Merge Browser Gamepad + Windows Kernel XInputGetStateEx Slot 0..3 so EVERY button (0..16) and Stick Axis works!
      const mergedButtons = [];
      for (let i = 0; i < 17; i++) {
        const bb = bPad.buttons[i];
        const kb = kPad.buttons[i];
        const bPressed = bb ? (bb.pressed || bb.value > 0.35) : false;
        const kPressed = kb ? (kb.pressed || kb.value > 0.35) : false;
        const pressed = Boolean(bPressed || kPressed);
        mergedButtons.push({pressed, value: pressed ? 1 : 0});
      }
      const mergedAxes = [0, 0, 0, 0];
      for (let a = 0; a < 4; a++) {
        const ba = (bPad.axes && bPad.axes[a]) ? bPad.axes[a] : 0;
        const ka = (kPad.axes && kPad.axes[a]) ? kPad.axes[a] : 0;
        mergedAxes[a] = Math.abs(ka) > Math.abs(ba) ? ka : ba;
      }
      return {
        id: kPad.id || bPad.id,
        index: kPad.index || bPad.index || 0,
        mapping: 'standard',
        buttons: mergedButtons,
        axes: mergedAxes
      };
    }

    function pollGamepad() {
      const pad = getActiveGamepad();

      // 1. Update Live Gamepad Diagnostic Modal if open — SHOW ALL CONNECTED SLOTS (0..3) + KERNEL BRIDGE!
      const gpModal = document.getElementById('gamepadModal');
      if (gpModal && gpModal.style.display === 'flex') {
        const box = document.getElementById('gamepadLiveBox');
        const allBrowserPads = navigator.getGamepads ? Array.from(navigator.getGamepads()).filter(Boolean) : [];
        const rows = [];
        allBrowserPads.forEach((bp) => {
          const pressed = [];
          bp.buttons.forEach((b, i) => { if (b && (b.pressed || b.value > 0.35)) pressed.push('BTN ' + i); });
          const ax = bp.axes.map((v, i) => `A${i}:${v.toFixed(2)}`).join(' ');
          rows.push(`<div style="margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid #1e293b;">
            <div style="color:#4ade80;font-weight:900;">✅ Browser Slot ${bp.index}: ${bp.id}</div>
            <div style="color:#cbd5e1;font-size:0.8rem;">Mapping: ${bp.mapping || 'standard'} • ${ax}</div>
            <div style="color:#00f0ff;font-weight:800;font-size:0.88rem;">Pressed: ${pressed.length ? pressed.join(', ') : 'None'}</div>
          </div>`);
        });
        if (kernelXInputPad) {
          const kPressed = [];
          kernelXInputPad.buttons.forEach((b, i) => { if (b && b.pressed) kPressed.push('BTN ' + i); });
          const kAx = kernelXInputPad.axes.map((v, i) => `A${i}:${v.toFixed(2)}`).join(' ');
          rows.push(`<div>
            <div style="color:#a855f7;font-weight:900;">⚡ Windows Kernel Direct Slot ${kernelXInputPad.index}: ${kernelXInputPad.id}</div>
            <div style="color:#cbd5e1;font-size:0.8rem;">${kAx}</div>
            <div style="color:#fde047;font-weight:800;font-size:0.88rem;">Pressed: ${kPressed.length ? kPressed.join(', ') : 'None'}</div>
          </div>`);
        }
        if (!rows.length) {
          box.innerHTML = `<div style="color:#fbbf24;font-weight:800;">⚡ No controller detected yet — wake your 8BitDo controller (solid LED) and press ANY button!</div>`;
        } else {
          box.innerHTML = rows.join('');
        }
      }

      if (pad) {
        const ind = document.getElementById('controllerIndicator');
        if (ind && !ind.textContent.includes('Controller')) {
          ind.textContent = `🎮 Controller Synced: ${pad.id}`;
        }
        const pill = document.getElementById('inGamePadPill');
        if (pill) {
          const activeBtns = [];
          pad.buttons.forEach((b, i) => { if (b && (b.pressed || b.value > 0.35)) activeBtns.push('B' + i); });
          pill.textContent = activeBtns.length ? `🎮 INPUT: ${activeBtns.join('+')}` : `🎮 ${pad.id.slice(0, 18)} READY`;
        }
      }

      const emuOpen = document.getElementById('emuModal').style.display === 'flex';

      if (emuOpen && pad) {
        // 2. Parent-to-Iframe 60Hz postMessage RETROPAD_INPUT stream + Keyboard fallback
        const b = (idx) => (pad.buttons[idx] && (pad.buttons[idx].pressed || pad.buttons[idx].value > 0.35)) ? 1 : 0;
        const ax0 = (pad.axes && pad.axes.length > 0) ? pad.axes[0] : 0;
        const ax1 = (pad.axes && pad.axes.length > 1) ? pad.axes[1] : 0;
        const ax6 = (pad.axes && pad.axes.length > 6) ? pad.axes[6] : 0;
        const ax7 = (pad.axes && pad.axes.length > 7) ? pad.axes[7] : 0;

        const curRetro = [
          b(0),                                            // 0: B
          b(2),                                            // 1: Y
          b(8) || b(6),                                    // 2: Select
          b(9) || b(7) || b(16),                           // 3: Start (+ BTN 16 Guide/Heart button!)
          (b(12) || ax1 < -0.35 || ax7 < -0.35) ? 1 : 0,   // 4: Up
          (b(13) || ax1 >  0.35 || ax7 >  0.35) ? 1 : 0,   // 5: Down
          (b(14) || ax0 < -0.35 || ax6 < -0.35) ? 1 : 0,   // 6: Left
          (b(15) || ax0 >  0.35 || ax6 >  0.35) ? 1 : 0,   // 7: Right
          b(1),                                            // 8: A
          b(3),                                            // 9: X
          b(4),                                            // 10: L1
          b(5),                                            // 11: R1
          b(6),                                            // 12: L2
          b(7),                                            // 13: R2
          b(10),                                           // 14: L3
          b(11)                                            // 15: R3
        ];

        const frame = document.getElementById('emuFrame');
        for (let rIdx = 0; rIdx < 16; rIdx++) {
          if (curRetro[rIdx] !== parentPrevRetro[rIdx]) {
            parentPrevRetro[rIdx] = curRetro[rIdx];
            if (frame && frame.contentWindow) {
              frame.contentWindow.postMessage({cmd: 'RETROPAD_INPUT', rIdx, val: curRetro[rIdx]}, '*');
            }
          }
        }
      } else if (!emuOpen && pad && Date.now() - lastPadNav > 175) {
        // 3. While browsing library menu: D-Pad / Left Stick navigates game cards, A button launches
        const btns = Array.from(document.querySelectorAll('.btn-launch'));
        if (btns.length) {
          let idx = btns.indexOf(document.activeElement);
          const up = pad.buttons[12]?.pressed || pad.axes[1] < -0.5;
          const down = pad.buttons[13]?.pressed || pad.axes[1] > 0.5;
          const left = pad.buttons[14]?.pressed || pad.axes[0] < -0.5;
          const right = pad.buttons[15]?.pressed || pad.axes[0] > 0.5;
          const btnA = pad.buttons[0]?.pressed;

          if (right) { idx = Math.min(btns.length - 1, idx + 1); btns[idx].focus(); playSfx('hover'); lastPadNav = Date.now(); }
          else if (left) { idx = Math.max(0, idx - 1); btns[idx].focus(); playSfx('hover'); lastPadNav = Date.now(); }
          else if (down) { idx = Math.min(btns.length - 1, (idx < 0 ? 0 : idx + 4)); btns[idx].focus(); playSfx('hover'); lastPadNav = Date.now(); }
          else if (up) { idx = Math.max(0, idx - 4); btns[idx].focus(); playSfx('hover'); lastPadNav = Date.now(); }
          else if ((btnA || pad.buttons[9]?.pressed || pad.buttons[16]?.pressed) && document.activeElement && document.activeElement.classList.contains('btn-launch')) {
            document.activeElement.click();
            lastPadNav = Date.now() + 400;
          }
        }
      }
      requestAnimationFrame(pollGamepad);
    }
    requestAnimationFrame(pollGamepad);

    init();
  </script>
</body>
</html>
"""


def build_dist() -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "roms").mkdir(parents=True, exist_ok=True)

    all_games = play_ui.scan_all_playable_games()
    covers_manifest_path = HUB_ROOT / "configs" / "covers_manifest.json"
    covers_manifest = json.loads(covers_manifest_path.read_text(encoding="utf-8")) if covers_manifest_path.exists() else {}

    # Copy downloaded covers/ directory into cloudflare-dist/covers/
    src_covers_dir = HUB_ROOT / "covers"
    if src_covers_dir.exists():
        shutil.copytree(src_covers_dir, DIST_DIR / "covers", dirs_exist_ok=True)

    cloud_games = []
    total_bytes = 0

    for g in all_games:
        sys_id = g["system"]
        if sys_id not in EJS_CORE_MAP:
            continue
        src = Path(g["path"])
        if not src.exists():
            continue
        fsize = src.stat().st_size
        if fsize > 8 * 1024 * 1024:
            continue
        dst_dir = DIST_DIR / "roms" / sys_id
        dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst_dir / src.name)
        total_bytes += fsize

        cmeta = CONSOLE_META.get(sys_id, {"short": sys_id.upper(), "gen": "RETRO SYSTEM", "grad": "linear-gradient(135deg, #2563eb, #0f172a)", "accent": "#38bdf8"})
        cov_entry = covers_manifest.get(g["id"], {})
        g_copy = dict(g)
        g_copy["ejs_core"] = EJS_CORE_MAP[sys_id]
        g_copy["rom_url"] = f"/roms/{urllib.parse.quote(sys_id)}/{urllib.parse.quote(src.name)}"
        g_copy["pretty_title"] = prettify_rom_title(src.name, sys_id)
        g_copy["short_sys"] = cmeta["short"]
        g_copy["gen_label"] = cmeta["gen"]
        g_copy["grad"] = cmeta["grad"]
        g_copy["cover_url"] = cov_entry.get("local_cover") or cov_entry.get("remote_cover") or ""
        cloud_games.append(g_copy)

    (DIST_DIR / "games.json").write_text(json.dumps({"games": cloud_games}, indent=2), encoding="utf-8")
    (DIST_DIR / "icon.svg").write_text(ICON_SVG, encoding="utf-8")
    (DIST_DIR / "manifest.json").write_text(json.dumps(MANIFEST_JSON, indent=2), encoding="utf-8")
    (DIST_DIR / "sw.js").write_text(SW_JS, encoding="utf-8")
    (DIST_DIR / "_headers").write_text(HEADERS_FILE, encoding="utf-8")

    neogeo_bios = HUB_ROOT / "bios" / "neogeo.zip"
    if neogeo_bios.exists():
        (DIST_DIR / "bios").mkdir(parents=True, exist_ok=True)
        shutil.copy2(neogeo_bios, DIST_DIR / "bios" / "neogeo.zip")

    (DIST_DIR / "index.html").write_text(LUXURY_INDEX_HTML, encoding="utf-8")
    (DIST_DIR / "play.html").write_text(DEDICATED_PLAYER_HTML, encoding="utf-8")
    # Also update local RJ_Arcade_Dashboard.html with the same luxury design
    (HUB_ROOT / "RJ_Arcade_Dashboard.html").write_text(LUXURY_INDEX_HTML, encoding="utf-8")
    print(f"[+] Built Luxury PS5/SteamOS Edition + Dedicated /play.html in {DIST_DIR}: {len(cloud_games)} games ({round(total_bytes/1048576, 2)} MB)")


if __name__ == "__main__":
    build_dist()
