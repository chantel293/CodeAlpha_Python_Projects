"""Command-line entry point: python main.py <task> [options]."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

log = logging.getLogger("automation")


def build_parser() -> argparse.ArgumentParser:
    """Define one subcommand per automation, with shared safety flags."""
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--dry-run", action="store_true", help="preview without changes")
    shared.add_argument("--log-file", type=Path, help="also write the log to this file")

    parser = argparse.ArgumentParser(description="Task Automation Toolkit")
    tasks = parser.add_subparsers(dest="task", required=True)

    move = tasks.add_parser("move-jpg", parents=[shared], help="move JPEG files")
    move.add_argument("source", type=Path)
    move.add_argument("destination", type=Path)

    emails = tasks.add_parser("extract-emails", parents=[shared], help="collect emails")
    emails.add_argument("source", type=Path)
    emails.add_argument("-o", "--output", type=Path, default=Path("output/emails.txt"))

    title = tasks.add_parser("scrape-title", parents=[shared], help="save a page title")
    title.add_argument("url", nargs="?", help="default: https://example.com")
    title.add_argument("-o", "--output", type=Path, default=Path("output/titles.txt"))
    title.add_argument("--timeout", type=float, default=10.0)
    return parser


def setup_logging(log_file: Path | None) -> None:
    """Log to the console and, optionally, to a file."""
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    logging.basicConfig(level=logging.INFO, handlers=handlers, force=True,
                        format="%(asctime)s %(levelname)s %(message)s")


def main(argv: list[str] | None = None) -> int:
    """Run the chosen task. Exit codes: 0 success, 1 failure."""
    args = build_parser().parse_args(argv)
    try:
        setup_logging(args.log_file)
        # Imported here so only scrape-title needs the 'requests' package.
        if args.task == "move-jpg":
            from automations.move_jpg import move_jpgs
            result = move_jpgs(args.source, args.destination, args.dry_run)
        elif args.task == "extract-emails":
            from automations.extract_emails import extract_emails
            result = extract_emails(args.source, args.output, args.dry_run)
        else:
            from automations.scrape_title import DEFAULT_URL, scrape_title
            result = scrape_title(args.url or DEFAULT_URL, args.output,
                                  args.dry_run, args.timeout)
    except ModuleNotFoundError as error:
        print(f"Missing package '{error.name}'. Run: pip install -r requirements.txt",
              file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 1

    log.info(result.summary())
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main())
