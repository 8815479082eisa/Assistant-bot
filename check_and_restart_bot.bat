@echo off
REM Prueft ob Bot laeuft und startet ihn neu falls nicht
cd /d "%~dp0"

REM Pruefe ob Bot laeuft
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I /N "python.exe">NUL
if "%ERRORLEVEL%"=="0" (
    REM Pruefe ob bot_telegram.py laeuft
    wmic process where "name='python.exe' and commandline like '%%bot_telegram.py%%'" get processid 2>NUL | find /I "ProcessId" >NUL
    if "%ERRORLEVEL%"=="0" (
        echo [%date% %time%] Bot laeuft bereits. >> bot_monitor.log
        exit /b 0
    )
)

REM Bot laeuft nicht - starte ihn
echo [%date% %time%] Bot laeuft nicht. Starte neu... >> bot_monitor.log
start /B /MIN pythonw.exe bot_telegram.py >> bot.log 2>> bot_error.log
echo [%date% %time%] Bot wurde gestartet. >> bot_monitor.log

