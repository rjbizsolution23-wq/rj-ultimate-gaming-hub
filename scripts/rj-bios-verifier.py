#!/usr/bin/env python3
"""
RJ SOVEREIGN BIOS & FIRMWARE CRYPTOGRAPHIC AUDITOR (scripts/rj-bios-verifier.py)
Checks `bios/` and `roms/neogeo/` for known console BIOS files, computes MD5 checksums,
and reports which of the 36 systems run via Built-in HLE (Zero BIOS needed) vs Hardware BIOS.
"""

import hashlib
import json
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
BIOS_DIR = HUB_ROOT / "bios"
MANIFEST_PATH = HUB_ROOT / "configs" / "systems_manifest.json"

KNOWN_BIOS_MD5 = {
    "scph5500.bin": ("8dd7d5296a650fac7319bce665a6a53c", "PlayStation 1 (NTSC-J) BIOS"),
    "scph5501.bin": ("490f666e1afb15b7362b406ed1cea246", "PlayStation 1 (NTSC-U) BIOS"),
    "scph5502.bin": ("32736f17079d0b2b7024407c39bd3050", "PlayStation 1 (PAL) BIOS"),
    "psxonpsp660.bin": ("c53ca5908936d412331790f4426c6c33", "PlayStation 1 (PSP 6.60 Region-Free) BIOS"),
    "bios_CD_U.bin": ("2efd74e3232ff260e371b99f84024f7f", "Sega CD (NTSC-U) BIOS"),
    "bios_CD_E.bin": ("e66fa1dc5820d254611fdcdba0662372", "Sega Mega-CD (PAL) BIOS"),
    "bios_CD_J.bin": ("278a9397d192149e84e820ac621a8edd", "Sega Mega-CD (NTSC-J) BIOS"),
    "sega_101.bin": ("85ec9ca47d8f6807718151cbcca8b964", "Sega Saturn (JP) BIOS"),
    "mpr-17933.bin": ("3240872c70984b6cbfda1586cab68dbe", "Sega Saturn (US/EU) BIOS"),
    "syscard3.pce": ("38179df8f4ac870017db21ebcbf53114", "PC Engine Super CD-ROM2 System v3.0"),
    "disksys.rom": ("ca30b50f880eb660a320674ed365ef7a", "Famicom Disk System BIOS"),
    "dc_boot.bin": ("e10c53c2f8b90bab96ead2d368858623", "Sega Dreamcast BIOS"),
}


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()


def main() -> None:
    print("=" * 78)
    print("  RJ SOVEREIGN BIOS & FIRMWARE CRYPTOGRAPHIC AUDITOR")
    print("=" * 78)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    hle_systems = [s["name"] for s in manifest["systems"] if not s["bios_required"]]
    bios_systems = [s for s in manifest["systems"] if s["bios_required"]]

    print(f"[+] Built-in HLE / Cartridge Systems (Play Out-of-the-Box without External BIOS): {len(hle_systems)} / {len(manifest['systems'])}")
    for s in hle_systems:
        print(f"    - {s}")

    print(f"\n[i] Optical / Hardware-BIOS Systems ({len(bios_systems)} systems):")
    for s in bios_systems:
        found = [b for b in s["bios_files"] if (BIOS_DIR / b).exists() or (HUB_ROOT / "roms" / s["id"] / b).exists()]
        status = f"READY ({', '.join(found)})" if found else f"Place {', '.join(s['bios_files'])} in bios/"
        print(f"    - {s['name']:<34} : {status}")

    present_files = [f for f in BIOS_DIR.iterdir() if f.is_file() and f.name != ".gitkeep"] if BIOS_DIR.exists() else []
    if present_files:
        print("\n[+] Cryptographic MD5 Audit of Files in bios/:")
        for f in present_files:
            digest = md5_file(f)
            expected = KNOWN_BIOS_MD5.get(f.name)
            if expected:
                match = "VERIFIED EXACT MATCH" if digest == expected[0] else f"CUSTOM DUMP (MD5: {digest})"
                print(f"    * {f.name:<20} ({expected[1]}) -> {match}")
            else:
                print(f"    * {f.name:<20} -> MD5: {digest}")
    print("=" * 78)


if __name__ == "__main__":
    main()
