# Plan: Integrate Faster Whisper Large V3 Turbo STT with LiveKit

## Objective

Leverage a local Faster Whisper Large V3 Turbo model as the speech-to-text (STT) component for LiveKit audio streams in [`livekit.py`](livekit.py:1), using patterns from [`model_loader.py`](../Yap/model/model_loader.py:1) and [`whisper_service.py`](../Yap/services/whisper_service.py:1), and supporting configuration via `config.yaml`.

---

## Architecture Overview

```mermaid
flowchart TD
    A[LiveKit Audio Stream] --> B[LiveKitSTT]
    B --> C[WhisperService.transcribe()]
    C --> D[ModelManager (Faster Whisper)]
    D --> E[Transcription Result]
    E --> F[LiveKit Event/Callback]
    G[config.yaml] --> H[AgentConfig]
    H --> D
    H --> I[Ollama Client]
```

---

## Steps

1. **Create a `LiveKitSTT` class/module in [`livekit.py`](livekit.py:1):**
    - Encapsulate all STT logic.
    - Use composition to call [`WhisperService.transcribe()`](../Yap/services/whisper_service.py:15) for transcription.

2. **Add `AgentConfig` class:**
    - On startup, read `config.yaml` for configuration settings.
    - Provide a `get(setting_name)` method for access.
    - Example config:
      ```yaml
      keepalive: 15
      ollama_model: llama3
      ```

3. **Model Keepalive:**
    - On startup, set the model keepalive timeout using `ModelManager.set_model_timeout(agentConfig.get("keepalive"))`.
    - Model is loaded on startup and on STT request if not already loaded.
    - Model unloads after keepalive expires (handled by ModelManager).

4. **Audio Input Handling:**
    - Accept audio input from LiveKit (e.g., PCM, WAV, or stream).
    - Convert audio to the format required by Whisper (mono, 16kHz, numpy array or file path).

5. **Thread Safety & Non-blocking:**
    - Use threading or async patterns to avoid blocking LiveKit event loop during transcription.
    - Ensure model loading and inference are thread-safe (see [`ModelManager`](../Yap/model/model_loader.py:19)).

6. **Integration Point:**
    - Provide a method (e.g., `transcribe_stream(audio_data)`) that can be called from LiveKit event handlers.
    - Return transcription results via callback or event.

7. **Error Handling & Logging:**
    - Catch and log exceptions as in [`WhisperService`](../Yap/services/whisper_service.py:30).
    - Optionally, provide progress or status updates.

8. **Ollama Model Usage:**
    - Read the `ollama_model` setting from `AgentConfig` for use by any LLM-related code (e.g., when calling the Ollama client).

---

## Example Skeleton (`livekit.py`)

```python
import yaml
from Yap.services.whisper_service import WhisperService
from Yap.model.model_loader import ModelManager
import threading

class AgentConfig:
    def __init__(self, config_path="config.yaml"):
        with open(config_path, "r") as f:
            self._config = yaml.safe_load(f)
    def get(self, key):
        return self._config.get(key)

class LiveKitSTT:
    def __init__(self, agentConfig):
        self.agentConfig = agentConfig
        ModelManager.set_model_timeout(self.agentConfig.get("keepalive"))
        ModelManager.load()  # Preload model

    def transcribe_stream(self, audio_data, callback):
        def worker():
            try:
                text = WhisperService.transcribe(audio_data)
                callback(text)
            except Exception as e:
                callback(None, error=str(e))
        threading.Thread(target=worker, daemon=True).start()

# Usage example (pseudo-code):
# agentConfig = AgentConfig()
# ollama_model = agentConfig.get("ollama_model")
# stt = LiveKitSTT(agentConfig)
# def on_audio_received(audio_data):
#     stt.transcribe_stream(audio_data, lambda text, error=None: print(text if error is None else error))
```

---

## Best Practices

- Use [`ModelManager`](../Yap/model/model_loader.py:19) for model lifecycle management.
- Keep STT logic modular and testable.
- Handle audio conversion robustly.
- Ensure thread safety for concurrent transcriptions.
- Document public methods and expected audio formats.
- Use `AgentConfig` for all configuration access.
- Use `ollama_model` setting for LLM-related operations.

---

## Next Steps

- Implement the `AgentConfig` and `LiveKitSTT` classes in [`livekit.py`](livekit.py:1).
- Integrate with LiveKit audio event handlers.
- Test with sample audio streams.
- Document usage and requirements.