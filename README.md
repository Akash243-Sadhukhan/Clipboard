# Python Clipboard Manager

A lightweight, cross-platform clipboard manager built with Python and Kivy. It runs in the background, tracking your clipboard history and providing global hotkeys to manage it.

## Features
- **History Tracking**: Automatically saves copied text to a history list.
- **Global Hotkeys**:
  - `Ctrl+C`: Copies text and adds it to the internal history.
  - `Ctrl+V`: Opes the history popup.
  - `Ctrl+Shift+C`: Stops the background listener.
- **UI**: Minimalist overlay UI powered by Kivy.
- **Multithreading**: Uses a custom `EventBus` to handle background monitoring without freezing the UI.

## Installation

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
2. Activate it:
   - Windows: `.\venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python clipboard_manager/main.py
```

### Note on Windows
On Windows, global hotkey listening often requires **Administrator privileges**.
- If the hotkeys (`Ctrl+C` / `Ctrl+V`) do not trigger the app, restart your terminal or IDE as Administrator and run the script again.

## Debugging
The application generates a `thread_dump.log` file in the root directory. This file updates every 2 seconds with a snapshot of all running threads, which is useful for debugging deadlocks or stuck threads.

## Architecture & Performance

- **Clipboard monitoring**:
  - A lightweight `ClipboardMonitor` thread polls the system clipboard and only emits events when the content actually changes.
  - New clipboard contents are sent via a central `EventBus` as `NEW_CLIPBOARD_DATA` events.
- **History pipeline**:
  - `HistoryManager` listens for `NEW_CLIPBOARD_DATA` and adds items to a background work queue.
  - The worker batches multiple clipboard items per database write, then refreshes a small in-memory cache and emits a `HISTORY_UPDATED` event.
  - The UI reads from this cache instead of hitting SQLite directly, which keeps redraws fast and responsive.
- **Database layer**:
  - `HistoryRepository` stores clips in `clipboard_manager/data/clipboard.db`.
  - Each clip is de-duplicated using a SHA-256 hash so identical content is not stored more than once, reducing both RAM and disk usage.
  - SQLite is configured with WAL journaling for fast concurrent reads/writes from the background threads.
- **UI behavior**:
  - The main Kivy app (`MainGui`) and the spotlight widget (`SpotlightApp`) subscribe to `HISTORY_UPDATED` and rebuild only the small visible list of recent items.
  - The number of active Kivy widgets is bounded by the history limit (default ~50 items), which keeps the app lightweight in memory even over long sessions.
