import sys
from typing import Generator
import ollama

class OllamaService:
    """Service for interacting with the Ollama API. Keep alive has been tweaked to 15 minutes to 
    match the whisper model's keep alive setting."""

    _system_prompt = """You are a helpful writing assistant. Your job is to take an audio transcription
    of the user's speech, combine it with a prompt template, and rewrite the content from the 
    transcription to meet the requirements of the prompt instructions. You will be provided with
    the transcription text and the prompt template. Your response should be a complete, polished
    piece of writing that adheres to the prompt's requirements. Do not include any additional commentary
    or explanations in your response.\n\n"""

    @classmethod
    def generate(cls, prompt, model_name, temperature, keep_alive=15):

        stream = ollama.generate(
            model=model_name,
            prompt=cls._system_prompt + prompt,
            options={
                "temperature": temperature,
            },
            stream=True,
            keep_alive="{}m".format(keep_alive)
        )
        for chunk in stream:
            yield chunk['response']

    @classmethod
    def preload_model(cls, model_name, keep_alive=15):

        result = ollama.generate(
            model=model_name,
            prompt='',
            keep_alive="{}m".format(keep_alive)
        )
        return result

    @staticmethod
    def list():
        """
        List available Ollama models using the Ollama client API.

        Returns:
            List[dict]: A list of models, each as a dict with at least 'name' and optionally 'details'.
        """
        models = ollama.list()
        return [
            m.get("model", "")
            for m in models.get("models", [])
        ]
    