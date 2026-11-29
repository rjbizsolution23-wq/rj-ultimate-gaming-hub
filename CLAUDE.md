# CLAUDE.md — RJ Sovereign Ultimate Gaming & Modding Hub Context

## Project Overview
This repository (`C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub`) is a self-contained Windows 11 Gaming, Console Emulation, and ROM Modding Studio supporting 36 console/arcade systems, 23 pre-compiled 64-bit Libretro cores, 12 standalone 4K emulators, 3 unified frontends (RetroArch, Playnite, RetroBat), and an 8-agent autonomous engineering swarm.

## Key CLI Entrypoints
- `python rj_arcade_manager.py status` (or `rj-arcade status` in PowerShell): Displays installed cores, standalone emulators, and ROM counts across all 36 systems.
- `python rj_arcade_manager.py turbo` (or `rj-arcade turbo`): Runs Windows RAM working-set optimization (`EmptyWorkingSet`), kills orphan background updaters, and switches Windows to High-Performance power mode.
- `python rj_arcade_manager.py install-all`: Downloads and updates all 23 Libretro cores, 15 emulators/launchers, and official MAME freeware ROMs.
- `python rj_mod_studio.py setup-all` (or `rj-mod setup-all`): Configures RetroArch soft-patching, downloads 10,000+ Libretro cheat files, installs Floating IPS (`flips.exe`), wires HD texture directories, and populates multi-console homebrew libraries.
- `python rj_mod_studio.py patch <rom> <patch> [--soft] [--out <path>]`: Native Python binary patcher for `.ips`, `.bps`, and `.ups` ROM hacks.
- `python rj_mod_studio.py scan`: Scans `Downloads`, `Desktop`, and `E:\` for ROM files and imports them into `roms/<system>/`.
- `python agents/swarm_orchestrator.py`: Invokes any of the 8 specialized gaming/modding agents.
- `python rj_gaming_mcp_server.py`: Model Context Protocol (MCP) JSON-RPC server exposing `arcade_status`, `turbo_boost`, `patch_rom`, `verify_bios`, and `scan_roms` tools to any MCP-compatible AI IDE.

## Testing & Verification
Run unit tests with:
```powershell
python -m unittest discover -s tests
```
