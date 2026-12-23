import os
import stat

import pytest

from kobo_date import (
    KoboDateError,
    is_valid_datetime,
    save_kobo_date,
    validate_kobo_date,
)

VALID_DATE = "2026-12-23T05:03:03.082"


def assert_only_date_file(tmp_path, date_path):
    assert list(tmp_path.iterdir()) == [date_path]


@pytest.mark.parametrize(
    "value", [None, 42, "", "not-a-date", "2026-02-30T10:00:00"]
)
def test_invalid_datetimes_are_rejected(value):
    assert not is_valid_datetime(value)
    with pytest.raises(KoboDateError):
        validate_kobo_date(value)


def test_valid_datetime_is_returned():
    assert is_valid_datetime(VALID_DATE)
    assert validate_kobo_date(VALID_DATE) == VALID_DATE


def test_save_replaces_existing_file_and_preserves_permissions(tmp_path):
    date_path = tmp_path / "kobo_date.txt"
    date_path.write_text("old date", encoding="utf-8")
    date_path.chmod(0o640)

    save_kobo_date(VALID_DATE, date_path)

    assert date_path.read_text(encoding="utf-8") == VALID_DATE
    assert stat.S_IMODE(date_path.stat().st_mode) == 0o640
    assert_only_date_file(tmp_path, date_path)


def test_save_creates_a_new_file(tmp_path):
    date_path = tmp_path / "kobo_date.txt"

    save_kobo_date(VALID_DATE, date_path)

    assert date_path.read_text(encoding="utf-8") == VALID_DATE
    assert_only_date_file(tmp_path, date_path)


@pytest.mark.parametrize("value", [None, "", "not-a-date"])
def test_invalid_save_preserves_existing_file(tmp_path, value):
    date_path = tmp_path / "kobo_date.txt"
    date_path.write_text("old date", encoding="utf-8")

    with pytest.raises(KoboDateError):
        save_kobo_date(value, date_path)

    assert date_path.read_text(encoding="utf-8") == "old date"
    assert_only_date_file(tmp_path, date_path)


def test_fsync_failure_preserves_existing_file(tmp_path, monkeypatch):
    date_path = tmp_path / "kobo_date.txt"
    date_path.write_text("old date", encoding="utf-8")

    def fail_fsync(file_descriptor):
        raise OSError("simulated fsync failure")

    monkeypatch.setattr(os, "fsync", fail_fsync)

    with pytest.raises(OSError, match="simulated fsync failure"):
        save_kobo_date(VALID_DATE, date_path)

    assert date_path.read_text(encoding="utf-8") == "old date"
    assert_only_date_file(tmp_path, date_path)


def test_replace_failure_preserves_existing_file(tmp_path, monkeypatch):
    date_path = tmp_path / "kobo_date.txt"
    date_path.write_text("old date", encoding="utf-8")

    def fail_replace(source, destination):
        raise OSError("simulated replace failure")

    monkeypatch.setattr(os, "replace", fail_replace)

    with pytest.raises(OSError, match="simulated replace failure"):
        save_kobo_date(VALID_DATE, date_path)

    assert date_path.read_text(encoding="utf-8") == "old date"
    assert_only_date_file(tmp_path, date_path)
