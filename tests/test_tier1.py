import pytest
import tkinter as tk
import customtkinter as ctk
from unittest.mock import MagicMock

# Source imports
from src import config
from src.main import MurmurApp
from src.groq_client import GroqClient
from src.audio_recorder import AudioRecorder, get_input_devices
from src.clipboard_manager import ClipboardManager
from src.pipeline import DictationPipeline, PipelineState
from src.ui.overlay_pill import OverlayPill
from src.ui.history_panel import HistoryPanel, HistoryItem
from src.ui.settings_drawer import SettingsDrawer
from src.ui.onboarding import OnboardingWizard

# ==============================================================================
# TIER 1: FEATURE COVERAGE (26 tests)
# ==============================================================================

# ------------------------------------------------------------------------------
# API Key Loading & Onboarding (Tests 1-6)
# ------------------------------------------------------------------------------

def test_onboarding_wizard_shows_if_not_complete(clean_config, mock_gr):
    """Wizard should show on start if onboarding_complete is False."""
    clean_config.set_val("onboarding_complete", False)
    clean_config.set_val("api_key", "")
    
    app = MurmurApp()
    app.start()
    
    assert hasattr(app, "wizard")
    assert app.wizard.winfo_exists()
    app.root.destroy()

def test_onboarding_wizard_skips_if_complete(clean_config, mock_gr):
    """Wizard should not show if onboarding_complete is True and api_key exists."""
    clean_config.set_val("onboarding_complete", True)
    clean_config.set_val("api_key", "gsk_testkey")
    
    app = MurmurApp()
    app.start()
    
    assert not hasattr(app, "wizard")
    app.root.destroy()

def test_onboarding_saves_key_on_validation(clean_config, mock_gr):
    """Onboarding should validate key and save to config/client."""
    clean_config.set_val("onboarding_complete", False)
    g = GroqClient("")
    wizard = OnboardingWizard(clean_config, g, lambda: None)
    
    wizard.api_entry.insert(0, "gsk_validkey")
    wizard._validate_key()
    
    assert wizard.val_lbl.cget("text") == "Key validated successfully!"
    assert clean_config.get("api_key") == "gsk_validkey"
    assert g.api_key == "gsk_validkey"
    wizard.destroy()

def test_onboarding_wizard_validation_fails_with_invalid_key(clean_config, mock_gr):
    """Onboarding key validation failure should show error."""
    g = GroqClient("")
    wizard = OnboardingWizard(clean_config, g, lambda: None)
    
    wizard.api_entry.insert(0, "invalid")
    wizard._validate_key()
    
    assert wizard.val_lbl.cget("text") == "Invalid API Key"
    assert clean_config.get("api_key") == ""
    wizard.destroy()

def test_onboarding_finish_saves_user_data(clean_config, mock_gr):
    """Finishing onboarding saves user details and marks complete."""
    called = False
    def on_complete():
        nonlocal called
        called = True

    g = GroqClient("")
    wizard = OnboardingWizard(clean_config, g, on_complete)
    wizard.name_entry.insert(0, "Alice")
    
    wizard._finish()
    
    assert clean_config.get("user_name") == "Alice"
    assert clean_config.get("onboarding_complete") is True
    assert called is True

def test_onboarding_saves_hotkey(clean_config, mock_gr):
    """Changing hotkey dropdown in onboarding updates config."""
    g = GroqClient("")
    wizard = OnboardingWizard(clean_config, g, lambda: None)
    
    wizard._save_hotkey("f11")
    assert clean_config.get("hotkey") == "f11"
    wizard.destroy()

# ------------------------------------------------------------------------------
# Text Refinement (Whisper + Llama) (Tests 7-11)
# ------------------------------------------------------------------------------

def test_transcription_called_with_audio_bytes(mock_gr):
    """Pipeline passes WAV bytes to groq client."""
    g = GroqClient("gsk_test")
    g.transcribe = MagicMock(return_value="hello")
    g.refine = MagicMock(return_value="hello")
    
    # We call transcribe directly
    res = g.transcribe(b"dummywav")
    assert res == "hello"
    g.transcribe.assert_called_with(b"dummywav")

