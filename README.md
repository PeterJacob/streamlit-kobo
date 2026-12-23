# Kobo → Anki Flashcards

A Streamlit app to aid language learning by bridging your Kobo e-reader, DeepL, ElevenLabs, and Anki.

**Workflow:** highlight a sentence on your Kobo → open the app → get a Dutch translation via DeepL → generate spoken audio via ElevenLabs TTS → export as an Anki flashcard with audio.

## Project structure

```
app.py                           # Native desktop launcher (PyWebView)
main.py                          # Streamlit app (UI and orchestration)
anki_export.py                   # AnkiConnect integration
kobo_date.py                     # Date validation and atomic timestamp storage
export_service.py                # Coordinates Anki export and timestamp storage
create_app_bundle.sh             # Script to create a macOS .app bundle
kobo_date.txt                    # Newest loaded Kobo highlight timestamp (high-water mark)
pyproject.toml                   # Dependencies and test configuration (managed with uv)
uv.lock                          # Locked dependency versions
.streamlit/secrets.toml          # API keys and config (not in repo)
.streamlit/secrets.toml.example  # Template for secrets.toml
tests/                           # Regression tests
tts_output/                      # Generated MP3 files (not in repo)
logs/                            # Native launcher logs (not in repo)
```

## Requirements

- [Kobo Desktop Edition](https://www.kobo.com/desktop) installed and synced (provides the local SQLite database)
- [Anki](https://apps.ankiweb.net/) running with the [AnkiConnect](https://ankiweb.net/shared/info/2055492159) add-on
- A [DeepL API](https://www.deepl.com/pro-api) key
- An [ElevenLabs API](https://elevenlabs.io/) key
- [uv](https://github.com/astral-sh/uv) for dependency management

## Installation

1. Clone the repo:
   ```
   git clone https://github.com/PeterJacob/streamlit-kobo.git
   cd streamlit-kobo
   ```

2. Install dependencies:
   ```
   uv sync
   ```

3. Copy the secrets template and fill in your values:
   ```
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   ```

   Edit `.streamlit/secrets.toml`:
   ```toml
   kobo_db_path = "/path/to/Kobo Desktop Edition/Kobo.sqlite"
   deepl_api_key = "your-deepl-api-key"
   elevenlabs_api_key = "your-elevenlabs-api-key"
   preferred_voices = [
       "Voice Name 1",
       "Voice Name 2",
   ]
   ```

   The Kobo SQLite database is typically found at:
   - **macOS:** `~/Library/Application Support/Kobo/Kobo Desktop Edition/Kobo.sqlite`
   - **Windows:** `%APPDATA%\Kobo\Kobo Desktop Edition\Kobo.sqlite`

4. Run the app as a native desktop window:
   ```
   uv run python app.py
   ```

   Or run as a regular Streamlit app in the browser:
   ```
   uv run streamlit run main.py
   ```

## Building a .app bundle (macOS)

To create a standalone `.app` you can put in your Applications folder or Dock:

```
bash create_app_bundle.sh
```

The `.app` bundle is created in `dist/`. It is a thin wrapper that calls `uv run python app.py` from the project directory, so the project directory and virtual environment must remain in place.

Source-code changes are picked up the next time the app launches; restart the app to pick them up. Rebuilding is only needed when the launcher itself, project location, `uv` path, or icon changes.

To add a custom icon, place an `icon.icns` file in the project root before running the script.

## Usage

1. Make sure Anki is open with AnkiConnect running.
2. Launch the app (double-click the `.app` bundle, or run `uv run python app.py`).
3. The **Highlights since** field is pre-filled from `kobo_date.txt`. Adjust it if needed.
4. Click **Load Kobo Highlights** to fetch and translate your recent highlights.
5. Review, edit, or remove sentences as needed.
6. Select a TTS voice and click **TTS and export to Anki** to generate audio and create flashcards in your `ZZZ_inbox` deck.

## Timestamp safety and recovery

`kobo_date.txt` stores the newest loaded Kobo highlight's `DateCreated` value as a high-water mark; it is not the wall-clock time of the export.

- The app validates this date before generating audio or calling Anki. If it is missing or invalid, reload the highlights before exporting.
- The date is saved only after Anki succeeds. Atomic replacement prevents a failed write from erasing the previous value.
- If Anki succeeds but the date save fails, the app preserves the previous file and offers **Retry timestamp save**. Use that action before loading or exporting again; it saves the pending date without repeating the Anki export.
- The native launcher writes Streamlit output and tracebacks to `logs/streamlit.log`. When running `uv run streamlit run main.py` directly, output remains in the terminal.

## Development

Install the application and development dependencies:

```
uv sync
```

Run the regression tests:

```
uv run pytest
```

The tests use temporary directories and mocked external services. They do not modify the real `kobo_date.txt` or call Kobo, Anki, DeepL, or ElevenLabs.

Run syntax checks with:

```
uv run python -m py_compile main.py app.py anki_export.py kobo_date.py export_service.py
```
