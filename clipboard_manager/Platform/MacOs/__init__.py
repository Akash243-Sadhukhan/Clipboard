"""
MacOS Platform Support.

Exports:
    - Clipboard: MacOS clipboard operations.
    - HotkeyListener: MacOS global hotkey listener.
"""

from .clipboard import Clipboard
from .hotkey_listener import HotkeyListener

__all__ = ["Clipboard", "HotkeyListener"]
