#!/bin/sh
# One-time setup for render.py in a fresh workspace (idempotent).
set -e
cd "$(dirname "$0")/.."
pip install -q --break-system-packages kokoro-onnx soundfile cairocffi scipy torch torchaudio "coqui-tts[codec]" 2>&1 | grep -v WARNING || true
mkdir -p models
R=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f models/kokoro-v1.0.onnx ] || curl -sL -o models/kokoro-v1.0.onnx $R/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ] || curl -sL -o models/voices-v1.0.bin $R/voices-v1.0.bin
if [ ! -f models/indic_hi/fastpitch/best_model.pth ]; then
  curl -sL -o /tmp/hi.zip https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/hi.zip
  mkdir -p /tmp/indic && unzip -q -o /tmp/hi.zip -d /tmp/indic && mkdir -p models/indic_hi
  cp -r /tmp/indic/hi/* models/indic_hi/ && rm -rf /tmp/hi.zip /tmp/indic
fi
echo "setup ok"
