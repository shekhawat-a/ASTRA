import unittest
from unittest.mock import MagicMock, patch

import command
import main


class TestProcessCommand(unittest.TestCase):
    """process_command always classifies with Groq first; the translated
    "open" check then takes precedence over the classified intent."""

    def run_command(self, classified, spoken="do something"):
        with patch.object(command, "classify_intent", return_value=classified), \
                patch.object(command, "translate", return_value=spoken), \
                patch.object(command, "open_website") as open_site, \
                patch.object(command, "search") as search, \
                patch.object(command, "play") as play, \
                patch.object(command, "llm") as llm, \
                patch.object(command, "speak") as speak:
            command.process_command(spoken)
        return open_site, search, play, llm, speak

    def test_open_takes_precedence_over_intent(self):
        open_site, search, play, llm, _ = self.run_command(
            {"category": "search", "query": "x", "platform": "google"},
            spoken="open youtube",
        )
        open_site.assert_called_once_with("open youtube")
        search.assert_not_called()
        llm.assert_not_called()

    def test_search_routing(self):
        _, search, _, _, _ = self.run_command(
            {"category": "search", "query": "python tutorial", "platform": "youtube"}
        )
        search.assert_called_once_with("python tutorial", "youtube")

    def test_search_missing_fields_asks_instead_of_crashing(self):
        _, search, _, _, speak = self.run_command({"category": "search"})
        search.assert_not_called()
        speak.assert_called_once()

    def test_play_missing_song_asks_instead_of_crashing(self):
        _, _, play, _, speak = self.run_command({"category": "play"})
        play.assert_not_called()
        speak.assert_called_once()

    def test_other_intents_go_to_llm_handler(self):
        _, _, _, llm, _ = self.run_command({"category": "weather", "city": "Jaipur"})
        llm.assert_called_once()


class TestSearchAndOpen(unittest.TestCase):
    def test_search_url_is_encoded(self):
        with patch.object(command.webbrowser, "open_new") as open_new, \
                patch.object(command, "speak"):
            command.search("lofi beats & chill", "youtube")
        url = open_new.call_args.args[0]
        self.assertIn("search_query=lofi+beats+%26+chill", url)

    def test_unknown_platform_is_reported(self):
        with patch.object(command.webbrowser, "open_new") as open_new, \
                patch.object(command, "speak") as speak:
            command.search("news", "bing")
        open_new.assert_not_called()
        speak.assert_called_once()

    def test_unknown_website_is_reported(self):
        with patch.object(command.webbrowser, "open_new") as open_new, \
                patch.object(command, "speak") as speak:
            command.open_website("open my bank")
        open_new.assert_not_called()
        speak.assert_called_once()


class TestPlay(unittest.TestCase):
    def test_no_results_is_reported_not_a_crash(self):
        ydl = MagicMock()
        ydl.__enter__.return_value.extract_info.return_value = {"entries": []}
        with patch.object(command, "YoutubeDL", return_value=ydl), \
                patch.object(command.webbrowser, "open_new") as open_new, \
                patch.object(command, "speak") as speak:
            command.play("a song that does not exist")
        open_new.assert_not_called()
        speak.assert_called_once()


class TestExitWords(unittest.TestCase):
    def test_whole_word_exit(self):
        self.assertTrue(main.is_exit_command("please stop"))
        self.assertTrue(main.is_exit_command("Goodbye!"))

    def test_substring_does_not_exit(self):
        self.assertFalse(main.is_exit_command("start the stopwatch"))
        self.assertFalse(main.is_exit_command("what is the weather"))


if __name__ == "__main__":
    unittest.main()
