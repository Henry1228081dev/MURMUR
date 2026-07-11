import customtkinter as ctk
from . import theme
from .glass_widgets import IconButton, MonoLabel

class HistoryItem(ctk.CTkFrame):
    def __init__(self, parent, entry, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.entry = entry
        
        # Top row: Time + WPM
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(8, 4))
        
        time_str = entry.get("timestamp", "").split("T")[-1].replace("Z", "")
        wpm = entry.get("wpm", 0)
        
        MonoLabel(top, f"{time_str} · {wpm} WPM").pack(side="left")
        
        # Text Preview
        self.text_lbl = ctk.CTkLabel(
            self, 
            text=entry.get("refined_text", "")[:60] + "...",
            font=theme.FONT_SANS_SMALL,
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
            justify="left"
        )
        self.text_lbl.pack(fill="x")
        
        # Bottom row: Actions
        bot = ctk.CTkFrame(self, fg_color="transparent")
        bot.pack(fill="x", pady=(4, 8))
        
        self.view_raw = False
        self.toggle_btn = ctk.CTkButton(
            bot, text="[Raw]", width=40, height=20, 
            font=theme.FONT_MONO_SMALL, fg_color="transparent",
            text_color=theme.TEXT_SECONDARY, hover_color=theme.GLASS_HIGHLIGHT,
            command=self._toggle_view
        )
        self.toggle_btn.pack(side="left")
        
        self.copy_btn = IconButton(bot, "⧉", self._on_copy)
        self.copy_btn.pack(side="right")
        
        # Divider
        ctk.CTkFrame(self, height=1, fg_color=theme.GLASS_BORDER).pack(fill="x")
        
    def _toggle_view(self):
        self.view_raw = not self.view_raw
        if self.view_raw:
            self.toggle_btn.configure(text="[Clean]")
            text = self.entry.get("raw_text", "")
        else:
            self.toggle_btn.configure(text="[Raw]")
            text = self.entry.get("refined_text", "")
        self.text_lbl.configure(text=text[:60] + "...")
        
    def _on_copy(self):
        text = self.entry.get("raw_text", "") if self.view_raw else self.entry.get("refined_text", "")
        import pyperclip
        pyperclip.copy(text)

class HistoryPanel(ctk.CTkFrame):
    def __init__(self, parent, config, close_callback, **kwargs):
        super().__init__(
            parent, 
            fg_color=theme.GLASS_BG_DARK,
            border_color=theme.GLASS_BORDER,
            border_width=1,
            **kwargs
        )
        self.config = config
        self.close_callback = close_callback
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(header, text="History", font=theme.FONT_SANS).pack(side="left")
        IconButton(header, "✕", self.close_callback).pack(side="right")
        
        ctk.CTkFrame(self, height=1, fg_color=theme.GLASS_BORDER).pack(fill="x")
        
        # List
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
    def load_history(self):
        # Clear existing
        for child in self.scroll.winfo_children():
            child.destroy()
            
        history = self.config.get("history", [])
        if not history:
            MonoLabel(self.scroll, "No history yet").pack(pady=40)
            return
            
        for entry in history:
            HistoryItem(self.scroll, entry).pack(fill="x", pady=4)
