cd /tmp/claude-0/s/622524402587/scratchpad/hands; in="";f="";n=0
while read id d; do in="$in -t $d -i ko/$id.mp4"; f="$f[$n:v]"; n=$((n+1)); done < <(python3 -c "
from tl import CUT
for k,(a,b) in CUT.items():print(k,round(b-a,3))")
ffmpeg -v error -y $in -loop 1 -t 3.2 -i title.png -i mix.wav -filter_complex "${f}concat=n=$n,setpts=PTS-STARTPTS,fps=30[a];[a][$n:v]overlay=0:120:eof_action=pass,ass=k.ass[v]" -map "[v]" -map $((n+1)):a -c:v libx264 -preset fast -crf 19 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart new_hand.mp4
