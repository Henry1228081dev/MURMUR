import pytest
import tkinter as tk
import customtkinter as ctk
import time
from unittest.mock import MagicMock, patch

# Source imports
from src import config
from src.main import MurmurApp
from src.groq_client import GroqClient
from src.audio_recorder import AudioRecorder
from src.clipboard_manager import ClipboardManager
from src.pipeline import DictationPipeline, PipelineState
from src.ui.history_panel import HistoryItem

# ==============================================================================
# TIER 4: REAL-WORLD APPLICATION SCENARIOS (5 tests)
# ==============================================================================

@pytest.fixture(autouse=True)
def sync_threads():
    with patch("src.pipeline.threading.Thread") as mock_thread:
        class SyncThread:
            def __init__(self, target, args=(), kwargs=None, **other):
                self.target = target
                self.args = args
                self.kwargs = kwargs or {}
            def start(self):
                self.target(*self.args, **self.kwargs)
            def join(self, timeout=None):
                pass
        mock_thread.side_effect = SyncThread
        yield

def test_scenario_onboarding_to_first_recording(clean_config, mock_gr, mock_kb, mock_clip):
    """Scenario: User runs the app for the first time, completes onboarding, and performs their first dictation."""
    clean_config.set_val("onboarding_complete", False)
    clean_config.set_val("api_key", "")
    
    app = MurmurApp()
    app.start()
    
    # Check that wizard is showing and dashboard is hidden
    assert app.wizard.winfo_exists()
    assert not app.dashboard.winfo_viewable()
    
    # Step 0: Welcome step. Click Next.
    app.wizard._next()
    assert app.wizard.current_step == 1
    
    # Step 1: User details. Enter name, click Next.
    app.wizard.name_entry.insert(0, "Henry")
    app.wizard._next()
    assert app.wizard.current_step == 2
    
    # Step 2: API key. Enter key, validate it, click Next.
    app.wizard.api_entry.insert(0, "gsk_valid")
    app.wizard._validate_key()
    assert "successfully" in app.wizard.val_lbl.cget("text")
    app.wizard._next()
    assert app.wizard.current_step == 3
    
    # Step 3: Hotkey settings. Accept default 'f9', click Next.
    app.wizard._next()
    assert app.wizard.current_step == 4
    
    # Step 4: Ready step. Click Finish.
    app.wizard._finish()
    
    # Verify app configuration is complete and onboarding wizard closed
    assert clean_config.get("onboarding_complete") is True
    assert clean_config.get("user_name") == "Henry"
    assert clean_config.get("api_key") == "gsk_valid"
    
    # Let Tkinter finalize dashboard show
    app.root.update()
    assert app.dashboard.winfo_viewable()
    
    # Set mock responses for dictation
    app.groq.transcription_response = "Hello onboarding is complete"
    app.groq.refinement_response = "Hello, onboarding is complete."
    
    # Perform first dictation
    mock_kb.simulate_press("f9")
    assert app.pipeline.state == PipelineState.LISTENING
    mock_kb.simulate_release("f9")
    
    app.root.update()
    
    # Verify text copied to clipboard and displayed on dashboard
    assert mock_clip.paste() == "Hello, onboarding is complete."
    assert app.dashboard.transcript.get_text() == "Hello, onboarding is complete."
    
    app.root.destroy()

