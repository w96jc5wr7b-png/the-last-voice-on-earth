# pk.sh OUT fracs id id ...  quick contact sheet, three shots at a time
S=/tmp/claude-0/s/331482154292/scratchpad/f; O=$1; F=$2; shift 2; rm -rf $S/pk/$O; mkdir -p $S/pk/$O
cd /home/user/the-last-voice-on-earth/blocky; printf '%s\n' "$@" | timeout 110 xargs -P 4 -I{} node render.mjs fridge $S/t.json $S/pk/$O {} $F
cd $S/pk/$O; n=$(echo $F | tr ',' '\n' | wc -l); i=0; for s in "$@"; do for k in $(seq 0 $((n-1))); do [ -f ${s}_$k.jpg ] && cp ${s}_$k.jpg $(printf 'z%03d.jpg' $i) && i=$((i+1)); done; done
ffmpeg -v error -y -i z%03d.jpg -vf "scale=360:-1,tile=${COL:-6}x${ROW:-2}:padding=4" -frames:v 1 ../$O.png
