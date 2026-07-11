import sounddevice as sd
import numpy as np
import io
import wave
from .constants import SAMPLE_RATE, CHANNELS, DTYPE

class AudioRecorder:
    def __init__(self, sample_rate=SAMPLE_RATE, channels=CHANNELS):
        self.sample_rate = sample_rate
        self.channels = channels
        self.stream = None
        self.audio_chunks = []
        self.current_volume = 0.0

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"Audio status: {status}")
        self.audio_chunks.append(indata.copy())
        # Calculate RMS volume (0.0 to ~1.0)
        rms = np.sqrt(np.mean(indata.astype(np.float32) ** 2)) / 32768.0
        self.current_volume = min(1.0, rms * 10) # Multiply to make it more visible

    def start(self, device=None, device_index=None):
        self.audio_chunks = []
        self.current_volume = 0.0
        dev = device_index if device_index is not None else device
        self.stream = sd.InputStream(
            device=dev,
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype=DTYPE,
            callback=self._audio_callback,
            blocksize=1024
        )
        self.stream.start()

    def stop(self) -> bytes:
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
            
        if not self.audio_chunks:
            return b""
            
        recording = np.concatenate(self.audio_chunks, axis=0)
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)  # 2 bytes for int16
            wf.setframerate(self.sample_rate)
            wf.writeframes(recording.tobytes())
            
        wav_buffer.seek(0)
        return wav_buffer.read()

    def cancel(self):
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        self.audio_chunks = []
        self.current_volume = 0.0

    def get_volume_level(self) -> float:
        return self.current_volume

def get_input_devices() -> list:
    try:
        devices = sd.query_devices()
        hostapis = sd.query_hostapis()
        input_devices = []
        for i, d in enumerate(devices):
            if d.get('max_input_channels', 0) > 0:
                api_name = hostapis[d['hostapi']]['name']
                input_devices.append({
                    'name': f"{d['name']} ({api_name})",
                    'index': i
                })
        return input_devices
    except Exception as e:
        print(f"Error querying audio devices: {e}")
        return []
