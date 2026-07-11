import os
import shutil
import subprocess
import sys

def main():
    print("Building Murmur...")
    
    # Ensure assets dir exists for PyInstaller
    assets_dir = os.path.join(os.path.dirname(__file__), "src", "assets")
    os.makedirs(assets_dir, exist_ok=True)
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--windowed",
        "--onedir",
        "--name", "Murmur",
        "--add-data", f"{assets_dir};src/assets/",
        "--collect-all", "customtkinter",
        "--collect-all", "sounddevice",
        "src/main.py"
    ]
    
    print("Running PyInstaller...")
    subprocess.run(cmd, check=True)
    
    print("Build complete! Executable is in the 'dist' folder.")

if __name__ == "__main__":
    main()
