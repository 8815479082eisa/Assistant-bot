@echo off
REM Startet den Bot im Hintergrund (ohne Fenster)
cd /d "%~dp0"

REM Pruefe ob Bot bereits laeuft
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I /N "python.exe">NUL
if "%ERRORLEVEL%"=="0" (
    wmic process where "name='python.exe' and commandline like '%%bot_telegram.py%%'" get processid 2>NUL | find /I "ProcessId" >NUL
    if "%ERRORLEVEL%"=="0" (
        echo Bot laeuft bereits!
        exit /b 0
    )
)

REM Starte Bot im Hintergrund mit Logging
start /B /MIN pythonw.exe bot_telegram.py >> bot.log 2>> bot_error.log
echo Bot wurde im Hintergrund gestartet.
echo Logs: bot.log und bot_error.log
echo Zum Beenden verwenden Sie: stop_bot.bat

