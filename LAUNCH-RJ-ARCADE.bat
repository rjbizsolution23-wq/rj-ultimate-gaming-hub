@echo off
title RJ SOVEREIGN 1-CLICK SELECT & PLAY ARCADE
color 0B
echo ============================================================================
echo   🕹️ RJ SOVEREIGN ULTIMATE GAMING HUB — 1-CLICK SELECT ^& PLAY UI
echo ============================================================================
echo.
python "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\rj_arcade_manager.py" turbo
echo.
echo Starting 1-Click Select ^& Play Arcade UI Server on http://127.0.0.1:7777 ...
python "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\rj_play_ui.py" --port 7777
pause
