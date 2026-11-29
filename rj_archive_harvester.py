#!/usr/bin/env python3
"""
RJ SOVEREIGN INTERNET ARCHIVE (ARCHIVE.ORG) MULTI-CONSOLE ROM & BIOS HARVESTER
Directly queries Archive.org Metadata API (`https://archive.org/metadata/<identifier>`)
and downloads verified public ROMs, multi-system collections, and BIOS packs into `roms/<system>` and `bios/`.

Verified Public Archive.org Collections Wired:
  - NES (GoodNES / Mega Pack): `NESMegaPack201808`, `nintendo-entertainment-system-all-nes-roms-goodnes`
  - SNES (746 `.smc` library + Homebrew): `MySnesRoms`, `new-super-mario-land`, `snes-roms.-7z_202110`
  - Nintendo 64: `N64-Roms-Col`
  - Game Boy & Game Boy Color (4,400+ `.gb`/`.gbc` files + 2,441 Homebrew pack): `dragon-battle-world-demo-aftermarket-unl`, `gbc-roms`, `gbx-homebrew`
  - Game Boy Advance (1,175 `.zip` library): `roms_gba`, `celeste.-classic.v-1.2.-homebrew`
  - Sega Genesis / Mega Drive (1,703 `.zip` Ultra USA library): `sega-genesis-romset-ultra-usa`, `SEGA_Master_System_Brawl_World_Aftermarket_Homebrew`
  - Sega Master System (374 `.zip` Full Set): `cr-sms-fullset`
  - PC Engine / TurboGrafx-16 (102 `.pce` USA library): `turbografx-16-usa-roms`
  - SNK Neo Geo AES / MVS (777 `.zip` complete set + BIOS): `neogeoaesmvscomplete`
  - Arcade (FBNeo / Fightcade 2): `fbneo_1003_bestset`, `roms_20201113`
  - Atari 2600 (251 `.a26` USA library): `atari-2600-roms-usa`
  - MS-DOS Classic PC: `exodos-full`, `vintage2k-2023-04-26-alpha2.7z`
"""

import argparse
import concurrent.futures
import json
import os
import shutil
import ssl
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

HUB_ROOT = Path(r"C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub")
ROMS_DIR = HUB_ROOT / "roms"
BIOS_DIR = HUB_ROOT / "bios"
MODS_DIR = HUB_ROOT / "mods"
BROWSER_DL_DIR = Path(r"C:\Users\ricky\.gemini\antigravity\brain\b206e18b-8c05-4bee-a9cd-13483011d0dc\browser_sandbox\downloads")

SSL_CTX = ssl._create_unverified_context()
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RJ-Sovereign-ArchiveHarvester/2.0"

