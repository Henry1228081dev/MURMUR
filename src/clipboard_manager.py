import pyperclip
import keyboard
import time

class ClipboardManager:
    def __init__(self):
        self._saved_content = None

    def save(self):
        try:
            self._saved_content = pyperclip.paste()
        except Exception:
            self._saved_content = ""

    def inject(self, text: str):
        if not text:
            self.restore()
            return
            
        try:
            # 1. Set our text
            pyperclip.copy(text)
            time.sleep(0.05)  # Let OS register the clipboard change
            
            # 2. Simulate Ctrl+V
            keyboard.send('ctrl+v')
            time.sleep(0.3)  # Increased wait for paste to complete
            
        except Exception as e:
            print(f"Error injecting clipboard: {e}")
        finally:
            # 3. Restore original clipboard
            self.restore()

    def restore(self):
        try:
            if self._saved_content is not None:
                pyperclip.copy(self._saved_content)
        except Exception as e:
            print(f"Error restoring clipboard: {e}")
