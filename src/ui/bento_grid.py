import customtkinter as ctk
from . import theme
from .glass_widgets import GlassFrame, MonoLabel, ValueLabel

class BentoCard(GlassFrame):
    def __init__(self, parent, label, value, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.pack_propagate(False)
        
        self.lbl = MonoLabel(self, label)
        self.lbl.pack(anchor="w", padx=theme.CARD_PADDING, pady=(theme.CARD_PADDING, 4))
        
        self.val = ValueLabel(self, value)
        self.val.pack(anchor="w", padx=theme.CARD_PADDING, pady=(0, theme.CARD_PADDING))
        
        # Hover effect
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        for child in self.winfo_children():
            child.bind("<Enter>", self._on_enter)
            child.bind("<Leave>", self._on_leave)
            
    def _on_enter(self, e):
        self.configure(fg_color=theme.GLASS_HIGHLIGHT)
        
    def _on_leave(self, e):
        self.configure(fg_color=theme.GLASS_BG_LIGHT)
        
    def update_value(self, new_val):
        self.val.configure(text=str(new_val))

class BentoGrid(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        self.columnconfigure((0, 1, 2), weight=1, uniform="bento")
        
        self.speed_card = BentoCard(self, "Speed", "-- WPM", height=90)
        self.speed_card.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        
        self.latency_card = BentoCard(self, "Pipeline Latency", "-- ms", height=90)
        self.latency_card.grid(row=0, column=1, padx=(8, 8), sticky="ew")
        
        self.model_card = BentoCard(self, "Active Model", "--", height=90)
        self.model_card.grid(row=0, column=2, padx=(8, 0), sticky="ew")

    def update_telemetrics(self, wpm, latency_ms, model):
        self.speed_card.update_value(f"{wpm} WPM")
        self.latency_card.update_value(f"{latency_ms}ms")
        
        # Shorten model name if needed
        model_display = model.replace("llama-", "").replace("-instant", "")
        if len(model_display) > 12:
            model_display = model_display[:10] + ".."
        self.model_card.update_value(model_display)
