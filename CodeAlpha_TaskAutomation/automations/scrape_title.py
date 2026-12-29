"""Fetch a web page and save its title."""

from __future__ import annotations

import logging
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import requests

from .result import TaskResult

log = logging.getLogger("automation")
DEFAULT_URL = "https://example.com"


class _TitleParser(HTMLParser):
    """Collect the text of the first <title> element."""

    def __init__(self) -> None:
        super().__init__()
        self._inside = False
        self._done = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title" and not self._done:
            self._inside = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title" and self._inside:
            self._inside, self._done = False, True

    def handle_data(self, data: str) -> None:
        if self._inside:
            self.parts.append(data)


def parse_title(html: str) -> str | None:
    """Return the page title with tidy spacing, or None if there is none."""
    parser = _TitleParser()
    parser.feed(html)
    return " ".join("".join(parser.parts).split()) or None


def scrape_title(url: str, output: Path, dry_run: bool = False,
                 timeout: float = 10.0) -> TaskResult:
    """Append 'time, url, title' to output.

    A dry run validates the URL but makes no network request and writes nothing.
    Network problems are logged and counted as 'failed', not raised.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Not a valid http(s) URL: {url}")
    if timeout <= 0:
        raise ValueError("Timeout must be above 0.")

    result = TaskResult(dry_run)
    if dry_run:
        log.info("Would fetch %s and append its title to %s", url, output)
        result.count("would_fetch")
        return result

    try:
        response = requests.get(url, timeout=timeout,
                                headers={"User-Agent": "CodeAlpha-TitleScraper/1.0"})
        response.raise_for_status()
    except requests.Timeout:
        log.error("Timed out after %s seconds: %s", timeout, url)
    except requests.ConnectionError:
        log.error("Could not connect. Check your internet connection and the URL: %s", url)
    except requests.RequestException as error:
        log.error("Request failed: %s", error)
    else:
        # Servers that omit a charset are usually UTF-8, not requests' Latin-1 default.
        if "charset" not in response.headers.get("content-type", "").lower():
            response.encoding = response.apparent_encoding
        title = parse_title(response.text)
        if title:
            output.parent.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().astimezone().isoformat(timespec="seconds")
            with output.open("a", encoding="utf-8") as handle:
                handle.write(f"{stamp}\t{url}\t{title}\n")
            log.info("Title: %s (saved to %s)", title, output)
            result.count("saved")
            return result
        log.error("No <title> found at %s", url)

    result.count("failed")
    return result
