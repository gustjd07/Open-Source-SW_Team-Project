@echo off
setlocal
cd /d "%~dp0"

rem Use Python 3.11 or newer.
set "PY_LAUNCHER="
py -3.11 --version >nul 2>&1
if not errorlevel 1 set "PY_LAUNCHER=py -3.11"
if not defined PY_LAUNCHER (
    python --version >nul 2>&1
    if not errorlevel 1 (
        python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>&1
        if not errorlevel 1 set "PY_LAUNCHER=python"
    )
)
if not defined PY_LAUNCHER goto no_python

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    %PY_LAUNCHER% -m venv .venv
    if errorlevel 1 goto setup_error
)

echo Installing required packages...
call ".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto setup_error
call ".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto setup_error

echo Starting Smart Traffic Flow Analyzer...
call ".venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 goto setup_error
goto end

:no_python
echo Python 3.11 or newer was not found.
echo Install Python 3.11+ from https://www.python.org/downloads/ and enable the PATH option.
pause
goto end

:setup_error
echo.
echo Setup or launch failed. Read the error message above.
echo You can also open CMD in this folder and run the commands in README.md.
pause

:end
endlocal
