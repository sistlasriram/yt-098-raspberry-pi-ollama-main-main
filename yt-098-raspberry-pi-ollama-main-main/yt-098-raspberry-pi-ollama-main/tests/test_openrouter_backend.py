import json
import unittest
from unittest.mock import patch

import httpx

from openrouter_backend import (
    OpenRouterResponseError,
    OpenRouterStreamError,
    openrouter_response_error_message,
    stream_openrouter_chat,
    validate_openrouter_connection,
)


class OpenRouterBackendTests(unittest.TestCase):
    def test_requires_api_key_and_secure_openrouter_endpoint(self):
        self.assertIn(
            "OPENROUTER_API_KEY",
            validate_openrouter_connection(
                "https://openrouter.ai/api/v1",
                "",
            ),
        )
        self.assertIn(
            "https://openrouter.ai/api/v1",
            validate_openrouter_connection(
                "http://openrouter.ai/api/v1",
                "test-key",
            ),
        )
        self.assertIsNone(
            validate_openrouter_connection(
                "https://openrouter.ai/api/v1",
                "test-key",
            )
        )

    def test_streams_text_and_sends_bearer_authentication(self):
        requests = []

        def handle_request(request):
            requests.append(request)
            return httpx.Response(
                200,
                headers={"content-type": "text/event-stream"},
                content=(
                    b": OPENROUTER PROCESSING\n\n"
                    b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n\n'
                    b'data: {"choices":[{"delta":{"content":"!"}}]}\n\n'
                    b'data: {"choices":[]}\n\n'
                    b"data: [DONE]\n\n"
                ),
            )

        client = httpx.Client(transport=httpx.MockTransport(handle_request))
        with patch("openrouter_backend.httpx.Client", return_value=client):
            chunks = list(
                stream_openrouter_chat(
                    "https://openrouter.ai/api/v1",
                    "test-key",
                    "openrouter/free",
                    [{"role": "user", "content": "Hi"}],
                )
            )

        self.assertEqual(chunks, ["Hello", "!"])
        self.assertEqual(
            requests[0].headers["Authorization"],
            "Bearer test-key",
        )
        self.assertEqual(
            json.loads(requests[0].content),
            {
                "model": "openrouter/free",
                "messages": [{"role": "user", "content": "Hi"}],
                "stream": True,
            },
        )

    def test_http_errors_and_malformed_streams_are_reported(self):
        client = httpx.Client(
            transport=httpx.MockTransport(
                lambda request: httpx.Response(402, json={"error": "payment required"})
            )
        )
        with patch("openrouter_backend.httpx.Client", return_value=client):
            with self.assertRaises(OpenRouterResponseError) as raised:
                list(
                    stream_openrouter_chat(
                        "https://openrouter.ai/api/v1",
                        "test-key",
                        "openrouter/free",
                        [{"role": "user", "content": "Hi"}],
                    )
                )
        self.assertEqual(raised.exception.status_code, 402)

        client = httpx.Client(
            transport=httpx.MockTransport(
                lambda request: httpx.Response(
                    200,
                    headers={"content-type": "text/event-stream"},
                    content=b"data: not-json\n\n",
                )
            )
        )
        with patch("openrouter_backend.httpx.Client", return_value=client):
            with self.assertRaises(OpenRouterStreamError):
                list(
                    stream_openrouter_chat(
                        "https://openrouter.ai/api/v1",
                        "test-key",
                        "openrouter/free",
                        [{"role": "user", "content": "Hi"}],
                    )
                )

    def test_reports_authentication_and_rate_limit_errors(self):
        self.assertIn("API key", openrouter_response_error_message(401))
        self.assertIn("rate-limiting", openrouter_response_error_message(429))


if __name__ == "__main__":
    unittest.main()
