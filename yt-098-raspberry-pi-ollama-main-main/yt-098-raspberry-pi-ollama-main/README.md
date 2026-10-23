# Raspberry Pi Ollama Chatbot

This project runs a lightweight local chatbot on a Raspberry Pi using Ollama and Streamlit.

## Requirements

- Raspberry Pi OS (64-bit recommended)
- Internet access for the initial package install
- A Raspberry Pi 4 or newer is recommended for smooth local LLM inference

## Deploy to Streamlit Community Cloud

Streamlit Community Cloud hosts the web app, but it does not run Ollama or download the model for you. You need an Ollama server that the deployed app can reach over the internet. Keep the Ollama server on your Pi or host it elsewhere; do not configure the cloud app to use `localhost`, because that would point to the cloud app's own container.

1. Push this project to a GitHub repository.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), choose **Create app**, select the repository and branch, and set the app file path to `app.py` (or the relative path to `app.py` if this project is inside a subfolder).
3. In the app's **Settings** → **Secrets**, add your reachable Ollama endpoint:

   ```toml
   OLLAMA_HOST = "https://ollama.example.com"
   OLLAMA_API_KEY = "your-bearer-token"
   ```

   `OLLAMA_API_KEY` is optional. Set it only if your endpoint or reverse proxy accepts an `Authorization: Bearer` token. Store real values in Streamlit's Secrets settings, not in the repository. For local development, the app also accepts these as environment variables.

4. Deploy the app. Make sure the remote Ollama server has the model you want to use (the default is `gemma2:2b`).

Use a secure HTTPS endpoint with authentication and suitable access controls. Do not expose Ollama's port directly to the public internet without protection. The configured endpoint must be reachable from Streamlit Community Cloud.

## Deploy to Render

Render hosts the Streamlit web app. It can connect either to [Ollama Cloud](https://ollama.com/settings/keys) or to your own Ollama server at a secure, reachable HTTPS endpoint. Ollama Cloud uses `https://ollama.com` as its API host.

1. Push this project, including `render.yaml`, to a GitHub repository.
2. In [Render](https://dashboard.render.com/), select **New** → **Blueprint**, connect the repository, and set the Blueprint file path to `yt-098-raspberry-pi-ollama-main-main/yt-098-raspberry-pi-ollama-main/render.yaml`.
3. In the web service's **Environment** settings, add `OLLAMA_API_KEY` with an API key from [Ollama](https://ollama.com/settings/keys). Keep this key private and out of the repository. For Ollama Cloud, `OLLAMA_HOST` is set to `https://ollama.com`; the Render app defaults to `gemma4:31b`.
4. Save the environment variable and let Render redeploy. Then open the service's Render URL.

The free web service may spin down when idle and take time to start on the next visit. If using your own Ollama server instead of Ollama Cloud, set `OLLAMA_HOST` to its HTTPS endpoint and protect it with authentication and access controls.

## Setup on Raspberry Pi

From the project folder:

```bash
chmod +x setup_pi.sh run_pi.sh
./setup_pi.sh
```

This script will:
- install Python and pip if needed
- install Ollama
- start the Ollama service
- create a virtual environment
- install the Python dependencies from requirements.txt
- pull the default model: gemma2:2b

## Start the app

```bash
./run_pi.sh
```

Then open the app in a browser at:

```text
http://<your-raspberry-pi-ip>:8501
```

## Environment variables

You can override the Ollama base URL if needed:

```bash
export OLLAMA_HOST=http://localhost:11434
```

For a secured remote Ollama endpoint, you can also set `OLLAMA_API_KEY` to the bearer token accepted by that endpoint.

## Troubleshooting

If the app cannot reach Ollama:

```bash
ollama list
ollama run gemma2:2b "Hello"
```

If the model is missing, run:

```bash
ollama pull gemma2:2b
```

## Notes

The app defaults to the model `gemma2:2b` and exposes the Streamlit UI on port `8501`.
