import customtkinter as ctk
import webbrowser
from . import theme
from .glass_widgets import GlassFrame, GlassButton, GlassToggle, GlassDropdown, GlassEntry, IconButton, MonoLabel
from ..constants import HotkeyMode, DEFAULT_MODELS

class SettingsDrawer(ctk.CTkFrame):
    def __init__(self, parent, config, groq_client, engine, close_callback, **kwargs):
        super().__init__(
            parent,
            fg_color=theme.GLASS_BG_DARK,
            border_color=theme.GLASS_BORDER,
            border_width=1,
            **kwargs
        )
        self.config = config
        self.groq_client = groq_client
        self.engine = engine
        self.close_callback = close_callback
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(header, text="Settings", font=theme.FONT_SANS).pack(side="left")
        IconButton(header, "✕", self.close_callback).pack(side="right")
        ctk.CTkFrame(self, height=1, fg_color=theme.GLASS_BORDER).pack(fill="x")
        
        content = ctk.CTkScrollableFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Hotkey
        MonoLabel(content, "HOTKEY").pack(anchor="w", pady=(0, 8))
        hk_frame = ctk.CTkFrame(content, fg_color="transparent")
        hk_frame.pack(fill="x", pady=(0, 24))
        
        self.mode_var = ctk.StringVar(value=self.config.get("hotkey_mode", HotkeyMode.HOLD.value))
        ctk.CTkRadioButton(hk_frame, text="Hold to Talk", variable=self.mode_var, value=HotkeyMode.HOLD.value, 
                           command=self._save_mode, font=theme.FONT_SANS).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(hk_frame, text="Toggle", variable=self.mode_var, value=HotkeyMode.TOGGLE.value, 
                           command=self._save_mode, font=theme.FONT_SANS).pack(side="left")
        
        ctk.CTkLabel(hk_frame, text="Key:", font=theme.FONT_SANS).pack(side="left", padx=(40, 10))
        self.key_dd = GlassDropdown(hk_frame, values=["f9", "f10", "f11", "f12", "ctrl+shift+space"], command=self._save_key)
        self.key_dd.set(self.config.get("hotkey", "f9"))
        self.key_dd.pack(side="left")
        
        # Microphone Input
        MonoLabel(content, "MICROPHONE INPUT").pack(anchor="w", pady=(0, 8))
        from ..audio_recorder import get_input_devices
        devices = get_input_devices()
        device_names = ["Default"] + [d['name'] for d in devices]
        
        self.mic_dd = GlassDropdown(content, values=device_names, command=self._save_mic)
        current_mic = self.config.get("input_device", "Default")
        if current_mic in device_names:
            self.mic_dd.set(current_mic)
        else:
            self.mic_dd.set("Default")
        self.mic_dd.pack(anchor="w", pady=(0, 24))
        
        # Cleanup
        MonoLabel(content, "CLEANUP").pack(anchor="w", pady=(0, 8))
        self.cleanup_sw = GlassToggle(content, "LLM Refinement", self._save_cleanup)
        if self.config.get("cleanup_enabled", True):
            self.cleanup_sw.select()
        self.cleanup_sw.pack(anchor="w", pady=(0, 24))
        
        # API
        MonoLabel(content, "API CONFIGURATION").pack(anchor="w", pady=(0, 8))
        api_f = ctk.CTkFrame(content, fg_color="transparent")
        api_f.pack(fill="x", pady=(0, 8))
        self.api_entry = GlassEntry(api_f, "gsk_...", show="•")
        self.api_entry.insert(0, self.config.get("api_key", ""))
        self.api_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        GlassButton(api_f, "Save", self._save_api).pack(side="left")
        
        GlassButton(content, "🔗 Open Groq Console", lambda: webbrowser.open("https://console.groq.com/keys")).pack(anchor="w", pady=(0, 24))
        
        # Models
        MonoLabel(content, "MODEL SELECTION").pack(anchor="w", pady=(0, 8))
        self.model_dd = GlassDropdown(content, values=DEFAULT_MODELS + ["Custom"], command=self._on_model_select)
        
        current_model = self.config.get("selected_model", DEFAULT_MODELS[0])
        if current_model not in DEFAULT_MODELS:
            self.model_dd.set("Custom")
        else:
            self.model_dd.set(current_model)
        self.model_dd.pack(anchor="w", pady=(0, 8))
        
        self.custom_model_frame = ctk.CTkFrame(content, fg_color="transparent")
        ctk.CTkLabel(self.custom_model_frame, text="Custom Model ID:", font=theme.FONT_SANS).pack(side="left", padx=(0, 10))
        self.custom_model_entry = GlassEntry(self.custom_model_frame)
        self.custom_model_entry.insert(0, self.config.get("custom_model", ""))
        self.custom_model_entry.pack(side="left")
        GlassButton(self.custom_model_frame, "Save", self._save_custom_model).pack(side="left", padx=(10, 0))
        
        if self.model_dd.get() == "Custom":
            self.custom_model_frame.pack(fill="x")
            
    def _save_mode(self):
        val = self.mode_var.get()
        self.config.set_val("hotkey_mode", val)
        self.engine.update_mode(val)
        
    def _save_key(self, val):
        self.config.set_val("hotkey", val)
        self.engine.update_key(val)
        
    def _save_cleanup(self):
        self.config.set_val("cleanup_enabled", bool(self.cleanup_sw.get()))
        
    def _save_api(self):
        key = self.api_entry.get().strip()
        self.config.set_val("api_key", key)
        self.groq_client.set_api_key(key)

    def _save_mic(self, val):
        self.config.set_val("input_device", val)
        
    def _on_model_select(self, val):
        if val == "Custom":
            self.custom_model_frame.pack(fill="x")
        else:
            self.custom_model_frame.pack_forget()
            self.config.set_val("selected_model", val)
            
    def _save_custom_model(self):
        val = self.custom_model_entry.get().strip()
        self.config.set_val("custom_model", val)
        self.config.set_val("selected_model", val)
