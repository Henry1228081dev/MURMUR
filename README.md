# Murmur - Production-Ready Local AI Assistant

Murmur is a privacy-first, offline-intelligence Android application that provides real-time transcription and AI-driven insights. It is a powerful on-device alternative to Wispr Flow.

## Core Features

- **Live Ink**: Real-time, offline transcription using **Parakeet v3**. Every syllable is rendered directly on your silicon with zero latency.
- **The Polisher**: AI-driven formatting using **Llama 3.2 1B**. It removes stutters and formats text into professional messages.
- **Interrogate**: A local RAG (Retrieval-Augmented Generation) agent that allows you to chat with your transcripts. Ask questions like "What was that address I mentioned?"

## Technology Stack

- **Language**: Kotlin
- **UI Framework**: Jetpack Compose (Modern, Reactive UI)
- **AI Engines**:
  - **MediaPipe GenAI Tasks**: For Llama 3.2 1B inference.
  - **MediaPipe Audio Tasks**: For local transcription processing.
- **Architecture**: MVVM with Clean Architecture principles.

## Getting Started

### Prerequisites

1.  **Android Studio Hedgehog** (or newer).
2.  **SDK 34** (Android 14) installed.
3.  **Physical Device**: A device with a modern NPU (Snapdragon 8 Gen 2+, Google Tensor G2+, etc.) is recommended for optimal LLM performance.

### AI Model Setup

Due to size constraints, the AI models must be placed in the `app/src/main/assets` folder:

1.  **Llama 3.2 1B**: Download the `.bin` or `.tflite` model and rename it to `llama_3_2.bin`.
2.  **Parakeet v3**: Ensure the TFLite/Nemo model is present in the `assets/transcription` directory.

### Build and Run

1.  Clone this repository.
2.  Sync Gradle.
3.  Click **Run 'app'** in Android Studio.

## UI Principles (The Stitch System)

The UI follows the **Stitch Design System**, featuring:
- **Letterpress Insets**: Tactile, debossed viewport areas.
- **Micro-animations**: Pulsing status indicators and blinking cursors.
- **High-Fidelity Themes**: Silver, Ochre, Royal, and Crimson "Inks".

## Privacy Guarantee

Murmur is "Sovereign by Design". No audio data or transcriptions ever leave the device. All processing happens within the physical perimeter of the hardware.
