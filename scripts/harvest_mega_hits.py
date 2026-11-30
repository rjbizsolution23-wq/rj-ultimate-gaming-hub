#!/usr/bin/env python3
"""
RJ SOVEREIGN MEGA-HIT HARVESTER (scripts/harvest_mega_hits.py)
Searches and downloads iconic Mario, Sonic, Zelda, Chrono Trigger, Final Fantasy, Dragon Quest,
Pokemon, Breath of Fire, EarthBound, Secret of Mana, Super Metroid, Castlevania, Mega Man,
Donkey Kong, Street Fighter, Mortal Kombat, Golden Axe, Streets of Rage, Phantasy Star,
Shining Force, Fire Emblem, Metal Slug, and King of Fighters titles from our verified
Internet Archive collections (`MySnesRoms`, `sega-genesis-romset-ultra-usa`, `roms_gba`,
`gbc-roms`, `dragon-battle-world-demo-aftermarket-unl`, `cr-sms-fullset`, `turbografx-16-usa-roms`,
`neogeoaesmvscomplete`, `atari-2600-roms-usa`).
"""

import concurrent.futures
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
ROMS_DIR = HUB_ROOT / "roms"
sys.path.insert(0, str(HUB_ROOT))

import rj_archive_harvester as harv

SSL_CTX = ssl._create_unverified_context()
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RJ-Sovereign-MegaHits/2.0"

# Target keywords per console system to prioritize iconic Mario, Sonic, RPGs, JRPGs, and Action classics
SYSTEM_MEGA_KEYWORDS = {
    "snes": [
        "mario", "zelda", "chrono", "finalfantasy", "final fantasy", "breathoffire", "breath of fire",
        "earthbound", "secretofmana", "secret of mana", "metroid", "donkeykong", "donkey kong",
        "megaman", "mega man", "castlevania", "streetfighter", "street fighter", "contra",
        "kirby", "starfox", "star fox", "f-zero", "fzero", "illusionofgaia", "terranigma",
        "lufia", "supermariorpg", "dragonquest", "talesofphantasia", "ys", "ogrebattle",
        "frontmission", "bahamut", "shadowrun", "actraiser", "soulblazer", "harvestmoon",
        "mortalkombat", "turtles", "sunsetriders", "bomberman"
    ],
    "megadrive": [
        "sonic", "phantasy star", "shining force", "streets of rage", "golden axe",
        "castlevania", "contra", "shinobi", "gunstar heroes", "comix zone", "earthworm jim",
        "mortal kombat", "street fighter", "beyond oasis", "landstalker", "crusader of centy",
        "sword of vermilion", "uncharted waters", "shadowrun", "langrisser", "warsong",
        "toeJam", "vectorman", "ristar", "altered beast", "ghouls", "strider", "outRun",
        "after burner", "double dragon", "tmnt", "turtles", "spider-man", "x-men"
    ],
    "gba": [
        "mario", "zelda", "pokemon", "final fantasy", "fire emblem", "golden sun",
        "breath of fire", "castlevania", "metroid", "sonic", "mega man", "kirby",
        "dragon ball", "tactics ogre", "advance wars", "kingdom hearts", "mother 3",
        "tales of phantasia", "lunar", "shining soul", "shining force", "sword of mana",
        "donkey kong", "wario", "f-zero", "street fighter", "metal slug"
    ],
    "gbc": [
        "mario", "zelda", "pokemon", "dragon warrior", "dragon quest", "final fantasy",
        "lufia", "metal gear", "Wario", "donkey kong", "mega man", "castlevania",
        "harvest moon", "shantae", "tetris", "bomberman", "resident evil"
    ],
    "gb": [
        "mario", "zelda", "pokemon", "final fantasy", "dragon warrior", "metroid",
        "kirby", "castlevania", "mega man", "donkey kong", "wario", "tetris",
        "contra", "gargoyle", "mystic quest", "saga"
    ],
    "mastersystem": [
        "sonic", "phantasy star", "alex kidd", "wonder boy", "golden axe",
        "shinobi", "double dragon", "out run", "space harrier", "ys", "ghouls",
        "rastan", "bubble bobble", "R-Type", "castle of illusion"
    ],
    "pcengine": [
        "bonk", "bomberman", "Ys", "neutopia", "dungeon explorer", "military madness",
        "R-Type", "splatterhouse", "ninja spirit", "legendary axe", "cadash",
        "dragon's curse", "cosmic fantasy"
    ],
    "neogeo": [
        "mslug", "kof", "samsho", "fatfury", "garou", "lastblad", "sengoku",
        "shocktr", "blazstar", "pulstar", "maglord", "nam1975", "viewpoin",
        "windjamm", "turfmast", "RBFF", "whp", "aof", "svc"
    ],
    "atari2600": [
        "pac-man", "ms. pac-man", "space invaders", "pitfall", "frogger",
        "donkey kong", "mario bros", "dig dug", "centipede", "galaxian",
        "river raid", "missile command", "breakout", "kaboom", "q*bert", "yar"
    ],
}


def fetch_collection_metadata(identifier: str) -> list[dict]:
    url = f"https://archive.org/metadata/{identifier}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("files", [])
    except Exception as e:
        print(f"  [!] Failed metadata for {identifier}: {e}")
        return []


def score_filename(name: str, keywords: list[str]) -> int:
    low = name.lower()
    # Skip overly huge files (>8MB) so they stream fast on Cloudflare edge
    score = 0
    for kw in keywords:
        if kw.lower() in low:
            score += 10
            # Prefer USA / World / English versions over prototypes or foreign-only dumps
            if "(usa" in low or "(world" in low or "u.smc" in low:
                score += 5
            if "beta" in low or "proto" in low or "demo" in low:
                score -= 4
            break
    return score


