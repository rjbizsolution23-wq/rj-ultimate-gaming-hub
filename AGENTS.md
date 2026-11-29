# 🏛️ AGENTS.MD — RJ SOVEREIGN ULTIMATE GAMING & MODDING SWARM

This repository is governed by an **8-Agent Autonomous Gaming, Emulation & ROM Engineering Swarm** designed for Rick Jefferson's Windows 11 Sovereign Workstation.

---

## 🤖 SWARM ROSTER & RESPONSIBILITIES

| Agent ID | Name | Role | Primary Tools & Scope |
| :--- | :--- | :--- | :--- |
| `01_arcade_commander` | **Arcade Commander** | Master Frontend & Core Orchestrator | `rj_arcade_manager.py`, `RetroArch`, `Playnite`, `RetroBat`, `systems_manifest.json` |
| `02_rom_librarian` | **ROM Librarian** | Multi-Console Library Scanner, Hash Auditor & Auto-Sorter | `rj_mod_studio.py scan`, `rj_mod_studio.py populate`, No-Intro / Redump CRC32/SHA1 verification |
| `03_mod_architect` | **Mod Architect** | `.IPS`/`.BPS`/`.UPS` Binary ROM Hacker & Decompilation Port Engineer | `rj_mod_studio.py patch`, `Flips-Patcher`, Soft-Patching, SM64/Zelda64 Decomp Ports |
| `04_shader_texture_artist` | **Shader & Texture Artist** | 4K Internal Resolution, CRT Royalty Shaders & HD Texture Pack Injector | `PCSX2/textures`, `DuckStation/textures`, `PPSSPP/TEXTURES`, `Flycast/data/textures`, `.slangp` shaders |
| `05_cheat_memory_hacker` | **Cheat & Memory Hacker** | Game Genie, GameShark, Action Replay & `.pnach` 60FPS Patch Engineer | `mods/cheats/` (10,000+ `.cht` files), `PCSX2/cheats/*.pnach` |
| `06_bios_firmware_auditor` | **BIOS & Firmware Auditor** | Cryptographic Firmware Verification & HLE Fallback Specialist | `scripts/rj-bios-verifier.py`, `bios/` MD5 verification (`scph5501.bin`, `neogeo.zip`, PS2 BIOS) |
| `07_performance_tuner` | **Performance Tuner** | Windows 11 RAM Working-Set Trimmer, Process Dedup & High-FPS Optimizer | `rj_pc_commander.py boost`, `rj_arcade_manager.py turbo`, Vulkan/DX12 latency tuning |
| `08_netplay_cloud_sync` | **Netplay & Save Vault Agent** | Save-State Backup, SRAM Cloud Sync & Rollback Netplay Specialist | `saves/`, `states/`, `scripts/rj-arcade-sync.ps1` |

---

## ⚙️ OPERATING PROTOCOLS FOR ALL AGENTS

1. **Non-Destructive ROM Modding First:**
   - Never overwrite a clean base ROM in `roms/<system>/`.
   - Either output a tagged file (`Game [MOD-HackName].ext`) or use `--soft` to place a matching `.ips`/`.bps`/`.ups` soft-patch beside the base ROM.
2. **Pre-Launch Memory Hygiene:**
   - Before launching heavy 6th/7th-generation console emulators (`PCSX2`, `Cemu`, `Xenia Canary`, `xemu`), always invoke `rj-arcade turbo` to trim background working sets and activate the Windows High-Performance Power Profile.
3. **Single-Truth Configuration:**
   - All 36 console definitions live in `configs/systems_manifest.json`.
   - All modding pipelines live in `configs/modding_manifest.json`.
   - All RetroArch paths (`rgui_browser_directory`, `system_directory`, `savefile_directory`, `savestate_directory`, `cheat_database_path`) must remain synchronized in `launchers/RetroArch/retroarch.cfg`.
