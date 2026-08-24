#!/usr/bin/env bash
# Telegram AI Bot - macOS Launcher
# Double-click this file in Finder to run it (after the one-time setup
# described in INSTRUCTION.md, e.g. `chmod +x` and "Open Anyway" in
# System Settings > Privacy & Security).

set -uo pipefail
cd "$(dirname "$0")"

echo "=============================================================="
echo "  Telegram AI Bot - macOS Launcher (Was made by Oleh Datsyk)"
echo "=============================================================="
echo

# --- 1. Check Python is installed -----------------------------------------
echo "[1/6] Checking for Python..."
PYTHON_BIN=""
for candidate in python3.12 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_BIN="$candidate"
        break
    fi
done

if [ -z "$PYTHON_BIN" ]; then
    echo
    echo "[ERROR] Python was not found on your system."
    echo "Please install Python 3.12 or newer from https://www.python.org/downloads/"
    echo "See INSTRUCTION.md, section 1, for a full walkthrough."
    echo
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
fi
echo "    Found $($PYTHON_BIN --version)"
echo

# --- 2. Check / create virtual environment ----------------------------------
echo "[2/6] Checking for virtual environment..."
if [ ! -f ".venv/bin/activate" ]; then
    echo "    No virtual environment found. Creating one now..."
    "$PYTHON_BIN" -m venv .venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to create the virtual environment."
        read -n 1 -s -r -p "Press any key to close this window..."
        exit 1
    fi
    echo "    Virtual environment created."
else
    echo "    Virtual environment already exists."
fi
echo

# --- 3. Activate virtual environment ------------------------------------------
echo "[3/6] Activating virtual environment..."
# shellcheck disable=SC1091
source ".venv/bin/activate"
echo "    Activated."
echo

# --- 4. Install dependencies ----------------------------------------------------
echo "[4/6] Installing/updating dependencies (this may take a minute)..."
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies. Check your internet connection."
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
fi
echo "    Dependencies installed."
echo

# --- 5. Verify .env file -----------------------------------------------------------
echo "[5/6] Checking configuration..."
if [ ! -f ".env" ]; then
    echo "    No .env file found. Creating one from .env.example..."
    cp ".env.example" ".env"
    echo
    echo "[ACTION NEEDED] A new .env file was created."
    echo "Please open it in VS Code and add your TELEGRAM_BOT_TOKEN and"
    echo "OPENAI_API_KEY before continuing. See INSTRUCTION.md for details."
    echo
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 0
fi

if ! grep -q "^TELEGRAM_BOT_TOKEN=.\+" ".env"; then
    echo
    echo "[WARNING] TELEGRAM_BOT_TOKEN looks empty in your .env file."
    echo "The bot will not be able to connect to Telegram until this is set."
    echo "See INSTRUCTION.md, section 12."
    echo
fi

if ! grep -q "^OPENAI_API_KEY=.\+" ".env"; then
    echo
    echo "[WARNING] OPENAI_API_KEY looks empty in your .env file."
    echo "AI features will fail until this is set."
    echo "See INSTRUCTION.md, section 10."
    echo
fi
echo "    Configuration check complete."
echo

# --- 6. Start the application ----------------------------------------------------
echo "[6/6] Starting Telegram AI Bot (polling mode)..."
echo "Press CTRL+C to stop the bot."
echo "================================================"
echo
python run_polling.py
STATUS=$?

if [ $STATUS -ne 0 ]; then
    echo
    echo "================================================"
    echo "[ERROR] The application exited with an error (code $STATUS)."
    echo "Check the messages above and logs/app.log for details."
    echo "================================================"
fi

read -n 1 -s -r -p "Press any key to close this window..."