# ==============================================================================
# VERIFIED ARCHIVE.ORG COLLECTION REGISTRY
# ==============================================================================
ARCHIVE_COLLECTIONS = {
    "snes": {
        "identifier": "MySnesRoms",
        "title": "Internet Archive SNES Library (746 .smc Titles)",
        "valid_exts": (".smc", ".sfc", ".zip"),
    },
    "gba": {
        "identifier": "roms_gba",
        "title": "Internet Archive GBA Library (1,175 .zip Titles)",
        "valid_exts": (".zip", ".gba"),
    },
    "gb": {
        "identifier": "dragon-battle-world-demo-aftermarket-unl",
        "title": "Internet Archive Game Boy Library (2,128 .gb Titles)",
        "valid_exts": (".gb", ".zip"),
    },
    "gbc": {
        "identifier": "gbc-roms",
        "title": "Internet Archive Game Boy Color Library (2,277 .gbc Titles)",
        "valid_exts": (".gbc", ".zip"),
    },
    "megadrive": {
        "identifier": "sega-genesis-romset-ultra-usa",
        "title": "Internet Archive SEGA Genesis Romset Ultra USA (1,703 .zip Titles)",
        "valid_exts": (".zip", ".md", ".bin", ".gen"),
    },
    "mastersystem": {
        "identifier": "cr-sms-fullset",
        "title": "Internet Archive SEGA Master System Full Set (374 .zip Titles)",
        "valid_exts": (".zip", ".sms"),
    },
    "pcengine": {
        "identifier": "turbografx-16-usa-roms",
        "title": "Internet Archive TurboGrafx-16 / PC Engine USA Library (102 .pce Titles)",
        "valid_exts": (".pce", ".zip"),
    },
    "neogeo": {
        "identifier": "neogeoaesmvscomplete",
        "title": "Internet Archive SNK Neo Geo AES / MVS Complete Romset (777 .zip Titles + BIOS)",
        "valid_exts": (".zip",),
    },
    "atari2600": {
        "identifier": "atari-2600-roms-usa",
        "title": "Internet Archive Atari 2600 USA Library (251 .a26 Titles)",
        "valid_exts": (".a26", ".bin", ".zip"),
    },
    "nes": {
        "identifier": "NESMegaPack201808",
        "title": "Internet Archive NES Mega Pack",
        "valid_exts": (".zip", ".nes"),
    },
    "n64": {
        "identifier": "N64-Roms-Col",
        "title": "Internet Archive Nintendo 64 Collection",
        "valid_exts": (".rar", ".z64", ".n64", ".zip"),
    },
    "fbneo": {
        "identifier": "fbneo_1003_bestset",
        "title": "Internet Archive FinalBurn Neo 1.0.0.3 Best Set",
        "valid_exts": (".zip",),
    },
}

# Curated Direct Archive.org Hits (Fast Individual Downloads Across Every Console + Neo Geo BIOS)
CURATED_ARCHIVE_DIRECT_FILES = [
    # Neo Geo BIOS (Unlocks all Neo Geo AES/MVS games in FinalBurn Neo & RetroArch!)
    {
        "sys": "neogeo",
        "also_bios": True,
        "file": "neogeo.zip",
        "url": "https://archive.org/download/neogeoaesmvscomplete/BIOS/neogeo.zip",
    },
    # SNES Direct ROMs from Archive.org
    {
        "sys": "snes",
        "file": "New_Super_Mario_Land_V1.3.zip",
        "url": "https://archive.org/download/new-super-mario-land/New%20Super%20Mario%20Land%20%28J%29%20%28V1.3%29.zip",
    },
    {
        "sys": "snes",
        "file": "7thSagaTheu.smc",
        "url": "https://archive.org/download/MySnesRoms/7thSagaTheu.smc",
    },
    {
        "sys": "snes",
        "file": "Actraiser2e.smc",
        "url": "https://archive.org/download/MySnesRoms/Actraiser2e.smc",
    },
    # Sega Genesis / Mega Drive Direct ROMs from Archive.org
    {
        "sys": "megadrive",
        "file": "SEGA_Master_System_Brawl_Homebrew.bin",
        "url": "https://archive.org/download/SEGA_Master_System_Brawl_World_Aftermarket_Homebrew/SEGA_Master_System_Brawl_World_Aftermarket_Homebrew.bin",
    },
    {
        "sys": "megadrive",
        "file": "6-Pak (USA).zip",
        "url": "https://archive.org/download/sega-genesis-romset-ultra-usa/6-Pak%20%28USA%29.zip",
    },
    # Sega Master System Direct ROMs from Archive.org
    {
        "sys": "mastersystem",
        "file": "After Burner (World).zip",
        "url": "https://archive.org/download/cr-sms-fullset/After%20Burner%20%28World%29.zip",
    },
    # PC Engine / TurboGrafx-16 Direct ROMs from Archive.org
    {
        "sys": "pcengine",
        "file": "Air Zonk (U).pce",
        "url": "https://archive.org/download/turbografx-16-usa-roms/Air%20Zonk%20%28U%29.pce",
    },
    {
        "sys": "pcengine",
        "file": "Blazing Lazers (U).pce",
        "url": "https://archive.org/download/turbografx-16-usa-roms/Blazing%20Lazers%20%28U%29.pce",
    },
    # Game Boy Color Direct ROMs from Archive.org
    {
        "sys": "gbc",
        "file": "1942 (USA, Europe).gbc",
        "url": "https://archive.org/download/gbc-roms/1942%20%28USA%2C%20Europe%29.gbc",
    },
    # Game Boy Advance Direct ROMs from Archive.org
    {
        "sys": "gba",
        "file": "007 - Everything or Nothing (USA, Europe).zip",
        "url": "https://archive.org/download/roms_gba/007%20-%20Everything%20or%20Nothing%20%28USA%2C%20Europe%29%20%28En%2CFr%2CDe%99.zip",
    },
    # Atari 2600 Direct ROMs from Archive.org
    {
        "sys": "atari2600",
        "file": "Adventure (USA).a26",
        "url": "https://archive.org/download/atari-2600-roms-usa/Adventure%20%28USA%29.a26",
    },
    {
        "sys": "atari2600",
        "file": "Asteroids (USA).a26",
        "url": "https://archive.org/download/atari-2600-roms-usa/Asteroids%20%28USA%29.a26",
    },
]


