# Wrapper for EnglishModel to support push-to-talk logic
class GatedWrapper:
    def __init__(self, base_model):
        self.base_model = base_model
        self.ptt_active = False
        self.buffered_turn_end = False
        self.turn_end_callback = None

    def set_ptt_active(self, active: bool):
        self.ptt_active = active
        if not active and self.buffered_turn_end:
            self._fire_turn_end()

    def register_turn_end_callback(self, callback):
        self.turn_end_callback = callback

    def process_audio(self, audio_frame):
        # Delegate to base model
        turn_end = self.base_model.process_audio(audio_frame)
        if turn_end:
            if self.ptt_active:
                self.buffered_turn_end = True
            else:
                self._fire_turn_end()

    def _fire_turn_end(self):
        if self.turn_end_callback:
            self.turn_end_callback()
        self.buffered_turn_end = False