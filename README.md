# Murmur 🎙️

Meet Murmur—a gorgeous, ultra-lightweight dictation app for Windows that actually types out what you say, right where your cursor is. 

We got tired of clunky voice-to-text apps that feel like they belong in the 90s, so we built something better. Murmur uses Groq’s lightning-fast Whisper models under the hood, meaning it hears you instantly and gets your words on screen faster than you can blink. And thanks to some clever LLM magic, it even fixes your punctuation and formatting on the fly!

## Why you'll love it
- **Hold-to-talk**: Just press and hold `F9`, speak your mind, and release. No awkward toggles.
- **Auto-types anywhere**: It types directly into whatever app or text box you currently have open.
- **Smart Refinement**: Say goodbye to "comma" and "period" commands. Murmur automatically structures your sentences.
- **Looks amazing**: We built it with native Win32 acrylic/mica blur effects, so it looks like a premium, native part of your desktop.
- **Featherweight**: Built with pure Python. No bloated Electron framework eating up your RAM.

![Murmur App UI](docs/pill_preview.png)
*(The slick little pill that pops up when it's listening to you)*

## Getting Started

1. **Install Python**: Make sure you have Python installed on your PC.
2. **Grab the dependencies**: 
   ```bash
   pip install -r requirements.txt
   ```
3. **Fire it up**: 
   ```bash
   python src/main.py
   ```
4. **Hook it up**: The first time it opens, just pop your Groq API key into the settings drawer. That's it!

## How to use it
- **Hold `F9`** to start talking.
- **Let go of `F9`** to stop. Murmur will instantly paste the text right at your cursor.
- **Need settings?** Just click the little Murmur icon in your system tray to open the dashboard, change your mic, or update your API key.

## Want a standalone app?
If you'd rather have a standard `.exe` file so you don't need to run it from the command line:
```bash
python build.py
```
You'll find your brand new executable waiting for you in the `dist/` folder!
