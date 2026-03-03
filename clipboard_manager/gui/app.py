import os
from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.core.window import Window

from .widgets.Spotlight import SpotlightApp

# Construct an absolute path to the font file
font_path = os.path.join(os.path.dirname(__file__), "DejaVuSansMono.ttf")
LabelBase.register(name="DejaVuSansMono", fn_regular=font_path)

# Configure the window to look like a macOS-style floating palette:
# - borderless
# - transparent background (content draws its own blurred/glass look)
Window.borderless = True
Window.clearcolor = (0, 0, 0, 0)  # fully transparent background


class MainGui(App):
    """
    Lightweight Kivy shell around the Spotlight history widget.

    Optimizations:
    - Keeps the window hidden until explicitly requested via a hotkey so
      it does not consume unnecessary rendering resources.
    - Reacts to background history updates via the EventBus without polling.
    """

    def __init__(self, event_bus, history_manager, **kwargs):
        super().__init__(**kwargs)
        self.event_bus = event_bus
        self.history = history_manager
        self.spotlight_widget = None
        self.is_started = False

        # Show/hide and refresh are driven by events so the UI stays responsive.
        self.event_bus.subscribe(
            "SHOW_POPUP",
            lambda _: Clock.schedule_once(lambda dt: self._show_window()),
        )
        self.event_bus.subscribe(
            "HISTORY_UPDATED",
            lambda _: Clock.schedule_once(lambda dt: self.refresh()),
        )
        # Listen for hotkeys from the platform listener.
        self.event_bus.subscribe("hotkey_triggered", self.show_popup)

    def build(self):
        # Pass BOTH history_manager and event_bus to the widget
        self.spotlight_widget = SpotlightApp(
            history_manager=self.history,
            event_bus=self.event_bus,
        )
        return self.spotlight_widget

    def on_start(self):
        print("[DEBUG] Kivy app has started. Hiding window.")
        self.is_started = True
        # Hide the window immediately so it runs in the background
        Window.hide()

    def show_popup(self, data):
        Clock.schedule_once(lambda dt: self._handle_hotkey(data))

    def _handle_hotkey(self, data):
        if not self.is_started:
            return

        action = (data or {}).get("hotkey")

        # CASE 1: USER COPIES DATA (Capture Phase)
        if action == "copy_hotkey":
            # Use Kivy's clipboard to get the current string
            new_content = Clipboard.paste()

            if new_content:
                # Tell the manager to process and save via its background worker.
                self.history.handle_save_event(new_content)

        # CASE 2: USER WANTS TO PASTE (Viewing Phase)
        elif action == "paste_hotkey":
            # Ensure the UI is fresh before showing
            if self.spotlight_widget:
                self.spotlight_widget.refresh_history()

            Window.borderless = True
            self._show_window()

    def refresh(self):
        # Simply trigger the widget to redraw from the cached history.
        if self.spotlight_widget:
            self.spotlight_widget.refresh_history()

    def _show_window(self):
        """Helper to handle the showing/raising logic."""
        Window.show()
        Window.raise_window()