#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Installing Python 3..."
  sudo apt update
  sudo apt install -y python3 python3-venv python3-pip
fi

if ! command -v curl >/dev/null 2>&1; then
  sudo apt install -y curl
fi

if ! command -v ollama >/dev/null 2>&1; then
  echo "Installing Ollama..."
  curl -fsSL https://ollama.com/install.sh | sh
fi

if ! systemctl is-enabled --quiet ollama 2>/dev/null; then
  sudo systemctl enable ollama
fi

sudo systemctl start ollama || true

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

OLLAMA_HOST=${OLLAMA_HOST:-http://localhost:11434}
export OLLAMA_HOST

ollama pull gemma2:2b || true

printf "\nRaspberry Pi setup complete.\n"
printf "Run this command to start the app:\n"
printf "  OLLAMA_HOST=%s ./.venv/bin/streamlit run app.py --server.headless true --server.address 0.0.0.0 --server.port 8501\n" "$OLLAMA_HOST"
