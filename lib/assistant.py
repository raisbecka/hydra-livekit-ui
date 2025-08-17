from typing import AsyncIterable
from livekit import rtc
from livekit.agents import Agent, ChatMessage, StopResponse, ChatContext, llm
from livekit.agents.voice import ModelSettings

class Assistant(Agent):
    def __init__(self, system_prompt) -> None:
        super().__init__(instructions=system_prompt)

    # Overrides the TTS node to accumulate all text chunks prior to speech synthesis
    # Cerebras is so fast it doesn't need chunking, and this saves on rate limits
    async def tts_node(
        self,
        text: AsyncIterable[str],
        model_settings: ModelSettings
    ) -> AsyncIterable[rtc.AudioFrame]:

        async def one_shot_text(text):
            full_text = ""
            async for chunk in text:
                full_text += chunk
            yield full_text

        async for frame in Agent.default.tts_node(
            self,
            one_shot_text(text),
            model_settings
        ):
            yield frame

    async def on_user_turn_completed(self, turn_ctx: ChatContext, new_message: ChatMessage) -> None:
        if not new_message.text_content:
            # for example, raise StopResponse to stop the agent from generating a reply
            print("Turn: Discarded (No content)")
            raise StopResponse()
        
    def append_message(self, _role, _text):
        llm.ChatContext().append(
            role=_role,
            text=_text,
        )