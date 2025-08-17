# Use a minimal Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install bash (if not present) and any other required system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends bash && \
    rm -rf /var/lib/apt/lists/*

# Copy only the necessary files for the demo server

# Install required Python modules
RUN pip install --no-cache-dir python-dotenv numpy ollama faster-whisper huggingface_hub pyyaml
#RUN pip install torch torchaudio
RUN pip install "livekit-agents[openai,silero,groq,turn-detector,noise_cancellation]~=1.0"
RUN pip install livekit-plugins-noise-cancellation

COPY run.sh .
COPY .env .
COPY main.py .
COPY config.yaml .
ADD livekit_customizations ./livekit_customizations
# Add any other files your script needs here

# Make sure run.sh is executable
RUN chmod +x run.sh

# Expose any ports your server uses (optional, e.g., 8000)
# EXPOSE 8000
RUN python3.11 main.py download-files

# Set the entrypoint to run the demo server with hotkey
CMD ["./run.sh", "dev", "--hotkey"]