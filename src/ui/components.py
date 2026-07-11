import customtkinter as ctk
import time
from . import theme
from .glass_widgets import IconButton

class StepIndicator(ctk.CTkFrame):
    def __init__(self, parent, total, current, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.total = total
        self.current_step = current
        self.dots = []
        for i in range(total):
            color = theme.TEXT_PRIMARY if i == current else theme.TEXT_SECONDARY
            dot = ctk.CTkFrame(self, width=8, height=8, corner_radius=4, fg_color=color)
            dot.pack(side="left", padx=4)
            self.dots.append(dot)
            
    def update_step(self, current):
        if current < 0:
            current = 0
        elif current >= self.total:
            current = self.total - 1
            
        self.current_step = current
        for i, dot in enumerate(self.dots):
            color = theme.TEXT_PRIMARY if i == current else theme.TEXT_SECONDARY
            dot.configure(fg_color=color)

class CopyButton(IconButton):
    def __init__(self, parent, get_text_fn, **kwargs):
        super().__init__(parent, text="⧉", command=self._on_copy, **kwargs)
        self.get_text_fn = get_text_fn
        self._original_text = "⧉"
        
    def _on_copy(self):
        text = self.get_text_fn()
        if text:
            import pyperclip
            pyperclip.copy(text)
            self.configure(text="✓")
            self.after(1500, lambda: self.configure(text=self._original_text))

class PillDivider(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, height=1, fg_color=theme.GLASS_BORDER, **kwargs)
