import threading

from pynput import keyboard


class HotkeyListener(threading.Thread):
    """
    Global hotkey listener for macOS.

    Runs in its own daemon thread and forwards high-level actions to the
    EventBus so the rest of the app does not depend on pynput directly.
    """

    def __init__(self, event_bus, name: str = "HotkeyListener"):
        super().__init__(daemon=True, name=name)
        self.event_bus = event_bus
        self.current_keys = set()
        self.listener = None

    def run(self):
        print("[DEBUG] HotkeyListener thread started for MacOs.")
        self.listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release,
        )
        # Run the listener in this thread for lower overhead.
        with self.listener:
            self.listener.join()
        print("[DEBUG] HotkeyListener thread stopped.")

    # ── Key normalization ──────────────────────────────────
    def _normalize_key(self, key) -> str | None:
        """Return a simple string name for a key (e.g., 'ctrl', 'shift', 'v')."""
        # Modifier keys
        if key in (keyboard.Key.cmd, keyboard.Key.cmd_l, keyboard.Key.cmd_r):
            return "cmd"

        if key in (keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r):
            return "shift"

        if key in (keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
            return "ctrl"

        if key in (keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r):
            return "alt"

        # Simple character keys
        if hasattr(key, "char") and key.char is not None:
            c = key.char
            # Handle control codes (\x01 - \x1a) -> (a - z)
            if len(c) == 1 and 1 <= ord(c) <= 26:
                return chr(ord(c) + 96)
            return c.lower()

        # Fallback for other special keys
        if isinstance(key, keyboard.Key):
            # Clean up 'Key.enter' -> 'enter'
            return str(key).replace("Key.", "")

        return str(key)

    def on_press(self, key):
        name = self._normalize_key(key)
        if not name:
            return

        self.current_keys.add(name)
        self.check_key()

    def on_release(self, key):
        name = self._normalize_key(key)
        if not name:
            return

        self.current_keys.discard(name)

    def check_key(self):
        keys_dict = {
            frozenset({"cmd", "c"}): "copy_hotkey",
            frozenset({"cmd", "v"}): "paste_hotkey",
            frozenset({"ctrl", "shift", "c"}): "stop_hotkey",
        }
        # Sort hotkeys by length (longest first) to prevent partial matches
        sorted_hotkeys = sorted(
            keys_dict.items(), key=lambda item: len(item[0]), reverse=True
        )
        for key_combo, action in sorted_hotkeys:
            if key_combo.issubset(self.current_keys):
                print(f"[DEBUG] {key_combo} detected! Emitting action {action}.")
                if action == "stop_hotkey":
                    self.stop()

                self.event_bus.emit("hotkey_triggered", {"hotkey": action})
                # Clear so a long key hold does not re-trigger.
                self.current_keys.clear()

    def stop(self):
        if self.listener:
            self.listener.stop()
            print("[DEBUG] HotkeyListener stopped.")