# sh.sh OUT ids... : 6 frames per clip, one row each
o=$1;shift;i="";f="";n=0
for s in $@; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ko/$s.mp4); i="$i -i ko/$s.mp4"; f="$f[$n:v]fps=6/$d,scale=230:-1,tile=6x1:padding=3[r$n];"; n=$((n+1)); done
r=$(for k in $(seq 0 $((n-1)));do printf "[r$k]";done); ffmpeg -v error -y $i -filter_complex "$f${r}vstack=$n" -frames:v 1 pk/$o.png
