import os
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.core.text import LabelBase
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout

# Constructing an absolute path to the font file
font_path = os.path.join(os.path.dirname(__file__), 'DejaVuSansMono.ttf')
LabelBase.register(name='DejaVuSansMono', fn_regular=font_path)

class SpotlightApp(BoxLayout):
    def __init__(self, history_manager, **kwargs):
        super().__init__(**kwargs)
        self.history_manager = history_manager
        self.orientation = 'vertical' # Make sure it stacks vertically
        self.padding = 10
        self.spacing = 5
        
        print("[DEBUG] SpotlightApp initialized.")
        
        # Create a ScrollView to hold the list
        self.scroll_view = ScrollView()
        self.add_widget(self.scroll_view)

        # Create a layout for the items inside the scroll view
        self.list_layout = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll_view.add_widget(self.list_layout)

        # Populate the list initially
        self.refresh_history()

    def refresh_history(self):
        """Clears the current list and repopulates it from the history manager."""
        self.list_layout.clear_widgets()
        items = self.history_manager.get_history()
        # Debuging checking if items is empty or not
        for item in items:
            print(f"[DEBUG] data in items in spotlight widget: {item}")


            # --------
        if not items:
            self.list_layout.add_widget(
                Label(text="(Clipboard is empty)", size_hint_y=None, height=40, font_name='DejaVuSansMono'))
            return

        for item in items:
            # Create a label for each history item
            # Limiting text length for display
            display_text = item[:50] + "..." if len(item) > 50 else item
            lbl = Label(text=display_text, size_hint_y=None, height=40, font_name='DejaVuSansMono')
            self.list_layout.add_widget(lbl)
