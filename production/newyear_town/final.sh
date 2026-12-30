set -e
python3 - <<'P'
import json
T=json.load(open('tl.json'));S=T['shots'];n=len(S)
# frame-exact cuts, then subtitles
f=''.join(f"[{i}:v]trim=end_frame={round((s['start']+s['dur'])*30)-round(s['start']*30)},setpts=PTS-STARTPTS,setsar=1[a{i}];" for i,s in enumerate(S))
f+=''.join(f'[a{i}]' for i in range(n))+f"concat=n={n}:v=1:a=0,eq=saturation=1.06[v0];[{n}:v]fps=30,format=rgba[s];[v0][s]overlay=0:0:eof_action=pass,format=yuv420p[v]"
open('f.txt','w').write(f);open('in.txt','w').write(' '.join(f"-i v/{s['id']}.mp4" for s in S));open('dur.txt','w').write(str(T['dur']))
P
n=$(grep -o -- -i in.txt | wc -l)
ffmpeg -y -loglevel error $(cat in.txt) -f concat -i subs.txt -i mix.wav -filter_complex_script f.txt -map '[v]' -map $((n+1)):a -af loudnorm=I=-14:TP=-1.2:LRA=11 -ar 48000 -c:v libx264 -preset medium -crf 19 -profile:v high -c:a aac -b:a 192k -movflags +faststart -t $(cat dur.txt) out.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of compact out.mp4
