import json
from urllib.parse import urlsplit
from typing import Iterator, Mapping

import httpx


class OpenRouterResponseError(Exception):
    def __init__(self, status_code: int):
        self.status_code = status_code
        super().__init__(f"OpenRouter returned HTTP {status_code}.")


class OpenRouterStreamError(Exception):
    pass


def validate_openrouter_connection(base_url: str, api_key: str) -> str | None:
    if not api_key:
        return "Set OPENROUTER_API_KEY in the Render service environment."

    try:
        parsed = urlsplit(base_url)
        hostname = parsed.hostname
        parsed.port
    except ValueError:
        return "OPENROUTER_BASE_URL must be a valid HTTPS URL."

    if (
        parsed.scheme != "https"
        or hostname != "openrouter.ai"
        or parsed.path.rstrip("/") != "/api/v1"
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        return "Set OPENROUTER_BASE_URL to https://openrouter.ai/api/v1."

    return None


def stream_openrouter_chat(
    base_url: str,
    api_key: str,
    model: str,
    messages: list[Mapping[str, str]],
    timeout: int = 90,
) -> Iterator[str]:
    with httpx.Client(timeout=timeout) as client:
        with client.stream(
            "POST",
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": model, "messages": messages, "stream": True},
        ) as response:
            if response.is_error:
                raise OpenRouterResponseError(response.status_code)

            for line in response.iter_lines():
                if line.startswith(":") or not line.startswith("data:"):
                    continue

                payload = line[5:].strip()
                if payload == "[DONE]":
                    return

                try:
                    chunk = json.loads(payload)
                except json.JSONDecodeError as exc:
                    raise OpenRouterStreamError(
                        "OpenRouter returned invalid streaming data."
                    ) from exc

                if not isinstance(chunk, dict):
                    raise OpenRouterStreamError(
                        "OpenRouter returned an unexpected streaming response."
                    )
                if "error" in chunk:
                    raise OpenRouterStreamError(
                        "OpenRouter reported an error during generation. Check the "
                        "API key and selected model."
                    )

                choices = chunk.get("choices")
                if not isinstance(choices, list):
                    raise OpenRouterStreamError(
                        "OpenRouter returned an unexpected streaming response."
                    )
                if not choices:
                    continue

                if not isinstance(choices[0], dict):
                    raise OpenRouterStreamError(
                        "OpenRouter returned an unexpected streaming response."
                    )
                delta = choices[0].get("delta", {})
                if not isinstance(delta, dict):
                    raise OpenRouterStreamError(
                        "OpenRouter returned an unexpected streaming response."
                    )
                content = delta.get("content")
                if content is None:
                    continue
                if not isinstance(content, str):
                    raise OpenRouterStreamError(
                        "OpenRouter returned non-text content."
                    )
                if content:
                    yield content


def openrouter_response_error_message(status_code: int) -> str:
    if status_code in {401, 403}:
        return "OpenRouter rejected the API key. Check OPENROUTER_API_KEY in Render."
    if status_code == 402:
        return (
            "OpenRouter rejected the request. Confirm the selected model is free "
            "and available to your API key."
        )
    if status_code in {400, 404, 422}:
        return (
            "OpenRouter could not process the request. Check that the selected "
            "model is available."
        )
    if status_code == 429:
        return "OpenRouter is rate-limiting requests. Wait a moment and try again."
    if status_code >= 500:
        return "OpenRouter is temporarily unavailable. Please try again shortly."
    return f"OpenRouter rejected the request (HTTP {status_code})."


def openrouter_connection_error_message(error: Exception) -> str:
    if isinstance(error, httpx.TimeoutException):
        return "OpenRouter took too long to respond. Please try again."
    return "Could not connect to OpenRouter. Check the service and try again."
