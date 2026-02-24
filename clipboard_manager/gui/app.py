import os
from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.core.window import Window
from .Spotlight import SpotlightApp

# Construct an absolute path to the font file
font_path = os.path.join(os.path.dirname(__file__), 'DejaVuSansMono.ttf')
LabelBase.register(name='DejaVuSansMono', fn_regular=font_path)

# Set the window to be borderless (looks like a popup)
Window.borderless = True

class MainGui(App):
    def __init__(self, event_bus, history_manager, **kwargs):
        super().__init__(**kwargs)
        self.event_bus = event_bus
        self.history_manager = history_manager
        self.spotlight_widget = None
        self.is_started = False
        self.event_bus.subscribe("hotkey_triggered", self.show_popup)

    # Inside MainGui in gui/app.py
    def build(self):
        # Pass BOTH history_manager and event_bus to the widget
        self.spotlight_widget = SpotlightApp(
            history_manager=self.history_manager,
            event_bus=self.event_bus  # ✅ Add this line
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

        action = data.get("hotkey")

        # CASE 1: USER COPIES DATA (Capture Phase)
        if action == "copy_hotkey":
            # Use Kivy's clipboard to get the current string
            new_content = Clipboard.paste()

            if new_content:
                # 🚀 CALL THIS: Tell the manager to process and save
                # We don't update the UI here; we wait for the DB confirmation
                self.history_manager.handle_save_event(new_content)

        # CASE 2: USER WANTS TO PASTE (Viewing Phase)
        elif action == "paste_hotkey":
            # 🚀 CALL THIS: Ensure the UI is fresh before showing
            if self.spotlight_widget:
                self.spotlight_widget.refresh_history()

            Window.borderless = True

    def _show_window(self):
        """Helper to handle the showing/raising logic."""
        Window.show()
        Window.raise_window()
        # Remove the set_window_pos line.
        # If you want to force it to a specific spot, use:
        # Window.top = 100
        # Window.left = 100ft, Window.top)