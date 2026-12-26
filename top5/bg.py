"""Cut the stock clips to the timeline as numbered 1080x1920 frames. usage: bg.py WORKDIR
Clips: WORKDIR/web/<id>.mp4 from https://mixkit.co/free-stock-video/ (Mixkit Stock Video Free License)."""
import json,sys,subprocess,pathlib
from concurrent.futures import ThreadPoolExecutor
W=pathlib.Path(sys.argv[1]); TL=json.load(open(W/"timeline.json")); F=30; (W/"bg").mkdir(exist_ok=True)
for f in (W/"bg").glob("*.jpg"): f.unlink()
low="scale=-2:900,crop=1080:900:{x}:0,pad=1080:1920:0:1020"      # sits at the bottom, scene.js fades its top edge
full="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
# segment: [(clip, first second, length (None = rest), layout, x)]
P={"intro":[(100283,0,None,low,330)],"n5":[(49878,0,None,full,0)],"n4":[(99994,1,None,full,0)],
"n3":[(100280,0,3.6,low,330),(100294,0,4.4,low,300),(100306,0,None,low,330)],"n2":[(100290,0,None,low,300)],
"n1":[(100280,6,3.8,low,330),(100306,0,None,low,330)],"outro":[(99974,2,None,full,0)]}
jobs=[]
for s in TL["segs"]:
    t=0 if s["id"]=="intro" else s["start"]
    for c,ss,d,v,x in P[s["id"]]:
        e=t+d if d else s["end"]; a,b=round(t*F),round(e*F); t=e
        jobs.append((c,ss,a,b,v.format(x=x)))
def run(j):
    c,ss,a,b,v=j; src=W/f"web/{c}.mp4"
    L=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)-ss-.15
    k=max(1,(b-a)/F/L)   # slow down a clip that is too short
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(ss),"-i",src,"-vf",f"setpts={k}*PTS,fps={F},{v},tpad=stop_mode=clone:stop_duration=2","-frames:v",str(b-a),"-q:v","3","-start_number",str(a),W/"bg/%05d.jpg"],check=True); print(c,a,b,f"slow x{k:.2f}")
with ThreadPoolExecutor(4) as p: list(p.map(run,jobs))
