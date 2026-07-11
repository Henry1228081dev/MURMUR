from unittest.mock import MagicMock

class MockGroqClient:
    def __init__(self, api_key=None, **kwargs):
        self.api_key = api_key
        
        # Programmable test controls
        self.transcription_response = "Mocked speech transcript from Whisper"
        self.refinement_response = "Mocked refined speech transcript from Llama."
        self.should_fail_validation = False
        self.should_fail_transcribe = False
        self.should_fail_refine = False

    def set_api_key(self, api_key):
        self.api_key = api_key

    @property
    def models(self):
        models_mock = MagicMock()
        models_mock.list = self._mock_models_list
        return models_mock

    @property
    def audio(self):
        audio_mock = MagicMock()
        audio_mock.transcriptions = MagicMock()
        audio_mock.transcriptions.create = self._mock_transcribe
        return audio_mock

    @property
    def chat(self):
        chat_mock = MagicMock()
        chat_mock.completions = MagicMock()
        chat_mock.completions.create = self._mock_refine
        return chat_mock

    def _mock_models_list(self):
        import types
        # Validate that the API key is not empty, is a string, and is not the config module or invalid
        if self.should_fail_validation or not self.api_key or isinstance(self.api_key, types.ModuleType) or self.api_key == "invalid":
            raise Exception("Unauthorized: Invalid Groq API Key")
        return MagicMock()

    def _mock_transcribe(self, file, model, **kwargs):
        import types
        if self.should_fail_transcribe or not self.api_key or isinstance(self.api_key, types.ModuleType) or self.api_key == "invalid":
            raise Exception("Groq API Error: Transcription failed")
        return self.transcription_response

    def _mock_refine(self, model, messages, **kwargs):
        import types
        if self.should_fail_refine or not self.api_key or isinstance(self.api_key, types.ModuleType) or self.api_key == "invalid":
            raise Exception("Groq API Error: Refinement failed")
        
        mock_completion = MagicMock()
        mock_message = MagicMock()
        mock_message.content = self.refinement_response
        mock_completion.choices = [MagicMock(message=mock_message)]
        return mock_completion

class Groq(MockGroqClient):
    pass
