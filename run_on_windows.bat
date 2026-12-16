@echo off
setlocal
title CAREWISE Educators
REM ==================================================================
REM  Double-click this file to start CAREWISE Educators.
REM  First time: needs internet and takes 2-5 minutes to install.
REM  Needs Python 3.10 - 3.13 from https://www.python.org/downloads/
REM  Tick "Add python.exe to PATH" while installing Python.
REM ==================================================================
cd /d "%~dp0"

if not exist "app.py" goto :notunzipped

echo.
echo  [1/4] Looking for Python...
set "PY="
for %%V in (3.12 3.13 3.11 3.10 3.14) do (
    if not defined PY (
        py -%%V -c "import sys" >nul 2>&1 && set "PY=py -%%V"
    )
)
if not defined PY (
    python -c "import sys" >nul 2>&1 && set "PY=python"
)
if not defined PY goto :nopython

%PY% -c "import sys; sys.exit(0 if (3,9) <= sys.version_info[:2] <= (3,14) else 1)"
if errorlevel 1 goto :badversion
echo        Found:
%PY% --version

echo.
echo  [2/4] Preparing a private Python environment in the .venv folder...
if exist ".venv\Scripts\python.exe" goto :venvready
%PY% -m venv .venv
if errorlevel 1 goto :novenv
:venvready
set "VPY=.venv\Scripts\python.exe"

echo.
echo  [3/4] Installing / checking packages (first time takes a few minutes)...
"%VPY%" -m pip install --disable-pip-version-check -q --upgrade pip >nul 2>&1
"%VPY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :pipfail
"%VPY%" -c "import streamlit, pandas, plotly, openpyxl; print('       streamlit', streamlit.__version__, '| pandas', pandas.__version__, '| plotly', plotly.__version__)"
if errorlevel 1 goto :pipfail

echo.
echo  [4/4] Starting CAREWISE. Your browser will open in a few seconds.
echo        If it does not, open http://localhost:8501 yourself.
echo        Keep this black window open while you use the app. Close it to stop.
echo.
"%VPY%" -m streamlit run app.py --server.headless=false --browser.gatherUsageStats=false
echo.
echo  The app has stopped.
pause
exit /b 0

:notunzipped
echo.
echo  ERROR: app.py was not found next to this file.
echo  You are probably running this from inside the ZIP file.
echo  Right-click the ZIP, choose "Extract All...", open the extracted folder
echo  and double-click run_on_windows.bat there.
echo.
pause
exit /b 1

:nopython
echo.
echo  ERROR: Python was not found on this computer.
echo  1. Go to https://www.python.org/downloads/ and install Python 3.12.
echo  2. On the first installer screen TICK "Add python.exe to PATH".
echo  3. Restart your computer, then double-click this file again.
echo  Tip: if typing python opens the Microsoft Store, turn off the "App execution aliases"
echo  for python in Windows Settings - Apps - Advanced app settings.
echo.
pause
exit /b 1

:badversion
echo.
echo  ERROR: Your Python version is not supported by this app.
%PY% --version
echo  Please install Python 3.12 from https://www.python.org/downloads/
echo  then double-click this file again.
echo.
pause
exit /b 1

:novenv
echo.
echo  ERROR: Could not create the .venv folder.
echo  Move this folder somewhere simple such as Documents\CAREWISE-Educators
echo  - not inside OneDrive, a ZIP, or a read-only drive - and try again.
echo.
pause
exit /b 1

:pipfail
echo.
echo  ERROR: Installing the packages failed. Common fixes:
echo  - Check your internet connection, then double-click this file again.
echo  - Delete the .venv folder inside this folder and try again.
echo  - If you use Python 3.14 or newer, install Python 3.12 instead.
echo  - On office or college Wi-Fi, a firewall may block downloads: try mobile data.
echo.
pause
exit /b 1
