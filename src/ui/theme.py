# === COLOR TOKENS (mapped from CSS :root) ===
GLASS_BG_DARK = "#030303"           
GLASS_BG_DARK_ALPHA = 1.0          
GLASS_BG_LIGHT = "#000000"          
GLASS_BORDER = "#1A1A1E"            
GLASS_HIGHLIGHT = "#262629"         
TEXT_PRIMARY = "#F7F6F3"
TEXT_SECONDARY = "#7D7C79"          
ACCENT_RED = "#FF3B30"              
ACCENT_GREEN = "#34C759"            

# === TYPOGRAPHY ===
FONT_SANS = ("Geist", 14)           
FONT_SANS_SMALL = ("Geist", 11)
FONT_SANS_LARGE = ("Geist", 28)     
FONT_MONO = ("Geist Mono", 11)      
FONT_MONO_SMALL = ("Geist Mono", 9) 
FONT_MONO_VALUE = ("Geist Mono", 20) 

# === GEOMETRY ===
WINDOW_WIDTH = 720                   
WINDOW_CORNER_RADIUS = 16           
CARD_CORNER_RADIUS = 12             
PILL_HEIGHT = 36                     
PILL_BORDER_RADIUS = 9999           
TITLEBAR_HEIGHT = 44                
CONTENT_PADDING = 40                
SECTION_GAP = 48                    
CARD_GAP = 16                      
CARD_PADDING = 20                  

# === ANIMATION TIMING ===
SLIDE_UP_DURATION_MS = 600          
WINDOW_OPEN_DURATION_MS = 500       
PULSE_INTERVAL_MS = 1500            
WAVEFORM_UPDATE_MS = 120            

def hex_to_rgb(hex_color: str) -> tuple:
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
