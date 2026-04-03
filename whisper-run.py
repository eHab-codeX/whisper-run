#!/usr/bin/env bash

# One-command Faster-Whisper transcription tool
# Uses your local model and outputs TXT, SRT, VTT

MODEL_PATH="/home/ehab/.cache/faster-whisper/medium"

if [ -z "$1" ]; then
    echo "Usage: whisper-run <audio_or_video_file>"
    exit 1
fi

INPUT="$1"
BASENAME="$(basename "$INPUT")"
NAME="${BASENAME%.*}"

# Clean filename for output
SAFE_NAME=$(echo "$NAME" | tr ' ' '_' | tr -cd 'A-Za-z0-9._-')

TXT="${SAFE_NAME}.txt"
SRT="${SAFE_NAME}.srt"
VTT="${SAFE_NAME}.vtt"

python3 - << EOF
import re
from faster_whisper import WhisperModel

model = WhisperModel("$MODEL_PATH")

def format_timestamp(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

input_path = "$INPUT"
txt_path = "$TXT"
srt_path = "$SRT"
vtt_path = "$VTT"

segments, info = model.transcribe(input_path)

# TXT
with open(txt_path, "w", encoding="utf-8") as f:
    for seg in segments:
        f.write(seg.text + "\n")

# SRT
segments, info = model.transcribe(input_path)
with open(srt_path, "w", encoding="utf-8") as f:
    index = 1
    for seg in segments:
        start = format_timestamp(seg.start)
        end = format_timestamp(seg.end)
        f.write(f"{index}\n{start} --> {end}\n{seg.text}\n\n")
        index += 1

# VTT
segments, info = model.transcribe(input_path)
with open(vtt_path, "w", encoding="utf-8") as f:
    f.write("WEBVTT\n\n")
    for seg in segments:
        start = format_timestamp(seg.start).replace(",", ".")
        end = format_timestamp(seg.end).replace(",", ".")
        f.write(f"{start} --> {end}\n{seg.text}\n\n")

print("Saved:")
print("  TXT:", txt_path)
print("  SRT:", srt_path)
print("  VTT:", vtt_path)
EOF

