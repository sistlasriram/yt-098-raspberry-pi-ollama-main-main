#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"
source .venv/bin/activate

export OLLAMA_HOST="${OLLAMA_HOST:-http://localhost:11434}"

streamlit run app.py --server.headless true --server.address 0.0.0.0 --server.port 8501
