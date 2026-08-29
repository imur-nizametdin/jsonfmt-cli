"""Reading, rendering, and writing helpers used by the CLI."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

DEFAULT_INDENT = 2
DEFAULT_BACKUP_SUFFIX = ".bak"


class JsonFormatError(Exception):
    """Raised when a file cannot be read, parsed, or written."""


def load_json(path: Path) -> Any:
    """Parse ``path`` and return the decoded document."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise JsonFormatError(f"cannot read {path}: {exc}") from exc
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise JsonFormatError(
            f"{path}:{exc.lineno}:{exc.colno}: {exc.msg}"
        ) from exc


def render(data: Any, indent: int = DEFAULT_INDENT, sort_keys: bool = False) -> str:
    """Return ``data`` as pretty JSON text ending with a newline."""
    if indent < 0:
        raise JsonFormatError("indent must be zero or greater")
    text = json.dumps(data, indent=indent, sort_keys=sort_keys, ensure_ascii=False)
    return text + "\n"


def backup_path(path: Path, suffix: str = DEFAULT_BACKUP_SUFFIX) -> Path:
    """Return the backup location for ``path``."""
    return path.with_name(path.name + suffix)


def write_with_backup(
    path: Path, text: str, suffix: str = DEFAULT_BACKUP_SUFFIX
) -> Path:
    """Copy the current file aside, then write ``text`` over it."""
    backup = backup_path(path, suffix)
    try:
        shutil.copy2(path, backup)
    except OSError as exc:
        raise JsonFormatError(f"cannot back up {path}: {exc}") from exc
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as exc:
        raise JsonFormatError(f"cannot write {path}: {exc}") from exc
    return backup


def format_file(
    path: Path,
    indent: int = DEFAULT_INDENT,
    sort_keys: bool = False,
    in_place: bool = False,
    suffix: str = DEFAULT_BACKUP_SUFFIX,
) -> str:
    """Format one file and return the rendered text."""
    text = render(load_json(path), indent=indent, sort_keys=sort_keys)
    if in_place:
        write_with_backup(path, text, suffix)
    return text
