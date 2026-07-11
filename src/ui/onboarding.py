import customtkinter as ctk
import webbrowser
from . import theme
from .glass_widgets import GlassFrame, GlassButton, GlassEntry, IconButton
from .components import StepIndicator

class OnboardingWizard(ctk.CTkToplevel):
    def __init__(self, config, groq_client, on_complete):
        super().__init__()
        self.config = config
        self.groq_client = groq_client
        self.on_complete_callback = on_complete
        
        self.overrideredirect(True)
        self.geometry("600x500")
        self.wm_attributes("-topmost", True)
        
        # Center on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 600) // 2
        y = (self.winfo_screenheight() - 500) // 2
        self.geometry(f"+{x}+{y}")
        
        self.configure(fg_color=theme.GLASS_BG_DARK)
        
        # Draw border
        self.container = ctk.CTkFrame(
            self, 
            fg_color="transparent",
            border_color=theme.GLASS_BORDER, 
            border_width=1,
            corner_radius=theme.WINDOW_CORNER_RADIUS
        )
        self.container.pack(fill="both", expand=True)
        
        self.current_step = 0
        self.frames = []
        
        self._build_steps()
        self.show_step(0)

    def _build_steps(self):
        # Step 1: Welcome
        f1 = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(f1, text="M U R M U R", font=theme.FONT_SANS_LARGE).pack(pady=(60, 10))
        ctk.CTkLabel(f1, text="Ultra-lightweight voice dictation\npowered by Groq.", 
                     font=theme.FONT_SANS, text_color=theme.TEXT_SECONDARY).pack(pady=(0, 40))
        
        ctk.CTkLabel(f1, text="What should we call you?", font=theme.FONT_SANS).pack()
        self.name_entry = GlassEntry(f1, "Your name")
        self.name_entry.pack(pady=10, ipadx=20, ipady=5)
        
        self.frames.append(f1)
        
        # Step 2: Video
        f2 = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(f2, text="HOW IT WORKS", font=theme.FONT_MONO).pack(pady=(40, 20))
        
        vid_frame = GlassFrame(f2, width=300, height=150)
        vid_frame.pack_propagate(False)
        vid_frame.pack(pady=20)
        # Placeholder for video
        ctk.CTkLabel(vid_frame, text="▶ Hold F9\n▶ Speak\n▶ Release\n▶ Text appears", 
                     font=theme.FONT_SANS, justify="center").pack(expand=True)
                     
        ctk.CTkLabel(f2, text="Hold F9, speak naturally, release.\nYour words appear at your cursor,\ncleaned up and ready.",
                     font=theme.FONT_SANS, text_color=theme.TEXT_SECONDARY, justify="center").pack()
        self.frames.append(f2)
        
        # Step 3: API Key
        f3 = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(f3, text="CONNECT TO GROQ", font=theme.FONT_MONO).pack(pady=(40, 20))
        ctk.CTkLabel(f3, text="Murmur uses Groq's API for blazing-fast\nspeech-to-text. Get your free API key:",
                     font=theme.FONT_SANS, text_color=theme.TEXT_SECONDARY, justify="center").pack(pady=(0, 20))
                     
        GlassButton(f3, "🔗 Open Groq Console", lambda: webbrowser.open("https://console.groq.com/keys")).pack(pady=10)
        
        ctk.CTkLabel(f3, text="Paste your API key below:", font=theme.FONT_SANS).pack(pady=(20, 5))
        self.api_entry = GlassEntry(f3, "gsk_...", show="•")
        self.api_entry.pack(ipadx=40, ipady=5)
        
        self.val_btn = GlassButton(f3, "✓ Validate Key", self._validate_key)
        self.val_btn.pack(pady=10)
        self.val_lbl = ctk.CTkLabel(f3, text="", text_color=theme.ACCENT_GREEN)
        self.val_lbl.pack()
        self.frames.append(f3)
        
        # Step 4: Hotkey Configuration
        f4 = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(f4, text="CHOOSE YOUR HOTKEY", font=theme.FONT_MONO).pack(pady=(40, 20))
        ctk.CTkLabel(f4, text="By default, Murmur uses F9 to record.\nSelect your preferred key below:",
                     font=theme.FONT_SANS, text_color=theme.TEXT_SECONDARY, justify="center").pack(pady=(0, 20))
        
        from .glass_widgets import GlassDropdown
        self.hotkey_dd = GlassDropdown(f4, values=["f9", "f10", "f11", "f12", "ctrl+shift+space"], command=self._save_hotkey)
        self.hotkey_dd.set("f9")
        self.hotkey_dd.pack(pady=20)
        self.frames.append(f4)
        
        # Step 5: Ready
        f5 = ctk.CTkFrame(self.container, fg_color="transparent")
        self.ready_lbl = ctk.CTkLabel(f5, text="✓ You're all set!", font=theme.FONT_SANS_LARGE, text_color=theme.ACCENT_GREEN)
        self.ready_lbl.pack(pady=(60, 20))
        
        self.ready_desc = ctk.CTkLabel(f5, text="• Press F9 to start dictating\n• Release to submit\n• Text appears at your cursor",
                     font=theme.FONT_SANS, justify="left")
        self.ready_desc.pack(pady=20)
                     
        ctk.CTkLabel(f5, text="Murmur will live in your system tray.\nRight-click the icon for options.",
                     font=theme.FONT_SANS, text_color=theme.TEXT_SECONDARY).pack(pady=20)
        
        GlassButton(f5, "Launch Murmur 🚀", self._finish, fg_color=theme.ACCENT_GREEN, text_color="white").pack(pady=20, ipadx=20)
        self.frames.append(f5)
        
        # Bottom navigation
        self.nav = ctk.CTkFrame(self.container, fg_color="transparent")
        self.nav.pack(side="bottom", fill="x", padx=40, pady=40)
        
        self.btn_prev = GlassButton(self.nav, "← Back", self._prev, width=100)
        self.btn_prev.pack(side="left")
        
        self.btn_next = GlassButton(self.nav, "Continue →", self._next, width=100)
        self.btn_next.pack(side="right")
        
        self.indicator = StepIndicator(self.nav, 5, 0)
        self.indicator.pack(side="top")

    def _save_hotkey(self, val):
        self.config.set_val("hotkey", val)

    def show_step(self, i):
        for f in self.frames:
            f.pack_forget()
        self.frames[i].pack(fill="both", expand=True)
        self.indicator.update_step(i)
        
        if i == 0:
            self.btn_prev.pack_forget()
        else:
            self.btn_prev.pack(side="left")
            
        if i == len(self.frames) - 1:
            self.btn_next.pack_forget()
            self.nav.pack_forget()
            name = self.name_entry.get().strip() or "User"
            hk = self.config.get("hotkey", "f9").upper()
            self.ready_lbl.configure(text=f"✓ Hey {name}, you're all set!")
            self.ready_desc.configure(text=f"• Press {hk} to start dictating\n• Release to submit\n• Text appears at your cursor")
        else:
            self.nav.pack(side="bottom", fill="x", padx=40, pady=40)
            self.btn_next.pack(side="right")
            
    def _next(self):
        if self.current_step == 2:
            # Check validation on step 3 (index 2)
            if not self.val_lbl.cget("text") == "Key validated successfully!":
                self.val_lbl.configure(text="Please validate key first", text_color=theme.ACCENT_RED)
                return
                
        if self.current_step < len(self.frames) - 1:
            self.current_step += 1
            self.show_step(self.current_step)

    def _prev(self):
        if self.current_step > 0:
            self.current_step -= 1
            self.show_step(self.current_step)
            
    def _validate_key(self):
        self.val_btn.configure(state="disabled", text="Validating...")
        self.update_idletasks()
        
        key = self.api_entry.get().strip()
        self.groq_client.set_api_key(key)

        if self.groq_client.validate_key():
            self.val_lbl.configure(text="Key validated successfully!", text_color=theme.ACCENT_GREEN)
            self.config.set_val("api_key", key)
        else:
            self.val_lbl.configure(text="Invalid API Key", text_color=theme.ACCENT_RED)
            
        self.val_btn.configure(state="normal", text="✓ Validate Key")

    def _finish(self):
        name = self.name_entry.get().strip() or "User"
        self.config.set_val("user_name", name)
        self.config.set_val("onboarding_complete", True)
        self.destroy()
        self.on_complete_callback()
