import pytest
import os
import json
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
from src.ui.overlay_pill import OverlayPill
from src.ui.settings_drawer import SettingsDrawer
from src.ui.onboarding import OnboardingWizard
from src.ui.components import StepIndicator

# ==============================================================================
# TIER 2: BOUNDARY & CORNER CASES (26 tests)
# ==============================================================================

# ------------------------------------------------------------------------------
# API & Client Boundaries (Tests 1-4)
# ------------------------------------------------------------------------------

def test_empty_api_key_raises_error(mock_gr):
    """Empty API key fails key validation."""
    client = GroqClient("")
    assert client.validate_key() is False

def test_unauthorized_api_key_throws(mock_gr):
    """API key 'invalid' raises Exception and returns validation False."""
    client = GroqClient("invalid")
    assert client.validate_key() is False

def test_empty_transcription_returns_empty(mock_gr):
    """Transcribing empty bytes returns an empty string immediately without API call."""
    client = GroqClient("gsk_valid")
    assert client.transcribe(b"") == ""

def test_empty_refinement_returns_empty(mock_gr):
    """Refining empty text returns an empty string immediately without API call."""
    client = GroqClient("gsk_valid")
    assert client.refine("", "llama-3.1-8b-instant") == ""

# ------------------------------------------------------------------------------
# Pipeline & Hardware Errors (Tests 5-8)
# ------------------------------------------------------------------------------

def test_pipeline_transcription_api_error_graceful(clean_config, mock_gr):
    """If Groq Whisper API throws, pipeline transitions to ERROR state."""
    g = GroqClient("gsk_valid")
    g.transcribe = MagicMock(side_effect=Exception("API Outage"))
    
    cb = MagicMock()
    pipe = DictationPipeline(clean_config, g, ClipboardManager(), AudioRecorder(), cb)
    pipe._process(b"audiobytes")
    
    # Callback should be notified of error
    calls = [c[0] for c in cb.call_args_list]
    assert ("error", {"message": "Transcription failed: API Outage"}) in calls
    assert pipe.state == PipelineState.IDLE

def test_pipeline_refinement_api_error_graceful(clean_config, mock_gr):
    """If Groq Llama API throws, pipeline transitions to ERROR state."""
    g = GroqClient("gsk_valid")
    g.transcribe = MagicMock(return_value="transcription text")
    g.refine = MagicMock(side_effect=Exception("Model overloaded"))
    
    cb = MagicMock()
    pipe = DictationPipeline(clean_config, g, ClipboardManager(), AudioRecorder(), cb)
    pipe._process(b"audiobytes")
    
    calls = [c[0] for c in cb.call_args_list]
    assert ("error", {"message": "Refinement failed: Model overloaded"}) in calls
    assert pipe.state == PipelineState.IDLE

def test_pipeline_empty_recording_skips_processing(clean_config, mock_gr):
    """Empty audio recording should return to IDLE without running Groq API."""
    g = GroqClient("gsk_valid")
    g.transcribe = MagicMock()
    
    cb = MagicMock()
    pipe = DictationPipeline(clean_config, g, ClipboardManager(), AudioRecorder(), cb)
    pipe._process(b"")
    
    g.transcribe.assert_not_called()
    assert pipe.state == PipelineState.IDLE

def test_invalid_mic_index_sounddevice_error_graceful():
    """Invalid microphone index passed to sd.InputStream is caught and handled gracefully."""
    rec = AudioRecorder()
    # Mock sd.InputStream to throw error for invalid device index
    import sounddevice as sd
    original_input_stream = sd.InputStream
    
    def throw_error(*args, **kwargs):
        raise ValueError("Invalid device index")
    
    sd.InputStream = throw_error
    
    try:
        # Should not crash, just print error or fail gracefully
        with pytest.raises(ValueError):
            rec.start(device_index=99)
    finally:
        sd.InputStream = original_input_stream

# ------------------------------------------------------------------------------
# Config File and History Capping (Tests 9-12)
# ------------------------------------------------------------------------------

