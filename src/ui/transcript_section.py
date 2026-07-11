import customtkinter as ctk
from . import theme
from .glass_widgets import SectionLabel, CopyButton

class TranscriptSection(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        # Header
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", pady=(0, 16))
        
        self.label = SectionLabel(self.header, "Latest Output")
        self.label.pack(side="left")
        
        self.copy_btn = CopyButton(self.header, self._get_text)
        self.copy_btn.pack(side="right")
        
        # Textbox
        self.textbox = ctk.CTkTextbox(
            self, 
            height=120,
            font=theme.FONT_SANS_LARGE,
            fg_color="transparent",
            text_color=theme.TEXT_PRIMARY,
            wrap="word",
            activate_scrollbars=False,
            state="disabled"
        )
        self.textbox.pack(fill="x")
        self.textbox.tag_config("dim", foreground=theme.TEXT_SECONDARY)
        
        self.clear()

    def _get_text(self):
        return self.textbox.get("1.0", "end-1c")

    def set_text(self, text: str):
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        
        if not text:
            self.textbox.insert("1.0", "Ready.", "dim")
        else:
            # Dim text after ~80 chars for styling
            if len(text) > 80:
                self.textbox.insert("1.0", text[:80])
                self.textbox.insert("end", text[80:], "dim")
            else:
                self.textbox.insert("1.0", text)
                
        self.textbox.configure(state="disabled")

    def clear(self):
        self.set_text("")
