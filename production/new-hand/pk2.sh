S=/tmp/claude-0/s/622524402587/scratchpad/hands; cd /home/user/the-last-voice-on-earth/blocky; mkdir -p $S/pk; FR=${FR:-.1,.4,.7,.95}
A="$*"; echo $A | tr ' ' '\n' | RW=1080 RH=1920 xargs -P4 -I{} timeout 280 node render.mjs hands $S/t2.json $S/pk {} $FR
cd $S/pk; in="";n=0; for i in $A; do ffmpeg -v error -y -i ${i}_%d.jpg -vf scale=230:-2,tile=5x1 -frames:v 1 r_$i.png; in="$in -i r_$i.png"; n=$((n+1)); done
[ $n -gt 1 ] && ffmpeg -v error -y $in -filter_complex vstack=$n ${O:-all}.png || cp r_$A.png ${O:-all}.png
