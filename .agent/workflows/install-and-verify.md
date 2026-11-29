---
description: Verify and update all 23 Libretro console cores, 15 standalone emulators/frontends, and multi-console starter ROMs
---
1. Run the RJ Arcade Manager status check to inspect all 23 console cores, 15 emulators/frontends, and 36 ROM directories:
```powershell
python "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\rj_arcade_manager.py" status
```
2. Run the BIOS & Firmware cryptographic auditor:
```powershell
python "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\scripts\rj-bios-verifier.py"
```
3. Run the automated unit test suite to verify the IPS/BPS/UPS ROM modding engine and manifests:
```powershell
python -m unittest discover -s "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\tests"
```
