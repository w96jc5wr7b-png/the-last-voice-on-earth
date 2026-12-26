// Stick-figure people for "Sa Bawat Biyahe": big pale heads, thick outlines, real clothes, thin limbs. Pure functions of the pose, drawn on Canvas 2D.
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,u)=>a+(b-a)*u;
export const ease=(t,a=0,b=1)=>{const u=clamp((t-a)/(b-a));return u*u*(3-2*u)};
export const rand=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const INK='#2a2327',LIMB='#3b2b2a';
export const path=(g,p,close=1)=>{g.beginPath();p.forEach((q,i)=>i?(q.length===2?g.lineTo(...q):q.length===4?g.quadraticCurveTo(...q):g.bezierCurveTo(...q)):g.moveTo(...q));if(close)g.closePath()};
export const shape=(g,p,f,o=7,c=INK)=>{path(g,p);if(f){g.fillStyle=f;g.fill()}if(o){g.lineWidth=o;g.strokeStyle=c;g.lineJoin='round';g.stroke()}};
const grad=(g,y0,y1,a,b)=>{const q=g.createLinearGradient(0,y0,0,y1);q.addColorStop(0,a);q.addColorStop(1,b);return q};
const line=(g,p,w,c)=>{g.lineCap=g.lineJoin='round';g.lineWidth=w;g.strokeStyle=c;path(g,p,0);g.stroke()};
// two-bone reach: returns the elbow / knee
const ik=(a,b,l1,l2,bend)=>{let dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1;const m=(l1+l2)*.999;if(d>m){b=[a[0]+dx*m/d,a[1]+dy*m/d];dx=b[0]-a[0];dy=b[1]-a[1];d=m}const q=Math.acos(clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1)),A=Math.atan2(dy,dx)+q*bend;return[[a[0]+Math.cos(A)*l1,a[1]+Math.sin(A)*l1],b]};
const strands=(g,seed,n,box,c)=>{const r=rand(seed);g.lineWidth=2.2;for(let i=0;i<n;i++){const x=lerp(box[0],box[2],r()),y=lerp(box[1],box[3],r()),L=24+r()*46;g.strokeStyle=r()<.4?c[0]:c[1];g.globalAlpha=.25+r()*.4;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+x*.05-4,y+L*.5,x+x*.1+r()*8-4,y+L);g.stroke()}g.globalAlpha=1};
const hairFill=(g,p,k,box,o=7)=>{const h=k.hairC||['#2c2527','#4d4246','#15100f'];shape(g,p,h[0],0);g.save();path(g,p);g.clip();strands(g,(k.seed||1)*7+3,130,box,[h[1],h[2]]);g.restore();shape(g,p,null,o)};
// head is about 300 wide and 330 tall around (0,0); chin at y=150
const HEAD=[[-138,-20],[-140,70,-108,128,-52,146],[0,158,52,146],[108,128,140,70,138,-20],[136,-120,70,-162,0,-162],[-70,-162,-136,-120,-138,-20]];
const HAIR={
 short(g,k,T){hairFill(g,[[-146,40],[-158,-60,-140,-150,-60,-178],[-30,-190,10,-186],[26,-222],[46,-184],[120,-172,158,-90,146,40],[122,34],[126,-10,118,-54],[92,-70,70,-96],[0,-70,-84,-92],[-108,-66,-118,-40],[-126,0,-122,34]],k,[-160,-220,160,40]);for(const x of[-70,-24,24,70])line(g,[[x*.7,-172],[x,-150,x*1.12,-112]],5,'#5d5156')},
 fringe(g,k){hairFill(g,[[-146,50],[-160,-70,-140,-160,-50,-184],[40,-200,140,-170,148,-50],[150,10,144,50],[122,40],[126,-10,112,-50],[70,-40,34,-84],[10,-40,-50,-44],[-46,-64,-34,-80],[-80,-40,-118,-34],[-126,0,-122,44]],k,[-160,-200,160,50])},
 buzz(g,k){hairFill(g,[[-142,-6],[-150,-110,-90,-176,0,-176],[90,-176,150,-110,142,-6],[128,-14],[122,-80,70,-104,0,-104],[-70,-104,-122,-80,-128,-14]],k,[-160,-180,160,0])},
 bangs(g,k){hairFill(g,[[-148,60],[-164,-70,-130,-184,0,-186],[130,-184,164,-70,148,60],[122,56],[128,0,120,-44],[60,-34,20,-58],[-30,-26,-118,-40],[-128,0,-122,56]],k,[-160,-190,160,60])},
 part(g,k){hairFill(g,[[-148,70],[-166,-70,-130,-184,0,-186],[130,-184,166,-70,148,70],[120,66],[130,-10,100,-60],[40,-86,-40,-128],[-60,-80,-116,-50],[-130,0,-122,66]],k,[-160,-190,160,70])},
 grey(g,k){hairFill(g,[[-146,20],[-160,-90,-110,-180,0,-182],[110,-180,160,-90,146,20],[124,10],[118,-70,60,-104,0,-112],[-60,-104,-118,-70,-124,10]],k,[-160,-190,160,20])},
};
const BACK={ // hair that hangs behind the head
 long(g,k,s){hairFill(g,[[-150,-60],[-190,120,-150+s,250],[-60+s,290,60+s,280],[170+s,262,176,120,150,-60]],k,[-180,-80,180,290])},
 pony(g,k,s){hairFill(g,[[90,-130],[230,-150,236+s,20],[230+s,120,176+s*1.4,190],[190+s,90,150,20],[130,-40,90,-70]],k,[90,-150,240,190]);g.fillStyle=k.tie||'#d8455a';g.beginPath();g.arc(118,-112,20,0,7);g.fill();g.lineWidth=6;g.strokeStyle=INK;g.stroke()},
 tails(g,k,s){for(const q of[-1,1]){hairFill(g,[[q*120,-70],[q*230,-90,q*226+s,40],[q*216+s,120,q*166+s,150],[q*180,70,q*130,-10]],k,q>0?[110,-90,230,150]:[-230,-90,-110,150]);g.fillStyle=k.tie||'#ff6f91';g.beginPath();g.arc(q*138,-50,20,0,7);g.fill();g.lineWidth=6;g.strokeStyle=INK;g.stroke()}},
 bun(g,k){const p=[[-54,-170],[-60,-250,0,-250],[60,-250,54,-170]];hairFill(g,p,k,[-60,-250,60,-170])},
};
function face(g,k,f,t){
 const T=(f.turn||0)*34,wet=f.wide||0;g.save();g.translate(T,(f.nod||0)*16);
 const bl=((t*.29+(k.seed||0)*.17)%1),bq=bl<.05?Math.abs(bl/.025-1):1,blink=f.eye!==0?.06+.94*bq*bq*(3-2*bq):1,E=f.eye??1;
 if(f.blush??k.blush){for(const s of[-1,1]){const q=g.createRadialGradient(s*82,44,0,s*82,44,40);q.addColorStop(0,`rgba(235,96,96,${.34*(f.blush??1)})`);q.addColorStop(1,'rgba(235,96,96,0)');g.fillStyle=q;g.fillRect(s*82-44,0,88,88)}}
 for(const s of[-1,1]){const x=s*54,y=2;
  if(E<0){line(g,[[x-28,y+6],[x,y-24,x+28,y+6]],9,INK)}                         // happy arc
  else if(E===0||E*blink<.12){line(g,[[x-28,y+2],[x,y+(f.sleep?12:4),x+28,y+2]],9,INK)}
  else if(k.dot&&!wet){g.fillStyle=INK;g.beginPath();g.ellipse(x+(f.px||0)*8,y+(f.py||0)*7,11,17*Math.min(1,E),0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(x+(f.px||0)*8+4,y-6,4,0,7);g.fill()}
  else{const h=30*E*(1+wet*.25),w=27*(1+wet*.12);g.save();g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.fillStyle='#fff';g.fill();if(E<.75){g.beginPath();g.rect(x-w-4,y+h-h*2*E-6,w*2+8,h*2+10);}g.save();g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.clip();g.fillStyle=INK;g.beginPath();g.ellipse(x+(f.px||0)*11,y+(f.py||0)*10,15-wet*3,19-wet*4,0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(x+(f.px||0)*11+5,y+(f.py||0)*10-8,5.5,0,7);g.fill();if(f.tear){g.fillStyle='rgba(150,210,255,.75)';g.beginPath();g.ellipse(x,y+h,w,h*.55,0,0,7);g.fill()}g.restore();g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.lineWidth=7;g.strokeStyle=INK;g.stroke();g.restore()}
  if(k.lash&&E!==0){for(const a of[0,1])line(g,[[x+s*(26-a*5),y-14-a*9],[x+s*(42-a*6),y-24-a*12]],6,INK)}
  const by=-52-(f.bh||0)*14,b=(f.brow||0)*16;line(g,[[x-s*28,by+b],[x,by-9,x+s*28,by-b*.5]],k.browW||8,INK);          // brow>0 angry, <0 worried
  if(f.tear){const n=f.tear;g.fillStyle='rgba(140,205,250,.85)';g.fillRect(x-8,y+30,15,Math.min(1,n)*96);const u=(t*.8+(s>0?.45:0))%1;g.beginPath();g.ellipse(x,y+34+u*100,10,15,0,0,7);g.fill();g.strokeStyle='rgba(70,140,200,.8)';g.lineWidth=3;g.stroke()}
  if(f.sweat){const u=(t*.45+(s>0?.5:0))%1;g.fillStyle=`rgba(130,200,245,${1-u*.6})`;g.beginPath();g.ellipse(s*112,-60+u*130,9,15,0,0,7);g.fill();g.strokeStyle='rgba(60,130,190,.8)';g.lineWidth=3;g.stroke()}
  if(f.tired)line(g,[[x-20,y+42],[x,y+50,x+20,y+42]],4,'rgba(60,40,60,.45)');
 }
 if(k.glasses){for(const s of[-1,1]){g.beginPath();g.arc(s*54,4,42,0,7);g.lineWidth=6;g.strokeStyle='#6a5a52';g.stroke()}line(g,[[-12,0],[12,0]],6,'#6a5a52')}
 if(k.stubble){g.fillStyle='rgba(70,60,60,.45)';const r=rand(4);for(let i=0;i<16;i++){const a=.35+r()*2.4;g.beginPath();g.arc(Math.cos(a)*72*(.7+r()*.4),88+Math.sin(a)*36,3,0,7);g.fill()}}
 if(k.wrinkle)for(const s of[-1,1])line(g,[[s*56,72],[s*68,88,s*60,106]],4,'rgba(60,45,45,.5)');
 // mouth: m 0..1 open, c -1..1 curve
 const m=clamp(f.m||0),c=f.c||0,y=92;
 if(k.mask){}
 else if(m>.1){const w=(f.wideM??1)*(36+18*Math.max(0,c)+m*6),h=14+m*46,up=c*12;path(g,[[-w,y-up],[0,y+up*.6-(c<0?10:0),w,y-up],[w*.86,y+h,0,y+h],[-w*.86,y+h,-w,y-up]]);g.fillStyle='#3a1218';g.fill();g.save();g.clip();g.fillStyle='#d9606c';g.beginPath();g.ellipse(0,y+h+4,w*.62,h*.45,0,0,7);g.fill();g.fillStyle='#fff';path(g,[[-w,y-up-9],[0,y+up*.6-20,w,y-up-9],[w,y-up+9],[0,y+up*.6+12-(c<0?10:0),-w,y-up+9]]);g.fill();g.strokeStyle='#b9aeb0';g.lineWidth=2.5;for(let i=-3;i<4;i++){g.beginPath();g.moveTo(i*w/3.6,y-30);g.lineTo(i*w/3.6,y+up*.3+1);g.stroke()}g.restore();path(g,[[-w,y-up],[0,y+up*.6-(c<0?10:0),w,y-up],[w*.86,y+h,0,y+h],[-w*.86,y+h,-w,y-up]]);g.lineWidth=7;g.strokeStyle=INK;g.lineJoin='round';g.stroke()}
 else{const w=(f.wideM??1)*(30+12*Math.abs(c)),q=f.quiv?Math.sin(t*26)*3:0;line(g,[[-w,y-c*9],[0,y+c*20+q,w,y-c*9]],8,INK)}
 if(k.tache){g.fillStyle=INK;path(g,[[-46,78],[-20,52,0,66],[20,52,46,78],[20,74,0,78],[-20,74,-46,78]]);g.fill()}
 g.restore();
 if(k.mask){const M=[[-137,30],[-60,14,0,34],[60,14,137,30],[136,90,96,136,46,148],[0,158,-46,148],[-96,136,-136,90,-137,30]];shape(g,M,'#3d4650');for(const q of[62,88,112])line(g,[[-84+T*.6,q],[0+T*.6,q+12,84+T*.6,q]],3,'#2a3138');}
}
function helmet(g,k,T){const c=k.helmet;const p=[[-158,64],[-176,-80,-120,-206,0,-206],[120,-206,176,-80,158,64],[140,92,118,66],[126,-20,104,-66],[0,-96,-104,-66],[-126,-20,-118,66],[-140,92,-158,64]];shape(g,p,c[0],9);g.save();path(g,p);g.clip();g.fillStyle=c[1];g.fillRect(-26+T*.8,-220,52,150);const q=g.createLinearGradient(-160,-200,160,60);q.addColorStop(0,'rgba(255,255,255,.42)');q.addColorStop(.35,'rgba(255,255,255,0)');q.addColorStop(1,'rgba(0,0,0,.32)');g.fillStyle=q;g.fillRect(-180,-220,360,330);g.restore();shape(g,p,null,9);
 shape(g,[[-122+T*.3,-74],[-116+T*.3,-122,0+T*.3,-138],[116+T*.3,-122,122+T*.3,-74],[0+T*.3,-104,-122+T*.3,-74]],'rgba(70,92,112,.78)',7)}
function cap(g,k,T){shape(g,[[-150,-44],[-160,-190,0,-196],[160,-190,150,-44],[0,-84,-150,-44]],'#1f2226',8);shape(g,[[-120+T*1.6,-66],[0+T*1.6,-104,120+T*1.6,-66],[126+T*2.4,-26,0+T*2.4,-40],[-126+T*2.4,-26,-120+T*1.6,-66]],'#15171a',8)}
export const backHair=(g,k,f,t)=>{if(k.back&&!(k.helmet&&f.helm!==0&&k.back!=='long'))BACK[k.back](g,k,Math.sin(t*1.8+(k.seed||0))*5-(f.sway||0))};
export function head(g,k,f={},t=0){const T=(f.turn||0)*34;
 const q=g.createRadialGradient(-30,-50,30,0,0,210);q.addColorStop(0,k.skin||'#fdf7f1');q.addColorStop(.72,k.skin||'#f6ebe3');q.addColorStop(1,k.skinD||'#d8c4b9');shape(g,HEAD,q,10);
 g.save();path(g,HEAD);g.clip();if(f.fever){const z=g.createLinearGradient(0,-150,0,60);z.addColorStop(0,`rgba(226,72,60,${.42*f.fever})`);z.addColorStop(1,'rgba(226,72,60,0)');g.fillStyle=z;g.fillRect(-150,-170,300,260)}g.restore();
 face(g,k,f,t);
 if(k.helmet&&f.helm!==0)helmet(g,k,T);else if(k.cap)cap(g,k,T);else{g.save();g.translate(T*.35,0);HAIR[k.hair](g,k);g.restore()}
 if(f.cloth){shape(g,[[-92,-92],[0,-112,92,-92],[96,-44],[0,-62,-96,-44]],'#bfe3ee',7);line(g,[[-84,-78],[0,-98,84,-78]],3,'#7fb6c8')}
 if(k.flower){for(let i=0;i<5;i++){g.fillStyle='#ff86a6';g.beginPath();g.arc(-96+Math.cos(i*1.257)*15,-112+Math.sin(i*1.257)*15,12,0,7);g.fill()}g.fillStyle='#ffd75a';g.beginPath();g.arc(-96,-112,9,0,7);g.fill()}
}
const knit=(g,x0,y0,x1,y1)=>{g.strokeStyle='rgba(0,0,0,.07)';g.lineWidth=1.5;for(let y=y0;y<y1;y+=5){g.beginPath();g.moveTo(x0,y);g.lineTo(x1,y);g.stroke()}for(let x=x0;x<x1;x+=5){g.beginPath();g.moveTo(x,y0);g.lineTo(x,y1);g.stroke()}};
// person: feet on (0,0). p: {hip:[x,y], lean, tilt, f, hL,hR,fL,fR (targets; hands are relative to the hips, feet to the ground), bL,bR,kL,kR bends, front:'L'|'R'|'both'|''}
export const HIP=-262,HS=.87;
// ---- motion: every pose target runs through a spring, so changes flow, overshoot a little and settle; living noise and speech energy go on top
export const M={now:0,dt:0,key:'',tag:'',n:{},st:{},heads:{},inv:null};
const wob=(t,a,b=0)=>Math.sin(t*.83+a*2.1+b)*.5+Math.sin(t*1.37+a*5.3+b*2)*.32+Math.sin(t*2.21+a*1.7)*.18;
const FK={turn:12,nod:14,px:20,py:20,brow:14,bh:12,c:13,eye:26,wide:16,tear:5,sweat:6,fever:3,wideM:14};
function alive(k,x,y,s,p,t){
 const id=M.key+M.tag+'/'+k.seed,i=M.n[id]=(M.n[id]||0)+1,key=id+'#'+i;let S=M.st[key];const dt=M.dt;
 if(!S||dt<=0||dt>.2||Math.abs(S.x-x)>110||Math.abs(S.s/s-1)>.12||S.rot!==!!p.rot||S.flip!==!!p.flip)S=M.st[key]={v:{},x,y,s,rot:!!p.rot,flip:!!p.flip,vx:0,E:0};
 const sp=(n,T,w,z=.82)=>{let q=S.v[n];if(!q){S.v[n]=[T,0];return T}const m=Math.max(1,Math.round(dt*120)),h=dt/m;for(let j=0;j<m;j++){q[1]+=((T-q[0])*w*w-2*z*w*q[1])*h;q[0]+=q[1]*h}return q[0]};
 S.vx=dt>0?S.vx+((x-S.x)/dt-S.vx)*Math.min(1,dt*10):0;S.x=x;S.y=y;S.s=s;const f0=p.f||{},E=S.E=sp('E',f0.say||0,7,1),L=p.rot?.35:1,z=k.seed||0,R0=62;
 const rest=q=>[q*((k.w||62)+16),24],ge=q=>[q*(92+18*wob(t*2.1,z,q)),-58-46*Math.max(0,wob(t*2.6,z+3,q*2))];
 const hand=(n,T,q)=>{let A=T;if(!A){const e=E*(q>0?1:.75)*(p.rot||p.sit?0:.9),a=rest(q),b=ge(q);A=[a[0]+(b[0]-a[0])*e+wob(t,z,q)*3,a[1]+(b[1]-a[1])*e]}return[sp(n+'x',A[0],15,.78),sp(n+'y',A[1],15,.78)]};
 const o={...p,hL:hand('L',p.hL,-1),hR:hand('R',p.hR,1),lean:sp('lean',(p.lean||0)+wob(t*.8,z,1)*.012*L+E*wob(t*2.3,z,4)*.035*L,9),hip:[sp('hpx',(p.hip?.[0]||0)+wob(t*.6,z,2)*4*L,10),sp('hpy',p.hip?.[1]||0,14)]};
 const tl=(p.tilt||0)+wob(t,z)*.022*L+E*wob(t*2.6,z,7)*.075*L;o.tilt=sp('tilt',tl,11,.7);o.hx=sp('hx',(p.hx||0)+wob(t*.9,z,3)*2.5*L,12);o.hy=sp('hy',(p.hy||0)-E*3,14);
 const f={...f0};f.turn=(f0.turn||0)+wob(t*.7,z,5)*.07;f.nod=(f0.nod||0)+E*wob(t*3.4,z,6)*.4;f.bh=(f0.bh||0)+E*(.35+.4*wob(t*2.9,z,8));for(const n in FK)if(f[n]!==undefined&&!(n==='eye'&&f.eye===0&&S.v.eye===undefined))f[n]=sp(n,+f[n]||0,FK[n],1);
 if(f0.eye===0&&Math.abs(f.eye)<.1)f.eye=0;f.sway=(sp('sway',clamp(S.vx*(p.flip?-1:1)*.06,-26,26)+(S.v.tilt[1]||0)*26,7,.45));o.f=f;return o}
export function person(g,k,x,y,s,p={},t=0){p=alive(k,x,y,s,p,t);
 {const h=M.inv?M.inv.multiply(g.getTransform()):0;if(h&&!p.rot){const q=h.transformPoint(new DOMPoint(x+(p.hip[0]+(p.hx||0))*s*(p.flip?-1:1),y+(HIP+p.hip[1]-205*(k.tall||1)-134)*s*(k.size||1)));const z=s*(k.size||1)*h.d;if(!M.heads[k.seed]||z>M.heads[k.seed][2])M.heads[k.seed]=[q.x,q.y,z]}}
 g.save();g.translate(x,y);g.scale(s*(p.flip?-1:1)*(k.size||1),s*(k.size||1));if(p.rot){g.translate(0,p.pivot??0);g.rotate(p.rot);g.translate(0,-(p.pivot??0))}
 const br=Math.sin(t*2.1+(k.seed||0)*2)*2*(p.still?0:1),hip=[p.hip?.[0]||0,HIP+(p.hip?.[1]||0)],lean=p.lean||0,legs=k.legs||'#46536e';
 if(p.shadow!==0&&!p.rot){g.fillStyle=`rgba(10,10,30,${p.shadow??.3})`;g.beginPath();g.ellipse(hip[0]+36,2,140,19,0,0,7);g.fill()}
 const leg=(s,foot,bend)=>{const a=[hip[0]+s*24,hip[1]-6],[kn,b]=ik(a,[foot[0],foot[1]-12],122,123,bend);line(g,[a,kn,b],k.bare?17:23,INK);if(!k.bare)line(g,[a,kn,b],14,legs);else line(g,[a,kn,b],11,LIMB);if(k.socks){const m=[lerp(kn[0],b[0],.6),lerp(kn[1],b[1],.6)];line(g,[m,b],13,'#fff')}const d=p.toe??1;shape(g,[[b[0]-13,b[1]+15],[b[0]-16,b[1]-13,b[0]+d*4,b[1]-13],[b[0]+d*42,b[1]-6,b[0]+d*36,b[1]+15]],k.shoe||'#f4f1ee',6)};
 const L=205*(k.tall||1),sh=[hip[0]+Math.sin(lean)*L,hip[1]-Math.cos(lean)*L-br],W=k.w||62;
 const arm=(s,h,bend)=>{const a=[sh[0]+s*(W-14)*Math.cos(lean),sh[1]+34+s*(W-14)*Math.sin(lean)],T=h?[hip[0]+h[0],hip[1]+h[1]]:[a[0]+s*30+Math.sin(t*1.3+s)*2,hip[1]+22],E=[1,-1].map(q=>ik(a,T,112,112,q)),sc=e=>e[0][1]+s*(e[0][0]-a[0])*1.2,[el,b]=sc(E[0])>sc(E[1])?E[0]:E[1];   // the elbow falls down and outwards
  line(g,[a,el,b],17,INK);line(g,[a,el,b],10,k.tattoo?'#c9a58c':LIMB);
  if(k.sleeve!=='none'){const q=k.sleeve==='long'?[a,el,[lerp(el[0],b[0],.86),lerp(el[1],b[1],.86)]]:[a,[lerp(a[0],el[0],.62),lerp(a[1],el[1],.62)]];line(g,q,42,INK);line(g,q,30,k.slv||k.top);if(k.sleeve==='long'){const m=[lerp(el[0],b[0],.5),lerp(el[1],b[1],.5)],n=[lerp(el[0],b[0],.62),lerp(el[1],b[1],.62)];if(k.stripe){g.lineCap='butt';g.lineWidth=30;g.strokeStyle=k.stripe;g.beginPath();g.moveTo(...m);g.lineTo(...n);g.stroke()}}}
  if(k.tattoo){g.strokeStyle='#26343c';g.lineWidth=3;for(let i=1;i<6;i++){const u=i/6.5,m=[lerp(el[0],b[0],u),lerp(el[1],b[1],u)];g.beginPath();g.moveTo(m[0]-5,m[1]-5);g.lineTo(m[0]+5,m[1]);g.lineTo(m[0]-5,m[1]+5);g.stroke()}}
  g.fillStyle=k.skin||'#f6ebe3';g.beginPath();g.arc(b[0],b[1],15,0,7);g.fill();g.lineWidth=6;g.strokeStyle=INK;g.stroke();
  if(p.hold){const q=p.hold[s<0?'L':'R'];if(q){g.save();g.translate(...b);q(g,Math.atan2(b[1]-el[1],b[0]-el[0]));g.restore()}}};
 const fr=p.front??'both',aL=()=>arm(-1,p.hL,p.bL??1),aR=()=>arm(1,p.hR,p.bR??-1);
 if(p.legs!==0){leg(-1,p.fL||[-26,0],p.kL??-1);leg(1,p.fR||[28,0],p.kR??-1)}
 {g.save();g.translate(...hip);g.rotate(lean);g.translate(p.hx||0,-L-br-134+(p.hy||0));g.rotate((p.tilt||0)-lean*.75);g.scale(HS,HS);backHair(g,k,p.f||{},t);g.restore()}
 if(fr!=='both'&&fr!=='L')aL();if(fr!=='both'&&fr!=='R')aR();
 // neck, then torso in the leaning frame
 g.save();g.translate(...hip);g.rotate(lean);const H=-L-br,w=W,b=k.belly||w-4;
 if(k.skirt){const sw=(p.fL&&p.fR)?(p.fR[0]-p.fL[0])*.12:0;const S=[[-b,-34],[b,-34],[b+34+sw,k.skirtL||74],[0,(k.skirtL||74)+14,-b-34+sw,k.skirtL||74]];if(p.sit)shape(g,[[-b,-34],[b,-34],[b+90,10],[b+84,52],[-b-6,44]],k.skirt);else{shape(g,S,k.skirt);for(let i=-1;i<2;i++)line(g,[[i*b*.5,-24],[i*(b*.5+18)+sw,k.skirtL||74]],3,'rgba(0,0,0,.28)')}}
 line(g,[[0,H+20],[0,H-22]],30,INK);line(g,[[0,H+20],[0,H-22]],19,k.skin||'#efe1d6');
 const B=[[-w+14,H+4],[-w-2,H+10,-w,H+44],[-b,-60,-b,2],[0,12,b,2],[b,-60,w,H+44],[w+2,H+10,w-14,H+4],[0,H+18,-w+14,H+4]];shape(g,B,grad(g,H,0,k.top,k.topD||k.top),0);
 g.save();path(g,B);g.clip();knit(g,-w,H,w,4);k.front&&k.front(g,H,w,b);g.fillStyle='rgba(20,12,40,.17)';path(g,[[w*.35,H],[w*.15,H*.5,w*.5,8],[w+30,8],[w+30,H]]);g.fill();g.restore();shape(g,B,null,8);
 if(!k.skirt&&!k.dress){shape(g,[[-b,-8],[0,2,b,-8],[b,18],[0,34,-b,18]],legs,7)}
 if(k.vest)k.vest(g,H,w,b);
 g.save();g.translate(p.hx||0,H-134+(p.hy||0));g.rotate((p.tilt||0)-lean*.75);g.scale(HS,HS);head(g,k,p.f||{},t);g.restore();
 g.restore();
 if(fr==='both'||fr==='L')aL();if(fr==='both'||fr==='R')aR();
 g.restore()}
export const walk=(t,sp=1,a=70)=>{const u=t*sp*Math.PI*2,F=q=>{const s=Math.sin(u+q),c=Math.cos(u+q);return[s*a,-Math.max(0,c)*34]};return{fL:F(0),fR:F(Math.PI),hip:[0,-6*Math.abs(Math.cos(u))+4],hL:[-30-Math.sin(u)*60,10],hR:[30+Math.sin(u)*60,10],kL:-1,kR:-1,bL:1,bR:1,front:'L',tilt:Math.sin(u*2)*.02}};
const collar=c=>(g,H)=>{for(const s of[-1,1])shape(g,[[0,H+26],[s*46,H-6],[s*52,H+30],[s*20,H+52]],c,5)};
const buttons=(g,H,c='#fff')=>{line(g,[[0,H+30],[0,4]],3,'rgba(0,0,0,.3)');for(let y=H+60;y<0;y+=42){g.fillStyle=c;g.beginPath();g.arc(8,y,5,0,7);g.fill()}};
const band=(g,H,w,y,c,h=20)=>{g.fillStyle=c;g.fillRect(-w-4,H+y,w*2+8,h)};
const R=(g,H,w)=>{band(g,H,w,92,'#f4e04b',11);band(g,H,w,103,'#f3f6f8',9);line(g,[[0,H+84],[0,8]],5,'rgba(10,30,60,.6)');g.fillStyle='#fff';g.font='900 21px Poppins,"Liberation Sans",sans-serif';g.textAlign='center';{const M=g.getTransform();if(M.a*M.d-M.b*M.c<0)g.scale(-1,1);g.fillText('RIDER',0,H+70);if(M.a*M.d-M.b*M.c<0)g.scale(-1,1)}};
const ribbon=(g,H,c)=>{collar('#fff')(g,H);shape(g,[[0,H+42],[-34,H+26],[-34,H+62]],c,5);shape(g,[[0,H+42],[34,H+26],[34,H+62]],c,5);shape(g,[[-6,H+46],[-14,H+96],[0,H+86],[14,H+96],[6,H+46]],c,5)};
const HB=['#2c2527','#4d4246','#15100f'],HN=['#3a2620','#6a4838','#1d110d'],HG=['#a9a5a6','#d8d5d6','#77727a'];
export const IVAN={seed:1,hair:'short',stubble:1,top:'#2f7ec4',topD:'#1f5c98',sleeve:'long',slv:'#2a6fb0',stripe:'#f4e04b',legs:'#3f4e6b',shoe:'#e9e6e2',front:R,helmet:['#f08a24','#fff4dc'],w:66,browW:10};
export const IVAN_HOME={...IVAN,helmet:null,sleeve:'short',top:'#e9e2d2',topD:'#cfc5b0',slv:'#c2513f',stripe:null,legs:'#6b7a5a',front:(g,H,w)=>{g.fillStyle='#c2513f';g.beginPath();g.ellipse(0,H,34,24,0,0,7);g.fill()}};
export const GELA={seed:2,hair:'part',back:'long',lash:1,blush:.6,top:'#a98bd0',topD:'#8568b2',sleeve:'short',legs:'#4a6288',shoe:'#fff',w:52,belly:44,size:.95,front:(g,H,w)=>{collar('#f7f1ff')(g,H);buttons(g,H)}};
export const JAJA={seed:3,hair:'bangs',back:'pony',lash:1,blush:.6,hairC:HN,top:'#fbfbfd',topD:'#dfe3ee',sleeve:'short',skirt:'#24406e',skirtL:84,bare:1,socks:1,shoe:'#26222a',w:50,belly:42,size:.88,front:(g,H)=>ribbon(g,H,'#24406e')};
export const JAJA_HOME={...JAJA,skirt:null,bare:0,socks:0,legs:'#7a4b5e',shoe:'#fff',top:'#58b3a6',topD:'#3d9184',front:(g,H,w)=>{band(g,H,w,70,'#fff',14);band(g,H,w,98,'#fff',14)}};
export const ANGEL={seed:4,hair:'bangs',back:'tails',lash:1,blush:1,top:'#ffd34f',topD:'#efb02c',sleeve:'short',skirt:'#e8743b',skirtL:70,bare:1,shoe:'#ff86a6',w:48,belly:46,size:.66,tall:.92,front:(g,H)=>{g.fillStyle='#fff';g.beginPath();g.arc(0,H+96,22,0,7);g.fill();g.fillStyle='#ff6f91';g.font='900 30px sans-serif';g.textAlign='center';g.fillText('♥',0,H+107)}};
export const BF={seed:5,hair:'fringe',top:'#3c4048',topD:'#2a2d34',sleeve:'long',legs:'#8a7a62',shoe:'#e14d43',w:60,front:(g,H)=>{shape(g,[[-40,H],[0,H+48,40,H],[52,H+30],[0,H+80,-52,H+30]],'#50555f',5);line(g,[[-14,H+60],[-14,H+110]],4,'#ddd');line(g,[[14,H+60],[14,H+104]],4,'#ddd')}};
export const PARE={seed:6,hair:'buzz',tache:1,top:'#d9553f',topD:'#b03c2b',sleeve:'short',legs:'#4d5a49',shoe:'#5a4334',w:74,belly:82,front:(g,H,w)=>{for(let i=0;i<4;i++)band(g,H,90,46+i*46,'#f1c75a',12)}};
export const RIDER2={seed:7,hair:'buzz',tache:1,top:'#3f9e5a',topD:'#2c7a42',slv:'#358a4d',stripe:'#f3f6f8',sleeve:'long',legs:'#2f3540',helmet:['#c8342c','#ffffff'],w:70,front:R};
export const RIDER3={...RIDER2,seed:17,tache:0,top:'#8a4fb0',topD:'#693a8a',slv:'#7a449c',helmet:['#2b2f38','#e8c23c']};
export const NENA={seed:8,hair:'bangs',back:'bun',blush:1,hairC:HN,lash:1,top:'#e87a9a',topD:'#c75a7b',sleeve:'short',skirt:'#5f7fb8',bare:1,shoe:'#8a5a3a',w:68,belly:76,size:.93,front:(g,H,w)=>{const r=rand(3);for(let i=0;i<26;i++){g.fillStyle='#fff';g.beginPath();g.arc((r()-.5)*w*2.4,H+20+r()*180,6,0,7);g.fill()}shape(g,[[-44,H+60],[44,H+60],[58,20],[-58,20]],'#fdf3dd',5)}};
export const MAAM={seed:9,hair:'part',back:'long',lash:1,hairC:HN,top:'#4fae9f',topD:'#37897c',sleeve:'long',legs:'#5a4a58',shoe:'#d8455a',w:56,belly:52,front:(g,H)=>collar('#d7f3ee')(g,H)};
export const SUKI={seed:10,hair:'grey',glasses:1,hairC:HB,blush:.8,top:'#f2a154',topD:'#d9812f',sleeve:'short',legs:'#5b6678',shoe:'#6b4a3a',w:72,belly:78,front:(g,H)=>{collar('#fff1df')(g,H);buttons(g,H)}};
export const SIR={seed:11,hair:'fringe',top:'#5a6fa8',topD:'#43558a',sleeve:'short',legs:'#3b3b46',shoe:'#fff',w:68,belly:70,browW:12,front:(g,H)=>{collar('#cdd8f5')(g,H);buttons(g,H)}};
export const LOLA={seed:12,hair:'grey',back:'bun',glasses:1,wrinkle:1,hairC:HG,blush:.7,top:'#c39ad6',topD:'#a279b8',sleeve:'long',skirt:'#7d5a94',skirtL:120,bare:1,shoe:'#6b4a3a',w:56,belly:60,size:.82};
export const HOLD={seed:13,hair:'buzz',cap:1,mask:1,tattoo:1,sleeve:'none',top:'#2c2f35',topD:'#1b1d22',legs:'#34363c',shoe:'#777',w:48,belly:40,browW:11};
export const SELLER={seed:14,hair:'bangs',back:'pony',lash:1,blush:.6,top:'#f7f3ee',topD:'#ded6cc',sleeve:'short',legs:'#2e2b33',shoe:'#222',w:54,belly:46,front:(g,H)=>{collar('#2e2b33')(g,H);g.fillStyle='#d8455a';g.fillRect(16,H+70,34,14)}};
export const TITSER={seed:15,hair:'grey',back:'bun',glasses:1,lash:1,hairC:HN,top:'#3e6fa8',topD:'#2b5385',sleeve:'long',skirt:'#2b3a58',bare:1,w:58,front:(g,H)=>collar('#fff')(g,H)};
const kid=(seed,hair,back,top,legs,o={})=>({seed,hair,back,top,topD:top,sleeve:'short',legs,shoe:'#fff',w:50,belly:46,size:.68,tall:.92,blush:1,dot:1,...o});
export const KIDS=[kid(21,'short',0,'#e8503a','#35507a'),kid(22,'bangs','tails','#7ecb6a','#8a4b6a',{lash:1}),kid(23,'fringe',0,'#4fa3e0','#6b5a3a'),kid(24,'buzz',0,'#f3c33a','#3a6a52')];
export const FRIENDS=[{...JAJA,seed:31,hair:'part',back:'long',hairC:HB,size:.9},{...BF,seed:32,hair:'short',size:.92,sleeve:'short',top:'#f2f4f8',topD:'#d5dae6',legs:'#24406e',front:(g,H)=>{collar('#fff')(g,H);buttons(g,H,'#99a')}},{...BF,seed:33,hair:'fringe',size:.94,sleeve:'short',top:'#f2f4f8',topD:'#d5dae6',legs:'#24406e',front:(g,H)=>{collar('#fff')(g,H);buttons(g,H,'#99a')}}];
export const CROWD=[SUKI,MAAM,{...PARE,seed:41,tache:0},NENA,{...SIR,seed:42},{...BF,seed:43},{...SELLER,seed:44},LOLA,{...PARE,seed:45,hair:'short',top:'#6a8f4c',topD:'#547539'}];
