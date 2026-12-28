in="";f="";n=0
while read id d; do in="$in -t $d -i ko/$id.mp4"; f="$f[$n:v]"; n=$((n+1)); done < <(python3 -c "
import json
for s in json.load(open('k.json'))['shots']:print(s['id'],s['dur'])")
ffmpeg -v error -y $in -loop 1 -t 26.4 -i title.png -i kmix.wav -filter_complex "${f}concat=n=$n,setpts=PTS-STARTPTS,fps=30,pad=1080:1920:0:480:black[a];[a][$n:v]overlay=0:150:shortest=1,ass=k.ass[v]" -map "[v]" -map $((n+1)):a -t 26.4 -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart none_dialogue_sample.mp4
