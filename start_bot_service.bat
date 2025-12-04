@echo off
REM Startet Bot als Windows Service (mit Auto-Restart)
REM Dieses Script sollte in Task Scheduler verwendet werden

cd /d "%~dp0"

REM Pruefe ob Bot bereits laeuft
tasklist /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq bot_telegram.py*" 2>NUL | find /I /N "python.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo Bot laeuft bereits!
    exit /b 0
)

REM Starte Bot im Hintergrund
start /B /MIN pythonw.exe bot_telegram.py >> bot.log 2>> bot_error.log

echo Bot wurde gestartet!
echo Logs: bot.log und bot_error.log

