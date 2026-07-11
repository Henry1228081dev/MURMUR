import os
import sys
import threading
import customtkinter as ctk
import pystray
from PIL import Image

# Redirect stderr and stdout to log only if not running under pytest
if "pytest" not in sys.modules:
    log_file = open("error.log", "a", encoding="utf-8")
    sys.stderr = log_file
    sys.stdout = log_file

# Ensure local imports work whether run directly or packaged
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import config
from src.audio_recorder import AudioRecorder
from src.groq_client import GroqClient
from src.clipboard_manager import ClipboardManager
from src.pipeline import DictationPipeline
from src.hotkey_engine import HotkeyEngine
from src.ui.dashboard import Dashboard
from src.ui.onboarding import OnboardingWizard
from src.ui.overlay_pill import OverlayPill

class MurmurApp:
    def __init__(self):
        # Set up customtkinter
        ctk.set_appearance_mode("dark")
        
        # Init core classes
        self.config = config
        self.groq = GroqClient(self.config.get("api_key", ""))
        self.audio = AudioRecorder()
        self.clipboard = ClipboardManager()
        
        # Root window (hidden, acts as main loop container)
        self.root = ctk.CTk()
        self.root.withdraw()
        
        # Pipeline and UI
        self.dashboard = None
        self.pill = None
        
        self.pipeline = DictationPipeline(
            self.config, self.groq, self.clipboard, self.audio,
            self._on_pipeline_event
        )
        
        self.engine = HotkeyEngine(
            self.config.get("hotkey", "f9"),
            self.config.get("hotkey_mode", "hold"),
            self._on_hotkey_start,
            self._on_hotkey_stop,
            self._on_hotkey_cancel
        )
        
        # Initialize System Tray
        self._init_tray()

    def _init_tray(self):
        # Create a simple icon if no image provided
        try:
            # We'll try to load an icon if it exists, else fallback to a basic generated one
            icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.png")
            if os.path.exists(icon_path):
                image = Image.open(icon_path)
            else:
                image = Image.new('RGB', (64, 64), color=(15, 15, 17))
        except Exception:
            image = Image.new('RGB', (64, 64), color=(15, 15, 17))
            
        menu = pystray.Menu(
            pystray.MenuItem("Dashboard", self._show_dashboard),
            pystray.MenuItem("Quit", self.quit)
        )
        
        self.tray = pystray.Icon("Murmur", image, "Murmur", menu)
        # We need to run tray in a separate thread so it doesn't block tkinter
        self.tray_thread = threading.Thread(target=self.tray.run, daemon=True)
        self.tray_thread.start()

    def start(self):
        # Build UI
        self.dashboard = Dashboard(self.config, self.groq, self.engine)
        self.pill = OverlayPill()
        
        # Check onboarding
        if not self.config.get("onboarding_complete", False) or not self.config.get("api_key", ""):
            self.wizard = OnboardingWizard(self.config, self.groq, self._onboarding_done)
        else:
            self._onboarding_done()
            
        self.root.mainloop()
        
    def _onboarding_done(self):
        self.engine.start()
        if hasattr(self, "wizard"):
            self._show_dashboard()

    def _show_dashboard(self, icon=None, item=None):
        self.root.after(0, self.dashboard.show_with_animation)

    def _poll_volume(self):
        from src.constants import PipelineState
        if self.pipeline.state == PipelineState.LISTENING:
            volume = self.audio.get_volume_level()
            self.pill.update_volume(volume)
            self.root.after(50, self._poll_volume)

    # Hotkey callbacks
    def _on_hotkey_start(self):
        self.root.after(0, lambda: self.pill.show("HOLD"))
        self.pipeline.start_recording()
        self.root.after(50, self._poll_volume)
        
    def _on_hotkey_stop(self):
        self.root.after(0, self.pill.set_processing)
        self.pipeline.stop_and_submit()
        
    def _on_hotkey_cancel(self):
        self.root.after(0, self.pill.hide)
        self.pipeline.cancel()

    # Pipeline callbacks
    def _on_pipeline_event(self, event_type, data):
        if event_type == "state_changed":
            from src.constants import PipelineState
            if data["state"] == PipelineState.INJECTING:
                self.root.after(0, self.pill.set_injecting)
        elif event_type == "result":
            self._on_transcription_complete(data)
        elif event_type == "error":
            self._on_transcription_error(data.get("message", "Unknown error"))
        
    def _on_transcription_complete(self, result):
        self.root.after(0, self.pill.hide)
        self.root.after(0, lambda: self.dashboard.update_ui_from_result(result))
        
    def _on_transcription_error(self, err):
        self.root.after(0, lambda: self.pill.set_error(str(err)))
        self.root.after(2000, self.pill.hide)

    def quit(self, icon=None, item=None):
        self.engine.stop()
        self.tray.stop()
        self.root.quit()

if __name__ == "__main__":
    try:
        app = MurmurApp()
        app.start()
    except Exception as e:
        import traceback
        with open("error.log", "a") as f:
            f.write(f"Global error: {str(e)}\n{traceback.format_exc()}\n")
