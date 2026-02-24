import os
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.text import LabelBase
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.clock import Clock

# Register font
font_path = os.path.join(os.path.dirname(__file__), 'DejaVuSansMono.ttf')
if os.path.exists(font_path):
    LabelBase.register(name='DejaVuSansMono', fn_regular=font_path)


class SpotlightApp(BoxLayout):
    def __init__(self, history_manager, event_bus, **kwargs):
        super().__init__(**kwargs)
        self.history_manager = history_manager
        self.event_bus = event_bus

        # UI Properties
        self.orientation = 'vertical'
        self.padding = [10, 10, 10, 10]
        self.spacing = 5

        # 1. Setup ScrollView and Internal Layout
        self.scroll_view = ScrollView(do_scroll_x=False, bar_width=10)
        self.list_layout = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))

        self.scroll_view.add_widget(self.list_layout)
        self.add_widget(self.scroll_view)

        # 2. Subscribe to Event Bus for real-time updates
        self.event_bus.subscribe("DB_UPDATED", lambda data: Clock.schedule_once(lambda dt: self.refresh_history()))
        # 3. Initial Load
        print("[DEBUG] SpotlightApp UI initialized.")
        self.refresh_history()

    def refresh_history(self):
        """Clears the list and repopulates with interactive clipboard items."""
        self.list_layout.clear_widgets()

        # Fetch data from DB via Manager
        items = self.history_manager.get_history()

        if not items:
            self.list_layout.add_widget(
                Label(
                    text="(Clipboard is empty)",
                    size_hint_y=None,
                    height=50,
                    color=(0.5, 0.5, 0.5, 1)
                )
            )
            return

        for item in items:
            raw_text = item.get('content', "").strip()
            device = item.get('device_name', "PC")

            # Formatting preview: Remove newlines for the button text
            preview_text = raw_text.replace('\n', ' ')
            display_text = f"[{device}] {preview_text[:50]}..." if len(
                preview_text) > 50 else f"[{device}] {preview_text}"

            # Create interactive Button
            btn = Button(
                text=display_text,
                size_hint_y=None,
                height=45,
                font_name='DejaVuSansMono' if os.path.exists(font_path) else None,
                halign='left',
                valign='middle',
                background_normal='',
                background_color=(0.15, 0.15, 0.15, 1)  # Dark theme
            )

            # Ensure text aligns left correctly
            btn.bind(size=btn.setter('text_size'))

            # Bind click event: uses 't=raw_text' to capture the specific string
            btn.bind(on_release=lambda instance, t=raw_text: self.on_item_selected(t))

            self.list_layout.add_widget(btn)

    def on_item_selected(self, text):
        """Action when a clipboard item is clicked."""
        # 1. Copy back to system clipboard
        Clipboard.copy(text)
        print(f"[GUI] Item re-copied to clipboard.")

        # 2. Hide the window so the user can paste immediately
        Window.hide()