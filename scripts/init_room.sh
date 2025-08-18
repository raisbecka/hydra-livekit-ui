#!/bin/bash
# User must provide room name for new room creation
# URL FOR JOINING ROOM: https://meet.livekit.io/?tab=custom
lk room join \
    --identity $2 \
    --attribute status=testing \
    $1
