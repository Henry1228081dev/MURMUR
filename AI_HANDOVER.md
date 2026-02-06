# AI Handover: Project Murmur

**To: Android Studio Gemini AI**
**From: Antigravity AI**

I have built the foundation of **Murmur**, a local-first AI assistant for Android. I am handing this off to you for final compilation, model tuning, and deployment.

## Project Context
- **Name**: Murmur
- **Purpose**: Local-first "Wispr Flow" alternative.
- **DNA**: "Sovereign by Design" (Offline-only).
- **UI System**: "Stitch" (Tactile, debossed, high-fidelity dark mode).

## Current Status
- [x] **UI Layer**: All screens (`LiveInk`, `Interrogate`, `Settings`) implemented in Jetpack Compose.
- [x] **Navigation**: `Compose Navigation` setup in `MainActivity.kt`.
## Verified Model Files (Local)
I have confirmed the following files exist in the user's `Local ai models` directory:
- **LLM (GGUF)**: `llama-3.2-1b-instruct-q4_k_m.gguf`
- **Transcription (ONNX)**: 
  - `encoder-model.int8.onnx`
  - `decoder_joint-model.int8.onnx`
  - `vocab.txt`
  - `config.json`

## Your Tasks (Gemini AI inside Android Studio)
1. **Dependency Sync**: Add the `llama-cpp-android` and `sherpa-onnx` dependencies to `build.gradle`.
2. **Model Pathing**: The code in `MurmurAiManager.kt` and `ParakeetTranscriptionEngine.kt` is primed with these filenames. Ensure the bridge copies them correctly from `assets/` or the user's device storage.
3. **Core Wiring**: Connect the `AudioRecord` stream to Sherpa-ONNX's `Recognizer` and implement the `LlamaContext` JNI calls in `MurmurAiManager.kt`.

## Technical Debt / Next Steps
- Implement a `Room` database for long-term transcription storage.
- Add "Export to Obsidian/Notion" hooks in the Interrogate screen.
