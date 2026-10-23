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

Render also hosts the Streamlit web app, but it does not run Ollama or download the model. Configure a separate Ollama server with a secure, reachable HTTPS endpoint first.

1. Push this project, including `render.yaml`, to a GitHub repository.
2. In [Render](https://dashboard.render.com/), select **New** → **Blueprint**, connect the repository, and deploy the Blueprint. If the project is inside a subfolder of the repository, set that folder as the Blueprint's root directory.
3. When prompted, set `OLLAMA_HOST` to the HTTPS URL of your Ollama endpoint. Set `OLLAMA_API_KEY` only if the endpoint accepts a bearer token.
4. Open the web service's Render URL after the deploy finishes. Make sure the Ollama server has the model you want to use (the default is `gemma2:2b`).

The free web service may spin down when idle and take time to start on the next visit. Never expose Ollama's port directly to the public internet without authentication and access controls.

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
