import pytest
import tkinter as tk
import customtkinter as ctk
from unittest.mock import MagicMock, patch

# Source imports
from src import config
from src.main import MurmurApp
from src.groq_client import GroqClient
from src.audio_recorder import AudioRecorder
from src.clipboard_manager import ClipboardManager
from src.pipeline import DictationPipeline, PipelineState
from src.hotkey_engine import HotkeyEngine
from src.ui.settings_drawer import SettingsDrawer
from src.ui.history_panel import HistoryItem

# ==============================================================================
# TIER 3: CROSS-FEATURE COMBINATIONS (5 tests)
# ==============================================================================

def test_change_mic_then_record(clean_config, mock_gr, mock_kb):
    """Changing microphone in settings should direct the next recording to use that microphone's device index."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    app = MurmurApp()
    app.start()
    
    # 1. Open settings drawer
    app.dashboard.toggle_settings()
    drawer = app.dashboard.settings_drawer
    
    # 2. Select microphone
    drawer._save_mic("Mock USB Podcast Microphone (MME)")
    
    # Mock audio recorder start
    app.audio.start = MagicMock()
    
    # 3. Simulate dictation hotkey trigger
    mock_kb.simulate_press("f9")
    
    # Check that audio recorder start was called with resolved device index 1
    app.audio.start.assert_called_once_with(device=1)
    
    app.root.destroy()

def test_change_key_then_trigger_hotkey(clean_config, mock_gr, mock_kb):
    """Changing the hotkey in settings should unbind the old key, bind the new key, and respond to the new key press."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    app = MurmurApp()
    app.start()
    
    # 1. Old hotkey 'f9' is bound. Pressing it triggers listening.
    mock_kb.simulate_press("f9")
    assert app.pipeline.state == PipelineState.LISTENING
    mock_kb.simulate_release("f9")
    
    # Reset state
    app.pipeline._set_state(PipelineState.IDLE)
    
    # 2. Open settings and select hotkey 'f10'
    app.dashboard.toggle_settings()
    drawer = app.dashboard.settings_drawer
    drawer._save_key("f10")
    
    # 3. Old hotkey 'f9' should do nothing now
    mock_kb.simulate_press("f9")
    assert app.pipeline.state == PipelineState.IDLE
    
    # 4. New hotkey 'f10' should trigger listening
    mock_kb.simulate_press("f10")
    assert app.pipeline.state == PipelineState.LISTENING
    mock_kb.simulate_release("f10")
    
    app.root.destroy()

def test_record_with_refinement_disabled_then_enabled(clean_config, mock_gr, mock_kb, mock_clip):
    """Enabling/disabling refinement in settings updates the transcription pipeline output format."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    app = MurmurApp()
    app.start()
    
    # Configure mock groq client
    app.groq.transcription_response = "Raw transcript"
    app.groq.refinement_response = "Refined transcript."
    
    # 1. Open settings, disable refinement
    app.dashboard.toggle_settings()
    drawer = app.dashboard.settings_drawer
    drawer.cleanup_sw.deselect()
    drawer._save_cleanup()
    
    # Record
    mock_kb.simulate_press("f9")
    mock_kb.simulate_release("f9")
    
    # Let tkinter run tasks
    app.root.update()
    
    # Output should copy raw text directly
    assert mock_clip.paste() == "Raw transcript"
    
    # 2. Open settings, enable refinement
    drawer.cleanup_sw.select()
    drawer._save_cleanup()
    
    # Record again
    mock_kb.simulate_press("f9")
    mock_kb.simulate_release("f9")
    
    # Let tkinter run tasks
    app.root.update()
    
    # Output should copy refined text
    assert mock_clip.paste() == "Refined transcript."
    
    app.root.destroy()

def test_record_success_updates_history_which_refreshes_panel(clean_config, mock_gr, mock_kb):
    """Recording a transcription while the history panel is open refreshes the panel immediately."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    app = MurmurApp()
    app.start()
    
    # Configure mock groq client
    app.groq.transcription_response = "Test dictation"
    app.groq.refinement_response = "Test dictation."
    
    # 1. Open history panel
    app.dashboard.deiconify()
    app.dashboard.update()
    app.dashboard.toggle_history()
    app.dashboard.update()
    panel = app.dashboard.history_panel
    assert panel.winfo_ismapped()
    
    # Check current list is empty
    children = [c for c in panel.scroll.winfo_children() if isinstance(c, HistoryItem)]
    assert len(children) == 0
    
    # 2. Record audio
    mock_kb.simulate_press("f9")
    mock_kb.simulate_release("f9")
    
    # Let tasks complete
    app.root.update()
    
    # 3. Check history panel refreshed and has 1 item
    children = [c for c in panel.scroll.winfo_children() if isinstance(c, HistoryItem)]
    assert len(children) == 1
    assert "Test dictation." in children[0].text_lbl.cget("text")
    
    app.root.destroy()

def test_invalid_api_key_then_valid_api_key_flow(clean_config, mock_gr, mock_kb, mock_clip):
    """Starting with an invalid key, recording fails; saving a valid key in settings restores working recording."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_valid")
    app = MurmurApp()
    app.start()
    
    # 1. Start with invalid key
    app.groq.set_api_key("invalid")
    
    # Record with patched time.sleep so the 2-second error display doesn't expire during synchronous execution
    with patch("time.sleep"):
        mock_kb.simulate_press("f9")
        mock_kb.simulate_release("f9")
        app.root.update()
    
    # Overlay should be in error state
    assert app.pill._state == PipelineState.ERROR
    
    # 2. Open settings and save valid key
    app.dashboard.toggle_settings()
    drawer = app.dashboard.settings_drawer
    drawer.api_entry.delete(0, "end")
    drawer.api_entry.insert(0, "gsk_valid")
    drawer._save_api()
    
    # Configure mock
    app.groq.transcription_response = "Working transcription"
    app.groq.refinement_response = "Working transcription."
    
    # Record again
    mock_kb.simulate_press("f9")
    mock_kb.simulate_release("f9")
    
    app.root.update()
    
    # Output should succeed and paste text
    assert mock_clip.paste() == "Working transcription."
    assert app.pill._state == PipelineState.IDLE
    
    app.root.destroy()
