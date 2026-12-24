import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import api
import memory


def fake_response(status_code, payload):
    return SimpleNamespace(status_code=status_code, json=lambda: payload)


class TestNews(unittest.TestCase):
    def test_success_returns_headline_list_with_timeout(self):
        payload = {"articles": [{"title": f"Headline {i}"} for i in range(7)]}
        with patch.object(api.requests, "get", return_value=fake_response(200, payload)) as get:
            result = api.get_news()
        self.assertEqual(result, [f"Headline {i}" for i in range(5)])
        self.assertEqual(get.call_args.kwargs["timeout"], api.HTTP_TIMEOUT)
        self.assertIn("apiKey", get.call_args.kwargs["params"])

    def test_http_error_still_returns_a_list(self):
        with patch.object(api.requests, "get", return_value=fake_response(429, {})):
            result = api.get_news()
        self.assertIsInstance(result, list)
        self.assertIn("429", result[0])

    def test_connection_error_returns_a_list(self):
        error = api.requests.exceptions.ConnectionError()
        with patch.object(api.requests, "get", side_effect=error):
            result = api.get_news()
        self.assertIsInstance(result, list)


class TestWeather(unittest.TestCase):
    def test_success_passes_city_as_param(self):
        payload = {"weather": [{"description": "clear sky"}], "main": {"temp": 25}}
        with patch.object(api.requests, "get", return_value=fake_response(200, payload)) as get:
            result = api.get_weather(" new delhi ")
        self.assertEqual(result[0], {"city": "New Delhi"})
        self.assertEqual(result[1], "clear sky")
        # params= lets requests URL-encode the city instead of string-building.
        self.assertEqual(get.call_args.kwargs["params"]["q"], "New Delhi")
        self.assertEqual(get.call_args.kwargs["timeout"], api.HTTP_TIMEOUT)

    def test_unknown_city_returns_error_dict(self):
        with patch.object(api.requests, "get", return_value=fake_response(404, {})):
            result = api.get_weather("Nowhereville")
        self.assertIn("error", result)


def fake_groq_client(content):
    message = SimpleNamespace(content=content)
    completion = SimpleNamespace(choices=[SimpleNamespace(message=message)])
    client = MagicMock()
    client.chat.completions.create.return_value = completion
    return client


class TestClassifyIntent(unittest.TestCase):
    def setUp(self):
        memory.clear_history()

    def test_parses_plain_json(self):
        client = fake_groq_client('{"category": "weather", "city": "Jaipur"}')
        with patch.object(api, "Groq", return_value=client):
            result = api.classify_intent("Weather in Jaipur")
        self.assertEqual(result, {"category": "weather", "city": "Jaipur"})
        kwargs = client.chat.completions.create.call_args.kwargs
        self.assertEqual(kwargs["model"], api.GROQ_MODEL)

    def test_tolerates_markdown_fences(self):
        client = fake_groq_client('```json\n{"category": "play", "song": "Believer"}\n```')
        with patch.object(api, "Groq", return_value=client):
            result = api.classify_intent("Play Believer")
        self.assertEqual(result["category"], "play")

    def test_unknown_category_falls_back_to_chat(self):
        client = fake_groq_client('{"category": "teleport"}')
        with patch.object(api, "Groq", return_value=client):
            self.assertEqual(api.classify_intent("beam me up"), {"category": "chat"})

    def test_garbage_output_falls_back_to_chat(self):
        client = fake_groq_client("not json at all")
        with patch.object(api, "Groq", return_value=client):
            self.assertEqual(api.classify_intent("hello"), {"category": "chat"})


class TestGenerateEmail(unittest.TestCase):
    def setUp(self):
        memory.clear_history()

    def test_missing_fields_are_rejected(self):
        self.assertIn("subject", api.generate_email("", "a@example.com"))
        self.assertIn("recipient", api.generate_email("Hi", ""))

    def test_gemini_body_is_sent_via_smtp_helper(self):
        with patch.object(api, "gemini_request", return_value="<p>Hello</p>"), \
                patch.object(api, "email", return_value="Email sent to a@example.com successfully.") as send:
            result = api.generate_email("Meeting", "a@example.com")
        send.assert_called_once_with("Meeting", "<p>Hello</p>", "a@example.com")
        self.assertIn("successfully", result)

    def test_failed_send_is_not_recorded_as_sent(self):
        failure = "failed to send email to a@example.com. Please try again."
        with patch.object(api, "gemini_request", return_value="<p>Hello</p>"), \
                patch.object(api, "email", return_value=failure):
            api.generate_email("Meeting", "a@example.com")
        self.assertEqual(memory.get_history()[-1]["content"], failure)

    def test_gemini_failure_sends_nothing(self):
        with patch.object(api, "gemini_request", return_value=api._GEMINI_FALLBACK), \
                patch.object(api, "email") as send:
            result = api.generate_email("Meeting", "a@example.com")
        send.assert_not_called()
        self.assertIn("nothing was sent", result)


class TestTranslate(unittest.TestCase):
    def test_translation_failure_returns_original(self):
        broken = MagicMock(side_effect=RuntimeError("offline"))
        with patch.object(api, "gt", broken):
            self.assertEqual(api.translate("namaste"), "namaste")


if __name__ == "__main__":
    unittest.main()
