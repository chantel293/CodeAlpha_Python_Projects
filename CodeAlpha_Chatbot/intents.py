"""Chatbot knowledge base. Add an Intent here to teach the bot something new."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Intent:
    """Something a user may mean, the phrases that signal it, and the reply."""

    name: str
    patterns: tuple[str, ...]
    reply: str


INTENTS: tuple[Intent, ...] = (
    Intent("greeting", ("hello", "hi", "hey", "good morning", "good evening"), "Hi!"),
    Intent("wellbeing", ("how are you", "how are you doing", "how is it going"),
           "I'm fine, thanks!"),
    Intent("name", ("your name", "who are you"), "I'm CodeBot, a rule-based chatbot."),
    Intent("abilities", ("what can you do", "help me"),
           "I can greet you and answer a few simple questions. Type /help for commands."),
    Intent("thanks", ("thanks", "thank you"), "You're welcome!"),
    Intent("farewell", ("bye", "goodbye", "see you", "see you later"), "Goodbye!"),
)

FALLBACK = "Sorry, I didn't understand that. Try 'hello', 'how are you' or /help."
UNSURE = "I'm not sure I got that. Did you mean '{suggestion}'?"
