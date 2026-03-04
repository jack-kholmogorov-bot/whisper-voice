#!/usr/bin/env python3
"""
Telegram Voice Handler for OpenClaw
Downloads voice messages from Telegram and transcribes them using whisper.cpp
"""

import os
import sys
import json
import subprocess
import tempfile
import requests

WHISPER_DIR = "/data/.openclaw/workspace/whisper.cpp"
MODEL = f"{WHISPER_DIR}/models/ggml-small.bin"
WHISPER_CLI = f"{WHISPER_DIR}/build/bin/whisper-cli"

BOT_TOKEN = "7976775683:AAG9EHyjCw-y6u8Q4-iktI236SWxkxRc0iQ"

def download_voice_file(file_id, output_path):
    """Download voice file from Telegram"""
    # Get file path
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile"
    resp = requests.get(url, params={"file_id": file_id})
    data = resp.json()
    
    if not data.get("ok"):
        raise Exception(f"Failed to get file info: {data}")
    
    file_path = data["result"]["file_path"]
    
    # Download file
    download_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
    resp = requests.get(download_url)
    
    with open(output_path, "wb") as f:
        f.write(resp.content)
    
    return output_path

def convert_to_wav(input_path, output_path):
    """Convert audio to WAV format"""
    # Check if ffmpeg is available
    result = subprocess.run(
        ["which", "ffmpeg"],
        capture_output=True
    )
    if result.returncode != 0:
        # Try using ffmpeg from brew
        ffmpeg_path = "/home/linuxbrew/.linuxbrew/bin/ffmpeg"
        if os.path.exists(ffmpeg_path):
            ffmpeg = ffmpeg_path
        else:
            raise Exception("ffmpeg not found. Install with: brew install ffmpeg")
    else:
        ffmpeg = "ffmpeg"
    
    subprocess.run([
        ffmpeg, "-i", input_path,
        "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
        "-y", output_path
    ], check=True, capture_output=True)

def transcribe(audio_path):
    """Transcribe audio using whisper.cpp"""
    output_prefix = audio_path.replace(".wav", "")
    
    subprocess.run([
        WHISPER_CLI,
        "-m", MODEL,
        "-f", audio_path,
        "-l", "ru",
        "--output-txt",
        "-of", output_prefix
    ], check=True, capture_output=True)
    
    txt_file = f"{output_prefix}.txt"
    if os.path.exists(txt_file):
        with open(txt_file, "r") as f:
            return f.read().strip()
    return ""

def main():
    if len(sys.argv) < 2:
        print("Usage: voice_handler.py <file_id_or_path>")
        sys.exit(1)
    
    input_arg = sys.argv[1]
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Check if input is a file_id or local path
        if os.path.exists(input_arg):
            # Local file
            input_audio = input_arg
            wav_path = os.path.join(tmpdir, "audio.wav")
            convert_to_wav(input_audio, wav_path)
        else:
            # Telegram file_id
            voice_path = os.path.join(tmpdir, "voice.oga")
            download_voice_file(input_arg, voice_path)
            wav_path = os.path.join(tmpdir, "audio.wav")
            convert_to_wav(voice_path, wav_path)
        
        # Transcribe
        text = transcribe(wav_path)
        print(text)

if __name__ == "__main__":
    main()
