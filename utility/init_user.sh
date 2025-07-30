# !/bin/bash
# User must provide room name and identity as args in order

LIVEKIT_API_KEY=APIpdMXrtdnkmKi
LIVEKIT_API_SECRET=HpD8U7TG5V38M02MReIHia1EbT01wgQBhf2njUoh0L7
LIVEKIT_URL=wss://assistant-d3gtbcmd.livekit.cloud

lk token create \
  --api-key $LIVEKIT_API_KEY \
  --api-secret $LIVEKIT_API_SECRET \
  --join \
  --room $1 \
  --identity $2 \
  --valid-for 24h
