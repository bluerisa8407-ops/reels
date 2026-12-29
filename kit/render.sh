#!/bin/bash
# usage: ./render.sh NAME SEED   -> ../videos/NAME.mp4 + out/check.png
set -euo pipefail
cd "$(dirname "$0")"; NAME=$1; SEED=${2:-7}; mkdir -p out ../videos
[ -d node_modules ] || npm install --no-audit --no-fund
python3 -c 'import numpy' 2>/dev/null || pip install --break-system-packages -q numpy
python3 music.py "$SEED"
ffmpeg -y -loglevel error -i public/raw.wav -af loudnorm=I=-16:TP=-1.5 -ar 48000 public/music.wav; rm public/raw.wav
BIN=$(find -L /opt/pw-browsers "$HOME/.cache/ms-playwright" -type f \( -name chrome-headless-shell -o -name headless_shell \) 2>/dev/null | head -1 || true)
rm -rf build; npx remotion bundle src/index.jsx --out-dir build
npx remotion render build Reel "../videos/$NAME.mp4" --codec=h264 --crf=18 --pixel-format=yuv420p ${BIN:+--browser-executable="$BIN"}
F="../videos/$NAME.mp4"
ffmpeg -y -loglevel error -i "$F" -vf "select='not(mod(n-20,75))',scale=360:-1,tile=6x2" -frames:v 1 out/check.png
S=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$F" | tr -d "\n" | sed "s/,$//"); D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F")
VOL=$(ffmpeg -hide_banner -i "$F" -af volumedetect -vn -f null - 2>&1 | sed -n 's/.*mean_volume: \(.*\) dB/\1/p')
echo "size=$S duration=$D mean_volume=$VOL"
[ "$S" = "1080,1920" ] || { echo "FAIL size"; exit 1; }
python3 - "$D" "$VOL" <<'P'
import sys
d,v=map(float,sys.argv[1:]); assert 28<=d<=32,"FAIL duration"; assert -30<v<-8,"FAIL volume"; print("CHECK OK")
P
