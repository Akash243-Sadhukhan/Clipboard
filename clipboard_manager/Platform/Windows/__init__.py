"""
Windows Platform Support.

Exports:
    - Clipboard: Windows clipboard operations.
    - HotkeyListener: Windows global hotkey listener.
"""

from .clipboard import Clipboard
from .hotkey_listener import HotkeyListener

__all__ = ["Clipboard", "HotkeyListener"]