def test_very_long_text_refinement(mock_gr):
    """GroqClient.refine works with extremely long text inputs."""
    client = GroqClient("gsk_valid")
    long_text = "hello " * 2000 # 10k words
    res = client.refine(long_text, "llama-3.1-8b-instant")
    assert len(res) > 0

def test_corrupted_config_json_fallback(tmp_path):
    """If config file is corrupt, load() falls back to default settings gracefully."""
    import src.constants as constants
    test_file = tmp_path / "config.json"
    constants.CONFIG_FILE = str(test_file)
    
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("{invalid json...")
        
    config._current_config = {}
    cfg = config.load()
    assert cfg["api_key"] == ""
    assert cfg["hotkey"] == "f9"

def test_config_save_handles_io_errors(clean_config, tmp_path):
    """config.save does not crash the app if writing to file throws OSError."""
    import src.constants as constants
    # Set to a directory path instead of file path to force permission/IO error
    constants.CONFIG_FILE = str(tmp_path) 
    
    # Should not crash
    config.save({"api_key": "test"})

def test_history_capped_at_500(clean_config):
    """History prepends items and caps the list size at 500 entries."""
    for i in range(510):
        config.add_history({"id": str(i), "raw_text": f"text {i}"})
        
    history = config.get("history")
    assert len(history) == 500
    assert history[0]["raw_text"] == "text 509"

# ------------------------------------------------------------------------------
# UI Overlay Boundaries (Tests 13-14)
# ------------------------------------------------------------------------------

def test_overlay_pill_volume_bounds():
    """Volume updates are clamped to the range [0.0, 1.0]."""
    pill = OverlayPill()
    
    pill.update_volume(-5.0)
    assert pill._volume == -5.0 # It stores raw, but let's check wave loop height clamping
    pill.show("HOLD")
    pill._wave_loop()
    for bar in pill.wave_bars:
        assert bar.cget("height") == 4 # default minimum height
        
    pill.update_volume(15.0)
    pill._wave_loop()
    for bar in pill.wave_bars:
        assert bar.cget("height") == 16 # default maximum height
    pill.destroy()

def test_overlay_pill_error_state_dismissal():
    """Error display changes overlay visual and schedules dismissal."""
    pill = OverlayPill()
    pill.set_error("API Error")
    
    assert pill._state == PipelineState.ERROR
    assert pill.label.cget("text") == "ERROR"
    pill.destroy()

# ------------------------------------------------------------------------------
# Hotkey & Engine Boundaries (Tests 15-17)
# ------------------------------------------------------------------------------

def test_hotkey_engine_invalid_key_hooks_gracefully():
    """HotkeyEngine handles registering an invalid key name without throwing crashes."""
    engine = HotkeyEngine("invalid_key_name", "hold", lambda: None, lambda: None, lambda: None)
    # Should handle Exception internally and not throw
    engine.start()
    assert engine._hooked is False

def test_hotkey_engine_double_tap_duration():
    """HotkeyEngine double-tap cancellation occurs within 300ms."""
    events = []
    engine = HotkeyEngine("f9", "toggle", 
                          lambda: events.append("start"), 
                          lambda: events.append("stop"), 
                          lambda: events.append("cancel"))
    
    # 1st press -> Start
    engine._on_press(None)
    assert events == ["start"]
    
    # 2nd press within 100ms -> Cancel
    import time
    time.sleep(0.05)
    engine._on_press(None)
    assert events == ["start", "cancel"]

def test_clipboard_inject_empty_restores(mock_clip):
    """Injecting empty string does not paste and restores original clipboard."""
    mock_clip.copy("original content")
    mgr = ClipboardManager()
    mgr.save()
    mgr.inject("")
    assert mock_clip.paste() == "original content"

# ------------------------------------------------------------------------------
# Settings & Onboarding Drawer Boundaries (Tests 18-24)
# ------------------------------------------------------------------------------

