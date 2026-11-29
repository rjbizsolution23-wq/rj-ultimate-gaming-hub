# 🎮 RJ SOVEREIGN ULTIMATE GAMING, EMULATION & ROM MODDING HUB

**Owner:** Rick Jefferson | **RJ Business Solutions** (`rjbizsolution23-wq`)  
**Repository Root:** `C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub`  
**Architecture:** Multi-Frontend Windows 11 Gaming Command Center + 23 Libretro Console Cores + 12 Standalone 4K Emulators + Native `.IPS`/`.BPS`/`.UPS` ROM Modding Studio + 8-Agent Autonomous Swarm + MCP Server

---

## 🏗️ 1. REPOSITORY ARCHITECTURE

```text
rj-ultimate-gaming-hub/
├── AGENTS.md                        # Autonomous Agent Swarm & Operating Rules
├── CLAUDE.md                        # Claude Code / AI IDE Context & Commands
├── .cursorrules                     # Cursor / Windsurf / Antigravity AI Rules
├── README.md                        # Full System Architecture & Usage Manual
├── package.json                     # NPM/Node Script Runner & Metadata
├── pyproject.toml                   # Python Package & Dependency Specification
├── .gitignore                       # Tracks all code/agents/configs, ignores heavy binary dumps
├── LAUNCH-RJ-ARCADE.bat             # 1-Click Windows Turbo Launcher + Dashboard
├── RJ_Arcade_Dashboard.html         # Interactive Visual Console & Modding Command Center
├── rj_arcade_manager.py             # Core CLI: Installs 23 Cores, 15 Emulators/Launchers & Turbo Mode
├── rj_mod_studio.py                 # Modding CLI: IPS/BPS/UPS Patcher, 10k+ Cheats, 4K Textures & Library Sync
├── rj_gaming_mcp_server.py          # Model Context Protocol (MCP) Server for AI IDE Integration
│
├── agents/                          # 8 Specialized Gaming, Emulation & Modding AI Agents
│   ├── agent_registry.json          # Machine-readable registry of all 8 agents
│   ├── swarm_orchestrator.py        # Multi-agent router & autonomous task dispatcher
│   ├── 01_arcade_commander.md       # System Architect & Launcher Orchestrator
│   ├── 02_rom_librarian.md          # Multi-Console ROM Indexer, Hash Verifier & Scraper
│   ├── 03_mod_architect.md          # IPS/BPS/UPS Binary Patcher & Decompilation Port Engineer
│   ├── 04_shader_texture_artist.md  # 4K Upscaling, CRT Royalty Shaders & HD Texture Packs
│   ├── 05_cheat_memory_hacker.md    # Game Genie, GameShark, Action Replay & RAM Search Agent
│   ├── 06_bios_firmware_auditor.md  # MD5/SHA256 BIOS & Firmware Verification Specialist
│   ├── 07_performance_tuner.md      # Windows 11 Kernel, RAM Working-Set, Vulkan/DX12 & Frame-Pacing Agent
│   └── 08_netplay_cloud_sync.md     # Save-State Vault, RetroAchievements & Rollback Netplay Agent
│
├── .agent/
│   └── workflows/                   # Reusable AI Slash-Command Workflows
│       ├── install-and-verify.md    # /install-and-verify workflow
│       ├── mod-rom.md               # /mod-rom workflow
│       └── turbo-boost.md           # /turbo-boost workflow
│
├── configs/
│   ├── systems_manifest.json        # Complete 36-Console System Matrix (Cores, Extensions, BIOS, Formats)
│   └── modding_manifest.json        # Modding Pipelines (IPS/BPS/UPS, Cheats, Texture Replacement Paths)
│
├── scripts/
│   ├── rj-arcade-sync.ps1           # PowerShell Automation: Library Scanner, Save Backup & Integrity Check
│   └── rj-bios-verifier.py          # Cryptographic MD5/SHA1 Verifier for Console BIOS Files
│
├── tests/
│   └── test_mod_studio.py           # Automated Unit Tests for IPS/BPS/UPS Patching & System Integrity
│
├── launchers/                       # Installed Frontends (RetroArch v1.19.1, RetroBat v8.4.0, Playnite v10.65)
├── emulators/                       # 12 Standalone 4K Emulators (DuckStation, PCSX2, PPSSPP, Snes9x, mGBA, melonDS, Azahar, Cemu, Flycast, xemu, Xenia, DOSBox)
├── cores/                           # 23 Pre-Compiled 64-Bit Libretro Console & Arcade Cores (.dll)
├── roms/                            # 36 Console ROM Directories (64 Pre-Installed Playable Games!)
├── mods/                            # Cheats (10,000+ .cht files), ROM Hacks, 4K HD Textures, Shaders, Flips GUI
├── bios/                            # Console Firmware & BIOS Vault
├── saves/                           # Unified Battery / Memory Card Saves
└── states/                          # Unified Instant Save States
```

---

## ⚡ 2. QUICK START COMMANDS (POWERSHELL)

All commands are wired globally into your Windows PowerShell profile:

