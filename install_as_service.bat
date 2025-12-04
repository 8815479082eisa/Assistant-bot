@echo off
REM Script zum Installieren des Bots als Windows Service mit NSSM
REM Benoetigt Administrator-Rechte

echo ========================================
echo Telegram Bot Service Installer
echo ========================================
echo.

REM Pruefen ob als Administrator ausgefuehrt
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo FEHLER: Dieses Script muss als Administrator ausgefuehrt werden!
    echo Bitte Rechtsklick -> Als Administrator ausfuehren
    pause
    exit /b 1
)

REM NSSM Pfad (anpassen falls noetig)
set NSSM_PATH=C:\nssm\nssm.exe

REM Pruefen ob NSSM existiert
if not exist "%NSSM_PATH%" (
    echo FEHLER: NSSM nicht gefunden!
    echo Bitte NSSM von https://nssm.cc/download herunterladen
    echo und in C:\nssm\ extrahieren
    pause
    exit /b 1
)

REM Python Pfad finden
where python >nul 2>&1
if %errorLevel% neq 0 (
    echo FEHLER: Python nicht gefunden!
    echo Bitte Python installieren oder zu PATH hinzufuegen
    pause
    exit /b 1
)

for /f "delims=" %%i in ('where python') do set PYTHON_PATH=%%i

REM Aktuelles Verzeichnis
set SCRIPT_DIR=%~dp0
set SCRIPT_PATH=%SCRIPT_DIR%bot_telegram.py

echo Python gefunden: %PYTHON_PATH%
echo Script Pfad: %SCRIPT_PATH%
echo.

REM Service installieren
echo Installiere Service...
"%NSSM_PATH%" install TelegramBot "%PYTHON_PATH%" "%SCRIPT_PATH%"
if %errorLevel% neq 0 (
    echo FEHLER beim Installieren des Services!
    pause
    exit /b 1
)

REM Service konfigurieren
echo Konfiguriere Service...
"%NSSM_PATH%" set TelegramBot AppDirectory "%SCRIPT_DIR%"
"%NSSM_PATH%" set TelegramBot Description "Telegram Calendar Bot Service"
"%NSSM_PATH%" set TelegramBot Start SERVICE_AUTO_START
"%NSSM_PATH%" set TelegramBot AppStdout "%SCRIPT_DIR%bot.log"
"%NSSM_PATH%" set TelegramBot AppStderr "%SCRIPT_DIR%bot_error.log"

echo.
echo ========================================
echo Service erfolgreich installiert!
echo ========================================
echo.
echo Moegliche Befehle:
echo   Service starten:  nssm start TelegramBot
echo   Service stoppen:  nssm stop TelegramBot
echo   Service entfernen: nssm remove TelegramBot confirm
echo.
echo Moechten Sie den Service jetzt starten? (J/N)
set /p START_SERVICE=

if /i "%START_SERVICE%"=="J" (
    echo Starte Service...
    "%NSSM_PATH%" start TelegramBot
    echo Service gestartet!
)

pause

