// node render.mjs PART TIMELINE.json OUTDIR [ids] [preview]   renders each shot at 30 fps (or 3 stills)
import {createRequire} from 'module';const {chromium}=createRequire(import.meta.url)('playwright');import fs from 'fs';import path from 'path';import http from 'http';import {spawn} from 'child_process';
const [,,part,tl,out,ids,prev]=process.argv,root=path.dirname(new URL(import.meta.url).pathname),T=JSON.parse(fs.readFileSync(tl)),FPS=+process.env.FPS||30;fs.mkdirSync(out,{recursive:true});
const srv=http.createServer((q,s)=>{const f=path.join(root,q.url==='/'?'index.html':path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,b)=>{s.writeHead(e?404:200,{'content-type':{'.js':'text/javascript','.html':'text/html'}[path.extname(f)]||'application/octet-stream'});s.end(b)})}).listen(0,'127.0.0.1');await new Promise(r=>srv.on('listening',r));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const list=T.shots.filter(s=>!ids||ids==='all'||ids.split(',').includes(s.id));
for(const s of list){const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',s.id,e.message));p.on('console',m=>m.type()==='error'&&console.log('ERR',s.id,m.text()));await p.goto(`http://127.0.0.1:${srv.address().port}/`);await p.waitForFunction('window.ready');const full=!prev||s.id==='thumb',RW=+process.env.RW||1080,RH=+process.env.RH||1920,W=full?RW:RW>>1,H=full?RH:RH>>1,t0=Date.now();
 await p.evaluate(a=>window.start(...a),[part,s.id,W,H,s.dur,s.voice,s.words||[],s.end||s.dur]);
 if(prev==='clash'){const r={};for(let t=0;t<s.dur;t+=.2)for(const[k,v]of Object.entries(await p.evaluate(t=>window.clash(t),t)))if(!r[k]||r[k][0]<v)r[k]=[v,+t.toFixed(1)];console.log('CLASH',s.id,JSON.stringify(r))}
 else if(prev){let i=0;for(const u of prev==='preview'?[.12,.5,.88]:prev.split(',').map(Number))fs.writeFileSync(`${out}/${s.id}_${i++}.jpg`,Buffer.from(await p.evaluate(t=>window.frame(t),u*s.dur),'base64'))}
 else{const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',`${out}/${s.id}.mp4`]);const n=Math.ceil((s.dur+.3)*FPS);for(let i=0;i<n;i++){const d=Buffer.from(await p.evaluate(t=>window.frame(t),i/FPS),'base64');if(!ff.stdin.write(d))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 console.log(s.id,((Date.now()-t0)/1000).toFixed(1)+'s');await p.close()}
await b.close();srv.close();
