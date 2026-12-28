# joins the shots, burns captions, adds THE END on black, muxes the mix.  usage: bash final.sh OUT.mp4
in="";f="";n=0
while read id d; do in="$in -i ko/$id.mp4"; f="$f[$n:v]trim=end_frame=$d,setpts=PTS-STARTPTS[s$n];"; g="$g[s$n]"; n=$((n+1)); done < <(python3 -c "
import json
t=0;p=0
for s in json.load(open('t.json'))['shots']:
    t+=s['dur'];e=round(t*30);print(s['id'],e-p);p=e")
printf '%s\n' "[Script Info]" "PlayResX: 1080" "PlayResY: 1920" "[V4+ Styles]" "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Spacing, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV" "Style: E,Inter Black,132,&H00FFFFFF,&H00000000,&H00000000,-1,14,1,0,0,5,0,0,0" "[Events]" "Format: Layer, Start, End, Style, Text" "Dialogue: 0,0:01:47.75,0:01:50.55,E,{\\fad(60,500)\\fscx104\\fscy104\\t(0,2800,\\fscx100\\fscy100)}THE END" > end.ass
ffmpeg -v error -y $in -i mix.wav -filter_complex "${f}${g}concat=n=$n,fps=30,setpts=PTS-STARTPTS,drawbox=c=black:t=fill:enable='gte(t,106.74)',tpad=stop_duration=4:color=black,trim=duration=110.6,ass=c.ass,ass=end.ass,format=yuv420p[v]" -map "[v]" -map $n:a -t 110.6 -c:v libx264 -preset medium -crf 21 -maxrate 5500k -bufsize 11M -c:a aac -b:a 192k -movflags +faststart "$1"
