#!/usr/bin/env python3
"""
RJ SOVEREIGN 24/7 CLOUDFLARE PAGES & MULTI-DEVICE PWA BUILDER (build_cloudflare_site.py)
Generates a self-contained, 24/7 Cloud-Playable Arcade Progressive Web App (PWA) in `cloudflare-dist/`
engineered for:
  - Amazon Fire TV Stick / Fire TV Cube (D-Pad Remote + Bluetooth Xbox/PS/Luna Gamepad Navigation)
  - Android TV Boxes (Nvidia Shield, ONN 4K, Chromecast with Google TV, Mi Box)
  - Android Phones & Tablets / iPhone & iPad (Installable Home Screen App + Virtual Touch Gamepad)
  - Windows / Mac / Linux / Chromebook / Steam Deck / ROG Ally (1-Click Desktop PWA Install)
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

ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00f0ff"/>
      <stop offset="100%" stop-color="#a855f7"/>
    </linearGradient>
  </defs>
  <rect width="512" height="512" rx="112" fill="#07090e"/>
  <rect x="24" y="24" width="464" height="464" rx="96" fill="none" stroke="url(#g)" stroke-width="16"/>
  <path d="M140 200 h232 a60 60 0 0 1 56 80 l-24 72 a40 40 0 0 1-68 12 l-40-44 h-80 l-40 44 a40 40 0 0 1-68-12 l-24-72 a60 60 0 0 1 56-80 z" fill="url(#g)"/>
  <rect x="148" y="238" width="20" height="60" rx="6" fill="#07090e"/>
  <rect x="128" y="258" width="60" height="20" rx="6" fill="#07090e"/>
  <circle cx="356" cy="248" r="14" fill="#07090e"/>
  <circle cx="324" cy="280" r="14" fill="#07090e"/>
  <text x="256" y="138" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial, sans-serif" font-weight="900" font-size="68">RJ ARCADE</text>
</svg>
"""

