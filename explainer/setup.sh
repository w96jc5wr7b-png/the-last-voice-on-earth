#!/bin/bash
# setup.sh WORK   voice model, speech model, python and node packages (about 1.5 GB, free, no account)
set -e; cd "$(dirname "$0")"; W=$1; mkdir -p $W/whisper
H=https://huggingface.co; get(){ [ -s "$1" ] || curl -fsSL --retry 2 -o "$1" "$2"; }
for v in am_michael am_puck; do get $W/$v.bin $H/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/voices/$v.bin & done
get $W/model.onnx $H/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model.onnx &
for f in model.bin config.json tokenizer.json vocabulary.txt; do get $W/whisper/$f $H/Systran/faster-whisper-base.en/resolve/main/$f & done
( [ -d $W/k ] || uv venv -q $W/k; uv pip install -q --python $W/k/bin/python kokoro-onnx faster-whisper soundfile numpy scipy ) &
npm i --silent --no-audit --no-fund & wait; ls $W $W/whisper
