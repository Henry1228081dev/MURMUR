# Project: Murmur Dictation App Fixes

## Architecture
Murmur is a Windows-based dictation desktop application built with Tkinter.
- **Entry Point**: `src/main.py` starts the `MurmurApp` class, manages global hotkeys, and orchestrates the dictation lifecycle.
- **Dictation Pipeline**: `src/pipeline.py` runs the core transcription process (`DictationPipeline`).
- **Audio Recording**: `src/audio_recorder.py` captures audio using the `sounddevice` library.
- **API Clients**: `src/groq_client.py` interacts with the Groq API for both transcription (Whisper) and text refinement (LLM).
- **UI Components**:
  - `src/ui/overlay_pill.py`: On-screen listening/injecting pill overlay.
  - `src/ui/settings_drawer.py`: Configures API keys and (now) microphone selection.
  - `src/ui/dashboard.py`: Displays app status, stats, and provides access to the history panel.
  - `src/ui/history_panel.py`: Displays past dictation transcripts.
- **Configuration**: `src/config.py` loads and saves settings to `config.json`.

## Code Layout
- `src/main.py`: Main app entry, overlay integration, global hotkey listener.
- `src/pipeline.py`: Runs recording, transcription, LLM refinement, and clipboard injection.
- `src/audio_recorder.py`: Audio recording using `sounddevice`.
- `src/groq_client.py`: Interacts with Groq client.
- `src/constants.py`: Stores prompt templates and constants.
- `src/ui/`: Contains UI files.

## Milestones
| # | Name | Track | Scope | Dependencies | Status | Conversation ID |
|---|------|-------|-------|-------------|--------|-----------------|
| 0 | Setup & Exploration | Setup | Initial exploration and analysis of codebase | None | DONE | 0295ba7d-4972-4e2f-8cec-f69dad135fcd |
| 1 | E2E Testing Track | Testing | Build test harness, write Tiers 1-4 tests, write `TEST_READY.md` | None | IN_PROGRESS | 0543f30e-681f-44af-a61f-56d65cf8433b |
| 2 | Milestone 1: API & Prompt | Implementation | Fix Groq client startup & Refinement prompt | None | DONE | 12c22df8-f878-4ef4-8698-1f7a78bb931c |
| 3 | Milestone 2: Microphone | Implementation | Add microphone input selection dropdown & resolve index | M1 | IN_PROGRESS | e17513fe-df76-4643-830b-89b683236ed5 |
| 4 | Milestone 3: UI & Waveform | Implementation | Fix overlay state crash & volume polling animation | M2 | PLANNED | |
| 5 | Milestone 4: History Fixes | Implementation | Fix history double prepending & refresh history UI | M3 | PLANNED | |
| 6 | E2E Verification & Hardening | Implementation | Pass 100% E2E tests, run adversarial testing | All | PLANNED | |

## Interface Contracts
### `MurmurApp` ↔ `DictationPipeline`
- Pipeline is instantiated in `MurmurApp`.
- Start recording: starts recorder, updates pill.
- Stop recording: stops recorder, processes audio, refines, copies to clipboard.
- History: updates `config.json` history list.

### `DictationPipeline` ↔ `AudioRecorder`
- AudioRecorder records audio into bytes.
- Microphone device index passed from pipeline on starting recording.
