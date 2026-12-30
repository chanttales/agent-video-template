#!/usr/bin/env bash
# Install libraries and models (about 1.2 GB) into ~/.cache/tachverse-video. Safe to re-run.
set -euo pipefail
D="${1:-$HOME/.cache/tachverse-video}"; mkdir -p "$D"; cd "$D"
R=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
get(){ [ -d "$1" ] || { curl -fsSL -o "$1.part" "$R/$1.tar.bz2" && tar xjf "$1.part" && rm "$1.part"; }; }
get sherpa-onnx-whisper-small & a=$!
get sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12 & b=$!
{ [ -f rvm.onnx ] || { curl -fsSL -o rvm.part https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx && mv rvm.part rvm.onnx; }; } & c=$!
{ [ -f isnet.onnx ] || { curl -fsSL -o isnet.part https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx && mv isnet.part isnet.onnx; }; } & e=$!
{ python3 -c "import sherpa_onnx,onnxruntime,PIL,numpy" 2>/dev/null || pip install -q sherpa-onnx onnxruntime pillow numpy; } & d=$!
for p in $a $b $c $d $e; do wait $p; done
command -v ffmpeg >/dev/null || echo "WARNING: ffmpeg is missing"
echo "ready: $D"
