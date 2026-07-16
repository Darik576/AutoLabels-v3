@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion
cd /d "%~dp0"

where py >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python ne znaideno na tsomu komp'yuteri.
    echo.
    echo Vstanovy Python z https://www.python.org/downloads/
    echo Pid chas vstanovlennya postav galochku: Add python.exe to PATH
    echo Pislya vstanovlennya zapusty tsey fail sche raz.
    pause
    exit /b
)

py -c "import reportlab, pandas, openpyxl" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [INFO] Pershyi zapusk: vstanovlyuyu potribni biblioteky, zachekay khvylynku...
    py -m pip install --quiet --disable-pip-version-check reportlab pandas openpyxl
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Ne vdalosya vstanovyty biblioteky. Perevir internet-zyednannya.
        pause
        exit /b
    )
    echo [OK] Biblioteky vstanovleno.
)

echo [START] Pochynayu generatsiyu...

py main.py

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Pomylka pid chas generatsiyi!
    pause
    exit /b
)

set "PARENT_DIR=%~dp0.."
set "TARGET_FOLDER=%PARENT_DIR%\Ready_Labels"

set "LATEST_PDF="
for /f "delims=" %%i in ('dir "%TARGET_FOLDER%\Labels_*.pdf" /b /a-d /od') do set "LATEST_PDF=%TARGET_FOLDER%\%%i"

if defined LATEST_PDF (
    echo [OK] Vidkryvayu fail: !LATEST_PDF!
    start "" "!LATEST_PDF!"
) else (
    echo [WARN] PDF ne znaideno v papci Ready_Labels.
)

echo.
echo Gotovo. Natysny bud-yaku klavishu, schob zakryty vikno.
pause >nul
exit
