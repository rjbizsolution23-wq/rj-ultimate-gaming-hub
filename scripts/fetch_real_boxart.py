#!/usr/bin/env python3
"""
RJ SOVEREIGN REAL BOX-ART & GAME COVER SCRAPER (scripts/fetch_real_boxart.py)
Fetches authentic, high-resolution retail Box-Art & Arcade Cabinet Flyers/Titles for every installed game
from the official Libretro Thumbnails repositories (`https://thumbnails.libretro.com/` and GitHub trees),
saves them locally into `covers/<system>/<game>.png`, and outputs `configs/covers_manifest.json`.
"""

import concurrent.futures
import difflib
import json
import os
import re
import shutil
import ssl
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HUB_ROOT = Path(r"C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub")
COVERS_DIR = HUB_ROOT / "covers"
MANIFEST_OUT = HUB_ROOT / "configs" / "covers_manifest.json"
sys.path.insert(0, str(HUB_ROOT))

import build_cloudflare_site as bcs
import rj_play_ui as play_ui

SSL_CTX = ssl._create_unverified_context()
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RJ-Sovereign-BoxArtScraper/2.0"

# Map our system IDs to Official Libretro Thumbnail GitHub Repository Names
LIBRETRO_THUMB_REPOS = {
    "snes": ("Nintendo_-_Super_Nintendo_Entertainment_System", "Nintendo - Super Nintendo Entertainment System"),
    "nes": ("Nintendo_-_Nintendo_Entertainment_System", "Nintendo - Nintendo Entertainment System"),
    "n64": ("Nintendo_-_Nintendo_64", "Nintendo - Nintendo 64"),
    "gb": ("Nintendo_-_Game_Boy", "Nintendo - Game Boy"),
    "gbc": ("Nintendo_-_Game_Boy_Color", "Nintendo - Game Boy Color"),
    "gba": ("Nintendo_-_Game_Boy_Advance", "Nintendo - Game Boy Advance"),
    "nds": ("Nintendo_-_Nintendo_DS", "Nintendo - Nintendo DS"),
    "megadrive": ("Sega_-_Mega_Drive_-_Genesis", "Sega - Mega Drive - Genesis"),
    "mastersystem": ("Sega_-_Master_System_-_Mark_III", "Sega - Master System - Mark III"),
    "gamegear": ("Sega_-_Game_Gear", "Sega - Game Gear"),
    "pcengine": ("NEC_-_PC_Engine_-_TurboGrafx_16", "NEC - PC Engine - TurboGrafx 16"),
    "atari2600": ("Atari_-_2600", "Atari - 2600"),
    "neogeo": ("SNK_-_Neo_Geo", "SNK - Neo Geo"),
    "mame": ("MAME", "MAME"),
    "arcade": ("MAME", "MAME"),
    "fbneo": ("FBNeo_-_Arcade_Games", "FBNeo - Arcade Games"),
    "scummvm": ("ScummVM", "ScummVM"),
}

# Known MAME / Neo Geo short ROM zip -> Full Arcade Title for accurate Boxart/Flyer matching
ARCADE_SHORTNAME_MAP = {
    "starfire": "Star Fire",
    "gridlee": "Gridlee",
    "alienar": "Alien Arena",
    "teetert": "Teeter Torture",
    "circus": "Circus",
    "robotbwl": "Robot Bowl",
    "carpolo": "Car Polo",
    "ripcord": "Rip Cord",
    "sidetrac": "Side Trak",
    "spectar": "Spectar",
    "targ": "Targ",
    "topgunnr": "Top Gunner",
    "crash": "Crash",
    "fireone": "Fire One",
    "hardhat": "Hard Hat",
    "victory": "Victory",
    "2020bb": "2020 Super Baseball",
    "3countb": "3 Count Bout",
    "alpham2": "Alpha Mission II",
    "androdun": "Andro Dunos",
    "aodk": "Aggressors of Dark Kombat",
    "bbust2": "Beast Busters: Second Nightmare",
    "buriki": "Buriki One",
    "fatfurwa": "Fatal Fury: Wild Ambition",
    "roadedge": "Roads Edge",
    "sams64": "Samurai Shodown 64",
    "sams64_2": "Samurai Shodown: Warriors Rage",
    "xrally": "Xtreme Rally",
}


