@echo off
REM Script zum Starten des Telegram Bots als Service
REM Dieses Script startet den Bot im Hintergrund

cd /d "%~dp0"
python bot_telegram.py
pause

