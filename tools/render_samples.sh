#!/bin/bash
# Pre-render the offline demo set from YOUR voice using VoxCPM + strong emotion prompts.
# Backend URL is read from .api_url.txt (written by the Colab driver).
# usage:  bash tools/render_samples.sh /path/to/your_voice.wav
REF="${1:-/tmp/ref.wav}"
ROOT=/Users/m1pro/Code/fyp-voice-clone
URL=$(cat "$ROOT/.api_url.txt")
OUT="$ROOT/frontend/samples"
SENT="Hello, this is a demonstration of one shot voice cloning with emotion control."

declare -A P=(
  [default]=""
  [friendly]="(warm, friendly, welcoming and kind tone) "
  [cheerful]="(extremely cheerful, upbeat, joyful and smiling) "
  [excited]="(extremely excited, energetic, fast and enthusiastic) "
  [sad]="(deeply sad, sorrowful, slow and trembling, on the verge of tears) "
  [angry]="(furious, shouting angrily with intense rage) "
  [terrified]="(terrified, fearful, trembling and panicked) "
  [shouting]="(shouting very loudly and forcefully) "
  [whispering]="(very soft quiet whisper, hushed and breathy) "
)

echo "rendering from: $REF"
echo "via: $URL"
for emo in default friendly cheerful excited sad angry terrified shouting whispering; do
  curl -s -X POST "$URL/clone" \
    -F "text=${P[$emo]}$SENT" -F emotion=default -F speed=1.0 \
    -F "reference=@$REF" -o "$OUT/$emo.wav" -w "$emo: HTTP %{http_code}\n"
done
echo "done -> $OUT"
