docker build -t livekit-agent-worker .
docker rm -f lk-agent
docker run --name lk-agent livekit-agent-worker