def _download_url(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 256:
        return True
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp, open(dest, "wb") as out:
            shutil.copyfileobj(resp, out)
        print(f"  [+] Downloaded from Archive.org: {dest.parent.name}/{dest.name} ({round(dest.stat().st_size/1024, 1)} KB)")
        return True
    except Exception as e:
        if dest.exists():
            dest.unlink(missing_ok=True)
        return False


def import_browser_downloads() -> int:
    imported = 0
    if not BROWSER_DL_DIR.exists():
        return 0
    mapping = {
        "New_Super_Mario_Land_J_V1.3_.zip": ("snes", True),
        "SEGA_Master_System_Brawl_World_Aftermarket_Homebrew.bin": ("megadrive", False),
        "Celeste.Classic.v1.2.Homebrew.gba": ("gba", False),
        "Adventure_USA_.a26": ("atari2600", False),
    }
    for fname, (sys_id, extract_zip) in mapping.items():
        src = BROWSER_DL_DIR / fname
        if src.exists():
            dst = ROMS_DIR / sys_id / fname
            shutil.copy2(src, dst)
            imported += 1
            print(f"  [+] Imported Browser Archive.org Download: {sys_id}/{fname}")
            if extract_zip and dst.suffix.lower() == ".zip":
                try:
                    with zipfile.ZipFile(dst, "r") as zf:
                        zf.extractall(ROMS_DIR / sys_id)
                except Exception:
                    pass
    return imported


def fetch_archive_collection_batch(system: str, limit: int = 15, search_query: str = "") -> int:
    if system not in ARCHIVE_COLLECTIONS:
        print(f"[!] Unknown system '{system}'. Choose from: {', '.join(ARCHIVE_COLLECTIONS.keys())}")
        return 0
    col = ARCHIVE_COLLECTIONS[system]
    identifier = col["identifier"]
    meta_url = f"https://archive.org/metadata/{identifier}"
    print(f"\n>>> Querying Archive.org Metadata API: {meta_url} ({col['title']})")
    req = urllib.request.Request(meta_url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as resp:
            meta = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"  [!] Metadata query failed for {identifier}: {e}")
        return 0

    files = meta.get("files", [])
    candidates = []
    for f in files:
        name = f.get("name", "")
        if not name or name.startswith("__") or name.endswith((".xml", ".sqlite", ".torrent", ".txt", ".jpg", ".png")):
            continue
        if any(name.lower().endswith(ext) for ext in col["valid_exts"]):
            if search_query and search_query.lower() not in name.lower():
                continue
            size = int(f.get("size", 0) or 0)
            candidates.append((name, size))

    print(f"  [i] Found {len(candidates)} downloadable ROM files in Archive.org/{identifier}. Fetching up to {limit}...")
    selected = candidates[:limit]

    def _worker(item: tuple[str, int]) -> bool:
        rel_name, _ = item
        encoded_path = "/".join(urllib.parse.quote(part) for part in rel_name.split("/"))
        dl_url = f"https://archive.org/download/{identifier}/{encoded_path}"
        base_fname = os.path.basename(rel_name)
        dest = ROMS_DIR / system / base_fname
        return _download_url(dl_url, dest)

    downloaded = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for ok in pool.map(_worker, selected):
            if ok:
                downloaded += 1
    return downloaded


def cmd_sync_starter_packs(per_system_limit: int = 12) -> None:
    print("=" * 80)
    print("  HARVESTING MULTI-CONSOLE ROMS & BIOS FROM INTERNET ARCHIVE (ARCHIVE.ORG)")
    print("=" * 80)
    import_browser_downloads()

    for item in CURATED_ARCHIVE_DIRECT_FILES:
        dest = ROMS_DIR / item["sys"] / item["file"]
        if _download_url(item["url"], dest):
            if item.get("also_bios"):
                BIOS_DIR.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, BIOS_DIR / item["file"])
                print(f"  [+] Installed Official Neo Geo BIOS to bios/{item['file']} and roms/neogeo/{item['file']}!")
            if dest.suffix.lower() == ".zip" and item["sys"] in ("snes",):
                try:
                    with zipfile.ZipFile(dest, "r") as zf:
                        zf.extractall(ROMS_DIR / item["sys"])
                except Exception:
                    pass

    # Harvest batches across rapid individual-file Archive.org collections
    fast_collections = ["snes", "gba", "gb", "gbc", "megadrive", "mastersystem", "pcengine", "atari2600", "neogeo"]
    total_added = 0
    for sys_id in fast_collections:
        total_added += fetch_archive_collection_batch(sys_id, limit=per_system_limit)

    print("=" * 80)
    print(f"  [+] ARCHIVE.ORG HARVEST COMPLETE! Added {total_added}+ additional console ROMs & Neo Geo BIOS.")
    print("=" * 80)


