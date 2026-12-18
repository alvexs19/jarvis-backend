import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from jarvis.config import Settings
from main import create_app


class JarvisApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "data" / "memoria.db"
        self.client = TestClient(
            create_app(Settings(database_path=self.database_path))
        )
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        self.temp_dir.cleanup()

    def test_health_reports_local_mode_without_api_key(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "ai": "local"})

    def test_memory_can_be_created_listed_and_deleted(self) -> None:
        created = self.client.post(
            "/api/v1/memories",
            json={"key": "projeto", "value": "Jarvis"},
        )

        self.assertEqual(created.status_code, 201)
        self.assertEqual(
            self.client.get("/api/v1/memories").json(),
            [{"key": "projeto", "value": "Jarvis"}],
        )
        updated = self.client.post(
            "/api/v1/memories",
            json={"key": "projeto", "value": "Jarvis 2"},
        )
        self.assertEqual(updated.status_code, 201)
        self.assertEqual(
            self.client.get("/api/v1/memories").json(),
            [{"key": "projeto", "value": "Jarvis 2"}],
        )
        deleted = self.client.delete("/api/v1/memories/projeto")
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(self.client.get("/api/v1/memories").json(), [])

    def test_local_command_saves_memory_and_returns_open_intent(self) -> None:
        saved = self.client.post(
            "/jarvis",
            json={"command": "Salve que meu projeto fica em C:/jarvis"},
        )
        opened = self.client.post(
            "/api/v1/jarvis",
            json={"command": "abra o vscode"},
        )

        self.assertEqual(
            saved.json(),
            {"acao": "salvar", "alvo": "meu projeto:C:/jarvis"},
        )
        self.assertEqual(opened.json(), {"acao": "abrir", "alvo": "code"})
        self.assertEqual(
            self.client.get("/api/v1/memories").json(),
            [{"key": "meu projeto", "value": "C:/jarvis"}],
        )

    def test_command_must_not_be_empty(self) -> None:
        response = self.client.post("/jarvis", json={"command": "  "})

        self.assertEqual(response.status_code, 422)

    def test_groq_response_is_returned_using_the_legacy_contract(self) -> None:
        upstream_response = Mock()
        upstream_response.json.return_value = {
            "choices": [
                {"message": {"content": '{"acao":"responder","alvo":"Olá"}'}}
            ]
        }
        client = TestClient(
            create_app(
                Settings(
                    database_path=self.database_path,
                    groq_api_key="test-key",
                )
            )
        )

        with patch(
            "jarvis.assistant.requests.post",
            return_value=upstream_response,
        ) as post:
            with client:
                response = client.post("/jarvis", json={"command": "Oi"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"acao": "responder", "alvo": "Olá"})
        self.assertEqual(
            post.call_args.kwargs["json"]["response_format"],
            {"type": "json_object"},
        )


if __name__ == "__main__":
    unittest.main()
