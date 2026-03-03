# clipboard_manager/platform/permissions.py
# clipboard_manager/platform/permissions.py

import platform
from typing import Optional


def _macos_accessibility_check(prompt: bool = False) -> bool:
    """
    macOS Accessibility permission check.
    Returns True if trusted, False otherwise.
    """
    try:
        from Quartz import (
            AXIsProcessTrustedWithOptions,
            kAXTrustedCheckOptionPrompt,
        )
    except Exception:
        # Quartz / PyObjC not installed
        print("[Permissions] Quartz not available. Install 'pyobjc' if needed.")
        return False

    options = {kAXTrustedCheckOptionPrompt: prompt}
    return bool(AXIsProcessTrustedWithOptions(options))


def ensure(prompt: bool = True) -> bool:
    """
    Cross-platform permission guard.
    On macOS checks Accessibility permission.
    On other OS always returns True.
    """
    system = platform.system()

    if system == "Darwin":
        trusted = _macos_accessibility_check(prompt=prompt)

        if not trusted:
            print(
                "\n[Permissions] Accessibility permission required.\n"
                "System Settings → Privacy & Security → Accessibility\n"
                "Add your Terminal / Python / App and restart.\n"
            )

        return trusted

    # Windows / Linux
    return True