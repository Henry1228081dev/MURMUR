class MockPyperclip:
    def __init__(self):
        self._content = ""

    def copy(self, text):
        self._content = str(text)

    def paste(self):
        return self._content

# Single instance/module-level functions
_instance = MockPyperclip()

def copy(text):
    _instance.copy(text)

def paste():
    return _instance.paste()
