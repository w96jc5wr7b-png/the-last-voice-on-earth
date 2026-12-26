#!/bin/bash
# WORK=dir PY=python render_all.sh OUT.mp4   four slices at once, then the soundtrack
cd "$(dirname "$0")"; ${PY:-python3} tight.py && ${PY:-python3} timeline.py || exit 1; ${PY:-python3} sound.py &
n=$(python3 -c "import json;T=json.load(open('$WORK/timeline.json'));print(round(T['total']*T['fps']))"); q=$(((n+3)/4))
for k in 0 1 2 3; do node render.mjs frames $WORK/part$k.mp4 $((k*q)) $(((k+1)*q)) & done; wait
for k in 0 1 2 3; do echo "file '$WORK/part$k.mp4'"; done > $WORK/parts.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i $WORK/parts.txt -i $WORK/mix.wav -c:v libx264 -preset medium -crf 24 -maxrate 1400k -bufsize 5000k -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$1" && echo RENDERED
