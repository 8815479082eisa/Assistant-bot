@echo off
REM Stoppt den laufenden Bot
echo Bot wird beendet...
taskkill /F /IM pythonw.exe /FI "WINDOWTITLE eq bot_telegram.py*" 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq bot_telegram.py*" 2>nul
echo Fertig.

