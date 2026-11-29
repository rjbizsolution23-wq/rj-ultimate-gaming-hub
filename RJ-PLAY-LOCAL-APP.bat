@echo off
title RJ SOVEREIGN ARCADE — NATIVE DESKTOP APP
color 0B
echo ============================================================================
echo   🕹️ LAUNCHING RJ SOVEREIGN ARCADE LOCAL DESKTOP APPLICATION
echo ============================================================================
python "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\rj_arcade_manager.py" turbo
start "" pythonw "C:\Users\ricky\.gemini\antigravity\scratch\rj-ultimate-gaming-hub\rj_play_ui.py" --app --port 7777
