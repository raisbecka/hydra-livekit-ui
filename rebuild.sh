docker build -t livekit-agent-worker .
docker rm -f lk-agent || true
docker run -d --name lk-agent --restart unless-stopped livekit-agent-worker
