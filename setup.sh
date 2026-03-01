#!/usr/bin/env bash
# AI Agent Workspace v2.0 — Setup Script
# Run once after cloning. Safe to re-run.
set -e

BOLD="\033[1m"
GREEN="\033[0;32m"
YELLOW="\033[0;33m"
RED="\033[0;31m"
RESET="\033[0m"

info()    { echo -e "${GREEN}[INFO]${RESET}  $*"; }
warn()    { echo -e "${YELLOW}[WARN]${RESET}  $*"; }
section() { echo -e "\n${BOLD}=== $* ===${RESET}"; }

# ── 1. Python version check ────────────────────────────────────────────────
section "Python Version"
PYTHON=$(command -v python3 || command -v python)
PY_VER=$($PYTHON --version 2>&1 | awk '{print $2}')
MAJOR=$(echo "$PY_VER" | cut -d. -f1)
MINOR=$(echo "$PY_VER" | cut -d. -f2)
if [ "$MAJOR" -lt 3 ] || [ "$MINOR" -lt 11 ]; then
    echo -e "${RED}[ERR]${RESET}   Python 3.11+ required (found $PY_VER)"
    exit 1
fi
info "Python $PY_VER — OK"

# ── 2. Virtual environment ─────────────────────────────────────────────────
section "Virtual Environment"
if [ ! -d "venv" ]; then
    info "Creating venv..."
    $PYTHON -m venv venv
fi
info "Activating venv..."
source venv/bin/activate || source venv/Scripts/activate 2>/dev/null
info "Active: $(which python)"

# ── 3. Install dependencies ────────────────────────────────────────────────
section "Python Dependencies"
pip install --upgrade pip -q
pip install -r requirements.txt -q
info "Dependencies installed"

# ── 4. Playwright browser ──────────────────────────────────────────────────
section "Playwright Chromium"
playwright install chromium
info "Chromium installed"

# ── 5. Environment file ────────────────────────────────────────────────────
section "Environment Configuration"
if [ -f ".env" ]; then
    info ".env already exists — skipping copy"
else
    cp config/.env.example .env
    warn ".env created from template — EDIT IT BEFORE RUNNING THE BOT"
    warn "Minimum required: TELEGRAM_BOT_TOKEN, CLAUDE_API_KEY, ALLOWED_USERS"
fi

# ── 6. Generate encryption key if needed ──────────────────────────────────
section "Encryption Key"
if grep -q "your_encryption_key_here" .env 2>/dev/null; then
    FERNET_KEY=$(python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
    sed -i "s|your_encryption_key_here|$FERNET_KEY|" .env
    info "Generated Fernet encryption key and saved to .env"
else
    info "Encryption key already set"
fi

# ── 7. Done ────────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}✅ Setup complete!${RESET}"
echo ""
echo -e "${BOLD}Next steps:${RESET}"
echo ""
echo "  1. Edit .env with your credentials:"
echo "       nano .env"
echo "       Required: TELEGRAM_BOT_TOKEN, CLAUDE_API_KEY, ALLOWED_USERS, REDIS_PASSWORD"
echo ""
echo "  2. Start infrastructure (Redis + Qdrant):"
echo "       docker-compose up -d redis qdrant"
echo ""
echo "  3. Activate venv and run the bot:"
echo "       source venv/bin/activate  # Linux/Mac"
echo "       venv\Scripts\activate     # Windows"
echo "       python src/main.py"
echo ""
echo "  4. Open Telegram and test:"
echo "       /start  — bot says hello"
echo "       /briefing — daily briefing"
echo "       /jobs Flutter Developer — search jobs"
echo "       /trade BTC — trading signal"
echo "       /status — system health"
echo ""
echo -e "${YELLOW}NOTE: First startup takes 30-60s (lazy-loading crews)${RESET}"
