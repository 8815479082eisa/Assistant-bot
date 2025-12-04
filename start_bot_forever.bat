@echo off
REM Bot startet automatisch und restartet bei Fehlern
cd /d "%~dp0"

:loop
echo [%date% %time%] Starte Telegram Bot...
python bot_telegram.py >> bot.log 2>> bot_error.log

REM Wenn Bot beendet wird, warte 10 Sekunden und starte neu
echo [%date% %time%] Bot wurde beendet. Warte 10 Sekunden...
timeout /t 10 /nobreak >nul
goto loop

