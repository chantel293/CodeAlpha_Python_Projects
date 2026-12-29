"""Move JPEG images from one folder to another without overwriting anything."""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

from .result import TaskResult

log = logging.getLogger("automation")
EXTENSIONS = {".jpg", ".jpeg"}


def free_name(target: Path, taken: set[Path]) -> Path:
    """Return target, or 'name_1.jpg', 'name_2.jpg', ... if it is already used."""
    candidate, number = target, 1
    while candidate.exists() or candidate in taken:
        candidate = target.with_name(f"{target.stem}_{number}{target.suffix}")
        number += 1
    return candidate


def move_jpgs(source: Path, destination: Path, dry_run: bool = False) -> TaskResult:
    """Move .jpg/.jpeg files (not those in subfolders) from source to destination.

    Raises FileNotFoundError or NotADirectoryError for bad paths, and ValueError
    if both paths point to the same folder.
    """
    if not source.exists():
        raise FileNotFoundError(f"Source folder not found: {source}")
    if not source.is_dir():
        raise NotADirectoryError(f"Source is not a folder: {source}")
    if destination.exists() and not destination.is_dir():
        raise NotADirectoryError(f"Destination is not a folder: {destination}")
    if source.resolve() == destination.resolve():
        raise ValueError("Source and destination must be different folders.")

    result = TaskResult(dry_run)
    files = sorted(
        p for p in source.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS
    )
    result.count("found", len(files))
    if files and not dry_run:
        destination.mkdir(parents=True, exist_ok=True)

    planned: set[Path] = set()
    for path in files:
        target = free_name(destination / path.name, planned)
        planned.add(target)
        if target.name != path.name:
            result.count("renamed")
        if dry_run:
            log.info("Would move %s -> %s", path, target)
            result.count("would_move")
            continue
        try:
            shutil.move(str(path), str(target))
            log.info("Moved %s -> %s", path, target)
            result.count("moved")
        except OSError as error:
            log.error("Could not move %s: %s", path, error)
            result.count("failed")
    return result