def test_scenario_settings_customization(clean_config, mock_gr, mock_kb):
    """Scenario: User opens settings drawer, changes hotkey to F10, selects a custom mic, enters a custom LLM model, saves, and verifies everything matches."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    
    app = MurmurApp()
    app.start()
    app.dashboard.show_with_animation()
    app.root.update()
    
    # 1. Open settings
    app.dashboard.toggle_settings()
    app.root.update()
    drawer = app.dashboard.settings_drawer
    assert drawer.winfo_ismapped()
    
    # 2. Select F10 hotkey
    drawer._save_key("f10")
    
    # 3. Select custom microphone
    drawer._save_mic("Mock USB Podcast Microphone (MME)")
    
    # 4. Disable LLM refinement toggle
    drawer.cleanup_sw.deselect()
    drawer._save_cleanup()
    
    # 5. Choose 'Custom' model and type in a custom name
    drawer._on_model_select("Custom")
    drawer.custom_model_entry.delete(0, "end")
    drawer.custom_model_entry.insert(0, "my-fine-tuned-llama")
    drawer._save_custom_model()
    
    # Verify configuration changes
    assert clean_config.get("hotkey") == "f10"
    assert clean_config.get("input_device") == "Mock USB Podcast Microphone (MME)"
    assert clean_config.get("cleanup_enabled") is False
    assert clean_config.get("selected_model") == "my-fine-tuned-llama"
    assert clean_config.get("custom_model") == "my-fine-tuned-llama"
    
    # Verify HotkeyEngine updated
    assert app.engine.key == "f10"
    
    app.root.destroy()

def test_scenario_handling_api_outage_during_dictation(clean_config, mock_gr, mock_kb, mock_clip):
    """Scenario: User dictates text, but Llama refinement API throws error due to outage. The raw Whisper transcript is saved, overlay displays error, then goes idle."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    
    app = MurmurApp()
    app.start()
    
    # Configure mock responses: transcription works, but refinement fails
    app.groq.transcription_response = "Whisper transcription content"
    app.groq.should_fail_refine = True
    mock_clip.copy("pre-existing clipboard contents")
    
    # Trigger recording
    mock_kb.simulate_press("f9")
    mock_kb.simulate_release("f9")
    
    app.root.update()
    
    # Overlay should be in error state
    assert app.pill._state == PipelineState.ERROR
    
    # Clipboard should not be altered since refinement failed
    assert mock_clip.paste() == "pre-existing clipboard contents"
    
    # Run tkinter updates to check error dismissal
    app.root.update()
    
    app.root.destroy()

def test_scenario_history_review_and_copy(clean_config, mock_gr, mock_clip):
    """Scenario: User opens history panel, toggles raw/clean views on list items, and copies text to clipboard."""
    # Seed history newest first
    clean_config.set_val("history", [
        {"timestamp": "2026-06-05T12:01:00Z", "wpm": 90, "raw_text": "uh second test data", "refined_text": "Second test data."},
        {"timestamp": "2026-06-05T12:00:00Z", "wpm": 120, "raw_text": "um first test", "refined_text": "First test."}
    ])
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    
    app = MurmurApp()
    app.start()
    app.dashboard.show_with_animation()
    app.root.update()
    
    # Open history panel
    app.dashboard.toggle_history()
    app.root.update()
    panel = app.dashboard.history_panel
    panel.load_history()
    
    # Get history item widgets
    items = [c for c in panel.scroll.winfo_children() if isinstance(c, HistoryItem)]
    assert len(items) == 2
    
    # First item (Second test data)
    assert "Second test data..." in items[0].text_lbl.cget("text")
    items[0]._on_copy()
    assert mock_clip.paste() == "Second test data."
    
    # Toggle to raw view on second item (First test)
    assert "First test..." in items[1].text_lbl.cget("text")
    items[1]._toggle_view()
    assert "um first test..." in items[1].text_lbl.cget("text")
    
    # Copy raw text from second item
    items[1]._on_copy()
    assert mock_clip.paste() == "um first test"
    
    app.root.destroy()

def test_scenario_tray_minimize_and_restore(clean_config, mock_gr):
    """Scenario: User minimizes app window, does dictation via system tray, and restores dashboard to view updated telemetrics."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    
    app = MurmurApp()
    app.start()
    app.dashboard.show_with_animation()
    app.root.update()
    
    # Set mock outputs
    app.groq.transcription_response = "Tray dictation raw"
    app.groq.refinement_response = "Tray dictation refined."
    
    # Minimize to tray
    app.dashboard.hide_to_tray()
    app.root.update()
    assert not app.dashboard.winfo_viewable()
    
    # Record via hotkey in background
    app.engine._on_press(None)
    assert app.pipeline.state == PipelineState.LISTENING
    app.engine._on_release(None)
    
    app.root.update()
    
    # Restore dashboard via tray icon
    app.tray.click_menu_item("Dashboard")
    app.root.update()
    assert app.dashboard.winfo_viewable()
    
    # Verify transcription text updated on dashboard
    assert app.dashboard.transcript._get_text() == "Tray dictation refined."
    
    app.root.destroy()