def harvest_system_hits(sys_id: str, max_add: int = 35) -> int:
    col = harv.ARCHIVE_COLLECTIONS.get(sys_id)
    if not col:
        return 0
    identifier = col["identifier"]
    valid_exts = col["valid_exts"]
    keywords = SYSTEM_MEGA_KEYWORDS.get(sys_id, [])

    print(f"\n>>> Scanning Archive.org/{identifier} for [{sys_id.upper()}] Mario, Sonic, RPGs & Mega-Hits...")
    files = fetch_collection_metadata(identifier)
    matches = []
    for f in files:
        name = f.get("name", "")
        if not name or name.startswith("__"):
            continue
        if not any(name.lower().endswith(ext) for ext in valid_exts):
            continue
        size = int(f.get("size", 0) or 0)
        if size > 7500000 or size < 1024:
            continue
        base_fname = os.path.basename(name)
        if (ROMS_DIR / sys_id / base_fname).exists():
            continue
        sc = score_filename(base_fname, keywords)
        if sc > 0:
            matches.append((sc, name, size))

    # Sort highest relevance score first, keeping diverse franchises
    matches.sort(key=lambda x: (-x[0], x[1]))

    # Deduplicate near-identical regional revisions so we get maximum variety of distinct games!
    seen_stems = set()
    curated = []
    for sc, rel_name, size in matches:
        base_fname = os.path.basename(rel_name)
        core_stem = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", os.path.splitext(base_fname)[0]).strip().lower()
        core_stem = re.sub(r"[^a-z0-9]", "", core_stem)[:16]
        if core_stem in seen_stems:
            continue
        seen_stems.add(core_stem)
        curated.append((rel_name, size))
        if len(curated) >= max_add:
            break

    print(f"  [i] Found {len(matches)} matching classics; downloading top {len(curated)} distinct titles for {sys_id.upper()}...")

    def _dl(item: tuple[str, int]) -> bool:
        rel_name, _ = item
        encoded = "/".join(urllib.parse.quote(p) for p in rel_name.split("/"))
        dl_url = f"https://archive.org/download/{identifier}/{encoded}"
        dest = ROMS_DIR / sys_id / os.path.basename(rel_name)
        return harv._download_url(dl_url, dest)

    added = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for ok in pool.map(_dl, curated):
            if ok:
                added += 1
    return added


def harvest_nes_classics() -> int:
    """Downloads individual NES classics from Archive.org's NESMegaPack201808 or open NES collections."""
    print("\n>>> Searching Archive.org for individual NES Mario, Zelda, RPG & Mega Man ROMs...")
    search_url = (
        "https://archive.org/advancedsearch.php?"
        "q=title%3A%28%22nes+roms%22+OR+%22nintendo+entertainment+system%22%29+AND+mediatype%3Asoftware"
        "&fl%5B%5D=identifier&rows=15&output=json"
    )
    req = urllib.request.Request(search_url, headers={"User-Agent": USER_AGENT})
    nes_keywords = [
        "super mario", "zelda", "final fantasy", "dragon warrior", "mega man",
        "castlevania", "metroid", "contra", "punch-out", "kirby", "donkey kong",
        "double dragon", "ninja gaiden", "tetris", "pac-man", "duck tales",
        "chip 'n dale", "river city", "crystalis", "earthbound", "mother", "turtles"
    ]
    added = 0
    try:
        with urllib.request.urlopen(req, timeout=20, context=SSL_CTX) as resp:
            docs = json.loads(resp.read().decode("utf-8")).get("response", {}).get("docs", [])
        for d in docs:
            ident = d.get("identifier")
            if not ident:
                continue
            files = fetch_collection_metadata(ident)
            nes_files = [
                f for f in files
                if f.get("name", "").lower().endswith(".nes")
                and 8192 <= int(f.get("size", 0) or 0) <= 2000000
            ]
            if len(nes_files) >= 10:
                print(f"  [+] Found individual NES ROM repository on Archive.org: {ident} ({len(nes_files)} .nes files)")
                seen = set()
                to_pull = []
                for f in nes_files:
                    bname = os.path.basename(f["name"])
                    if (ROMS_DIR / "nes" / bname).exists():
                        continue
                    if score_filename(bname, nes_keywords) > 0:
                        core = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", os.path.splitext(bname)[0]).strip().lower()
                        if core not in seen:
                            seen.add(core)
                            to_pull.append(f["name"])
                        if len(to_pull) >= 30:
                            break
                for rel_name in to_pull:
                    enc = "/".join(urllib.parse.quote(p) for p in rel_name.split("/"))
                    url = f"https://archive.org/download/{ident}/{enc}"
                    if harv._download_url(url, ROMS_DIR / "nes" / os.path.basename(rel_name)):
                        added += 1
                if added >= 15:
                    break
    except Exception as e:
        print(f"  [!] NES search note: {e}")
    return added


def main() -> None:
    print("=" * 82)
    print("  RJ SOVEREIGN MEGA-HIT HARVESTER — MARIO • SONIC • ZELDA • RPGS • JRPGS • ARCADE")
    print("=" * 82)
    total_new = 0
    total_new += harvest_nes_classics()
    for sys_id, limit in [
        ("snes", 40),
        ("megadrive", 35),
        ("gba", 35),
        ("gbc", 30),
        ("gb", 25),
        ("mastersystem", 20),
        ("pcengine", 20),
        ("neogeo", 18),
        ("atari2600", 20),
    ]:
        total_new += harvest_system_hits(sys_id, max_add=limit)

    print("=" * 82)
    print(f"  [+] MEGA-HIT HARVEST COMPLETE! Added {total_new} new Mario, Sonic, RPG, JRPG & Action Classics!")
    print("=" * 82)


if __name__ == "__main__":
    main()
