# clipboard_manager/platform/__init__.py

"""
Platform abstraction layer.
Dynamically exports the correct Clipboard and HotkeyListener based on the OS.
"""

import platform as _platform

if _platform.system() == "Darwin":
    from .MacOs import HotkeyListener, Clipboard

elif _platform.system() == "Windows":
    from .Windows import HotkeyListener, Clipboard

else:
    raise RuntimeError(f"Unsupported OS: {_platform.system()}")

__all__ = ["HotkeyListener", "Clipboard"]
