#!/bin/bash
# RB=people-dir render_all.sh FILM TIMELINE OUTDIR   every shot at 1080x1920, four at a time, longest first
cd "$(dirname "$0")"; node -e "console.log(JSON.parse(require('fs').readFileSync('$2')).shots.sort((a,b)=>b.dur-a.dur).map(s=>s.id).join('\n'))" | xargs -P 4 -I{} node render.mjs $1 $2 $3 {}
echo "$1 RENDERED"
