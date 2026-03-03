import time
import pyperclip
from pynput.keyboard import Key, Controller

kb = Controller()


class Clipboard:
    """
    Windows clipboard implementation.
    Responsible for reading, writing, and simulating copy/paste.
    """

    # ---------- READ ----------

    @staticmethod
    def get() -> str:
        try:
            text = pyperclip.paste()
            return text.strip() if text else ""
        except Exception as e:
            print("[Clipboard][Windows] Read error:", e)
            return ""

    # ---------- WRITE ----------

    @staticmethod
    def set(text: str) -> None:
        try:
            pyperclip.copy(text)
        except Exception as e:
            print("[Clipboard][Windows] Write error:", e)

    # ---------- SIMULATION ----------

    @staticmethod
    def simulate_copy() -> None:
        """
        Simulate Ctrl+C.
        """
        try:
            with kb.pressed(Key.ctrl):
                kb.press("c")
                kb.release("c")
            time.sleep(0.05)  # allow OS clipboard update
        except Exception as e:
            print("[Clipboard][Windows] simulate_copy error:", e)

    @staticmethod
    def simulate_paste() -> None:
        """
        Simulate Ctrl+V.
        """
        try:
            with kb.pressed(Key.ctrl):
                kb.press("v")
                kb.release("v")
        except Exception as e:
            print("[Clipboard][Windows] simulate_paste error:", e)