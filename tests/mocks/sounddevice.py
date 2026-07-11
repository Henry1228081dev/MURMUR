import time
import threading
import numpy as np

class MockInputStream:
    def __init__(self, samplerate=16000, channels=1, dtype='int16', callback=None, blocksize=1024, **kwargs):
        self.samplerate = samplerate
        self.channels = channels
        self.dtype = dtype
        self.callback = callback
        self.blocksize = blocksize
        self.device = kwargs.get('device', None)
        self._running = False
        self._thread = None

    def start(self):
        self._running = True
        # Generate one initial chunk immediately so instant recordings are not empty in tests
        t = time.time()
        freq = 440.0
        time_array = np.arange(self.blocksize) / self.samplerate
        volume_factor = 0.55
        data = (volume_factor * 15000 * np.sin(2 * np.pi * freq * (t + time_array))).astype(np.int16)
        data = data.reshape(-1, self.channels)
        if self.callback:
            class DummyTimeInfo:
                inputBufferAdcTime = t
                currentTime = t
            try:
                self.callback(data, self.blocksize, DummyTimeInfo(), None)
            except Exception:
                pass
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def close(self):
        self.stop()

    def _run(self):
        while self._running:
            # Generate dummy audio data (modulate amplitude to simulate volume levels)
            t = time.time()
            freq = 440.0
            time_array = np.arange(self.blocksize) / self.samplerate
            # Varies between 0.1 and 1.0 slowly
            volume_factor = 0.55 + 0.45 * np.sin(2 * np.pi * 0.25 * t)
            data = (volume_factor * 15000 * np.sin(2 * np.pi * freq * (t + time_array))).astype(np.int16)
            data = data.reshape(-1, self.channels)
            
            if self.callback:
                class DummyTimeInfo:
                    inputBufferAdcTime = t
                    currentTime = t
                # Status argument is None
                self.callback(data, self.blocksize, DummyTimeInfo(), None)
            time.sleep(self.blocksize / self.samplerate)

def query_devices():
    return [
        {'name': 'Mock Built-in Microphone', 'index': 0, 'max_input_channels': 1, 'default_samplerate': 16000, 'hostapi': 0},
        {'name': 'Mock USB Podcast Microphone', 'index': 1, 'max_input_channels': 2, 'default_samplerate': 44100, 'hostapi': 0}
    ]

def query_hostapis(index=None):
    apis = [
        {'name': 'MME', 'devices': [0, 1], 'default_device': 0}
    ]
    if index is not None:
        return apis[index]
    return apis

class MockDefault:
    device = [0, 0]

default = MockDefault()
InputStream = MockInputStream
