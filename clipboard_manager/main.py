import platform
import threading
import sys


from core.Event_bus import EventBus
from core.history_manager import HistoryManager
from core.clipboard_monitor import ClipboardMonitor
from persistence.repository import HistoryRepository
from gui.app import MainGui
from Platform import HotkeyListener
from Platform.Permissions import ensure


def main():
    print("🚀 Starting Clipboard Manager...")

    # 1️⃣ Permission check (macOS)
    if  ensure():
        print("❌ Accessibility permission required. Exiting.")
        sys.exit(1)

    # 2️⃣ Core services
    event_bus = EventBus()
    repository = HistoryRepository()
    history_manager = HistoryManager(event_bus, repository)

    # 3️⃣ Start EventBus loop
    threading.Thread(
        target=event_bus.start,
        name="event_bus",
        daemon=True
    ).start()

    # 4️⃣ Start Clipboard monitor (source of truth)
    ClipboardMonitor(event_bus).start()

    # 5️⃣ Start Hotkey listener
    HotkeyListener(event_bus).start()

    # 6️⃣ Launch GUI (main thread)
    gui = MainGui(event_bus=event_bus, history_manager=history_manager)
    
    try:
        gui.run()
    except KeyboardInterrupt:
        print("\n[INFO] Application interrupted by user. Shutting down gracefully...")
    finally:
        print("🛑 Clipboard Manager stopped.")


if __name__ == "__main__":
    system = platform.system()

    if system == "Darwin":
        print("Running on macOS")
        main()

    elif system == "Windows":
        print("Running on Windows")
        main()

    else:
        print("Running on unsupported OS (best effort)")
        main()