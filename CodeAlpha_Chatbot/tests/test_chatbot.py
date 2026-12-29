"""Unit tests for the chatbot."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chatbot import ChatBot  # noqa: E402
from intents import FALLBACK  # noqa: E402


class ChatBotTests(unittest.TestCase):
    def test_required_replies(self) -> None:
        bot = ChatBot()
        self.assertEqual(bot.handle("hello"), "Hi!")
        self.assertEqual(bot.handle("How are you?"), "I'm fine, thanks!")
        self.assertEqual(bot.handle("bye"), "Goodbye!")
        self.assertFalse(bot.running)

    def test_fallback_and_negated_farewell(self) -> None:
        bot = ChatBot()
        self.assertEqual(bot.handle("quantum physics"), FALLBACK)
        bot.handle("don't say bye")
        self.assertTrue(bot.running)

    def test_typo_is_understood(self) -> None:
        self.assertEqual(ChatBot().handle("helo"), "Hi!")

    def test_closing_and_short_words(self) -> None:
        bot = ChatBot()
        bot.handle("by")
        self.assertTrue(bot.running)
        self.assertEqual(bot.handle("ok thanks bye"), "Goodbye!")
        self.assertFalse(bot.running)

    def test_commands_and_export(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            bot = ChatBot(Path(folder))
            self.assertIn("/clear", bot.handle("/help"))
            self.assertEqual(bot.handle("/export"), "Nothing to export yet.")
            bot.handle("hello")
            bot.handle("/export json")
            self.assertEqual(len(list(Path(folder).glob("*.json"))), 1)
            bot.handle("/clear")
            self.assertEqual(bot.history, [])


if __name__ == "__main__":
    unittest.main()
