import sys
import os
import pytest
import tkinter as tk
import customtkinter as ctk
from unittest.mock import MagicMock

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import threading
original_thread = threading.Thread

class SyncThread(original_thread):
    def __init__(self, group=None, target=None, name=None, args=(), kwargs=None, *, daemon=None):
        super().__init__(group=group, target=target, name=name, args=args, kwargs=kwargs, daemon=daemon)
        self._target = target
        self._args = args
        self._kwargs = kwargs or {}
    def start(self):
        if self._target and getattr(self._target, "__name__", "") == "_process":
            self._target(*self._args, **self._kwargs)
        else:
            super().start()

threading.Thread = SyncThread

# Import and inject mocks
from tests.mocks import keyboard as mock_keyboard
from tests.mocks import sounddevice as mock_sounddevice
from tests.mocks import groq as mock_groq
from tests.mocks import pyperclip as mock_pyperclip
from tests.mocks import pystray as mock_pystray

sys.modules['keyboard'] = mock_keyboard
sys.modules['sounddevice'] = mock_sounddevice
sys.modules['groq'] = mock_groq
sys.modules['pyperclip'] = mock_pyperclip
sys.modules['pystray'] = mock_pystray

# Mock ctypes/win32_blur to avoid platform specific dwmapi issues
sys_win32_blur = MagicMock()
sys_win32_blur.apply_acrylic_blur.return_value = True
sys_win32_blur.apply_mica.return_value = True
sys_win32_blur.is_windows.return_value = True
sys_win32_blur.is_windows_11.return_value = True
sys.modules['src.ui.win32_blur'] = sys_win32_blur

# Patch Tkinter to run headlessly and safely
tk.Tk.mainloop = lambda self, *args, **kwargs: self.update()
tk.Toplevel.overrideredirect = lambda self, *args, **kwargs: None

# Singleton CTk to prevent Windows Store sandbox init.tcl and resource exhaustion issues
_shared_ctk = None
original_ctk_init = ctk.CTk.__init__

def patched_ctk_new(cls, *args, **kwargs):
    global _shared_ctk
    if _shared_ctk is None:
        _shared_ctk = super(ctk.CTk, cls).__new__(cls)
        _shared_ctk._initialized = False
    return _shared_ctk

def patched_ctk_init(self, *args, **kwargs):
    if getattr(self, "_initialized", False):
        # Cancel all pending after callbacks
        try:
            for after_id in self.tk.call('after', 'info'):
                try:
                    self.after_cancel(after_id)
                except Exception:
                    pass
        except Exception:
            pass
        # Clean up children and withdraw
        for child in list(self.children.values()):
            try:
                child.destroy()
            except Exception:
                pass
        self.withdraw()
        return
    original_ctk_init(self, *args, **kwargs)
    self._initialized = True

def patched_ctk_destroy(self):
    # Cancel all pending after callbacks
    try:
        for after_id in self.tk.call('after', 'info'):
            try:
                self.after_cancel(after_id)
            except Exception:
                pass
    except Exception:
        pass
    for child in list(self.children.values()):
        try:
            child.destroy()
        except Exception:
            pass
    self.withdraw()

ctk.CTk.__new__ = patched_ctk_new
ctk.CTk.__init__ = patched_ctk_init
ctk.CTk.destroy = patched_ctk_destroy
ctk.CTk.mainloop = lambda self, *args, **kwargs: self.update()

@pytest.fixture
def mock_kb():
    """Access to keyboard mock simulation."""
    mock_keyboard._instance.unhook_all()
    mock_keyboard._instance.sent_events.clear()
    return mock_keyboard._instance

@pytest.fixture
def mock_gr():
    """Access to groq mock client configuration class."""
    return mock_groq.MockGroqClient

@pytest.fixture
def mock_clip():
    """Access to pyperclip mock clipboard content."""
    mock_pyperclip._instance.copy("")
    return mock_pyperclip._instance

@pytest.fixture
def clean_config(tmp_path):
    """Fixture to isolate config file reading and writing."""
    import src.config as config
    import src.constants as constants
    
    test_dir = tmp_path / "Murmur"
    test_file = test_dir / "config.json"
    
    # Backup original constants
    orig_dir = constants.CONFIG_DIR
    orig_file = constants.CONFIG_FILE
    
    # Inject test paths into constants and config modules
    constants.CONFIG_DIR = str(test_dir)
    constants.CONFIG_FILE = str(test_file)
    config.CONFIG_DIR = str(test_dir)
    config.CONFIG_FILE = str(test_file)
    
    # Reset config state
    config._current_config = {}
    config.load()
    
    yield config
    
    # Restore original constants
    constants.CONFIG_DIR = orig_dir
    constants.CONFIG_FILE = orig_file
    config.CONFIG_DIR = orig_dir
    config.CONFIG_FILE = orig_file
    config._current_config = {}