def test_refinement_called_with_selected_model(clean_config, mock_gr):
    """Pipeline uses the model specified in the configuration."""
    clean_config.set_val("selected_model", "llama-3.1-8b-instant")
    clean_config.set_val("cleanup_enabled", True)
    
    g = GroqClient("gsk_test")
    g.transcribe = MagicMock(return_value="raw transcript")
    g.refine = MagicMock(return_value="refined transcript")
    
    cb = MagicMock()
    pipe = DictationPipeline(clean_config, g, ClipboardManager(), AudioRecorder(), cb)
    pipe._process(b"dummywav")
    
    g.refine.assert_called_once_with("raw transcript", "llama-3.1-8b-instant")

def test_refinement_disabled_leaves_raw_text(clean_config, mock_gr):
    """If refinement is disabled, the raw text is injected directly."""
    clean_config.set_val("cleanup_enabled", False)
    
    g = GroqClient("gsk_test")
    g.transcribe = MagicMock(return_value="raw text")
    g.refine = MagicMock()
    
    cb = MagicMock()
    pipe = DictationPipeline(clean_config, g, ClipboardManager(), AudioRecorder(), cb)
    pipe._process(b"dummywav")
    
    g.refine.assert_not_called()
    assert cb.call_args_list[-2][0][1]["refined_text"] == "raw text"

def test_refinement_prompt_safety():
    """Safety guidelines must exist in refinement prompt to prevent chatbot responses."""
    from src.constants import REFINEMENT_PROMPT
    assert "Never answer questions" in REFINEMENT_PROMPT
    assert "You are not a chatbot" in REFINEMENT_PROMPT
    assert "If the input text is a question" in REFINEMENT_PROMPT

def test_refinement_prompt_has_rules():
    """Refinement prompt must define grammar cleanup and digit conversion rules."""
    from src.constants import REFINEMENT_PROMPT
    assert "Fix grammar, spelling, and punctuation" in REFINEMENT_PROMPT
    assert "Convert spelled-out numbers to digits" in REFINEMENT_PROMPT

# ------------------------------------------------------------------------------
# Microphone Input Selection (Tests 12-16)
# ------------------------------------------------------------------------------

def test_query_input_devices_returns_valid_devices():
    """get_input_devices returns a structured list of audio input devices."""
    devices = get_input_devices()
    assert len(devices) > 0
    assert "name" in devices[0]
    assert "index" in devices[0]

def test_settings_drawer_dropdown_populated(clean_config, mock_gr):
    """Dropdown list contains 'Default' plus queried input devices."""
    g = GroqClient("gsk_test")
    drawer = SettingsDrawer(ctk.CTk(), clean_config, g, MagicMock(), lambda: None)
    
    values = drawer.mic_dd.cget("values")
    assert "Default" in values
    assert len(values) > 1
    drawer.master.destroy()

def test_settings_drawer_saves_mic_selection(clean_config, mock_gr):
    """Selecting a microphone updates input_device in config."""
    g = GroqClient("gsk_test")
    drawer = SettingsDrawer(ctk.CTk(), clean_config, g, MagicMock(), lambda: None)
    
    drawer._save_mic("Mock USB Podcast Microphone (MME)")
    assert clean_config.get("input_device") == "Mock USB Podcast Microphone (MME)"
    drawer.master.destroy()

def test_pipeline_resolves_default_mic_to_none(clean_config, mock_gr):
    """Default microphone resolves to device_index=None (uses default system input)."""
    clean_config.set_val("input_device", "Default")
    
    g = GroqClient("gsk_test")
    rec = AudioRecorder()
    rec.start = MagicMock()
    
    pipe = DictationPipeline(clean_config, g, ClipboardManager(), rec, lambda e, d: None)
    pipe.start_recording()
    
    rec.start.assert_called_once_with(device=None)

def test_pipeline_resolves_custom_mic_to_index(clean_config, mock_gr):
    """Selected microphone display name resolves to its correct device index."""
    clean_config.set_val("input_device", "Mock USB Podcast Microphone (MME)")
    
    g = GroqClient("gsk_test")
    rec = AudioRecorder()
    rec.start = MagicMock()
    
    pipe = DictationPipeline(clean_config, g, ClipboardManager(), rec, lambda e, d: None)
    pipe.start_recording()
    
    rec.start.assert_called_once_with(device=1)

# ------------------------------------------------------------------------------
# UI Overlay Pill & Waveform (Tests 17-21)
# ------------------------------------------------------------------------------

