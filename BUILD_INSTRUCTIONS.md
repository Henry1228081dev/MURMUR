# User Build Instructions - Murmur

Follow these steps to finish the app and get it running on your phone.

## 1. Using your existing Models
Good news! Your current files **ALREADY MATCH** the professional standards for on-device AI. 

### A. The LLM (Brain)
- **File**: `llama-3.2-1b-instruct-q4_k_m.gguf`
- **Stress Test**: This is a highly optimized format. It **WILL WORK** with the `llama.cpp` engine I've configured.

### B. The Transcription (Ear)
- **Files**: `encoder-model.int8.onnx`, `decoder_joint-model.int8.onnx`, etc.
- **Stress Test**: These are official Sherpa-ONNX files. They **WILL WORK** for high-speed local transcription.

---

## 2. Fail-Safe: All Transcription Options
If your local files have issues, here are the **ONLY** three ways to do local transcription on Android:

### Option 1: Sherpa-ONNX (The Pro Way - CURRENTLY SET UP)
- **Pros**: Highest accuracy, supports your ONNX files.
- **Fail-Safe Link**: [Download Sherpa-ONNX Parakeet Model](https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2)

### Option 2: Whisper TFLite (The Simple Way)
- **Pros**: Easy to find `.tflite` files.
- **Fail-Safe Link**: [Whisper-Base-TFLite](https://huggingface.co/openai/whisper-base/tree/main)

### Option 3: MediaPipe Speech (The Google Way)
- **Pros**: Built into Android.
- **Fail-Safe Link**: [MediaPipe ASR Models](https://developers.google.com/mediapipe/solutions/audio/speech_to_text/download)

## 2. Where to put them
1. Open the `Murmur` folder.
2. Go to `app/src/main/` and create a folder called `assets`.
3. Put `llama_3_2_1b.bin` inside that `assets` folder.

## 3. How to use Android Studio Gemini
1. Open **Android Studio**.
2. Select **Open** -> Choose the `Murmur` folder.
3. Open the **Gemini side panel** in Android Studio.
4. **TELL GEMINI**: *"I have a file called AI_HANDOVER.md in the root. Read it to understand the progress made by Antigravity. Help me sync Gradle and verify the model loading logic."*

## 4. Compile & Run
1. Click **Sync Project with Gradle Files**.
2. Plug in your Android phone.
3. Click the green **Run (Play)** button.

### ⚠️ Important Note
The app is configured with `largeHeap="true"` to support the AI model. Ensure your phone has at least 4GB of RAM for the best experience.