```powershell
# 1. Check live status of all 23 console cores, 15 emulators/frontends, and 64 pre-installed ROMs
rj-arcade status

# 2. Activate Turbo Gaming Mode (Frees +2.3 GB RAM, kills background bloat, sets High-Performance Power Plan)
rj-arcade turbo

# 3. Apply any .IPS, .BPS, or .UPS ROM hack to create a modded game
rj-mod patch "roms\nes\nova.nes" "mods\rom-hacks\nes\nova_TurboMod.ips"

# 4. Install a non-destructive Soft-Patch (auto-loaded in memory by RetroArch without altering original ROM)
rj-mod patch "roms\snes\Space Rescue Squad Demo v1.1.sfc" "mods\rom-hacks\snes\my_hack.bps" --soft

# 5. Scan your entire PC (Downloads, Desktop, E:\ drive) and auto-import any new ROMs into their console folders
rj-mod scan

# 6. Run the Gaming AI Agent Swarm Orchestrator
python agents\swarm_orchestrator.py --list
python agents\swarm_orchestrator.py --agent 03_mod_architect --task "Audit all NES ROM hacks and verify IPS headers"

# 7. Run the automated test suite
python -m unittest discover -s tests
```

---

## 🕹️ 3. SUPPORTED CONSOLE SYSTEMS MATRIX (36 SYSTEMS)

| Console / System | Folder | Libretro Core(s) | Standalone Emulator | Formats |
| :--- | :--- | :--- | :--- | :--- |
| **NES / Famicom** | `roms/nes` | `mesen_libretro`, `fceumm_libretro` | Mesen / RetroArch | `.nes .fds .unf .zip` |
| **Super Nintendo (SNES)** | `roms/snes` | `snes9x_libretro`, `bsnes_libretro` | `Snes9x-SNES` | `.sfc .smc .zip` |
| **Nintendo 64 (N64)** | `roms/n64` | `mupen64plus_next_libretro` | RetroArch Vulkan | `.z64 .n64 .v64 .zip` |
| **Game Boy / GBC** | `roms/gb`, `roms/gbc` | `gambatte_libretro`, `mgba_libretro` | `mGBA` | `.gb .gbc .zip` |
| **Game Boy Advance (GBA)** | `roms/gba` | `mgba_libretro` | `mGBA` | `.gba .zip` |
| **Nintendo DS (NDS)** | `roms/nds` | `melondsds_libretro` | `melonDS-NDS` | `.nds .zip` |
| **Nintendo 3DS** | `roms/3ds` | `azahar_libretro` | `Azahar-3DS` | `.3ds .cci .cxi` |
| **Nintendo Wii U** | `roms/wiiu` | — | `Cemu-WiiU` | `.wua .rpx .wud` |
| **Sega Genesis / Mega Drive** | `roms/megadrive` | `genesis_plus_gx_libretro`, `picodrive_libretro` | RetroArch | `.md .gen .smd .bin .zip` |
| **Sega Master System / GG** | `roms/mastersystem`, `roms/gamegear` | `genesis_plus_gx_libretro` | RetroArch | `.sms .gg .zip` |
| **Sega CD / Mega-CD** | `roms/segacd` | `genesis_plus_gx_libretro` | RetroArch | `.chd .cue .iso` |
| **Sega Saturn** | `roms/saturn` | `mednafen_saturn_libretro` | RetroArch | `.chd .cue .ccd` |
| **Sega Dreamcast / Naomi** | `roms/dreamcast` | `flycast_libretro` | `Flycast-Dreamcast` | `.chd .gdi .cdi` |
| **Neo Geo (AES / MVS)** | `roms/neogeo` | `fbneo_libretro` | RetroArch FBNeo | `.zip .7z` |
| **Classic Arcade (MAME/FBNeo)** | `roms/mame`, `roms/arcade` | `mame2003_plus_libretro`, `fbneo_libretro` | RetroArch | `.zip` |
| **PlayStation 1 (PSX)** | `roms/psx` | `swanstation_libretro`, `mednafen_psx_hw_libretro` | `DuckStation-PS1` | `.chd .cue .bin .pbp` |
| **PlayStation 2 (PS2)** | `roms/ps2` | — | `PCSX2-PS2` | `.chd .iso .cso .gz` |
| **PlayStation Portable (PSP)** | `roms/psp` | `ppsspp_libretro` | `PPSSPP` | `.iso .cso .pbp` |
| **Original Xbox** | `roms/xbox` | — | `xemu-Xbox` | `.iso .xiso` |
| **Xbox 360** | `roms/xbox360` | — | `Xenia-Xbox360` | `.iso .xex` |
| **PC Engine / TurboGrafx-16** | `roms/pcengine` | `mednafen_pce_fast_libretro` | RetroArch | `.pce .chd .zip` |
| **Atari 2600** | `roms/atari2600` | `stella_libretro` | RetroArch | `.a26 .bin .zip` |
| **Commodore Amiga** | `roms/amiga` | `puae_libretro` | RetroArch | `.adf .lha .whd` |
| **DOS & Classic PC Adventures** | `roms/dos`, `roms/scummvm` | `dosbox_pure_libretro`, `scummvm_libretro` | `DOSBox-Staging` | `.zip .exe .svm` |
