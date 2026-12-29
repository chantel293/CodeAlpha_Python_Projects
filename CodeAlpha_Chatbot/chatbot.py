"""Chat session: replies, slash commands, history and export."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from intents import FALLBACK, UNSURE
from matcher import CONFIDENT, match, normalise

HELP = """Commands:
  /help               show this help
  /clear              erase the chat history
  /export [txt|json]  save the chat log (default: txt)
  /quit               leave the chat"""

NEGATIONS = {"not", "dont", "never"}


class ChatBot:
    """A single conversation. Has no input()/print(), so it is easy to test."""

    def __init__(self, export_dir: Path = Path("chat_logs")) -> None:
        self.export_dir = export_dir
        self.history: list[dict[str, str]] = []
        self.running = True

    def handle(self, message: str) -> str:
        """Return the reply to one line of user input."""
        text = message.strip()
        if not text:
            return "Please type something, or /help."
        if text.startswith("/"):
            return self._command(text)

        found = match(text)
        if found.intent is None:
            reply = FALLBACK
        elif found.confidence < CONFIDENT:
            reply = UNSURE.format(suggestion=found.pattern)
        else:
            reply = found.intent.reply
            if found.intent.name == "farewell":
                if NEGATIONS & set(normalise(text)):
                    reply = "Okay, I'm still here."
                else:
                    self.running = False
        self._log("You", text)
        self._log("Bot", reply)
        return reply

    def _log(self, speaker: str, text: str) -> None:
        stamp = datetime.now().astimezone().isoformat(timespec="seconds")
        self.history.append({"time": stamp, "speaker": speaker, "text": text})

    def _command(self, text: str) -> str:
        name, *args = text.lower().split()
        if name == "/help":
            return HELP
        if name == "/clear":
            self.history.clear()
            return "Chat history cleared."
        if name == "/quit":
            self.running = False
            return "Goodbye!"
        if name == "/export":
            return self._export(args[0] if args else "txt")
        return f"Unknown command '{name}'. Type /help."

    def _export(self, fmt: str) -> str:
        if fmt not in ("txt", "json"):
            return "Use /export txt or /export json."
        if not self.history:
            return "Nothing to export yet."
        path = self.export_dir / f"chat_{datetime.now():%Y%m%d_%H%M%S_%f}.{fmt}"
        if fmt == "json":
            content = json.dumps(self.history, indent=2, ensure_ascii=False)
        else:
            content = "\n".join(
                f"[{e['time']}] {e['speaker']}: {e['text']}" for e in self.history)
        try:
            self.export_dir.mkdir(parents=True, exist_ok=True)
            path.write_text(content + "\n", encoding="utf-8")
        except OSError as error:
            return f"Export failed: {error}"
        return f"Chat saved to {path}"
