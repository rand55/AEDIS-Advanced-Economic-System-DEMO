@echo off
REM ============================================================
REM  AEDIS one-click launcher (Windows)
REM  Double-click this file to start the app.
REM  It activates the virtual environment and runs app.py.
REM ============================================================

REM Move to the folder this script lives in (so it works no matter
REM where it's launched from).
cd /d "%~dp0"

echo.
echo  Starting AEDIS...
echo.

REM Check the virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo  ERROR: venv folder not found in this directory.
    echo  Make sure this file is inside your AEDIS GAME folder,
    echo  next to app.py and the venv folder.
    echo.
    pause
    exit /b 1
)

REM Activate the virtual environment
call venv\Scripts\activate.bat

REM Open the browser to the global portal after a short delay, while the
REM server starts up in this window.
start "" timeout /t 2 /nobreak >nul && start "" http://localhost:5000/portal

echo  Server starting at http://localhost:5000/
echo  Your browser should open to the Global portal automatically.
echo.
echo  KEEP THIS WINDOW OPEN while you use the app.
echo  Close it (or press Ctrl+C) to stop the server.
echo.

REM Run the app
python app.py

REM If the app exits/crashes, keep the window open so you can read any error
echo.
echo  The server has stopped.
pause
