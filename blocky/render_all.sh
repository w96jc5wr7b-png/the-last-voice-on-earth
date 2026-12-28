#!/bin/bash
# render_all.sh PART TIMELINE OUTDIR   all shots, three at a time, each to its own 1080x1920 file
cd "$(dirname "$0")"; node -e "console.log(JSON.parse(require('fs').readFileSync('$2')).shots.map(s=>s.id).join('\n'))" | xargs -P "${JOBS:-3}" -I{} node render.mjs $1 $2 $3 {}
echo "PART $1 RENDERED"
