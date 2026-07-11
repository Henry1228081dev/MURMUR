import threading
import time
from .constants import PipelineState

class DictationPipeline:
    def __init__(self, config_mod, groq_client, clipboard_mgr, audio_recorder, ui_callback):
        self.config = config_mod
        self.groq_client = groq_client
        self.clipboard_mgr = clipboard_mgr
        self.audio_recorder = audio_recorder
        self.ui_callback = ui_callback
        
        self.state = PipelineState.IDLE
        self._processing_thread = None

    def _set_state(self, state: PipelineState):
        self.state = state
        self.ui_callback("state_changed", {"state": state})

    def start_recording(self):
        if self.state != PipelineState.IDLE:
            return
            
        self._set_state(PipelineState.LISTENING)
        
        # Resolve device index
        saved_mic = self.config.get("input_device", "Default")
        device_index = None
        if saved_mic != "Default":
            from .audio_recorder import get_input_devices
            devices = get_input_devices()
            for d in devices:
                if d['name'] == saved_mic:
                    device_index = d['index']
                    break
                    
        self.audio_recorder.start(device=device_index)

    def stop_and_submit(self):
        if self.state != PipelineState.LISTENING:
            return
            
        self._set_state(PipelineState.PROCESSING)
        wav_bytes = self.audio_recorder.stop()
        
        # Start processing in background
        self._processing_thread = threading.Thread(
            target=self._process, 
            args=(wav_bytes,),
            daemon=True
        )
        self._processing_thread.start()

    def cancel(self):
        if self.state == PipelineState.LISTENING:
            self.audio_recorder.cancel()
            self._set_state(PipelineState.IDLE)
        # If processing, we can't easily kill the thread safely, but we can ignore result.
        # For simplicity, MVP cancel just handles listening state.

    def _process(self, wav_bytes: bytes):
        try:
            time_start = time.time()
            
            # 0. Skip empty
            if not wav_bytes:
                self._set_state(PipelineState.IDLE)
                return
            
            # 1. Transcribe
            try:
                raw_text = self.groq_client.transcribe(wav_bytes)
            except Exception as e:
                err_str = str(e)
                if not err_str.startswith("Transcription failed:"):
                    err_str = f"Transcription failed: {err_str}"
                raise Exception(err_str) from e
                
            if not raw_text:
                self._set_state(PipelineState.IDLE)
                return
                
            # 2. Refine (if enabled)
            refined_text = raw_text
            model = self.config.get("selected_model")
            
            if self.config.get("cleanup_enabled", True):
                try:
                    refined_text = self.groq_client.refine(raw_text, model)
                except Exception as e:
                    err_str = str(e)
                    if not err_str.startswith("Refinement failed:"):
                        err_str = f"Refinement failed: {err_str}"
                    raise Exception(err_str) from e
                
            # 3. Inject
            self._set_state(PipelineState.INJECTING)
            self.clipboard_mgr.inject(refined_text)
            
            # 4. Record history & telemetrics
            time_end = time.time()
            latency_ms = int((time_end - time_start) * 1000)
            audio_duration_s = len(wav_bytes) / (16000 * 2) # SAMPLE_RATE * 2 bytes
            wpm = 0
            if audio_duration_s > 0:
                words = len(refined_text.split())
                wpm = int(words / (audio_duration_s / 60))
                
            entry = {
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "raw_text": raw_text,
                "refined_text": refined_text,
                "wpm": wpm,
                "latency_ms": latency_ms,
                "model": model,
                "audio_duration_s": audio_duration_s
            }
            self.config.add_history(entry)
            
            self.ui_callback("result", entry)
            self._set_state(PipelineState.IDLE)
            
        except Exception as e:
            import traceback
            with open("error.log", "a") as f:
                f.write(f"Pipeline error: {str(e)}\n{traceback.format_exc()}\n")
            self.ui_callback("error", {"message": str(e)})
            self._set_state(PipelineState.ERROR)
            time.sleep(3) # Show error briefly
            self._set_state(PipelineState.IDLE)
