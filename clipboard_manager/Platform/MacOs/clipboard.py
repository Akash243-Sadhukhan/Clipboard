# import platform
import time
import pyperclip
from pynput.keyboard import Key, Controller

kb = Controller()

class Clipboard:

    @staticmethod
    def get():
        try:
            text = pyperclip.paste()
            return text.strip() if text else ""
        except Exception as e:
            print("[Clipboard] Read error:", e)
            return ""

    @staticmethod
    def set(text):
        pyperclip.copy(text)

    @staticmethod
    def simulate_copy():
        with kb.pressed(Key.cmd):
            kb.press('c')
            kb.release('c')
        time.sleep(0.05)

    @staticmethod
    def simulate_paste():
        with kb.pressed(Key.cmd):
            kb.press('v')
            kb.release('v')
