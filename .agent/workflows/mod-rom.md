---
description: Apply an .ips, .bps, or .ups ROM hack/mod patch to any console ROM (standalone or non-destructive soft-patch)
---
1. To create a standalone modded ROM file (leaves the original ROM untouched and outputs `Game [MOD-PatchName].ext`):
```powershell
python "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\rj_mod_studio.py" patch "<path-to-base-rom>" "<path-to-ips-bps-or-ups-patch>"
```
2. Or to install a non-destructive soft-patch beside the base ROM (automatically loaded in RAM by RetroArch at launch):
```powershell
python "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\rj_mod_studio.py" patch "<path-to-base-rom>" "<path-to-ips-bps-or-ups-patch>" --soft
```
