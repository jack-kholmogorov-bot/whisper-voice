#!/bin/bash
# voice-bridge.sh - Bridge between OpenClaw and whisper.cpp for Telegram voice

set -e

WHISPER_DIR="/data/.openclaw/workspace/whisper.cpp"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Function to transcribe a file
transcribe_file() {
    local input_file="$1"
    local tmpdir=$(mktemp -d)
    local wav_file="$tmpdir/audio.wav"
    
    # Convert to wav
    ffmpeg -i "$input_file" -ar 16000 -ac 1 -c:a pcm_s16le -y "$wav_file" 2>/dev/null
    
    # Transcribe
    local output_prefix="$tmpdir/transcription"
    "${WHISPER_DIR}/build/bin/whisper-cli" \
        -m "${WHISPER_DIR}/models/ggml-small.bin" \
        -f "$wav_file" \
        -l ru \
        --no-timestamps \
        -of "$output_prefix" 2>/dev/null
    
    # Output text
    if [ -f "${output_prefix}.txt" ]; then
        cat "${output_prefix}.txt"
    fi
    
    # Cleanup
    rm -rf "$tmpdir"
}

# Main
case "$1" in
    transcribe)
        transcribe_file "$2"
        ;;
    *)
        echo "Usage: $0 transcribe <audio_file>"
        exit 1
        ;;
esac
