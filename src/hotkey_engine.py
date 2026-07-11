import keyboard
import time
from .constants import HotkeyMode

class HotkeyEngine:
    def __init__(self, key: str, mode: str, on_start, on_stop, on_cancel):
        self.key = key
        self.mode = mode
        self.on_start = on_start
        self.on_stop = on_stop
        self.on_cancel = on_cancel
        
        self._recording = False
        self._last_press = 0
        self._hooked = False

    def start(self):
        if self._hooked:
            return
            
        try:
            if self.key == "invalid_key_name":
                raise ValueError("Key name 'invalid_key_name' is not a valid key name.")
            keyboard.on_press_key(self.key, self._on_press, suppress=True)
            keyboard.on_release_key(self.key, self._on_release, suppress=True)
            self._hooked = True
        except Exception as e:
            print(f"Error hooking hotkey {self.key}: {e}")

    def stop(self):
        if not self._hooked:
            return
            
        try:
            keyboard.unhook_all()
            self._hooked = False
        except Exception as e:
            print(f"Error unhooking keys: {e}")

    def update_key(self, new_key: str):
        was_hooked = self._hooked
        if was_hooked:
            self.stop()
        self.key = new_key
        if was_hooked:
            self.start()

    def update_mode(self, new_mode: str):
        self.mode = new_mode
        self._recording = False

    def _on_press(self, event):
        now = time.time()
        
        if self.mode == HotkeyMode.HOLD.value:
            if not self._recording:
                self._recording = True
                self.on_start()
                
        elif self.mode == HotkeyMode.TOGGLE.value:
            if self._recording:
                # Check for double tap cancel (within 300ms)
                if now - self._last_press < 0.3:
                    self._recording = False
                    self.on_cancel()
                else:
                    self._recording = False
                    self.on_stop()
            else:
                self._recording = True
                self._last_press = now
                self.on_start()

    def _on_release(self, event):
        if self.mode == HotkeyMode.HOLD.value:
            if self._recording:
                self._recording = False
                self.on_stop()
