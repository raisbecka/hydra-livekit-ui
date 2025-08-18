def open_meeting_link(LIVEKIT_URL, LIVEKIT_USER_TOKEN):
    webbrowser.open(f"https://meet.livekit.io/custom?liveKitUrl={LIVEKIT_URL}&token={LIVEKIT_USER_TOKEN}")

def open_client_ui(LIVEKIT_URL, LIVEKIT_USER_TOKEN):
    webbrowser.open(f"http://localhost:3000")