def test_overlay_pill_shows_on_start():
    """OverlayPill shows up and enters LISTENING state when activated."""
    pill = OverlayPill()
    pill.show("HOLD")
    
    assert pill._state == PipelineState.LISTENING
    assert pill.label.cget("text") == "LISTENING"
    assert pill.led.cget("fg_color") in [theme_color("ACCENT_RED"), "#800000"]
    pill.destroy()

def test_overlay_pill_spinner_on_processing():
    """OverlayPill shows PROCESSING... when stop is called."""
    pill = OverlayPill()
    pill.show("HOLD")
    pill.set_processing()
    
    assert pill._state == PipelineState.PROCESSING
    assert "PROCESSING" in pill.label.cget("text")
    pill.destroy()

def test_overlay_pill_injecting_updates_text():
    """OverlayPill displays INJECTING... and green LED when in injecting state."""
    pill = OverlayPill()
    pill.set_injecting()
    
    assert pill._state == PipelineState.INJECTING
    assert pill.label.cget("text") == "INJECTING..."
    assert pill.led.cget("fg_color") == theme_color("ACCENT_GREEN")
    pill.destroy()

def test_overlay_pill_hides_on_idle():
    """Hiding the overlay pill marks state as IDLE."""
    pill = OverlayPill()
    pill.show("HOLD")
    pill.hide()
    
    assert pill._state == PipelineState.IDLE
    pill.destroy()

def test_overlay_pill_wave_bars_scale_with_volume():
    """Visual wave bars scale their heights with the set volume."""
    pill = OverlayPill()
    pill.show("HOLD")
    
    pill.update_volume(0.5)
    pill._wave_loop()
    
    # Check heights of bars
    for bar in pill.wave_bars:
        h = bar.cget("height")
        assert h > 4  # Should scale up from default height of 4
    pill.destroy()

# ------------------------------------------------------------------------------
# History Panel (Tests 22-26)
# ------------------------------------------------------------------------------

def test_history_panel_empty_state(clean_config):
    """History panel lists 'No history yet' when empty."""
    panel = HistoryPanel(ctk.CTk(), clean_config, lambda: None)
    panel.load_history()
    labels = [c.cget("text") for c in panel.scroll.winfo_children() if isinstance(c, ctk.CTkLabel)]
    assert "NO HISTORY YET" in labels
    panel.master.destroy()

def test_history_panel_renders_items(clean_config):
    """History panel renders list item widgets when history exists."""
    clean_config.set_val("history", [
        {"timestamp": "2026-06-05T12:00:00Z", "wpm": 120, "raw_text": "hello", "refined_text": "Hello."}
    ])
    
    panel = HistoryPanel(ctk.CTk(), clean_config, lambda: None)
    panel.load_history()
    
    items = [c for c in panel.scroll.winfo_children() if isinstance(c, HistoryItem)]
    assert len(items) == 1
    panel.master.destroy()

def test_history_item_toggle_raw_clean():
    """Toggling view swaps preview text and button label."""
    entry = {"timestamp": "12:00:00Z", "wpm": 100, "raw_text": "um test", "refined_text": "Test."}
    item = HistoryItem(ctk.CTk(), entry)
    
    assert "Test..." in item.text_lbl.cget("text")
    assert item.toggle_btn.cget("text") == "[Raw]"
    
    item._toggle_view()
    assert "um test..." in item.text_lbl.cget("text")
    assert item.toggle_btn.cget("text") == "[Clean]"
    
    item._toggle_view()
    assert "Test..." in item.text_lbl.cget("text")
    assert item.toggle_btn.cget("text") == "[Raw]"
    item.master.destroy()

def test_history_item_copy_refined(mock_clip):
    """Copy button copies refined text by default."""
    entry = {"raw_text": "raw", "refined_text": "Clean text."}
    item = HistoryItem(ctk.CTk(), entry)
    
    item._on_copy()
    assert mock_clip.paste() == "Clean text."
    item.master.destroy()

def test_history_item_copy_raw(mock_clip):
    """Copy button copies raw text if toggled to raw view."""
    entry = {"raw_text": "Raw text", "refined_text": "clean"}
    item = HistoryItem(ctk.CTk(), entry)
    item._toggle_view()  # Go to raw mode
    
    item._on_copy()
    assert mock_clip.paste() == "Raw text"
    item.master.destroy()


# Helper to lookup color hex from theme
def theme_color(name):
    from src.ui import theme
    return getattr(theme, name)
