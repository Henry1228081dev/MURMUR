# Research: Murmur

## The Core Problem
Traditional voice dictation software (like Windows Voice Typing or Gboard) transcribes speech literally, forcing users to manually edit filler words, stutters, and self-corrections via their keyboard, which defeats the speed advantage of dictating. Paid AI dictation tools like Wispr Flow solve this using LLM refinement but are expensive ($15/month), run on bloated Electron clients (consuming ~800MB RAM on Windows), and compromise privacy by capturing screenshots of the active window for context.

## Root Cause Analysis (5 Whys)

> ⚠️ The root cause below is a **hypothesis** — not verified fact.
> Validate before building by: Testing the latency of the Groq Whisper + Llama 3.1 8B pipeline on a sample audio file.

| Why | Answer | Basis |
|-----|--------|-------|
| 1st | Users prefer typing over traditional voice dictation despite typing being slower (45 WPM vs 150 WPM). | Users spend more time editing transcripts than they save speaking. |
| 2nd | Traditional dictation software transcribes speech literally, including all speech tics, stutters, and verbal edits. | Gboard / Windows Voice Typing lack post-processing. |
| 3rd | Existing AI tools that fix this are expensive and heavy (Electron-based) desktop clients. | Wispr Flow costs $15/month and uses ~800MB RAM. |
| 4th | These apps process everything in the cloud and capture active screen screenshots for context, causing security concerns. | Wispr Flow's privacy settings lock zero-retention behind Pro. |
| 5th — Root Cause Hypothesis | Standard Windows laptops lack a lightweight, native, and private utility that offloads speech transcription and refinement to ultra-high-speed APIs (like Groq) using the user's own keys. | No lightweight open-source tool couples global hook typing with LLM-based self-correction. |

## Job Story (Outcome Frame)
"When I am working on Windows and need to write emails, documentation, or messages quickly, I want to dictate naturally (stutters and all) using a global hotkey, so that my speech is instantly cleaned up and pasted at the speed of thought without draining my battery or compromising my data privacy."

## Target Audience
General Windows users, developers, and writers who:
- Hate paying the subscription price for Wispr Flow.
- Do not want heavy background applications running on Electron (which uses high RAM and causes active apps to lag).
- Want to bring their own API keys (using Groq's high-speed API, achieving ~500 tokens/sec).
- Congregate in productivity and programming communities (e.g., [r/ProductivityApps](https://www.reddit.com/r/ProductivityApps/)).

## Existing Solutions
| Tool | Strengths | Weaknesses | Pricing | Market Position |
|------|-----------|------------|---------|-----------------|
| **Wispr Flow** | Excellent cleanup of self-corrections, context formatting, global hotkey integration. | High RAM usage (~800MB), takes screenshots of active windows, cloud data retention. | $15/mo or $144/yr | Market leader for AI dictation. |
| **Superwhisper** | Native local execution, high privacy. | Mac-only (very poor Windows support), high CPU/GPU load. | $8/mo or $119 lifetime | Leader for macOS local dictation. |
| **Whisper Desktop** | Lightweight Windows client, global hotkey. | No LLM post-processing layer; transcribes stutters and fillers literally. | Free (Open Source) | Developer-focused Windows utility. |
| **Murmur (Ours)** | Ultra-lightweight native client (near-zero idle RAM), sub-second Groq latency, local key privacy. | Requires user to bring their own Groq API key (onboarding video will guide them). | Free / BYO API Key | Budget-conscious, privacy-first alternative. |

## Market Landscape
- **Groq API Pricing:**
  - Whisper Large V3: **$0.111 per hour** of dictation (V3 Turbo is **$0.04/hour**).
  - Llama 3.1 8B (Cleanup): **$0.05 per million** input tokens.
  - *Result:* An average user pays less than $0.10/month using their own keys (or runs on Groq's free tier).
- **Key failure patterns in existing solutions:** Bloated framework (Electron), cloud data retention, paywalled privacy, high local hardware requirements.

## Main Consequence of Inaction
Users remain throttled by physical typing limits (45 WPM average), experiencing cumulative cognitive fatigue from having to "downclock" their thinking speed to match their keyboard input.

## Evidence
- **What works in existing solutions:** Seamless hold-to-talk hotkey, floating overlay indicators, clipboard copy + emulated paste, and system tray integration.
- **What fails:** High memory footprint, privacy leak via screenshots, high cost.
- **Quantitative proof:** Groq provides ~500+ tokens/sec on Llama-3-8B and sub-second Whisper transcription, making the cloud-assisted pipeline faster than most local GPU tools.

## Deep Dive: Source Analysis
- **Source 1 (whisper-desktop):** [README](https://github.com/dniasoff/whisper-desktop) — Shows how a lightweight Windows tray app records audio using PortAudio and handles global hotkeys.
- **Source 2 (Reddit Pricing Threads):** [r/ProductivityApps](https://www.reddit.com/r/ProductivityApps/) — High volume of user complaints regarding Wispr Flow's high recurring subscription cost and desire for BYO-key alternatives.
- **Source 3 (Privacy Concerns):** [Medium & Voibe](https://medium.com/) — Documents Wispr Flow's context-awareness screenshot behavior and the security risks associated with VDI/workplace compliance.
- **Source 4 (Groq Console):** [Groq Pricing](https://console.groq.com/) — Details the extremely low cost structure of Whisper Large V3 ($0.111/hr) and Llama 3.1 8B ($0.05/1M tokens).

## Verdict
✅ **Worth pursuing because:** There is an underserved segment of Windows users who love the functionality of Wispr Flow but are blocked by its cost, resource bloat, and privacy policy. By utilizing Groq's high-speed APIs, we can deliver a native, near-zero-resource tool that gives them the exact same speed and cleanup quality for free (or fraction-of-a-cent API costs).

---

## Appendix: Raw Research Log
- *"Wispr Flow takes screenshots of your active window to provide context..."* — [Voibe Analysis](https://getvoibe.com)
- *"Whisper Desktop minimises to system tray, hooks Ctrl+Q, uses SoX for recording."* — [whisper-desktop GitHub](https://github.com/dniasoff/whisper-desktop)
- *"Groq Llama 3.1 8B runs at ~800 tokens per second, Whisper Large V3 Turbo is $0.04/hour."* — [Groq Console](https://console.groq.com)
