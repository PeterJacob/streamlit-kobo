"""Coordinate Anki exports with Kobo high-water mark persistence."""

from pathlib import Path

from anki_export import export_to_anki
from kobo_date import KoboDateError, save_kobo_date, validate_kobo_date


class DateSaveError(Exception):
    """Raised when the Anki export succeeded but saving the Kobo date failed."""

    def __init__(self, export_date: str, cause: Exception):
        self.export_date = export_date
        self.cause = cause
        super().__init__(
            f"Anki export succeeded, but saving kobo_date.txt failed: {cause}"
        )


def export_and_save_date(
    flashcards: list[dict[str, str]],
    export_date: object,
    date_path: Path | str = Path("kobo_date.txt"),
) -> None:
    """Export flashcards, then atomically save their Kobo high-water mark."""
    valid_date = validate_kobo_date(export_date)
    export_to_anki(flashcards)
    try:
        save_kobo_date(valid_date, date_path)
    except (KoboDateError, OSError) as exc:
        raise DateSaveError(valid_date, exc) from exc
