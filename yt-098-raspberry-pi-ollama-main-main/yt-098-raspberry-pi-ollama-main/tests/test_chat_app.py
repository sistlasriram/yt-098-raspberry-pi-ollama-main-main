import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


class FakeOllamaClient:
    def __init__(self, fail_chat: bool = False):
        self.calls = []
        self.fail_chat = fail_chat

    def list(self):
        return SimpleNamespace(models=[SimpleNamespace(model="gemma2:2b")])

    def chat(self, **kwargs):
        if self.fail_chat:
            raise ConnectionError("Ollama is unavailable")
        self.calls.append(kwargs)
        answer = (
            "Hello there."
            if len(self.calls) == 1
            else "Nice to meet you."
        )
        return iter(
            [SimpleNamespace(message=SimpleNamespace(content=answer))]
        )


class ChatAppTests(unittest.TestCase):
    def test_openrouter_provider_streams_using_configured_free_model(self):
        with (
            patch(
                "openrouter_backend.stream_openrouter_chat",
                return_value=iter(["Hello from OpenRouter."]),
            ) as stream_chat,
            patch.dict(
                os.environ,
                {
                    "LLM_PROVIDER": "openrouter",
                    "OPENROUTER_BASE_URL": "https://openrouter.ai/api/v1",
                    "OPENROUTER_MODEL": "openrouter/free",
                    "OPENROUTER_API_KEY": "test-key",
                    "OLLAMA_MODEL": "gemma4:31b",
                    "RENDER_EXTERNAL_URL": "",
                },
            ),
        ):
            app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
            app.chat_input[0].set_value("Hi").run()

        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["ollama_model"], "openrouter/free")
        stream_chat.assert_called_once_with(
            "https://openrouter.ai/api/v1",
            "test-key",
            "openrouter/free",
            [{"role": "user", "content": "Hi"}],
        )
        self.assertTrue(
            any("Hello from OpenRouter." in item.value for item in app.markdown)
        )

    def test_multiple_messages_stream_and_preserve_conversation_history(self):
        client = FakeOllamaClient()
        with (
            patch("ollama.Client", return_value=client),
            patch.dict(
                os.environ,
                {
                    "OLLAMA_BASE_URL": "http://localhost:11434",
                    "OLLAMA_API_KEY": "",
                    "RENDER_EXTERNAL_URL": "",
                },
            ),
        ):
            app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
            app.chat_input[0].set_value("Hi").run()
            app.chat_input[0].set_value("How are you?").run()

        self.assertFalse(app.exception)
        self.assertEqual(len(client.calls), 2)
        self.assertEqual(
            client.calls[1]["messages"],
            [
                {"role": "user", "content": "Hi"},
                {"role": "assistant", "content": "Hello there."},
                {"role": "user", "content": "How are you?"},
            ],
        )
        self.assertTrue(
            any("Nice to meet you." in item.value for item in app.markdown)
        )

    def test_connection_failure_is_shown_without_crashing_chat(self):
        client = FakeOllamaClient(fail_chat=True)
        with (
            patch("ollama.Client", return_value=client),
            patch.dict(
                os.environ,
                {
                    "OLLAMA_BASE_URL": "http://localhost:11434",
                    "OLLAMA_API_KEY": "",
                    "RENDER_EXTERNAL_URL": "",
                },
            ),
        ):
            app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
            app.chat_input[0].set_value("Hi").run()

        self.assertFalse(app.exception)
        self.assertTrue(
            any("Could not connect to Ollama" in item.value for item in app.error)
        )


if __name__ == "__main__":
    unittest.main()
