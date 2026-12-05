#!/usr/bin/env bash
# Instala lo que necesita el pipeline de Pepa Minera (idempotente).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p tools build out
if [ ! -x tools/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb ]; then
  curl -sSL -o tools/rhubarb.zip https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.13.0/Rhubarb-Lip-Sync-1.13.0-Linux.zip
  (cd tools && unzip -q -o rhubarb.zip && rm rhubarb.zip)
fi
python3 -c "import cv2" 2>/dev/null || pip install -q opencv-python-headless
python3 -c "import PIL, numpy" 2>/dev/null || pip install -q pillow numpy
command -v ffmpeg >/dev/null || { echo "Falta ffmpeg"; exit 1; }
echo "Listo: $(tools/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb --version)"
