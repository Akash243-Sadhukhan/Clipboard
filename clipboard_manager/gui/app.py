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

    def build(self):
        # Instead of a label, we set the Spotlight widget as the main window content
        self.spotlight_widget = SpotlightApp(history_manager=self.history_manager)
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

        hotkey_action = data.get("hotkey")
        print(f"[DEBUG] Handling hotkey_action: {hotkey_action}")

        if hotkey_action == "copy_hotkey":
            print("[DEBUG] Ctrl+C detected. Capturing clipboard.")
            clipboard_content = Clipboard.get()
            if clipboard_content:
                print(f"[DEBUG] data in  clipboard content in app.py widget: {clipboard_content}")
                self.history_manager.add_to_history(clipboard_content)

                # REFRESH THE LIST: Update the UI with the new item
                # if self.spotlight_widget:
                #     self.spotlight_widget.refresh_history()

        elif hotkey_action == "paste_hotkey":
            print("[DEBUG] Ctrl+V detected. Showing window.")   # REFRESH THE LIST: Update the UI with the new item
                # if self.spotlight_widget:
                #     self.spotlight_widget.refresh_history()
            
            # REFRESH THE LIST: Ensure the list is current before showing
            if self.spotlight_widget:
                self.spotlight_widget.refresh_history()
                
            # Restore and show the window
            Window.show()
            Window.raise_window()
