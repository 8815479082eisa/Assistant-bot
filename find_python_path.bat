@echo off
echo Suche nach Python Pfad...
echo.

where python >nul 2>&1
if %errorLevel% equ 0 (
    echo Python gefunden:
    where python
    echo.
    
    echo Pythonw gefunden:
    where pythonw
    echo.
    
    echo Python Version:
    python --version
    echo.
) else (
    echo FEHLER: Python nicht gefunden!
    echo Bitte Python installieren oder zu PATH hinzufuegen.
    pause
    exit /b 1
)

echo.
echo Aktuelles Verzeichnis:
cd
echo.

pause


