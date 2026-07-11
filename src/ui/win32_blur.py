import ctypes
import sys
import platform

# Windows 11 DWM backdrop types
DWMWA_SYSTEMBACKDROP_TYPE = 38
DWMSBT_AUTO = 0
DWMSBT_NONE = 1
DWMSBT_MAINWINDOW = 2      # Mica
DWMSBT_TRANSIENTWINDOW = 3 # Acrylic

# Windows 10 SetWindowCompositionAttribute undocumented API
class ACCENTPOLICY(ctypes.Structure):
    _fields_ = [
        ("AccentState", ctypes.c_uint),
        ("AccentFlags", ctypes.c_uint),
        ("GradientColor", ctypes.c_uint),
        ("AnimationId", ctypes.c_uint)
    ]

class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
    _fields_ = [
        ("Attribute", ctypes.c_int),
        ("Data", ctypes.POINTER(ctypes.c_int)),
        ("SizeOfData", ctypes.c_size_t)
    ]

def is_windows():
    return sys.platform == "win32"

def get_build():
    if not is_windows():
        return 0
    return int(platform.version().split('.')[2])

def is_windows_11():
    return is_windows() and get_build() >= 22000

def is_windows_10_with_acrylic():
    build = get_build()
    return is_windows() and build >= 17134 and build < 22000

def get_hwnd(window):
    try:
        # For CTk/Tkinter windows, this gets the window handle
        window.update_idletasks()
        if hasattr(window, "wm_frame"):
            # This is the wrapper frame that holds the actual window chrome
            return int(window.wm_frame(), 16)
        return window.winfo_id()
    except Exception:
        return None

def apply_acrylic_blur(window) -> bool:
    """Apply acrylic blur to a tkinter window. Returns True if successful."""
    if not is_windows():
        return False
    
    hwnd = get_hwnd(window)
    if not hwnd:
        return False
        
    if is_windows_11():
        return _apply_dwm_backdrop(hwnd, DWMSBT_TRANSIENTWINDOW)
    elif is_windows_10_with_acrylic():
        return _apply_swca_acrylic(hwnd)
    return False

def apply_mica(window) -> bool:
    """Apply mica blur (Windows 11 only). Returns True if successful."""
    if not is_windows_11():
        return False
    hwnd = get_hwnd(window)
    if not hwnd:
        return False
    return _apply_dwm_backdrop(hwnd, DWMSBT_MAINWINDOW)

def _apply_dwm_backdrop(hwnd, backdrop_type) -> bool:
    try:
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 
            DWMWA_SYSTEMBACKDROP_TYPE, 
            ctypes.byref(ctypes.c_int(backdrop_type)), 
            ctypes.sizeof(ctypes.c_int)
        )
        return True
    except Exception as e:
        print(f"Failed to apply DWM backdrop: {e}")
        return False

def _apply_swca_acrylic(hwnd) -> bool:
    try:
        accent = ACCENTPOLICY()
        accent.AccentState = 3  # ACCENT_ENABLE_BLURBEHIND
        
        # 4 is ACCENT_ENABLE_ACRYLICBLURBEHIND
        # Build 17134+ supports Acrylic
        if get_build() >= 17134:
            accent.AccentState = 4 
            # Needs a gradient color to tint the background, e.g. 0x01000000 (ABGR)
            # Setting it to 0x00000000 seems to rely on window background color.
            accent.GradientColor = 0x01000000 
            
        data = WINDOWCOMPOSITIONATTRIBDATA()
        data.Attribute = 19 # WCA_ACCENT_POLICY
        data.SizeOfData = ctypes.sizeof(accent)
        data.Data = ctypes.cast(ctypes.pointer(accent), ctypes.POINTER(ctypes.c_int))
        
        ctypes.windll.user32.SetWindowCompositionAttribute(hwnd, ctypes.byref(data))
        return True
    except Exception as e:
        print(f"Failed to apply SWCA acrylic: {e}")
        return False
