// usage: node render.mjs WORKDIR [sheet]   renders frames in 4 parallel parts, or test stills
import {createRequire} from 'module';import {spawn} from 'child_process';import fs from 'fs';
const {chromium}=createRequire(import.meta.url)('playwright');
const [,,W,mode]=process.argv,dir=new URL('.',import.meta.url).pathname,FPS=30,TL=JSON.parse(fs.readFileSync(W+'/timeline.json'));
const N=Math.floor(TL.T*FPS),P=4;
async function page(){const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.setContent('<canvas width=1080 height=1920></canvas>');await p.addScriptTag({path:dir+'scene.js'});await p.evaluate(t=>{window.TL=t},TL);return [b,p]}
const shot=(p,t)=>{const f=`${W}/bg/${String(Math.round(t*FPS)).padStart(5,0)}.jpg`,bg=fs.existsSync(f)?fs.readFileSync(f,'base64'):null;
return p.evaluate(async([t,bg])=>{let im=null;if(bg){im=new Image();im.src='data:image/jpeg;base64,'+bg;await im.decode()}frame(t,TL,im);return cv.toDataURL('image/jpeg',.93).slice(23)},[t,bg]).then(s=>Buffer.from(s,'base64'))};
if(mode){const [b,p]=await page();let i=0;for(const s of TL.segs)for(const f of s.id[0]=='n'?[.04,.5,.88]:[.6])fs.writeFileSync(`${W}/st${String(i++).padStart(2,0)}.jpg`,await shot(p,s.start+f*(s.end-s.start)));await b.close()}
else{await Promise.all([...Array(P).keys()].map(async k=>{const [b,p]=await page(),ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',`${W}/p${k}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=Math.floor(N*k/P);i<Math.floor(N*(k+1)/P);i++)if(!ff.stdin.write(await shot(p,i/FPS)))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()}));
fs.writeFileSync(W+'/l.txt',[...Array(P).keys()].map(k=>`file 'p${k}.mp4'`).join('\n'))}
