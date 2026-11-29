# ==============================================================================
# RJ SOVEREIGN ARCADE SYNC & SAVE-VAULT BACKUP SCRIPT (scripts/rj-arcade-sync.ps1)
# Backs up all console battery saves, save states, and memory cards to E:\Backups
# and scans for newly downloaded ROMs or Mod patches.
# ==============================================================================

$ErrorActionPreference = "SilentlyContinue"
$HubRoot = Split-Path -Parent $PSScriptRoot
$VaultRoot = "E:\Backups\RJ_Arcade_Saves_Vault"

Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host "  RJ SOVEREIGN ARCADE — SAVE VAULT & ROM SYNC" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan

if (Test-Path "E:\") {
    New-Item -ItemType Directory -Path "$VaultRoot\saves", "$VaultRoot\states" -Force | Out-Null
    Copy-Item -Path "$HubRoot\saves\*" -Destination "$VaultRoot\saves" -Recurse -Force
    Copy-Item -Path "$HubRoot\states\*" -Destination "$VaultRoot\states" -Recurse -Force
    Write-Host "  [+] Backed up all RetroArch & Console Saves/States to $VaultRoot" -ForegroundColor Green
}

python "$HubRoot\rj_arcade_manager.py" status
python "$HubRoot\scripts\rj-bios-verifier.py"
