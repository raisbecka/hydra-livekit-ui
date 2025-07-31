#!/bin/bash
set -a && source .env && set +a

# DEFINE FLAGS YOU WANT TO HANDLE IN SCRIPT
bsh_args=("--hotkey" "--ui")
py_args=()
PIDs=()

cleanup() {
    echo "Cleaning up..."
    for pid in "${PIDs[@]}"; do
        if kill -0 "$pid" 2>/dev/null; then
            echo "Killing process $pid"
            kill "$pid"
        fi
    done
    exit 0
}

wait_for_file() {
    until [ -f $1 ]; do
        sleep 1
    done
}

# Trigger cleanup on script exit
trap cleanup EXIT

# DEFINE HOW TO HANDLE FLAGS
process_bsh_arg() {
    local arg="$1"
    case "$arg" in
        --hotkey)
            echo "Hotkey mode enabled."
            export LIVEKIT_PUSH_TO_TALK=1
            ;;
        --ui)
            echo "Launching Next.js UI..."
            (
                wait_for_file 'livekit_user.token'
                export LIVEKIT_USER_TOKEN=$(cat livekit_user.token)
                echo "User token received - firing up UI."
                cd js_client/agent-starter-react # UI code directory
                pnpm dev
            ) &
            PIDs+=($!)
            ;;
        *)
            echo "Unknown argument: $arg"
            ;;
    esac
}

for arg in "$@"; do
    found=false
    for bsh_arg in "${bsh_args[@]}"; do
        if [[ "$arg" == "$bsh_arg" ]]; then
            process_bsh_arg "$arg"
            found=true
            break
        fi
    done
    if [ "$found"  = false ]; then
        py_args+=("$arg")
    fi
done

# === INIT LIVEKIT SERVER ===
echo "Running Python script with args: ${py_args[@]}"
python3.11 main.py "${py_args[@]}"

# Wait for all background processes to finish
#echo "Waiting for all background processes to finish..."
#wait "${PIDs[@]}"