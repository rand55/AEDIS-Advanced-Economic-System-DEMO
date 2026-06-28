@echo off
REM ===================================================================
REM   AEDIS - One-Click Setup
REM   Double-click this file. It does everything for you.
REM ===================================================================
title AEDIS Setup
color 0B
cd /d "%~dp0"

echo.
echo   ============================================
echo            AEDIS  -  Setting things up
echo   ============================================
echo.
echo   This window will set up AEDIS for you.
echo   You do NOT need to type anything.
echo   Just wait until it says it is finished.
echo.
echo   --------------------------------------------
echo.

REM ---- Step 1: check that Python is installed --------------------
echo   Checking if Python is installed...
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 goto NO_PYTHON

echo   Good - Python is installed.
echo.

REM ---- Step 2: create the private workspace (the venv) -----------
if exist "venv\Scripts\python.exe" goto HAVE_VENV

echo   Creating a private workspace for AEDIS...
echo   (This happens only the first time. Please wait.)
echo.
python -m venv venv
if %errorlevel% neq 0 goto VENV_FAILED
goto INSTALL

:HAVE_VENV
echo   Workspace already exists - good.
echo.

:INSTALL
REM ---- Step 3: install the parts AEDIS needs ---------------------
echo   Installing the parts AEDIS needs to run...
echo   (This can take a minute or two the first time.)
echo.
call "venv\Scripts\python.exe" -m pip install --upgrade pip >nul 2>&1
call "venv\Scripts\python.exe" -m pip install flask>=3.0 flask-sqlalchemy>=3.1
if %errorlevel% neq 0 goto INSTALL_FAILED

echo.
echo   ============================================
echo            All done!  AEDIS is ready.
echo   ============================================
echo.
echo   From now on, to open AEDIS just double-click:
echo.
echo            START_AEDIS.bat
echo.
echo   Would you like to start AEDIS right now?
echo.
choice /c YN /m "   Press Y for yes, N for no"
if %errorlevel%==1 goto START_NOW
goto END_OK

:START_NOW
echo.
echo   Starting AEDIS...
echo.
start "" "START_AEDIS.bat"
goto END_OK

REM ===================================================================
REM   Problem messages (written for a complete beginner)
REM ===================================================================

:NO_PYTHON
color 0E
echo   --------------------------------------------
echo   Python is not installed yet.
echo.
echo   AEDIS needs a free program called Python to run.
echo   It is safe, and millions of people use it.
echo.
echo   HERE IS WHAT TO DO:
echo.
echo   1. Open this web page:
echo.
echo         https://www.python.org/downloads/
echo.
echo   2. Click the big yellow button that says
echo      "Download Python".
echo.
echo   3. Open the file you downloaded.
echo.
echo   4. VERY IMPORTANT: on the first screen, check the
echo      little box at the bottom that says
echo      "Add Python to PATH"  -  then click "Install Now".
echo.
echo   5. When it finishes, come back here and
echo      double-click this SETUP file again.
echo.
echo   --------------------------------------------
echo.
echo   (Tip: if you just installed Python and still see this,
echo    restart your computer once, then try again.)
echo.
pause
goto END

:VENV_FAILED
color 0C
echo.
echo   Hmm - something went wrong creating the workspace.
echo.
echo   The most common fix: restart your computer once,
echo   then double-click this SETUP file again.
echo.
echo   If it still does not work, make sure Python was
echo   installed with the "Add Python to PATH" box checked.
echo.
pause
goto END

:INSTALL_FAILED
color 0C
echo.
echo   Hmm - something went wrong installing the parts.
echo.
echo   Please check that you are connected to the internet,
echo   then double-click this SETUP file again to retry.
echo.
pause
goto END

:END_OK
echo.
pause

:END
