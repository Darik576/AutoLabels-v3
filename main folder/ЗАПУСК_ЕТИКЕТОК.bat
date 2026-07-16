@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion
cd /d "%~dp0"

:: --- Перевірка, чи встановлений Python (launcher "py") ---
where py >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] На цьому комп'ютері не знайдено Python.
    echo.
    echo Встанови Python з https://www.python.org/downloads/
    echo Під час встановлення обовʼязково постав галочку "Add python.exe to PATH".
    echo Після встановлення запусти цей файл ще раз.
    pause
    exit /b
)

:: --- Перевірка потрібних бібліотек (тільки при першому запуску або якщо чогось бракує) ---
py -c "import reportlab, pandas, openpyxl" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [INFO] Перший запуск: встановлюю потрібні бібліотеки, зачекай хвилинку...
    py -m pip install --quiet --disable-pip-version-check reportlab pandas openpyxl
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Не вдалося встановити бібліотеки. Перевір інтернет-з'єднання і спробуй ще раз.
        pause
        exit /b
    )
    echo [OK] Бібліотеки встановлено.
)

echo [START] Починаю генерацію...

py main.py

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Помилка!
    pause
    exit /b
)

:: Шукаємо останній PDF у папці, що знаходиться на рівень вище
set "PARENT_DIR=%~dp0.."
set "TARGET_FOLDER=%PARENT_DIR%\Ready_Labels"

set "LATEST_PDF="
for /f "delims=" %%i in ('dir "%TARGET_FOLDER%\Labels_*.pdf" /b /a-d /od') do set "LATEST_PDF=%TARGET_FOLDER%\%%i"

if defined LATEST_PDF (
    echo [OK] Відкриваю файл: !LATEST_PDF!
    start "" "!LATEST_PDF!"
)
timeout /t 2
exit