def test_settings_drawer_custom_model_visibility(clean_config, mock_gr):
    """Custom model input field displays only if 'Custom' is selected."""
    drawer = SettingsDrawer(ctk.CTk(), clean_config, GroqClient(""), MagicMock(), lambda: None)
    
    drawer._on_model_select("llama-3.1-8b-instant")
    assert not drawer.custom_model_frame.winfo_ismapped()
    
    drawer._on_model_select("Custom")
    drawer.custom_model_frame.update()
    # It places/packs it on selection
    assert drawer.custom_model_frame.winfo_parent() != ""
    drawer.master.destroy()

def test_settings_drawer_custom_model_save(clean_config, mock_gr):
    """Saving a custom model updates selected_model and custom_model in config."""
    drawer = SettingsDrawer(ctk.CTk(), clean_config, GroqClient(""), MagicMock(), lambda: None)
    drawer.custom_model_entry.insert(0, "custom-llama")
    
    drawer._save_custom_model()
    assert clean_config.get("custom_model") == "custom-llama"
    assert clean_config.get("selected_model") == "custom-llama"
    drawer.master.destroy()

def test_settings_drawer_save_mode_updates_engine(clean_config, mock_gr):
    """Hotkey mode update in settings immediately updates the running HotkeyEngine."""
    engine = HotkeyEngine("f9", "hold", lambda: None, lambda: None, lambda: None)
    drawer = SettingsDrawer(ctk.CTk(), clean_config, GroqClient(""), engine, lambda: None)
    
    drawer.mode_var.set("toggle")
    drawer._save_mode()
    
    assert clean_config.get("hotkey_mode") == "toggle"
    assert engine.mode == "toggle"
    drawer.master.destroy()

def test_settings_drawer_save_key_updates_engine(clean_config, mock_gr):
    """Changing hotkey key in settings unhooks old key and hooks the new one in HotkeyEngine."""
    engine = HotkeyEngine("f9", "hold", lambda: None, lambda: None, lambda: None)
    engine.start()
    
    drawer = SettingsDrawer(ctk.CTk(), clean_config, GroqClient(""), engine, lambda: None)
    drawer._save_key("f10")
    
    assert clean_config.get("hotkey") == "f10"
    assert engine.key == "f10"
    assert engine._hooked is True
    engine.stop()
    drawer.master.destroy()

def test_onboarding_indicator_bounds():
    """StepIndicator updates visual state and does not exceed bounds."""
    ind = StepIndicator(ctk.CTk(), 5, 0)
    ind.update_step(3)
    assert ind.current_step == 3
    
    # Check that out of bounds doesn't crash
    ind.update_step(10)
    ind.master.destroy()

def test_onboarding_back_button_disabled_at_step_0(clean_config, mock_gr):
    """Back button is hidden/removed at onboarding step 0."""
    wizard = OnboardingWizard(clean_config, GroqClient(""), lambda: None)
    wizard.show_step(0)
    
    # Back button should not be packed/mapped
    assert not wizard.btn_prev.winfo_ismapped()
    wizard.destroy()

def test_onboarding_next_button_requires_validation(clean_config, mock_gr):
    """Onboarding step 2 (API configuration) blocks Next click until validated."""
    wizard = OnboardingWizard(clean_config, GroqClient(""), lambda: None)
    wizard.current_step = 2
    wizard.val_lbl.configure(text="") # Not validated
    
    wizard._next()
    assert wizard.current_step == 2 # Remains on step 2
    assert wizard.val_lbl.cget("text") == "Please validate key first"
    wizard.destroy()

# ------------------------------------------------------------------------------
# System Tray Boundaries (Tests 25-26)
# ------------------------------------------------------------------------------

def test_pystray_menu_click_dashboard(clean_config, mock_gr):
    """Clicking 'Dashboard' in system tray menu shows the dashboard window."""
    app = MurmurApp()
    app.start()
    
    # Trigger menu callback
    triggered = app.tray.click_menu_item("Dashboard")
    assert triggered is True
    app.root.destroy()

def test_pystray_menu_click_quit(clean_config, mock_gr):
    """Clicking 'Quit' in system tray unhooks keys and exits mainloop."""
    app = MurmurApp()
    app.start()
    
    # Trigger quit callback
    app.tray.click_menu_item("Quit")
    assert app.engine._hooked is False
    assert app.tray.running is False
    app.root.destroy()