def normalize_key(text: str) -> str:
    t = os.path.splitext(text)[0].lower()
    # Remove parenthetical region/version tags for fuzzy core title matching
    t = re.sub(r"\([^)]*\)", " ", t)
    t = re.sub(r"\[[^\]]*\]", " ", t)
    t = re.sub(r"[^a-z0-9]+", " ", t).strip()
    return t


def _get_gh_token() -> str:
    try:
        import subprocess
        env = dict(os.environ)
        env.pop("GITHUB_TOKEN", None)
        env.pop("GH_TOKEN", None)
        res = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, env=env)
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    return ""

GH_TOKEN = _get_gh_token()


def fetch_directory_index(repo_tuple: tuple[str, str], subfolder: str = "Named_Boxarts") -> dict[str, str]:
    """Queries GitHub Git Trees API for libretro-thumbnails/<gh_repo> to index every .png in <subfolder>/"""
    gh_repo, cdn_folder = repo_tuple
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if GH_TOKEN:
        headers["Authorization"] = f"Bearer {GH_TOKEN}"

    mapping = {}
    try:
        # 1. Get top-level tree to find the SHA of Named_Boxarts or Named_Titles
        root_url = f"https://api.github.com/repos/libretro-thumbnails/{gh_repo}/git/trees/master"
        req = urllib.request.Request(root_url, headers=headers)
        with urllib.request.urlopen(req, timeout=20, context=SSL_CTX) as resp:
            root_data = json.loads(resp.read().decode("utf-8"))
        sub_sha = None
        for node in root_data.get("tree", []):
            if node.get("path") == subfolder and node.get("type") == "tree":
                sub_sha = node.get("sha")
                break
        if not sub_sha:
            return mapping

        # 2. Fetch the subtree of all .png files in that folder
        sub_url = f"https://api.github.com/repos/libretro-thumbnails/{gh_repo}/git/trees/{sub_sha}"
        req2 = urllib.request.Request(sub_url, headers=headers)
        with urllib.request.urlopen(req2, timeout=25, context=SSL_CTX) as resp2:
            sub_data = json.loads(resp2.read().decode("utf-8"))

        for node in sub_data.get("tree", []):
            fname = node.get("path", "")
            if not fname.lower().endswith(".png"):
                continue
            raw_url = f"https://raw.githubusercontent.com/libretro-thumbnails/{gh_repo}/master/{subfolder}/{urllib.parse.quote(fname)}"
            norm = normalize_key(fname)
            if norm not in mapping or ("(USA" in fname or "(World" in fname):
                mapping[norm] = raw_url
            exact_stem = os.path.splitext(fname)[0].lower()
            mapping[exact_stem] = raw_url
    except Exception as e:
        print(f"  [!] Could not index {gh_repo}/{subfolder}: {e}")
    return mapping


def find_best_cover_url(game: dict, sys_index: dict[str, str], titles_index: dict[str, str]) -> str | None:
    fname = game["filename"]
    stem = os.path.splitext(fname)[0]
    pretty = game["pretty_title"]

    # 1. Exact stem match (e.g. "007 - NightFire (USA, Europe) (En,Fr,De)")
    if stem.lower() in sys_index:
        return sys_index[stem.lower()]

    # 2. Check Arcade shortname map
    mapped_title = ARCADE_SHORTNAME_MAP.get(stem.lower(), pretty)

    # 3. Normalized core title match
    for candidate in (stem, mapped_title, pretty):
        norm = normalize_key(candidate)
        if norm in sys_index:
            return sys_index[norm]
        if norm in titles_index:
            return titles_index[norm]

    # 4. Fuzzy match against normalized keys in sys_index
    norm_target = normalize_key(mapped_title)
    if not norm_target:
        return None

    # Fast prefix / substring check first
    for k, url in sys_index.items():
        if len(norm_target) >= 4 and (k == norm_target or k.startswith(norm_target + " ") or norm_target.startswith(k + " ")):
            return url

    matches = difflib.get_close_matches(norm_target, list(sys_index.keys()), n=1, cutoff=0.72)
    if matches:
        return sys_index[matches[0]]

    matches_t = difflib.get_close_matches(norm_target, list(titles_index.keys()), n=1, cutoff=0.72)
    if matches_t:
        return titles_index[matches_t[0]]

    return None


