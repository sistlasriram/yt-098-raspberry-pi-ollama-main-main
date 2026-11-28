# Raspberry Pi Ollama Chatbot

A Streamlit chatbot that can use either a local Ollama server (for Raspberry Pi
development) or Ollama Cloud (for a Render deployment). The API key stays in the
server environment; it is never sent to the browser.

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

## Deploy to Render with Ollama Cloud

Render runs the Streamlit app; Ollama Cloud runs inference. No Ollama installation
or model download is needed on Render. Ollama's direct cloud API is
`https://ollama.com/api` and requires an API key sent as a Bearer token. The Python
client takes the server origin (`https://ollama.com`) as its host, and calls the
official `/api/chat` endpoint.

1. Push this project to GitHub and connect the repository to Render as a Blueprint.
   The Blueprint file is `yt-098-raspberry-pi-ollama-main-main/yt-098-raspberry-pi-ollama-main/render.yaml`.
2. Set `OLLAMA_API_KEY` in the Render service's Environment settings to a key from
   [Ollama API keys](https://ollama.com/settings/keys). Keep it out of source control
   and browser code.
3. Keep `OLLAMA_BASE_URL` set to `https://ollama.com` and `OLLAMA_MODEL` set to
   `gemma4:31b`, or choose another model shown in the
   [Ollama Cloud model library](https://ollama.com/search?c=cloud) and available to
   your account. Direct API model names are not the `:cloud` aliases used by a
   locally installed Ollama CLI.
4. Confirm the Ollama account has usage credits or an active plan. A valid API key
   without available usage returns HTTP 402; the app now reports this explicitly.
5. Save the settings and let Render redeploy. The service uses Render's `$PORT` and
   the `/_stcore/health` health check. Free Render services may spin down while idle.

The app's default model list is loaded from the configured Ollama endpoint. The
configured model remains selectable if model listing is temporarily unavailable.
Requests stream responses and retain conversation history for the current
Streamlit session. The last 40 messages are sent as context.

## Configuration

| Variable | Purpose | Render value |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | Ollama server origin | `https://ollama.com` |
| `OLLAMA_API_KEY` | Server-side Ollama Cloud key | Set privately in Render |
| `OLLAMA_MODEL` | Default model name | `gemma4:31b` |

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

The tests do not call Ollama Cloud or consume account credits. To verify a live
cloud response, configure the three Render variables above, confirm credits, then
send a greeting through the deployed chat.