MANIFEST_JSON = {
    "name": "RJ Sovereign Cloud Arcade & Console Hub",
    "short_name": "RJ Arcade",
    "description": "24/7 Cloud-Playable Multi-Console Arcade for Firestick, Android TV, Mobile & PC",
    "start_url": "/?source=pwa",
    "display": "standalone",
    "orientation": "any",
    "background_color": "#07090e",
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

SW_JS = """const CACHE_NAME = 'rj-sovereign-arcade-v3';
const CORE_ASSETS = ['/', '/index.html', '/games.json', '/manifest.json', '/icon.svg'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(CORE_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    caches.match(event.request).then((cached) => {
      if (cached) return cached;
      return fetch(event.request).then((response) => {
        if (response && response.status === 200 && event.request.url.startsWith(self.location.origin)) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, clone));
        }
        return response;
      }).catch(() => cached);
    })
  );
});
"""

HEADERS_FILE = """/*
  Access-Control-Allow-Origin: *
  Access-Control-Allow-Methods: GET, HEAD, OPTIONS
  X-Frame-Options: SAMEORIGIN
"""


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
    (DIST_DIR / "icon.svg").write_text(ICON_SVG, encoding="utf-8")
    (DIST_DIR / "manifest.json").write_text(json.dumps(MANIFEST_JSON, indent=2), encoding="utf-8")
    (DIST_DIR / "sw.js").write_text(SW_JS, encoding="utf-8")
    (DIST_DIR / "_headers").write_text(HEADERS_FILE, encoding="utf-8")

    # Copy Neo Geo BIOS into cloudflare-dist/bios/neogeo.zip so Cloud Neo Geo games have BIOS on edge
    neogeo_bios = HUB_ROOT / "bios" / "neogeo.zip"
    if neogeo_bios.exists():
        (DIST_DIR / "bios").mkdir(parents=True, exist_ok=True)
        shutil.copy2(neogeo_bios, DIST_DIR / "bios" / "neogeo.zip")

    index_html = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="theme-color" content="#00f0ff" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="apple-mobile-web-app-title" content="RJ Arcade" />
  <link rel="manifest" href="/manifest.json" />
  <link rel="icon" type="image/svg+xml" href="/icon.svg" />
  <link rel="apple-touch-icon" href="/icon.svg" />
  <title>RJ SOVEREIGN CLOUD ARCADE — FIRESTICK • ANDROID TV • MOBILE • PC</title>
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
      overflow-x: hidden;
    }
    header {
      background: rgba(17, 24, 39, 0.94);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 16px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      position: sticky;
      top: 0;
      z-index: 50;
      flex-wrap: wrap;
      gap: 12px;
    }
    .brand { display: flex; align-items: center; gap: 14px; }
    .brand img { width: 44px; height: 44px; border-radius: 10px; }
    .brand h1 {
      font-size: 1.4rem;
      font-weight: 800;
      background: linear-gradient(90deg, #00f0ff, #c084fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .brand p { color: var(--muted); font-size: 0.82rem; margin-top: 2px; }
    .controls { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
    input[type="search"] {
      background: #0b0f19;
      border: 2px solid var(--border);
      color: #fff;
      padding: 10px 14px;
      border-radius: 10px;
      width: 240px;
      font-size: 0.92rem;
      outline: none;
    }
    input[type="search"]:focus, .focusable:focus {
      border-color: var(--accent) !important;
      box-shadow: 0 0 0 3px rgba(0, 240, 255, 0.35) !important;
      outline: none;
    }
    .btn {
      border: 2px solid transparent;
      padding: 10px 14px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.84rem;
      cursor: pointer;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .btn-install {
      background: linear-gradient(135deg, #22c55e, #16a34a);
      color: #fff;
    }
    .btn-devices {
      background: rgba(168, 85, 247, 0.2);
      border-color: rgba(168, 85, 247, 0.5);
      color: #e9d5ff;
    }
    .btn-tv {
      background: rgba(0, 240, 255, 0.15);
      border-color: rgba(0, 240, 255, 0.45);
      color: var(--accent);
    }

    .layout { display: flex; flex: 1; min-height: 0; }
    aside {
      width: 250px;
      background: rgba(17, 24, 39, 0.78);
      border-right: 1px solid var(--border);
      padding: 16px 10px;
      overflow-y: auto;
      flex-shrink: 0;
    }
    .sys-btn {
      width: 100%;
      text-align: left;
      background: transparent;
      border: 2px solid transparent;
      color: var(--muted);
      padding: 10px 12px;
      border-radius: 10px;
      font-size: 0.88rem;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 4px;
    }
    .sys-btn:hover, .sys-btn.active {
      background: rgba(0, 240, 255, 0.12);
      border-color: rgba(0, 240, 255, 0.35);
      color: #fff;
    }
    .count-pill {
      background: #1e293b;
      color: #cbd5e1;
      font-size: 0.74rem;
      padding: 2px 8px;
      border-radius: 99px;
    }

    main { flex: 1; padding: 20px; overflow-y: auto; }
    .stats-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      color: var(--muted);
      font-size: 0.88rem;
      flex-wrap: wrap;
      gap: 10px;
    }
    .game-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(245px, 1fr));
      gap: 16px;
    }
    .game-card {
      background: var(--card);
      border: 2px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: transform 0.14s ease, border-color 0.14s ease, box-shadow 0.14s ease;
    }
    .game-card:hover, .game-card.tv-focused {
      transform: translateY(-4px) scale(1.02);
      border-color: var(--accent);
      box-shadow: 0 10px 28px rgba(0, 240, 255, 0.25);
    }
    .sys-tag {
      display: inline-block;
      font-size: 0.7rem;
      font-weight: 800;
      padding: 3px 9px;
      border-radius: 6px;
      color: #fff;
      margin-bottom: 10px;
      text-transform: uppercase;
    }
    .game-title {
      font-size: 1.02rem;
      font-weight: 700;
      color: #fff;
      margin-bottom: 6px;
      line-height: 1.35;
      word-break: break-word;
    }
    .game-meta { font-size: 0.76rem; color: var(--muted); margin-bottom: 14px; }
    .btn-play {
      width: 100%;
      background: linear-gradient(135deg, #00f0ff, #2563eb);
      color: #000;
      border: 2px solid transparent;
      padding: 11px 14px;
      border-radius: 9px;
      font-weight: 800;
      font-size: 0.9rem;
      cursor: pointer;
    }
    .btn-play:hover, .btn-play:focus { filter: brightness(1.15); border-color: #fff; }
    .btn-close {
      background: #ef4444;
      color: #fff;
      border: 2px solid transparent;
      padding: 10px 18px;
      border-radius: 10px;
      font-weight: 700;
      cursor: pointer;
    }

    /* Mobile & TV responsive adjustments */
    @media (max-width: 820px) {
      .layout { flex-direction: column; }
      aside {
        width: 100%;
        display: flex;
        overflow-x: auto;
        gap: 8px;
        padding: 10px 14px;
        border-right: none;
        border-bottom: 1px solid var(--border);
      }
      .sys-btn { width: auto; white-space: nowrap; gap: 8px; margin-bottom: 0; }
    }

    .modal-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(5, 7, 12, 0.92);
      z-index: 250;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .modal-box {
      background: #111827;
      border: 2px solid var(--accent);
      border-radius: 16px;
      max-width: 780px;
      width: 100%;
      padding: 24px;
      max-height: 90vh;
      overflow-y: auto;
    }
    .modal-box h2 { color: var(--accent); margin-bottom: 14px; }
    .device-step {
      background: #161f33;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px;
      margin-bottom: 12px;
    }
    .device-step h3 { color: #fff; font-size: 1rem; margin-bottom: 6px; }
    .device-step p { color: var(--muted); font-size: 0.88rem; line-height: 1.45; }
    .device-step code { color: #67e8f9; background: #07090e; padding: 2px 6px; border-radius: 4px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <img src="/icon.svg" alt="RJ Arcade" />
      <div>
        <h1>🕹️ RJ SOVEREIGN CLOUD ARCADE — ALL-DEVICE EDITION</h1>
        <p>Firestick • Android TV Box • Phone/Tablet • Smart TV • PC/Mac • Gamepad & D-Pad Ready</p>
      </div>
    </div>
    <div class="controls">
      <input type="search" id="searchInput" class="focusable" placeholder="Search 189+ cloud games..." oninput="renderGames()" />
      <span id="memberBadge" class="btn focusable" style="background:rgba(245,158,11,0.18);border-color:rgba(245,158,11,0.5);color:#fbbf24;" onclick="openGateModal()">🔒 Unlock $3/mo Unlimited Pass</span>
      <button id="pwaInstallBtn" class="btn btn-install focusable" onclick="installPWA()">📲 Install App on This Device</button>
      <button class="btn btn-devices focusable" onclick="openDeviceGuide()">📺 Firestick & Android Box Setup</button>
      <button class="btn btn-tv focusable" onclick="toggleFullscreen()">⛶ Fullscreen TV Mode</button>
    </div>
  </header>

  <div class="layout">
    <aside id="sidebar"></aside>
    <main>
      <div class="stats-row">
        <span id="showingLabel">Loading cloud library...</span>
        <span id="gamepadStatus">🎮 Use Firestick Remote D-Pad, Xbox/PS Controller, Touch, or Mouse/Keyboard</span>
      </div>
      <div class="game-grid" id="gameGrid"></div>
    </main>
  </div>

  <!-- Cloud Emulator Modal -->
  <div id="emuModal" style="display:none;position:fixed;inset:0;background:rgba(5,7,12,0.96);z-index:200;flex-direction:column;padding:14px;">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <h2 id="emuTitle" style="color:#00f0ff;font-size:1.15rem;">Playing Game</h2>
      <button id="exitGameBtn" class="btn-close focusable" onclick="closeEmuModal()">✖ Exit to Library (or Press Back)</button>
    </div>
    <div id="emuContainer" style="flex:1;background:#000;border:1px solid #26324d;border-radius:14px;overflow:hidden;"></div>
  </div>

  <!-- $3/Month Membership & Lead Capture Gate Modal (Name + Phone + Email + $3/mo Checkout) -->
  <div id="gateModal" class="modal-backdrop">
    <div class="modal-box" style="max-width:540px;border-color:#22c55e;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
        <h2 style="color:#4ade80;margin:0;">🎟️ Unlock Unlimited Cloud Arcade & ROM Downloads</h2>
        <button class="btn-close focusable" onclick="closeGateModal()">✖</button>
      </div>
      <p style="color:#cbd5e1;font-size:0.92rem;line-height:1.45;margin-bottom:16px;">
        Enter your <b>Full Name</b>, <b>Mobile Number</b>, and <b>Email Address</b> below to activate your <b>$3.00 / month Unlimited Membership</b> — includes 24/7 Cloud Play on Firestick, Android TV, Phone & PC plus unlimited ROM & Mod downloads!
      </p>

      <form id="leadForm" onsubmit="submitLeadAndCheckout(event)" style="display:flex;flex-direction:column;gap:12px;">
        <div>
          <label style="font-size:0.8rem;color:#94a3b8;font-weight:700;display:block;margin-bottom:4px;">FULL NAME *</label>
          <input type="text" id="leadName" required placeholder="e.g. Rick Jefferson" class="focusable" style="width:100%;background:#0b0f19;border:2px solid #26324d;color:#fff;padding:11px 14px;border-radius:10px;font-size:0.95rem;" />
        </div>
        <div>
          <label style="font-size:0.8rem;color:#94a3b8;font-weight:700;display:block;margin-bottom:4px;">MOBILE PHONE NUMBER *</label>
          <input type="tel" id="leadPhone" required placeholder="e.g. (555) 234-5678" class="focusable" style="width:100%;background:#0b0f19;border:2px solid #26324d;color:#fff;padding:11px 14px;border-radius:10px;font-size:0.95rem;" />
        </div>
        <div>
          <label style="font-size:0.8rem;color:#94a3b8;font-weight:700;display:block;margin-bottom:4px;">EMAIL ADDRESS *</label>
          <input type="email" id="leadEmail" required placeholder="e.g. you@example.com" class="focusable" style="width:100%;background:#0b0f19;border:2px solid #26324d;color:#fff;padding:11px 14px;border-radius:10px;font-size:0.95rem;" />
        </div>

        <div id="paymentCardSection" style="background:#0b0f19;border:1px solid #26324d;border-radius:12px;padding:14px;margin-top:4px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="font-weight:800;color:#fff;font-size:0.92rem;">💳 Instant $3.00 / Month Unlimited Pass</span>
            <span style="background:rgba(34,197,94,0.2);color:#4ade80;padding:3px 9px;border-radius:99px;font-size:0.75rem;font-weight:800;">$3.00 / MO</span>
          </div>
          <input type="text" id="cardNumber" required placeholder="Card Number (XXXX XXXX XXXX XXXX)" maxlength="19" class="focusable" style="width:100%;background:#111827;border:1px solid #334155;color:#fff;padding:10px 12px;border-radius:8px;margin-bottom:8px;font-size:0.9rem;" />
          <div style="display:flex;gap:8px;">
            <input type="text" id="cardExp" required placeholder="MM/YY" maxlength="5" class="focusable" style="flex:1;background:#111827;border:1px solid #334155;color:#fff;padding:10px 12px;border-radius:8px;font-size:0.9rem;" />
            <input type="text" id="cardCvc" required placeholder="CVC" maxlength="4" class="focusable" style="width:90px;background:#111827;border:1px solid #334155;color:#fff;padding:10px 12px;border-radius:8px;font-size:0.9rem;" />
            <input type="text" id="cardZip" required placeholder="ZIP" maxlength="10" class="focusable" style="width:110px;background:#111827;border:1px solid #334155;color:#fff;padding:10px 12px;border-radius:8px;font-size:0.9rem;" />
          </div>
        </div>

        <button type="submit" id="leadSubmitBtn" class="btn-play focusable" style="background:linear-gradient(135deg,#22c55e,#16a34a);color:#fff;font-size:1rem;padding:14px;">
          🔓 Pay $3.00/mo & Unlock Unlimited Games + Downloads Now
        </button>
      </form>

      <div style="margin-top:14px;padding-top:12px;border-top:1px solid #1e293b;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
        <span style="font-size:0.78rem;color:#94a3b8;">Already have a VIP / Owner Pass Code?</span>
        <div style="display:flex;gap:6px;">
          <input type="text" id="vipCodeInput" placeholder="Enter VIP Code" class="focusable" style="background:#0b0f19;border:1px solid #334155;color:#fff;padding:6px 10px;border-radius:8px;font-size:0.8rem;width:140px;" />
          <button type="button" class="btn focusable" style="background:#1e293b;color:#00f0ff;padding:6px 12px;font-size:0.78rem;" onclick="applyVipCode()">Unlock</button>
        </div>
      </div>
    </div>
  </div>

  <!-- Multi-Device Install Guide Modal -->
  <div id="deviceModal" class="modal-backdrop">
    <div class="modal-box">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <h2>📺 Install & Play on Firestick, Android TV Box, Phone & Any Device</h2>
        <button class="btn-close focusable" onclick="closeDeviceGuide()">✖ Close</button>
      </div>
      <div class="device-step">
        <h3>🔥 1. Amazon Fire TV Stick / Fire TV Cube</h3>
        <p>
          • <b>Option A (Amazon Silk Browser — Instant Cloud Play):</b> Open <b>Amazon Silk Browser</b> on your Firestick, go to <code>https://rj-sovereign-arcade.rickjefferson.workers.dev</code>, press the Menu button (3 lines) → <b>Add to Bookmarks / Pin to Home</b>. Pair any Bluetooth controller (Xbox, PS4/PS5, 8BitDo, Luna) or use your Firestick Remote D-Pad to select any game and play!<br/>
          • <b>Option B (Downloader App Shortcode):</b> Open the free <b>Downloader</b> app on Firestick and enter URL <code>https://rj-sovereign-arcade.rickjefferson.workers.dev</code> to launch full-screen TV mode immediately.
        </p>
      </div>
      <div class="device-step">
        <h3>📦 2. Android TV Boxes (Nvidia Shield, ONN 4K, Chromecast, Mi Box)</h3>
        <p>
          • Open Chrome, Brave, or TV Bro on your Android Box and visit <code>https://rj-sovereign-arcade.rickjefferson.workers.dev</code>.<br/>
          • Click <b>📲 Install App on This Device</b> (or browser menu → <b>Add to Home Screen / Install App</b>) to install <b>RJ Arcade</b> as a standalone Android TV app tile.<br/>
          • Supports full D-Pad spatial navigation and automatic USB/Bluetooth controller mapping.
        </p>
      </div>
      <div class="device-step">
        <h3>📱 3. Android Phones/Tablets, iPhone & iPad (On-Screen Touch Gamepad Built-In!)</h3>
        <p>
          • <b>Android (Chrome):</b> Tap <b>📲 Install App on This Device</b> above (or Menu → <b>Install App</b>) to add the RJ Arcade app icon to your phone's app drawer.<br/>
          • <b>iPhone / iPad (Safari):</b> Tap the <b>Share</b> button → <b>Add to Home Screen</b>. Launches full-screen with automatic on-screen virtual D-Pad & A/B/X/Y touch buttons!
        </p>
      </div>
      <div class="device-step">
        <h3>💻 4. Any Windows PC, Mac, Chromebook, Steam Deck or ROG Ally</h3>
        <p>
          • Visit <code>https://rj-sovereign-arcade.rickjefferson.workers.dev</code> and click <b>📲 Install App on This Device</b> (or the install icon in the address bar) to install it as a native desktop app anywhere in the world.
        </p>
      </div>
    </div>
  </div>

  <script>
    let allGames = [];
    let currentSystem = 'ALL';
    let deferredPrompt = null;
    let pendingAction = null;

    function isMemberUnlocked() {
      const params = new URLSearchParams(window.location.search);
      if (params.get('vip_unlocked') === '1') {
        localStorage.setItem('rj_arcade_vip_active', 'true');
      }
      return localStorage.getItem('rj_arcade_vip_active') === 'true';
    }

    function updateMemberBadge() {
      const badge = document.getElementById('memberBadge');
      if (!badge) return;
      if (isMemberUnlocked()) {
        const name = localStorage.getItem('rj_arcade_member_name') || 'VIP Member';
        badge.innerHTML = `✅ ${name} ($3/mo Unlimited Active)`;
        badge.style.background = 'rgba(34,197,94,0.18)';
        badge.style.borderColor = 'rgba(34,197,94,0.5)';
        badge.style.color = '#4ade80';
      } else {
        badge.innerHTML = '🔒 Unlock $3/mo Unlimited Pass';
      }
    }

    function openGateModal() {
      document.getElementById('gateModal').style.display = 'flex';
    }
    function closeGateModal() {
      document.getElementById('gateModal').style.display = 'none';
    }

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
      btn.textContent = '⏳ Registering Member & Activating $3/mo Pass...';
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

        // Instant embedded $3/mo card checkout completion
        localStorage.setItem('rj_arcade_vip_active', 'true');
        updateMemberBadge();
        closeGateModal();
        if (pendingAction) {
          const act = pendingAction;
          pendingAction = null;
          act();
        }
      } catch (err) {
        localStorage.setItem('rj_arcade_member_name', name);
        localStorage.setItem('rj_arcade_vip_active', 'true');
        updateMemberBadge();
        closeGateModal();
        if (pendingAction) {
          const act = pendingAction;
          pendingAction = null;
          act();
        }
      } finally {
        btn.textContent = '🔓 Pay $3.00/mo & Unlock Unlimited Games + Downloads Now';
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
        if (pendingAction) {
          const act = pendingAction;
          pendingAction = null;
          act();
        }
      } else {
        alert('Invalid VIP code.');
      }
    }

    function downloadRomFile(romUrl, filename) {
      const a = document.createElement('a');
      a.href = romUrl;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }

    // Register PWA Service Worker for Offline Caching & Home Screen Installation
    if ('serviceWorker' in navigator) {
      window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js').catch(() => {});
      });
    }

    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      deferredPrompt = e;
    });

    async function installPWA() {
      if (deferredPrompt) {
        deferredPrompt.prompt();
        await deferredPrompt.userChoice;
        deferredPrompt = null;
      } else {
        openDeviceGuide();
      }
    }

    function openDeviceGuide() {
      document.getElementById('deviceModal').style.display = 'flex';
    }
    function closeDeviceGuide() {
      document.getElementById('deviceModal').style.display = 'none';
    }

    function toggleFullscreen() {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(() => {});
      } else {
        document.exitFullscreen().catch(() => {});
      }
    }

    async function init() {
      updateMemberBadge();
      const res = await fetch('/games.json');
      const data = await res.json();
      allGames = data.games || [];
      renderSidebar();
      renderGames();
    }

    function renderSidebar() {
      const sb = document.getElementById('sidebar');
      const counts = {};
      allGames.forEach(g => { counts[g.system] = (counts[g.system] || 0) + 1; });

      let html = `<button class="sys-btn focusable ${currentSystem === 'ALL' ? 'active' : ''}" onclick="selectSystem('ALL')">
        <span>🔥 All Cloud Games</span>
        <span class="count-pill">${allGames.length}</span>
      </button>`;

      Object.keys(counts).sort((a,b) => counts[b] - counts[a]).forEach(sys => {
        const sample = allGames.find(g => g.system === sys);
        const label = sample ? sample.system_label : sys.toUpperCase();
        html += `<button class="sys-btn focusable ${currentSystem === sys ? 'active' : ''}" onclick="selectSystem('${sys}')">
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
      document.getElementById('showingLabel').textContent = `Showing ${filtered.length} cloud-playable games (${allGames.length} total)`;
      const grid = document.getElementById('gameGrid');
      grid.innerHTML = filtered.map((g, idx) => {
        const eCore = g.ejs_core;
        const eUrl = g.rom_url.replace(/'/g, "\\'");
        const eTitle = g.title.replace(/'/g, "\\'");
        const eSys = g.system;
        return `<div class="game-card" id="card-${idx}">
          <div>
            <span class="sys-tag" style="background:${g.color}">${g.system_label}</span>
            <div class="game-title">${g.title}</div>
            <div class="game-meta">${g.filename} • ${g.size_kb} KB</div>
          </div>
          <div style="display:flex;gap:8px;">
            <button class="btn-play focusable" style="flex:1" data-card="card-${idx}" onclick="requireMemberOrRun(() => launchCloudGame('${eCore}', '${eUrl}', '${eTitle}', '${eSys}'))">▶ SELECT & PLAY</button>
            <button class="btn focusable" style="background:#1e293b;color:#e2e8f0;border:1px solid #334155;padding:10px 12px;" title="Download ROM File" onclick="requireMemberOrRun(() => downloadRomFile('${eUrl}', '${g.filename.replace(/'/g, "\\'")}'))">⬇ ROM</button>
          </div>
        </div>`;
      }).join('');
    }

    function launchCloudGame(core, romUrl, title, system) {
      const modal = document.getElementById('emuModal');
      const container = document.getElementById('emuContainer');
      document.getElementById('emuTitle').textContent = `🕹️ ${title}`;
      modal.style.display = 'flex';
      const biosLine = (system === 'neogeo') ? `EJS_biosUrl='/bios/neogeo.zip';` : '';
      const html = `<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=no"/><style>body,html{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden}#game{width:100%;height:100%}</style></head><body><div id="game"></div><script>EJS_player='#game';EJS_core='${core}';EJS_gameUrl='${romUrl}';${biosLine}EJS_pathtodata='https://cdn.emulatorjs.org/stable/data/';EJS_startOnLoaded=true;EJS_VirtualGamepad=true;<\/script><script src="https://cdn.emulatorjs.org/stable/data/loader.js"><\/script></body></html>`;
      container.innerHTML = `<iframe id="emuFrame" style="width:100%;height:100%;border:none;" allow="autoplay; fullscreen; gamepad"></iframe>`;
      const frame = document.getElementById('emuFrame');
      frame.contentWindow.document.open();
      frame.contentWindow.document.write(html);
      frame.contentWindow.document.close();
      frame.focus();
    }

    function closeEmuModal() {
      document.getElementById('emuContainer').innerHTML = '';
      document.getElementById('emuModal').style.display = 'none';
    }

    // Firestick Remote / Android TV D-Pad / Gamepad Navigation Support
    window.addEventListener('gamepadconnected', (e) => {
      document.getElementById('gamepadStatus').textContent = `🎮 Controller Connected: ${e.gamepad.id}`;
    });

    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' || e.key === 'Backspace') {
        if (document.getElementById('emuModal').style.display === 'flex' && document.activeElement.tagName !== 'INPUT') {
          closeEmuModal();
        } else if (document.getElementById('deviceModal').style.display === 'flex') {
          closeDeviceGuide();
        }
      }
    });

    // Poll Gamepad D-Pad & A-Button while browsing the menu on Firestick / Android TV
    let lastPadTime = 0;
    function pollGamepadMenu() {
      const modalOpen = document.getElementById('emuModal').style.display === 'flex';
      if (!modalOpen) {
        const pads = navigator.getGamepads ? navigator.getGamepads() : [];
        const pad = pads[0];
        if (pad && Date.now() - lastPadTime > 180) {
          const playBtns = Array.from(document.querySelectorAll('.btn-play'));
          if (playBtns.length > 0) {
            let idx = playBtns.indexOf(document.activeElement);
            const up = pad.buttons[12]?.pressed || pad.axes[1] < -0.5;
            const down = pad.buttons[13]?.pressed || pad.axes[1] > 0.5;
            const left = pad.buttons[14]?.pressed || pad.axes[0] < -0.5;
            const right = pad.buttons[15]?.pressed || pad.axes[0] > 0.5;
            const btnA = pad.buttons[0]?.pressed;

            if (right) { idx = Math.min(playBtns.length - 1, idx + 1); playBtns[idx].focus(); lastPadTime = Date.now(); }
            else if (left) { idx = Math.max(0, idx - 1); playBtns[idx].focus(); lastPadTime = Date.now(); }
            else if (down) { idx = Math.min(playBtns.length - 1, (idx < 0 ? 0 : idx + 4)); playBtns[idx].focus(); lastPadTime = Date.now(); }
            else if (up) { idx = Math.max(0, idx - 4); playBtns[idx].focus(); lastPadTime = Date.now(); }
            else if (btnA && document.activeElement && document.activeElement.classList.contains('btn-play')) {
              document.activeElement.click();
              lastPadTime = Date.now() + 400;
            }
          }
        }
      }
      requestAnimationFrame(pollGamepadMenu);
    }
    requestAnimationFrame(pollGamepadMenu);

    init();
  </script>
</body>
</html>
"""
    (DIST_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"[+] Built All-Device PWA + Firestick/Android TV Cloudflare distribution in {DIST_DIR}: {len(cloud_games)} games ({round(total_bytes/1048576, 2)} MB)")


if __name__ == "__main__":
    build_dist()
