import os
import unittest
from unittest.mock import Mock, patch

import app


class AgentAppTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True, SECRET_KEY="test-secret")
        app.app.config["SESSION_COOKIE_SECURE"] = False
        self.client = app.app.test_client()
        self.environment = patch.dict(
            os.environ,
            {
                "APP_PASSWORD": "test-password",
                "AI_API_KEY": "test-api-key",
                "AI_MODEL": "test-model",
                "AI_BASE_URL": "https://provider.example/v1",
            },
        )
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def sign_in(self):
        return self.client.post("/login", json={"password": "test-password"})

    def test_home_shows_sign_in_form(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Sign in to chat with your agents.", response.data)

    def test_chat_requires_sign_in(self):
        response = self.client.post(
            "/api/chat",
            json={"agent": "BugSleuth", "message": "Find the issue"},
        )

        self.assertEqual(response.status_code, 401)

    def test_chat_uses_selected_agent_and_returns_provider_reply(self):
        self.assertEqual(self.sign_in().status_code, 200)
        provider_response = Mock()
        provider_response.json.return_value = {
            "choices": [{"message": {"content": "Here is the fix."}}]
        }

        with patch("app.requests.post", return_value=provider_response) as send:
            response = self.client.post(
                "/api/chat",
                json={"agent": "BugSleuth", "message": "Find the issue"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["reply"], "Here is the fix.")
        payload = send.call_args.kwargs["json"]
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertIn("BugSleuth", payload["messages"][0]["content"])
        self.assertEqual(payload["messages"][1]["content"], "Find the issue")

    def test_chat_rejects_unknown_agent(self):
        self.assertEqual(self.sign_in().status_code, 200)

        response = self.client.post(
            "/api/chat",
            json={"agent": "Unknown", "message": "Hello"},
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
