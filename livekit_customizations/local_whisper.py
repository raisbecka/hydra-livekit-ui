
import io
from livekit_customizations.model_loader import ModelManager
from livekit_customizations.whisper_service import WhisperService

class DummyTranscriptionResponse:
    def __init__(self, text, language=None):
        self.text = text
        self.language = language

class DummyTranscriptions:
    async def create(self, file, model, language, prompt, response_format, timeout):
        # file[1] is the audio bytes
        text = WhisperService.transcribe(
            io.BytesIO(file[1])
        )
        print (f"Transcribed text: {text}")
        return DummyTranscriptionResponse(text=text, language=language)

class DummyAudio:
    def __init__(self):
        self.transcriptions = DummyTranscriptions()

class LocalWhisperClient:
    def __init__(self, agentConfig):
        self.agentConfig = agentConfig
        self.api_key = "sk-FAKE_KEY"
        self.base_url = "http://FAKE_URL"
        self.audio = DummyAudio()