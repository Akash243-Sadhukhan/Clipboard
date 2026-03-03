import os
import json

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.text import LabelBase
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle

from Platform import Clipboard as SystemClipboard

# Register font
font_path = os.path.join(os.path.dirname(__file__), "../DejaVuSansMono.ttf")
if os.path.exists(font_path):
    LabelBase.register(name="DejaVuSansMono", fn_regular=font_path)


class SpotlightApp(BoxLayout):
    """
    Minimal, scrollable list of recent clipboard entries.

    Optimizations:
    - Uses a shared, cached history from HistoryManager instead of querying
      SQLite directly.
    - Automatically updates on "HISTORY_UPDATED" events; there is no polling.
    - Keeps the rendered widget list bounded, so the number of Kivy widgets
      on screen never explodes as the DB grows.
    """

    def __init__(self, history_manager, event_bus, **kwargs):
        super().__init__(**kwargs)
        self.history_manager = history_manager
        self.event_bus = event_bus
        self.selected_index = -1
        self._entries = []  # list of {"raw": raw_text, "button": btn}

        # UI Properties
        self.orientation = "vertical"
        self.padding = [10, 10, 10, 10]
        self.spacing = 5

        # Semi-transparent macOS-style background
        with self.canvas.before:
            Color(0.1, 0.1, 0.1, 0.85)  # dark, translucent
            self._bg_rect = RoundedRectangle(radius=[12], pos=self.pos, size=self.size)

        self.bind(pos=self._update_bg_rect, size=self._update_bg_rect)

        # 1. Setup ScrollView and Internal Layout
        self.scroll_view = ScrollView(do_scroll_x=False, bar_width=10)
        self.list_layout = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter("height"))

        self.scroll_view.add_widget(self.list_layout)
        self.add_widget(self.scroll_view)

        # 2. Subscribe to EventBus for real-time updates from HistoryManager.
        self.event_bus.subscribe(
            "HISTORY_UPDATED",
            lambda data: Clock.schedule_once(lambda dt: self.refresh_history()),
        )

        # 3. Keyboard handling for arrow navigation + selection
        Window.bind(on_key_down=self._on_key_down)

        # 4. Initial Load
        print("[DEBUG] SpotlightApp UI initialized.")
        self.refresh_history()

    def refresh_history(self):
        """Clears the list and repopulates with interactive clipboard items."""
        self.list_layout.clear_widgets()
        self._entries.clear()
        self.selected_index = -1

        # Fetch data from cache via HistoryManager
        items = self.history_manager.get_history()

        # #region agent log
        try:
            with open(
                "/Users/akash/Documents/Clipboard/.cursor/debug-bee660.log", "a"
            ) as f:
                f.write(
                    json.dumps(
                        {
                            "sessionId": "bee660",
                            "runId": "pre-fix",
                            "hypothesisId": "H1-H3",
                            "location": "gui/widgets/Spotlight.py:refresh_history",
                            "message": "refresh_history_items_snapshot",
                            "data": {
                                "count": len(items),
                                "first_type": type(items[0]).__name__
                                if items
                                else None,
                            },
                            "timestamp": __import__("time").time(),
                        }
                    )
                    + "\n"
                )
        except Exception:
            # Logging must never break the app
            pass
        # #endregion

        if not items:
            self.list_layout.add_widget(
                Label(
                    text="(Clipboard is empty)",
                    size_hint_y=None,
                    height=50,
                    color=(0.7, 0.7, 0.7, 1),
                )
            )
            return

        for item in items:
            # #region agent log
            try:
                with open(
                    "/Users/akash/Documents/Clipboard/.cursor/debug-bee660.log", "a"
                ) as f:
                    f.write(
                        json.dumps(
                            {
                                "sessionId": "bee660",
                                "runId": "pre-fix",
                                "hypothesisId": "H1-H3",
                                "location": "gui/widgets/Spotlight.py:refresh_history:item",
                                "message": "item_shape",
                                "data": {
                                    "type": type(item).__name__,
                                    "keys": list(item.keys())
                                    if hasattr(item, "keys")
                                    else None,
                                },
                                "timestamp": __import__("time").time(),
                            }
                        )
                        + "\n"
                    )
            except Exception:
                pass
            # #endregion

            # Normalized access for both sqlite3.Row and dict-like items.
            if hasattr(item, "keys"):
                keys = set(item.keys())
                raw_text = (
                    str(item["content"]).strip() if "content" in keys else ""
                )
                device = (
                    item["device_name"] if "device_name" in keys else "PC"
                )
            else:
                raw_text = str(item.get("content", "")).strip()
                device = item.get("device_name", "PC")

            # Formatting preview: Remove newlines for the button text
            preview_text = raw_text.replace("\n", " ")
            display_text = (
                f"[{device}] {preview_text[:50]}..."
                if len(preview_text) > 50
                else f"[{device}] {preview_text}"
            )

            # Create interactive Button
            btn = Button(
                text=display_text,
                size_hint_y=None,
                height=45,
                font_name="DejaVuSansMono" if os.path.exists(font_path) else None,
                halign="left",
                valign="middle",
                background_normal="",
                background_color=(0.12, 0.12, 0.12, 0.9),  # Dark translucent
            )

            # Ensure text aligns left correctly
            btn.bind(size=btn.setter("text_size"))

            # Bind click event: uses 't=raw_text' to capture the specific string
            btn.bind(on_release=lambda instance, t=raw_text: self.on_item_selected(t))

            self.list_layout.add_widget(btn)
            self._entries.append({"raw": raw_text, "button": btn})

        # Select the first entry by default
        if self._entries:
            self.selected_index = 0
            self._update_selection_visuals()

    def on_item_selected(self, text: str):
        """Action when a clipboard item is clicked."""
        # 1. Copy back to system clipboard
        Clipboard.copy(text)
        try:
            # Keep the internal platform clipboard in sync and simulate a real paste
            SystemClipboard.set(text)
            SystemClipboard.simulate_paste()
        except Exception:
            # If platform-specific paste fails, we still have the text on the Kivy clipboard.
            pass

        print("[GUI] Item re-copied to clipboard and paste triggered.")

        # 2. Hide the window so the user can paste immediately
        Window.hide()

    # --- Layout helpers -------------------------------------------------
    def _update_bg_rect(self, *args):
        if hasattr(self, "_bg_rect"):
            self._bg_rect.pos = self.pos
            self._bg_rect.size = self.size

    # --- Keyboard navigation --------------------------------------------
    def _on_key_down(self, window, keycode, scancode, text, modifiers):
        """
        Handle arrow key navigation and Enter to paste the selected item
        when the popup is visible.
        """
        if not self._entries:
            return False

        key_name = keycode[1] if isinstance(keycode, (list, tuple)) and len(keycode) > 1 else keycode

        if key_name == "up":
            self._move_selection(-1)
            return True
        elif key_name == "down":
            self._move_selection(1)
            return True
        elif key_name in ("enter", "kp_enter"):
            self._activate_selection()
            return True

        return False

    def _move_selection(self, delta: int):
        if not self._entries:
            return

        if self.selected_index == -1:
            self.selected_index = 0
        else:
            self.selected_index = (self.selected_index + delta) % len(self._entries)

        self._update_selection_visuals()

    def _update_selection_visuals(self):
        for idx, entry in enumerate(self._entries):
            btn = entry["button"]
            if idx == self.selected_index:
                btn.background_color = (0.25, 0.52, 0.96, 0.95)  # macOS-style blue selection
            else:
                btn.background_color = (0.12, 0.12, 0.12, 0.9)

    def _activate_selection(self):
        if 0 <= self.selected_index < len(self._entries):
            text = self._entries[self.selected_index]["raw"]
            self.on_item_selected(text)