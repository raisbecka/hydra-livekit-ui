"""whisper_service.py manages audio transcription using the Whisper STT model, including model loading, audio input, and result handling."""

from livekit_customizations.model_loader import ModelManager
import numpy as np

# Notification-based transcription progress (no model)

class WhisperService:
    """
    Static service for audio transcription using the Whisper STT model.
    All methods are static and do not interact with UI or controller objects.
    """

    @staticmethod
    def transcribe(audio):
        """
        audio: np.ndarray or file path (str)
        Returns: transcription text (str)
        Raises: Exception on failure
        """
        # Ensure audio is 1D for Whisper
        if isinstance(audio, np.ndarray) and audio.ndim == 2 and audio.shape[1] == 1:
            audio = audio.squeeze()
            
        try:
            model = ModelManager.get()
            segments, _ = model.transcribe(audio, language='en', beam_size=5, log_progress=True, best_of=10)
            text = " ".join(segment.text for segment in list(segments))
            return text
        except Exception as e:
            raise RuntimeError(f"Transcription failed: {e}")
        
