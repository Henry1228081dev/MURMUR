import customtkinter as ctk
import tkinter as tk
from ..constants import HotkeyMode, PipelineState
from . import theme

class OverlayPill(ctk.CTkToplevel):
    def __init__(self):
        super().__init__()
        
        self.overrideredirect(True)
        self.wm_attributes("-topmost", True)
        
        # Transparent background trick for rounded corners
        if tk.TkVersion >= 8.6:
            self.wm_attributes("-transparentcolor", "#000001")
            self.configure(fg_color="#000001")
            
        self.geometry(f"280x{theme.PILL_HEIGHT}+0+0")
        
        # Main Pill Container (uses native CTk rounded corners)
        self.container = ctk.CTkFrame(
            self, 
            height=theme.PILL_HEIGHT,
            fg_color=theme.GLASS_BG_DARK,
            border_color=theme.GLASS_BORDER,
            border_width=1,
            corner_radius=theme.PILL_HEIGHT // 2
        )
        self.container.pack(fill="both", expand=True, padx=1, pady=1)
        self.container.pack_propagate(False)
        
        # Layout inside the pill
        self.inner = ctk.CTkFrame(self.container, fg_color="transparent")
        self.inner.place(relx=0.5, rely=0.5, anchor="center")
        
        # LED indicator
        self.led = ctk.CTkFrame(self.inner, width=8, height=8, corner_radius=4, fg_color=theme.ACCENT_RED)
        self.led.pack(side="left", padx=(0, 12))
        
        # Waveform container
        self.wave_frame = ctk.CTkFrame(self.inner, fg_color="transparent", height=16)
        self.wave_frame.pack(side="left", padx=(0, 12))
        
        self.wave_bars = []
        for i in range(5):
            bar = ctk.CTkFrame(self.wave_frame, width=3, height=4, corner_radius=1, fg_color=theme.TEXT_PRIMARY)
            bar.pack(side="left", padx=1)
            self.wave_bars.append(bar)
            
        # Text label
        self.label = ctk.CTkLabel(
            self.inner, 
            text="LISTENING", 
            font=theme.FONT_MONO_SMALL, 
            text_color=theme.TEXT_SECONDARY
        )
        self.label.pack(side="left")
        
        # Animations state
        self._target_y = 0
        self._current_y = 0
        self._state = PipelineState.IDLE
        self._volume = 0.0
        self._spinner_idx = 0
        self._spinner_chars = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self._led_on = True
        
        self._after_ids = {}
        
        self.withdraw()

    def _cancel_after(self, name):
        if name in self._after_ids:
            self.after_cancel(self._after_ids[name])
            del self._after_ids[name]

    def show(self, mode_val: str):
        self._cancel_after("animate_out")
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x = (screen_width - 280) // 2
        self._target_y = screen_height - 120 # Near taskbar
        
        if self._state == PipelineState.IDLE:
            self._current_y = self._target_y + 20
            self.geometry(f"+{x}+{self._current_y}")
            self.wm_attributes("-alpha", 0.0)
            
        self.deiconify()
        
        self._state = PipelineState.LISTENING
        self.label.configure(text="LISTENING")
        self.led.configure(fg_color=theme.ACCENT_RED)
        
        self._animate_in()
        self._pulse_loop()
        self._wave_loop()

    def hide(self):
        if self._state == PipelineState.IDLE:
            return
        self._state = PipelineState.IDLE
        self._cancel_after("animate_in")
        self._cancel_after("pulse")
        self._cancel_after("wave")
        self._cancel_after("spinner")
        self._animate_out()

    def _animate_in(self):
        if self._state == PipelineState.IDLE: return
        self._cancel_after("animate_in")
        
        dy = (self._target_y - self._current_y) * 0.3
        self._current_y += dy
        
        try:
            alpha = float(self.attributes("-alpha"))
            if alpha < 0.95:
                self.attributes("-alpha", min(0.95, alpha + 0.15))
                
            self.geometry(f"+{self.winfo_x()}+{int(self._current_y)}")
            
            if abs(self._target_y - self._current_y) > 1 or alpha < 0.95:
                self._after_ids["animate_in"] = self.after(20, self._animate_in)
        except Exception:
            pass

    def _animate_out(self):
        self._cancel_after("animate_out")
        try:
            alpha = float(self.attributes("-alpha"))
            self._current_y += 3
            self.geometry(f"+{self.winfo_x()}+{int(self._current_y)}")
            
            if alpha > 0:
                self.attributes("-alpha", max(0.0, alpha - 0.2))
                self._after_ids["animate_out"] = self.after(20, self._animate_out)
            else:
                self.withdraw()
        except Exception:
            self.withdraw()

    def _pulse_loop(self):
        if self._state != PipelineState.LISTENING:
            return
        self._cancel_after("pulse")
            
        self._led_on = not self._led_on
        color = theme.ACCENT_RED if self._led_on else "#800000"
        self.led.configure(fg_color=color)
        
        self._after_ids["pulse"] = self.after(600, self._pulse_loop)

    def _wave_loop(self):
        if self._state != PipelineState.LISTENING:
            return
        self._cancel_after("wave")
            
        for bar in self.wave_bars:
            height = max(4, min(16, int((self._volume * 14) + 4)))
            bar.configure(height=height)
            
        self._after_ids["wave"] = self.after(100, self._wave_loop)

    def update_volume(self, level: float):
        self._volume = level

    def set_processing(self):
        self._state = PipelineState.PROCESSING
        self._cancel_after("pulse")
        self._cancel_after("wave")
        
        self.label.configure(text="PROCESSING...")
        self.led.configure(fg_color=theme.TEXT_SECONDARY)
        
        for bar in self.wave_bars:
            bar.configure(height=4)
            
        self._spinner_loop()

    def _spinner_loop(self):
        if self._state != PipelineState.PROCESSING:
            return
        self._cancel_after("spinner")
            
        char = self._spinner_chars[self._spinner_idx]
        self.label.configure(text=f"PROCESSING {char}")
        self._spinner_idx = (self._spinner_idx + 1) % len(self._spinner_chars)
        
        self._after_ids["spinner"] = self.after(100, self._spinner_loop)

    def set_error(self, message: str):
        self._state = PipelineState.ERROR
        self._cancel_after("spinner")
        self.label.configure(text="ERROR")
        self.led.configure(fg_color=theme.ACCENT_RED)
        
    def set_injecting(self):
        self._state = PipelineState.INJECTING
        self._cancel_after("spinner")
        self.label.configure(text="INJECTING...")
        self.led.configure(fg_color=theme.ACCENT_GREEN)
        for bar in self.wave_bars:
            bar.configure(height=4)
