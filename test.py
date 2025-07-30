import unittest
import asyncio
import subprocess
import os
import time
from livekit import rtc
from main import get_access_token

class TestAgentFunctionality(unittest.TestCase):
    AGENT_IDENTITY = "TestAgent"
    ROOM_NAME = "TestRoom"
    CLIENT_IDENTITY = "TestClient"

    def setUp(self):
        """Start the agent in dev mode before each test"""
        self.agent_process = subprocess.Popen(
            ["py", "-3.11", "main.py", "-u", self.AGENT_IDENTITY, "-r", self.ROOM_NAME, "--dev"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        # Wait for agent initialization
        time.sleep(5)

    def tearDown(self):
        """Terminate the agent process after each test"""
        self.agent_process.terminate()
        self.agent_process.wait()

    def test_agent_connection_and_response(self):
        """Test agent connects to room and responds to messages"""
        # Generate client token
        token = get_access_token(self.CLIENT_IDENTITY, self.ROOM_NAME)
        
        # Create client room instance
        client_room = rtc.Room()
        response_received = False

        async def on_chat_message(msg: rtc.ChatMessage):
            nonlocal response_received
            print(f"Agent response received: {msg.message}")
            response_received = True

        async def run_test():
            # Set up event listener
            client_room.on("chat_message", on_chat_message)
            
            # Connect to room
            await client_room.connect(os.getenv("LIVEKIT_URL"), token)
            print(f"Client connected to room {self.ROOM_NAME}")
            
            # Wait for connection stabilization
            await asyncio.sleep(2)
            
            # Send test message
            test_message = "Hello Agent, are you functioning correctly?"
            await client_room.local_participant.send_chat_message(test_message)
            print(f"Sent message: {test_message}")
            
            # Wait for response
            await asyncio.sleep(10)
            
            # Verify response received
            self.assertTrue(response_received, "Agent did not respond to chat message")
            
            # Clean up
            await client_room.disconnect()

        asyncio.run(run_test())

if __name__ == "__main__":
    unittest.main()
