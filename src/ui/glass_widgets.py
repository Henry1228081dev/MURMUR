import customtkinter as ctk
import webbrowser
from . import theme

class GlassFrame(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            fg_color=theme.GLASS_BG_LIGHT,
            border_color=theme.GLASS_BORDER,
            border_width=1,
            corner_radius=theme.CARD_CORNER_RADIUS,
            **kwargs
        )

class GlassButton(ctk.CTkButton):
    def __init__(self, parent, text, command, **kwargs):
        # Allow overriding defaults
        fg_color = kwargs.pop("fg_color", theme.GLASS_BG_LIGHT)
        text_color = kwargs.pop("text_color", theme.TEXT_PRIMARY)
        hover_color = kwargs.pop("hover_color", theme.GLASS_HIGHLIGHT)
        
        super().__init__(
            parent,
            text=text,
            command=command,
            font=theme.FONT_SANS,
            fg_color=fg_color,
            border_color=theme.GLASS_BORDER,
            border_width=1,
            text_color=text_color,
            hover_color=hover_color,
            corner_radius=theme.CARD_CORNER_RADIUS,
            **kwargs
        )

class MonoLabel(ctk.CTkLabel):
    def __init__(self, parent, text, **kwargs):
        super().__init__(
            parent,
            text=text.upper(),
            font=theme.FONT_MONO_SMALL,
            text_color=theme.TEXT_SECONDARY,
            **kwargs
        )

class ValueLabel(ctk.CTkLabel):
    def __init__(self, parent, text, **kwargs):
        super().__init__(
            parent,
            text=text,
            font=theme.FONT_MONO_VALUE,
            text_color=theme.TEXT_PRIMARY,
            **kwargs
        )

class SectionLabel(ctk.CTkFrame):
    def __init__(self, parent, text, dot_color=theme.ACCENT_GREEN, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        # Dot
        self.dot = ctk.CTkFrame(self, width=6, height=6, corner_radius=3, fg_color=dot_color)
        self.dot.pack(side="left", padx=(0, 8))
        
        # Text
        self.label = MonoLabel(self, text)
        self.label.pack(side="left")

class GlassToggle(ctk.CTkSwitch):
    def __init__(self, parent, text, command, **kwargs):
        super().__init__(
            parent,
            text=text,
            command=command,
            font=theme.FONT_SANS,
            text_color=theme.TEXT_PRIMARY,
            button_color=theme.TEXT_PRIMARY,
            button_hover_color=theme.TEXT_SECONDARY,
            progress_color=theme.ACCENT_GREEN,
            **kwargs
        )

class GlassEntry(ctk.CTkEntry):
    def __init__(self, parent, placeholder="", **kwargs):
        super().__init__(
            parent,
            placeholder_text=placeholder,
            font=theme.FONT_SANS,
            fg_color=theme.GLASS_BG_LIGHT,
            border_color=theme.GLASS_BORDER,
            text_color=theme.TEXT_PRIMARY,
            placeholder_text_color=theme.TEXT_SECONDARY,
            corner_radius=theme.CARD_CORNER_RADIUS,
            **kwargs
        )

class GlassDropdown(ctk.CTkOptionMenu):
    def __init__(self, parent, values, command, **kwargs):
        super().__init__(
            parent,
            values=values,
            command=command,
            font=theme.FONT_SANS,
            fg_color=theme.GLASS_BG_LIGHT,
            button_color=theme.GLASS_BG_LIGHT,
            button_hover_color=theme.GLASS_HIGHLIGHT,
            dropdown_fg_color=theme.GLASS_BG_DARK,
            dropdown_hover_color=theme.GLASS_HIGHLIGHT,
            text_color=theme.TEXT_PRIMARY,
            **kwargs
        )

class IconButton(ctk.CTkButton):
    def __init__(self, parent, text, command, **kwargs):
        super().__init__(
            parent,
            text=text,
            command=command,
            width=24,
            height=24,
            font=("Segoe UI", 14),
            fg_color="transparent",
            hover_color=theme.GLASS_HIGHLIGHT,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=4,
            **kwargs
        )

class LinkButton(ctk.CTkButton):
    def __init__(self, parent, text, url, **kwargs):
        super().__init__(
            parent,
            text=text,
            command=lambda: webbrowser.open(url),
            font=theme.FONT_SANS,
            fg_color="transparent",
            hover_color="transparent",
            text_color=theme.TEXT_SECONDARY,
            cursor="hand2",
            **kwargs
        )
        self.bind("<Enter>", lambda e: self.configure(text_color=theme.TEXT_PRIMARY))
        self.bind("<Leave>", lambda e: self.configure(text_color=theme.TEXT_SECONDARY))

class CopyButton(IconButton):
    def __init__(self, parent, get_text_func, **kwargs):
        super().__init__(parent, "⧉", self._copy, **kwargs)
        self.get_text_func = get_text_func
        
    def _copy(self):
        import pyperclip
        pyperclip.copy(self.get_text_func())
        self.configure(text="✓")
        self.after(2000, lambda: self.configure(text="⧉"))
