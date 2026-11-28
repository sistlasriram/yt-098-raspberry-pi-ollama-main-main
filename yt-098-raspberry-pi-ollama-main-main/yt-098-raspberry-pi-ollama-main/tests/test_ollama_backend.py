import sys
import types
import unittest
from unittest.mock import Mock, patch

import httpx

from ollama_backend import (
    connection_error_message,
    create_ollama_client,
    normalize_base_url,
    response_error_message,
    validate_connection,
)


class OllamaBackendTests(unittest.TestCase):
    def test_normalize_cloud_api_url_for_python_client(self):
        self.assertEqual(
            normalize_base_url("https://ollama.com/api/"),
            "https://ollama.com",
        )

    def test_render_requires_remote_ollama_endpoint(self):
        message = validate_connection(
            "http://localhost:11434",
            "",
            is_render=True,
        )
        self.assertIn("Render cannot reach Ollama", message)

    def test_ollama_cloud_requires_api_key(self):
        message = validate_connection("https://ollama.com", "", is_render=True)
        self.assertIn("OLLAMA_API_KEY", message)

    def test_local_development_endpoint_does_not_require_api_key(self):
        self.assertIsNone(
            validate_connection(
                "http://localhost:11434",
                "",
                is_render=False,
            )
        )

    def test_remote_http_endpoint_is_rejected(self):
        message = validate_connection("http://ollama.example.com", "secret", False)
        self.assertIn("Use HTTPS", message)

    def test_malformed_url_is_reported_as_configuration_error(self):
        message = validate_connection("http://[invalid", "", False)
        self.assertIn("valid HTTP or HTTPS URL", message)

    def test_client_sends_bearer_key_server_side_and_uses_timeout(self):
        client_factory = Mock(return_value=object())
        fake_ollama = types.ModuleType("ollama")
        fake_ollama.Client = client_factory

        with patch.dict(sys.modules, {"ollama": fake_ollama}):
            create_ollama_client("https://ollama.com", "test-key")

        client_factory.assert_called_once_with(
            host="https://ollama.com",
            headers={"Authorization": "Bearer test-key"},
            timeout=90,
        )

    def test_maps_cloud_billing_error(self):
        message = response_error_message(402)
        self.assertIn("usage credits", message)

    def test_maps_authentication_and_model_errors(self):
        self.assertIn("API key", response_error_message(401))
        self.assertIn("selected model", response_error_message(404))

    def test_maps_rate_limit_and_server_errors(self):
        self.assertIn("rate-limiting", response_error_message(429))
        self.assertIn("temporarily unavailable", response_error_message(503))

    def test_maps_connection_timeout(self):
        self.assertIn(
            "longer than 90 seconds",
            connection_error_message(httpx.ReadTimeout("timeout")),
        )

    def test_maps_connection_failure(self):
        self.assertIn(
            "Could not connect",
            connection_error_message(ConnectionError("offline")),
        )


if __name__ == "__main__":
    unittest.main()
