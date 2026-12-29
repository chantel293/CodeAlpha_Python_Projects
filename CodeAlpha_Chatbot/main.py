"""Command-line entry point for the chatbot."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from chatbot import ChatBot


def main(argv: list[str] | None = None) -> int:
    """Chat interactively, or replay messages from a script file."""
    parser = argparse.ArgumentParser(description="Rule-based chatbot")
    parser.add_argument("--script", type=Path, help="file with one message per line")
    args = parser.parse_args(argv)

    bot = ChatBot()
    if args.script:
        try:
            lines = args.script.read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeDecodeError) as error:
            print(f"Could not read script: {error}", file=sys.stderr)
            return 1
        for line in lines:
            print(f"You: {line}")
            print(f"Bot: {bot.handle(line)}")
            if not bot.running:
                break
        return 0

    print("CodeBot ready. Say hello, or type /help.")
    while bot.running:
        try:
            message = input("You: ")
        except (KeyboardInterrupt, EOFError):
            print("\nBot: Goodbye!")
            break
        print(f"Bot: {bot.handle(message)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
