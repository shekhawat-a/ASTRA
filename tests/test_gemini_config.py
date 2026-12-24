import unittest

import api


class TestModelConfig(unittest.TestCase):
    def test_gemini_model(self):
        self.assertEqual(api.GEMINI_MODEL, "gemini-3.1-flash-lite")

    def test_groq_model(self):
        self.assertEqual(api.GROQ_MODEL, "llama-3.3-70b-versatile")


if __name__ == "__main__":
    unittest.main()
