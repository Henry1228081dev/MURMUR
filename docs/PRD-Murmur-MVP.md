# Product Requirements Document (PRD): Murmur MVP

## 1. Product Overview
* **Product Name:** Murmur
* **Tagline:** Ultra-lightweight, privacy-first Windows voice dictation powered by Groq.
* **Launch Goal:** Build a personal utility and a premium portfolio piece that can be shared with a couple of hundred developers and students to provide sub-second dictation at near-zero cost.
* **Core Philosophy:** No Electron bloat, no invasive screenshotting, no expensive subscriptions. Just hold, speak, and type.

---

## 2. Problem Statement & Competitor Audits

### The Core Problem
Manual typing is a physical and cognitive bottleneck, slowing thought expression from ~150 words per minute (WPM) of speech down to a keyboard average of 45 WPM. Dictating is faster, but traditional speech-to-text engines (like Windows Voice Typing or Google Gboard) translate stutters, fillers ("ums", "ahs"), and false starts literally. This shifts the user's bottleneck from "typing" to "painstaking manual editing."

### Competitor Pain Points & Audits
Premium tools (like Wispr Flow and Willow Voice) solve the editing problem with LLM cleanup but introduce critical drawbacks:

1. **Vast Resource Consumption (Windows):** Wispr Flow is packaged via the **Electron framework**, which is notoriously heavy on Windows.
   * *User Complaint:* Reports document that it regularly consumes **~800MB of RAM while idle** and causes target applications (such as VS Code or web browsers) to lag and freeze.
2. **Invasive Privacy Features:** Wispr Flow achieves context-aware formatting by **capturing active window screenshots** in the background.
   * *User Complaint:* Users handling proprietary source code, legal transcripts, or HIPAA-sensitive data express intense discomfort with silent screen captures.
3. **Paywalled Privacy & Heavy Pricing:** Zero-data-retention guarantees are locked behind a **$15/month ($144/year)** subscription. Casual users and students face severe subscription fatigue for a basic utility.
4. **Local Hardware Throttling:** Offline alternatives like Superwhisper have Windows versions (Windows 10/11, x64/ARM64) but they are less stable and feature-complete than the macOS counterpart — and still require high-end local GPUs (CUDA/ROCm) to perform LLM cleanup at acceptable speed without draining battery or making laptops run hot.

---

## 3. Target Users
* **Primary Persona:** Windows-native developers, students, and writers who:
  - Demand maximum efficiency and want to write code prompts, documentation, or messages at 150+ WPM.
  - Require complete data privacy and do not want background software taking active window screenshots.
  - Are willing to paste their own Groq API keys to access high-speed, cost-effective inference (or use the Groq free tier).

---

## 4. User Journey & Interface Specification

### Glassmorphism UI Theme
Consistent with the premium concept design:
* **Backgrounds:** Translucent dark overlays (`rgba(15, 15, 17, 0.65)`) with a strong backdrop blur filter (`40px`).
* **Fonts:** `Geist` for body copy and UI elements, `Geist Mono` for telemetrics and codes.
* **Styling:** Minimalist borders (`rgba(255, 255, 255, 0.08)`) with subtle high-contrast accents (Apple/iOS native style `--accent-red` `#FF3B30` and `--accent-green` `#34C759`).

### Core Dictation Flow (Hold-to-Talk / Toggle)
```
[User presses / holds Hotkey] 
        ↓
[Stealth Overlay Pill slides up: status LED red, audio waveform moves]
        ↓
[User speaks up to 5 minutes]
        ↓
[User releases Hotkey / clicks confirm tick / double presses]
        ↓
[Waveform stops. Gear icon appears next to status LED spinning: "PROCESSING..."]
        ↓
[Audio sent to Groq Whisper -> raw text -> sent to selected Groq Refinement LLM]
        ↓
[Refined text copied to clipboard and pasted into the active application]
        ↓
[Overlay Pill disappears]
```

### Main Dashboard Interface
When the user launches the application, they see the premium glassmorphism window containing:
1. **Latest Transcript Header:** Displays the last processed text with a copy button.
2. **Bento Telemetrics Grid:**
   * **Speed Card:** Showcases speech WPM (e.g., `142 WPM`).
   * **Pipeline Latency Card:** Shows total turn-around time (e.g., `124ms`).
   * **Active Model Card:** Displays the current Groq clean-up model.
3. **Collapsible Sidebar History Panel:**
   * Collapsed by default (represented by a stealthy icon/handle).
   * Clicking the handle slides open the history drawer.
   * Displays a scrollable timeline of previous transcriptions (with dates, times, copy buttons, and raw vs. cleaned toggles).