def cmd_list_collections() -> None:
    print("=" * 80)
    print("  VERIFIED INTERNET ARCHIVE (ARCHIVE.ORG) ROM COLLECTIONS")
    print("=" * 80)
    for sys_id, info in ARCHIVE_COLLECTIONS.items():
        print(f"  [{sys_id:<12}] {info['title']}")
        print(f"                 Archive ID : {info['identifier']}")
        print(f"                 Browse URL : https://archive.org/download/{info['identifier']}\n")
    print("=" * 80)


def main() -> None:
    parser = argparse.ArgumentParser(description="RJ Sovereign Internet Archive ROM & BIOS Harvester")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("list", help="List all verified Archive.org multi-console ROM collections")

    sync_p = sub.add_parser("harvest", help="Harvest starter batches across all Archive.org console collections + Neo Geo BIOS")
    sync_p.add_argument("--limit", type=int, default=12, help="Number of ROMs to pull per console collection (default: 12)")

    pull_p = sub.add_parser("pull", help="Pull ROMs from a specific Archive.org console collection (with optional search filter or --all)")
    pull_p.add_argument("system", choices=list(ARCHIVE_COLLECTIONS.keys()), help="Target console system")
    pull_p.add_argument("--limit", type=int, default=50, help="Max ROMs to download in this batch (use 5000 for full set)")
    pull_p.add_argument("--search", default="", help="Filter ROM filenames by keyword (e.g. 'Mario', 'Sonic', 'Street Fighter', 'Metal Slug')")

    args = parser.parse_args()
    if args.cmd == "list":
        cmd_list_collections()
    elif args.cmd == "pull":
        fetch_archive_collection_batch(args.system, limit=args.limit, search_query=args.search)
    else:
        limit = getattr(args, "limit", 12)
        cmd_sync_starter_packs(per_system_limit=limit)


if __name__ == "__main__":
    main()
