"""Validation and atomic persistence for the Kobo highlight high-water mark."""

import os
import stat
import tempfile
from datetime import datetime
from pathlib import Path
from typing import TypeGuard


class KoboDateError(ValueError):
    """Raised when a value cannot be stored as a Kobo highlight date."""


def is_valid_datetime(value: object) -> TypeGuard[str]:
    """Return whether value is a string containing an ISO datetime."""
    if not isinstance(value, str):
        return False
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


def validate_kobo_date(value: object) -> str:
    """Return a valid ISO datetime or raise KoboDateError."""
    if not is_valid_datetime(value):
        raise KoboDateError(
            "A valid ISO datetime is required to update kobo_date.txt."
        )
    return value


def save_kobo_date(
    value: object, path: Path | str = Path("kobo_date.txt")
) -> None:
    """Atomically save a Kobo date without damaging an existing file on failure."""
    export_date = validate_kobo_date(value)
    destination = Path(path)

    try:
        target_mode = stat.S_IMODE(destination.stat().st_mode)
    except FileNotFoundError:
        target_mode = None

    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            temp_file.write(export_date)
            temp_file.flush()
            os.fsync(temp_file.fileno())

        if target_mode is not None:
            os.chmod(temp_path, target_mode)
        os.replace(temp_path, destination)
        temp_path = None
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
