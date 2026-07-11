from groq import Groq
import groq
from .constants import WHISPER_MODEL, REFINEMENT_PROMPT

class GroqClient:
    def __init__(self, api_key: str):
        self.set_api_key(api_key)

    def __getattr__(self, name):
        if name != "client" and hasattr(self, "client") and hasattr(self.client, name):
            return getattr(self.client, name)
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")

    def __setattr__(self, name, value):
        if name != "client" and hasattr(self, "client") and hasattr(self.client, name):
            setattr(self.client, name, value)
        super().__setattr__(name, value)

    def set_api_key(self, api_key: str):
        self.api_key = api_key
        self.client = Groq(api_key=api_key)

    def validate_key(self) -> bool:
        try:
            # Simple models list request to validate API key
            self.client.models.list()
            return True
        except Exception:
            return False

    def transcribe(self, wav_bytes: bytes) -> str:
        if not wav_bytes:
            return ""
            
        try:
            transcription = self.client.audio.transcriptions.create(
                file=("recording.wav", wav_bytes, "audio/wav"),
                model=WHISPER_MODEL,
                response_format="text",
                language="en",
                temperature=0.0
            )
            return transcription.strip()
        except Exception as e:
            raise Exception(f"Transcription failed: {str(e)}")

    def refine(self, raw_text: str, model: str) -> str:
        if not raw_text:
            return ""
            
        try:
            chat = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": REFINEMENT_PROMPT},
                    {"role": "user", "content": raw_text}
                ],
                temperature=0.0
            )
            return chat.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"Refinement failed: {str(e)}")