def download_cover(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 512:
        return True
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=25, context=SSL_CTX) as resp, open(dest, "wb") as out:
            shutil.copyfileobj(resp, out)
        return True
    except Exception:
        if dest.exists():
            dest.unlink(missing_ok=True)
        return False


def main() -> None:
    print("=" * 80)
    print("  RJ SOVEREIGN REAL BOX-ART & GAME COVER SCRAPER (LIBRETRO THUMBNAILS CDN)")
    print("=" * 80)
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    all_games = play_ui.scan_all_playable_games()
    for g in all_games:
        g["pretty_title"] = bcs.prettify_rom_title(g["filename"], g["system"])

    systems_needed = sorted({g["system"] for g in all_games if g["system"] in LIBRETRO_THUMB_REPOS})
    boxart_indexes: dict[str, dict[str, str]] = {}
    title_indexes: dict[str, dict[str, str]] = {}

    for sys_id in systems_needed:
        repo = LIBRETRO_THUMB_REPOS[sys_id]
        print(f"-> Indexing official box-art catalog for [{sys_id.upper()}] ({repo})...")
        boxart_indexes[sys_id] = fetch_directory_index(repo, "Named_Boxarts")
        title_indexes[sys_id] = fetch_directory_index(repo, "Named_Titles")
        # For Neo Geo, also merge MAME/FBNeo indexes for 3D Hyper Neo Geo 64 / MVS arcade flyers
        if sys_id == "neogeo":
            mame_idx = fetch_directory_index(LIBRETRO_THUMB_REPOS["mame"], "Named_Boxarts")
            mame_titles = fetch_directory_index(LIBRETRO_THUMB_REPOS["mame"], "Named_Titles")
            boxart_indexes[sys_id].update(mame_idx)
            title_indexes[sys_id].update(mame_titles)
        print(f"   [+] Indexed {len(boxart_indexes[sys_id])} Boxarts + {len(title_indexes[sys_id])} Title screens.")

    manifest = {}
    tasks = []
    for g in all_games:
        sys_id = g["system"]
        b_idx = boxart_indexes.get(sys_id, {})
        t_idx = title_indexes.get(sys_id, {})
        cover_url = find_best_cover_url(g, b_idx, t_idx)
        if cover_url:
            safe_stem = re.sub(r"[^a-zA-Z0-9._-]+", "_", os.path.splitext(g["filename"])[0])
            rel_cover = f"covers/{sys_id}/{safe_stem}.png"
            dest_path = HUB_ROOT / rel_cover
            tasks.append((g["id"], g["pretty_title"], cover_url, dest_path, "/" + rel_cover))

    print(f"\n>>> Matched {len(tasks)}/{len(all_games)} games to official Box-Art & Arcade Covers! Downloading in parallel...")

    def _dl_worker(item):
        gid, title, url, dest, web_path = item
        ok = download_cover(url, dest)
        return gid, title, url, web_path, ok

    downloaded = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        for gid, title, url, web_path, ok in pool.map(_dl_worker, tasks):
            if ok:
                downloaded += 1
                manifest[gid] = {"local_cover": web_path, "remote_cover": url}
            else:
                manifest[gid] = {"local_cover": url, "remote_cover": url}

    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_OUT.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("=" * 80)
    print(f"  [+] Downloaded {downloaded} Real High-Res Box-Art Covers into {COVERS_DIR}")
    print(f"  [+] Saved Cover Manifest -> {MANIFEST_OUT}")
    print("=" * 80)


if __name__ == "__main__":
    main()
