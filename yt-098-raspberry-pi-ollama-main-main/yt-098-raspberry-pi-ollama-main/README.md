# Raspberry Pi Ollama Chatbot

A Streamlit chatbot that can use a local Ollama server (for Raspberry Pi
development) or OpenRouter's free-model router on Render. Provider API keys stay
in the server environment and are never sent to the browser.

## Run locally on a Raspberry Pi

Requirements: Raspberry Pi OS, Python 3, internet access for initial setup, and a
Raspberry Pi 4 or newer for local inference.

```bash
chmod +x setup_pi.sh run_pi.sh
./setup_pi.sh
./run_pi.sh
```

Open `http://<your-raspberry-pi-ip>:8501`. The Pi scripts use
`http://localhost:11434` and the local `gemma2:2b` model by default. Override the
model with `OLLAMA_MODEL`; override the server with `OLLAMA_BASE_URL` (the legacy
`OLLAMA_HOST` variable is still accepted).

## Deploy to Render with OpenRouter

Render runs the Streamlit app; OpenRouter routes inference to an available free
model. No Ollama installation or model download is needed on Render.

1. Push this project to GitHub and connect the repository to Render as a Blueprint.
   The Blueprint file is `yt-098-raspberry-pi-ollama-main-main/yt-098-raspberry-pi-ollama-main/render.yaml`.
2. Set `OPENROUTER_API_KEY` in the Render service's Environment settings using a key
   from [OpenRouter](https://openrouter.ai/settings/keys). Keep it out of source
   control and browser code.
3. Keep `OPENROUTER_MODEL` set to `openrouter/free`, or choose another free model
   available to your account.
4. Save the settings and let Render redeploy. The service uses Render's `$PORT` and
   the `/_stcore/health` health check. Free Render services may spin down while idle.

OpenRouter's free models may be rate-limited or temporarily unavailable. The app
streams responses and retains conversation history for the current Streamlit
session. The last 40 messages are sent as context. Prompts are sent to OpenRouter
and the model provider it selects; avoid sharing sensitive information.

## Configuration

| Variable | Purpose | Render value |
| --- | --- | --- |
| `LLM_PROVIDER` | Inference provider | `openrouter` |
| `OPENROUTER_BASE_URL` | OpenRouter API URL | `https://openrouter.ai/api/v1` |
| `OPENROUTER_API_KEY` | Server-side OpenRouter key | Set privately in Render |
| `OPENROUTER_MODEL` | Model or router name | `openrouter/free` |

For local development, the app defaults to `http://localhost:11434` and
`gemma2:2b`. Local Ollama does not require an API key. Remote non-cloud endpoints
must use HTTPS; configure an API key if that server requires one. The app also
accepts `OLLAMA_HOST` as a compatibility alias for `OLLAMA_BASE_URL`.

Never commit credentials or include them in logs. Configure the production key in
Render's Environment settings; local development may use environment variables or
Streamlit secrets. `.env` files and `.streamlit/secrets.toml` are ignored by Git.

## Test

Run the backend configuration and error handling tests with:

```bash
python -m unittest discover -s tests -v
```

The tests do not call OpenRouter or consume provider quota. To verify a live
response, configure `OPENROUTER_API_KEY` in Render and send a greeting through the
deployed chat.
