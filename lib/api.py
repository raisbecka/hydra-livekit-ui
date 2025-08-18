from livekit import api
import os

# Get an access token - for participant authentication
def get_access_token(identity: str, room_name: str) -> api.AccessToken:
    token = api.AccessToken(os.getenv('LIVEKIT_API_KEY'), os.getenv('LIVEKIT_API_SECRET')) \
        .with_identity(f"{identity}-1") \
        .with_name(identity) \
        .with_grants(api.VideoGrants(
            room_join=True,
            room=room_name,
            can_publish=True,
            can_subscribe=True,
            can_publish_data=True,
            can_update_own_metadata=True
        )).to_jwt()
    return token

# Make a phone call to a specified number using LiveKit Twilio integration
async def make_phone_call(number: str, room: str = "Drewmans-Dungeon", identity: str = "anon_call_ptcpnt"):
    from livekit.protocol.sip import CreateSIPParticipantRequest, SIPParticipantInfo
    
    livekit_api = api.LiveKitAPI()

    request = CreateSIPParticipantRequest(
        sip_trunk_id = "TKa4c96b32115f409cf81267f2247fb669",
        sip_call_to = number,
        room_name = room,
        participant_identity = "phone-participant",
        participant_name = "Phone Participant",
        krisp_enabled = True,
        wait_until_answered = False,
        play_dialtone = True
    )
    
    try:
        participant = await livekit_api.sip.create_sip_participant(request)
        print(f"Successfully created {participant}")
    except Exception as e:
        print(f"Error creating SIP participant: {e}")
    finally:
        await livekit_api.aclose()