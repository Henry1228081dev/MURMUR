class MockKeyboard:
    def __init__(self):
        self.press_callbacks = {}
        self.release_callbacks = {}
        self.sent_events = []
        self.suppressed = []

    def on_press_key(self, key, callback, suppress=False):
        self.press_callbacks[key.lower()] = callback
        if suppress:
            self.suppressed.append(key.lower())

    def on_release_key(self, key, callback, suppress=False):
        self.release_callbacks[key.lower()] = callback
        if suppress:
            self.suppressed.append(key.lower())

    def unhook_all(self):
        self.press_callbacks.clear()
        self.release_callbacks.clear()
        self.suppressed.clear()

    def send(self, hotkey):
        self.sent_events.append(hotkey)

    # Test helpers
    def simulate_press(self, key):
        key = key.lower()
        if key in self.press_callbacks:
            class DummyEvent:
                name = key
            self.press_callbacks[key](DummyEvent())

    def simulate_release(self, key):
        key = key.lower()
        if key in self.release_callbacks:
            class DummyEvent:
                name = key
            self.release_callbacks[key](DummyEvent())

# Single module-level interface
_instance = MockKeyboard()

def on_press_key(key, callback, suppress=False):
    _instance.on_press_key(key, callback, suppress)

def on_release_key(key, callback, suppress=False):
    _instance.on_release_key(key, callback, suppress)

def unhook_all():
    _instance.unhook_all()

def send(hotkey):
    _instance.send(hotkey)
