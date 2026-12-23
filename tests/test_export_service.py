from unittest.mock import Mock

import pytest

import export_service
from anki_export import AnkiConnectError
from export_service import DateSaveError, export_and_save_date
from kobo_date import KoboDateError

VALID_DATE = "2026-12-23T05:03:03.082"
FLASHCARDS = [
    {
        "sentence": "Een zin.",
        "translation": "A sentence.",
        "audio_path": "tts_output/example.mp3",
    }
]


def test_invalid_date_prevents_anki_export_and_save(monkeypatch, tmp_path):
    exporter = Mock()
    saver = Mock()
    monkeypatch.setattr(export_service, "export_to_anki", exporter)
    monkeypatch.setattr(export_service, "save_kobo_date", saver)

    with pytest.raises(KoboDateError):
        export_and_save_date(FLASHCARDS, None, tmp_path / "kobo_date.txt")

    exporter.assert_not_called()
    saver.assert_not_called()


def test_anki_failure_prevents_date_save(monkeypatch, tmp_path):
    exporter = Mock(side_effect=AnkiConnectError("Anki is offline"))
    saver = Mock()
    monkeypatch.setattr(export_service, "export_to_anki", exporter)
    monkeypatch.setattr(export_service, "save_kobo_date", saver)

    with pytest.raises(AnkiConnectError, match="Anki is offline"):
        export_and_save_date(FLASHCARDS, VALID_DATE, tmp_path / "kobo_date.txt")

    saver.assert_not_called()


def test_successful_export_saves_date_afterward(monkeypatch, tmp_path):
    events = []
    date_path = tmp_path / "kobo_date.txt"
    exporter = Mock(side_effect=lambda cards: events.append("export"))
    saver = Mock(side_effect=lambda date, path: events.append("save"))
    monkeypatch.setattr(export_service, "export_to_anki", exporter)
    monkeypatch.setattr(export_service, "save_kobo_date", saver)

    export_and_save_date(FLASHCARDS, VALID_DATE, date_path)

    assert events == ["export", "save"]
    exporter.assert_called_once_with(FLASHCARDS)
    saver.assert_called_once_with(VALID_DATE, date_path)


def test_save_failure_after_export_returns_retryable_error(monkeypatch, tmp_path):
    events = []

    def fail_save(date, path):
        events.append("save")
        raise OSError("simulated disk failure")

    monkeypatch.setattr(
        export_service,
        "export_to_anki",
        Mock(side_effect=lambda cards: events.append("export")),
    )
    monkeypatch.setattr(export_service, "save_kobo_date", fail_save)

    with pytest.raises(DateSaveError) as exc_info:
        export_and_save_date(FLASHCARDS, VALID_DATE, tmp_path / "kobo_date.txt")

    assert events == ["export", "save"]
    assert exc_info.value.export_date == VALID_DATE
    assert isinstance(exc_info.value.cause, OSError)
    assert "simulated disk failure" in str(exc_info.value)
