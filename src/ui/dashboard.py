import customtkinter as ctk
from . import theme
from .win32_blur import apply_acrylic_blur
from .transcript_section import TranscriptSection
from .bento_grid import BentoGrid
from .history_panel import HistoryPanel
from .settings_drawer import SettingsDrawer
from .glass_widgets import IconButton

class Dashboard(ctk.CTkToplevel):
    def __init__(self, config, groq_client, engine):
        super().__init__()
        self.config = config
        self.groq_client = groq_client
        self.engine = engine
        
        self.title("Murmur")
        self.geometry(f"{theme.WINDOW_WIDTH}x560")
        
        # We will keep normal window chrome for now for simplicity, but hide titlebar if acrylic works
        # If we use overrideredirect(True), it loses taskbar icon.
        # But PRD asks for exact HTML look. We'll use overrideredirect.
        self.overrideredirect(True)
        
        if not apply_acrylic_blur(self):
            self.configure(fg_color=theme.GLASS_BG_DARK)
        else:
            self.configure(fg_color=theme.GLASS_BG_DARK) # We still need some dark base
            self.wm_attributes("-alpha", theme.GLASS_BG_DARK_ALPHA)
            
        # Draw border + bg
        self.container = ctk.CTkFrame(
            self,
            fg_color="transparent",
            border_color=theme.GLASS_BORDER,
            border_width=1,
            corner_radius=theme.WINDOW_CORNER_RADIUS
        )
        self.container.pack(fill="both", expand=True)
        
        self._build_titlebar()
        
        # Content padding
        self.content = ctk.CTkFrame(self.container, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=theme.CONTENT_PADDING, pady=theme.CONTENT_PADDING)
        
        self.transcript = TranscriptSection(self.content)
        self.transcript.pack(fill="x", pady=(0, theme.SECTION_GAP))
        
        self.bento = BentoGrid(self.content)
        self.bento.pack(fill="x")
        
        # Bottom buttons
        bot = ctk.CTkFrame(self.content, fg_color="transparent")
        bot.pack(fill="x", side="bottom")
        
        ctk.CTkButton(bot, text="☰ History", command=self.toggle_history, 
                      fg_color="transparent", text_color=theme.TEXT_SECONDARY, 
                      hover_color=theme.GLASS_HIGHLIGHT).pack(side="left")
                      
        ctk.CTkButton(bot, text="⚙ Settings", command=self.toggle_settings, 
                      fg_color="transparent", text_color=theme.TEXT_SECONDARY, 
                      hover_color=theme.GLASS_HIGHLIGHT).pack(side="right")
                      
        # Overlays
        self.history_panel = HistoryPanel(self.container, self.config, self.toggle_history)
        self.settings_drawer = SettingsDrawer(self.container, self.config, self.groq_client, self.engine, self.toggle_settings)
        
        # Load initial history
        history = self.config.get("history", [])
        if history:
            latest = history[0]
            self.update_ui_from_result(latest)
            
        self.withdraw()

    def _build_titlebar(self):
        self.titlebar = ctk.CTkFrame(self.container, height=theme.TITLEBAR_HEIGHT, fg_color="transparent")
        self.titlebar.pack(fill="x")
        self.titlebar.pack_propagate(False)
        
        ctk.CTkFrame(self.titlebar, height=1, fg_color=theme.GLASS_BORDER).pack(side="bottom", fill="x")
        
        # Dots
        dots = ctk.CTkFrame(self.titlebar, fg_color="transparent", width=60)
        dots.pack(side="left", padx=20)
        
        btn_close = ctk.CTkFrame(dots, width=12, height=12, corner_radius=6, fg_color=theme.GLASS_HIGHLIGHT, cursor="hand2")
        btn_close.pack(side="left", padx=(0, 8))
        btn_close.bind("<Button-1>", lambda e: self.hide_to_tray())
        
        ctk.CTkFrame(dots, width=12, height=12, corner_radius=6, fg_color=theme.GLASS_BORDER).pack(side="left", padx=(0, 8))
        ctk.CTkFrame(dots, width=12, height=12, corner_radius=6, fg_color=theme.GLASS_BORDER).pack(side="left")
        
        # Title
        ctk.CTkLabel(self.titlebar, text="Murmur Settings", font=theme.FONT_SANS_SMALL, text_color=theme.TEXT_SECONDARY).pack(side="left", expand=True)
        
        # Spacer
        ctk.CTkFrame(self.titlebar, fg_color="transparent", width=60).pack(side="right", padx=20)
        
        # Drag handling
        self.titlebar.bind("<Button-1>", self._start_drag)
        self.titlebar.bind("<B1-Motion>", self._do_drag)
        for child in self.titlebar.winfo_children():
            child.bind("<Button-1>", self._start_drag)
            child.bind("<B1-Motion>", self._do_drag)
            
    def _start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _do_drag(self, event):
        x = self.winfo_pointerx() - self._drag_x
        y = self.winfo_pointery() - self._drag_y
        self.geometry(f"+{x}+{y}")

    def update_ui_from_result(self, entry: dict):
        self.transcript.set_text(entry.get("refined_text", ""))
        self.bento.update_telemetrics(
            entry.get("wpm", 0),
            entry.get("latency_ms", 0),
            entry.get("model", "")
        )
        if self.history_panel.winfo_ismapped():
            self.history_panel.load_history()

    def toggle_history(self):
        if self.history_panel.winfo_ismapped():
            self.history_panel.place_forget()
        else:
            self.history_panel.load_history()
            self.history_panel.place(relx=0, rely=0, relwidth=0.4, relheight=1.0)
            self.history_panel.lift()
            
    def toggle_settings(self):
        if self.settings_drawer.winfo_ismapped():
            self.settings_drawer.place_forget()
        else:
            self.settings_drawer.place(relx=0, rely=0.3, relwidth=1.0, relheight=0.7)
            self.settings_drawer.lift()

    def show_with_animation(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - theme.WINDOW_WIDTH) // 2
        y = (self.winfo_screenheight() - 560) // 2
        self.geometry(f"+{x}+{y}")
        self.deiconify()
        self.lift()
        self.focus_force()

    def hide_to_tray(self):
        self.withdraw()