4. **Settings Drawer:**
   * **Keybind Selection:** Toggle between **"Hold key to talk"** and **"Press key to toggle."**
   * **Cleanup Mode:** Global toggle to run transcriptions raw or refined.
   * **API Configuration:** Onboarding video widget, API input text box, and links to the Groq Console.
   * **Model Selection:** Dropdown for Groq models + custom text field to input any custom model ID.

---

## 5. MVP Feature Specifications

### Feature 1: Stealth Overlay Pill
* **Visuals:** Floating 36px-tall pill, positioned above the taskbar.
* **States:**
  - **Listening:** Status indicator pulsates red; dynamic audio waveform reflects microphone input volume.
  - **Processing:** Waveform stops; a spinning gear icon displays next to the status label.
  - **Cancel/Confirm Buttons:** In toggle mode, displays an 'X' button (discard) and a Tick button (force submit).

### Feature 2: Native Hotkey Engine
* **Engine:** Global keyboard hooks that work system-wide without admin privileges (e.g., using pure Win32 hooks or lightweight wrappers).
* **Modes:** 
  - *Hold-to-Talk:* Activates on key down, triggers submission on key up.
  - *Toggle:* Single tap starts recording; a second tap stops and submits; double-tap cancels.

### Feature 3: Smart Clipboard Injection
* **Mechanism:** Saves the user's current clipboard content, copies the refined text, simulates a global `Ctrl+V` key stroke in the active application window, and then restores the original clipboard content.

### Feature 4: Onboarding Flow
* **First-run Wizard:** A clean glassmorphism wizard that:
  - Welcomes the user and asks for their name.
  - Embeds a short video guide demonstrating how to use the app and get a Groq API key.
  - Provides a single-click button to open the Groq Console.
  - Accepts the Groq API key and saves it securely in standard local app configuration files.

---

## 6. LLM Refinement & Model List

### Groq Models Supported
1. **`llama-3.1-8b-instant`** (Default - recommended for speed and low latency).
2. **`llama-3.3-70b-versatile`** (Recommended for advanced spelling/formatting and complex reasoning).
3. **`gemma2-9b-it`** (Google's lightweight model on Groq).
4. **`mixtral-8x7b-32768`** (Mixtral's high-context model).
5. **Custom Model Input:** Text input allowing the user to paste any valid Groq model identifier (to future-proof Llama 4/others).

### Refinement Prompt Design (Zero Context-Rot)
To prevent hallucinations or summary shortcuts on long 5-minute audio files, the system prompt must enforce rigid boundaries:
```markdown
You are a professional writing assistant. Clean up the following speech transcript.
Rules:
1. Fix grammar, spelling, and sentence structure.
2. Remove filler words (like "um", "ah", "uh", "you know", "like") and stutters.
3. Handle verbal self-corrections gracefully. If the speaker says "Let's meet at 2... actually scratch that, 3," output: "Let's meet at 3."
4. Maintain the speaker's exact tone, names, numbers, technical jargon, and narrative flow. 
5. Do NOT summarize. Do NOT shorten.
6. Respond ONLY with the refined text. No introductory remarks, explanations, or commentary.
```

---

## 7. Technical Stack Considerations

* **Platform:** Native Windows App (minimizes to System Tray).
* **Language & Build Environment:** 
  - *Alternative 1 (Recommended for portability):* Python with `sounddevice` (wrapped PortAudio DLL), `keyboard` / `pynput` global hooks, and packaged as a single-file executable using PyInstaller (`--collect-data sounddevice`). Compiled on a local machine.
  - *Alternative 2 (Recommended for footprint):* C# / .NET 8.0 Console/Tray Application using `NAudio` (pure Win32 audio capture) and `user32.dll` global hooks. Compiles to a self-contained single `.exe` of ~50MB (or ~150KB if using standard system .NET runtime).
* **API Dependencies:** Direct HTTPS client requests to Groq (no intermediate servers).

---

## 8. Definition of Done (DoD)
- [ ] Application compiles into a single, portable Windows `.exe` that launches and sits in the system tray.
- [ ] Onboarding captures name and validates Groq API key successfully.
- [ ] Global hotkey hooks capture start/stop actions reliably across all non-elevated application windows.
- [ ] Audio records correctly and transcribes via Groq Whisper.
- [ ] LLM cleanup works without truncating or summaries.
- [ ] Paste emulation inserts text directly at the active typing cursor.
