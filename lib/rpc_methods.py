from livekit import rtc
from lib.api import make_phone_call

def bind_rpc_methods(ctx, session):
        
    @ctx.room.local_participant.register_rpc_method("start_turn")
    async def start_turn(data: rtc.RpcInvocationData):
        session.interrupt()
        session.clear_user_turn()
        session._vad.update_options(min_silence_duration=30) # Allow up to 30 seconds of silence while PTT is activated
        # session.input.set_audio_enabled(True)

    @ctx.room.local_participant.register_rpc_method("end_turn")
    async def end_turn(data: rtc.RpcInvocationData):
        # session.input.set_audio_enabled(False)
        session._vad.update_options(min_silence_duration=0.5)
        session.commit_user_turn(
            transcript_timeout=10.0,
        )

    @ctx.room.local_participant.register_rpc_method("cancel_turn")
    async def cancel_turn(data: rtc.RpcInvocationData):
        session.input.set_audio_enabled(False)
        session.clear_user_turn()

    @ctx.room.local_participant.register_rpc_method("make_call")
    async def make_call(data: rtc.RpcInvocationData):
        phonenum = data.payload.get("phone_number", "2893386825")        
        print("making call to "+phonenum)
        make_phone_call(phonenum)
