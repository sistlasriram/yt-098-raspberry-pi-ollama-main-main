from urllib.parse import urlsplit

import httpx


def normalize_base_url(base_url: str) -> str:
    value = base_url.strip().rstrip("/")
    if value.lower().endswith("/api"):
        return value[:-4]
    return value


def validate_connection(base_url: str, api_key: str, is_render: bool) -> str | None:
    if not base_url:
        return "Set OLLAMA_BASE_URL to an Ollama server URL."

    try:
        parsed = urlsplit(base_url)
        hostname = parsed.hostname
        parsed.port
    except ValueError:
        return "OLLAMA_BASE_URL must be a valid HTTP or HTTPS URL."

    if parsed.scheme not in {"http", "https"} or not hostname:
        return "OLLAMA_BASE_URL must be a valid HTTP or HTTPS URL."
    if (
        parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        return "Do not put credentials, query parameters, or fragments in OLLAMA_BASE_URL."
    if parsed.path not in {"", "/"}:
        return "Set OLLAMA_BASE_URL to the server origin, without an API path."

    hostname = hostname.lower()
    is_local = hostname in {"localhost", "127.0.0.1", "::1"}
    if is_render and is_local:
        return (
            "Render cannot reach Ollama on your personal computer. Set "
            "OLLAMA_BASE_URL to https://ollama.com or another publicly reachable server."
        )
    if not is_local and parsed.scheme != "https":
        return "Use HTTPS for remote Ollama servers so credentials are encrypted."
    if hostname == "ollama.com" and not api_key:
        return "Set OLLAMA_API_KEY to an Ollama Cloud API key in the service environment."
    return None


def create_ollama_client(base_url: str, api_key: str, timeout: int = 90):
    from ollama import Client

    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    return Client(host=base_url, headers=headers, timeout=timeout)


def response_error_message(status_code: int | None) -> str:
    if status_code in {401, 403}:
        return "Ollama rejected the API key. Check OLLAMA_API_KEY in Render's environment."
    if status_code == 402:
        return (
            "Ollama Cloud has no available usage credits for this request. Add usage "
            "credits or subscribe in your Ollama account, then retry."
        )
    if status_code in {400, 404}:
        return (
            "Ollama could not process this request. Check that the selected model "
            "is available for your account and supported by this endpoint."
        )
    if status_code == 429:
        return "Ollama is rate-limiting requests. Wait a moment and try again."
    if status_code in {408, 504}:
        return "Ollama timed out while processing the request. Please try again."
    if status_code is not None and status_code >= 500:
        return "Ollama is temporarily unavailable. Please try again shortly."
    return "Ollama rejected the request. Check the endpoint and selected model."


def connection_error_message(
    error: Exception | None = None,
    timeout_seconds: int = 90,
) -> str:
    if isinstance(error, httpx.TimeoutException):
        return (
            f"Ollama took longer than {timeout_seconds} seconds to respond. "
            "Please try again."
        )
    if isinstance(error, ConnectionError):
        return (
            "Could not connect to Ollama. Check OLLAMA_BASE_URL and confirm the "
            "server is available."
        )
    return (
        "The connection to Ollama was interrupted. Check the server's availability "
        "and try again."
    )
