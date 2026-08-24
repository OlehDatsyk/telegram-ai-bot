@echo off
setlocal enabledelayedexpansion
title Telegram AI Bot - Launcher
cd /d "%~dp0"

echo ================================================================
echo   Telegram AI Bot - Windows Launcher (Was made by Oleh Datsyk)
echo ================================================================
echo.

REM --- 1. Check Python is installed ---------------------------------------
echo [1/6] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] Python was not found on your system.
    echo Please install Python 3.12 or newer from https://www.python.org/downloads/
    echo IMPORTANT: during setup, check the box "Add Python to PATH".
    echo See INSTRUCTION.md, section 1, for a full walkthrough.
    echo.
    pause
    exit /b 1
)
python --version
echo    Python found.
echo.

REM --- 2. Check / create virtual environment --------------------------------
echo [2/6] Checking for virtual environment...
if not exist ".venv\Scripts\activate.bat" (
    echo    No virtual environment found. Creating one now...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo    Virtual environment created.
) else (
    echo    Virtual environment already exists.
)
echo.

REM --- 3. Activate virtual environment --------------------------------------
echo [3/6] Activating virtual environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERROR] Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo    Activated.
echo.

REM --- 4. Install dependencies ------------------------------------------------
echo [4/6] Installing/updating dependencies (this may take a minute)...
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies. Check your internet connection.
    pause
    exit /b 1
)
echo    Dependencies installed.
echo.

REM --- 5. Verify .env file -----------------------------------------------------
echo [5/6] Checking configuration...
if not exist ".env" (
    echo    No .env file found. Creating one from .env.example...
    copy ".env.example" ".env" >nul
    echo.
    echo [ACTION NEEDED] A new .env file was created.
    echo Please open it in VS Code and add your TELEGRAM_BOT_TOKEN and
    echo OPENAI_API_KEY before continuing. See INSTRUCTION.md for details.
    echo.
    pause
    exit /b 0
)

findstr /C:"TELEGRAM_BOT_TOKEN=" ".env" | findstr /R "TELEGRAM_BOT_TOKEN=.\+" >nul
if errorlevel 1 (
    echo.
    echo [WARNING] TELEGRAM_BOT_TOKEN looks empty in your .env file.
    echo The bot will not be able to connect to Telegram until this is set.
    echo See INSTRUCTION.md, section 12, for how to get a token from @BotFather.
    echo.
)

findstr /C:"OPENAI_API_KEY=" ".env" | findstr /R "OPENAI_API_KEY=.\+" >nul
if errorlevel 1 (
    echo.
    echo [WARNING] OPENAI_API_KEY looks empty in your .env file.
    echo AI features will fail until this is set.
    echo See INSTRUCTION.md, section 10, for how to get an OpenAI API key.
    echo.
)
echo    Configuration check complete.
echo.

REM --- 6. Start the application --------------------------------------------------
echo [6/6] Starting Telegram AI Bot (polling mode)...
echo Press CTRL+C to stop the bot.
echo ================================================
echo.
python run_polling.py

if errorlevel 1 (
    echo.
    echo ================================================
    echo [ERROR] The application exited with an error.
    echo Check the messages above and logs\app.log for details.
    echo ================================================
    pause
    exit /b 1
)

pause
