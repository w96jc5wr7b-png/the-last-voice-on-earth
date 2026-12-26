const W=1080,H=1920,cv=document.querySelector('canvas'),c=cv.getContext('2d');
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),eo=x=>1-(1-cl(x))**3,back=x=>{x=cl(x)-1;return 1+2.7*x**3+1.7*x*x},R=i=>{const s=Math.sin(i*127.1+3.7)*43758.5453;return s-Math.floor(s)};
const D={intro:{h:265},n5:{h:205,n:5,t:['THE AVENGERS'],y:2012,s:'The first assembly'},n4:{h:42,n:4,t:['BLACK PANTHER'],y:2018,s:'First look at Wakanda'},n3:{h:345,n:3,t:['SPIDER-MAN:','NO WAY HOME'],y:2021,s:'The reunion'},n2:{h:275,n:2,t:['AVENGERS:','INFINITY WAR'],y:2018,s:'The ending'},n1:{h:22,n:1,t:['AVENGERS:','ENDGAME'],y:2019,s:'Everyone returns'},outro:{h:165}};
const col=(h,l=60,a=1,s=90)=>`hsla(${h},${s}%,${l}%,${a})`;
function txt(s,x,y,size,fill,{w=900,al='center',max=960,a=1}={}){c.save();c.globalAlpha*=a;c.font=`${w} ${size}px "Inter Display",Inter`;const m=c.measureText(s).width;if(m>max)c.font=`${w} ${size*max/m}px "Inter Display",Inter`;c.textAlign=al;c.textBaseline='middle';c.fillStyle=fill;c.fillText(s,x,y);c.restore()}
function glow(x,y,r,h,a){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col(h,60,a));g.addColorStop(1,col(h,50,0));c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)}
function crowd(t,j,h){// original audience silhouettes, rim lit
 for(let r=0;r<3;r++){const n=7+r,y=1760+r*75;for(let i=0;i<=n;i++){const k=r*20+i,x=(i+(r%2)*.5)*W/n,b=j*Math.abs(Math.sin(t*(5+R(k)*3)+k))*55,yy=y-b,s=52+r*7;
 c.fillStyle=`hsl(${h},35%,${11-r*3}%)`;c.strokeStyle=col(h,60,.5-r*.13);c.lineWidth=4;
 if(j>.3&&R(k+9)>.4){c.save();c.lineCap='round';c.lineWidth=26;c.strokeStyle=c.fillStyle;const sw=Math.sin(t*7+k)*22;c.beginPath();c.moveTo(x-s,yy+70);c.lineTo(x-s-22+sw,yy-95*j);c.moveTo(x+s,yy+70);c.lineTo(x+s+22+sw,yy-95*j);c.stroke();c.restore()}
 c.beginPath();c.arc(x,yy,s,0,7);c.fill();c.stroke();c.beginPath();c.ellipse(x,yy+140,s*1.75,95,0,0,7);c.fill()}}}
function wave(t,amp,h,y){c.lineCap='round';c.lineWidth=13;for(let i=0;i<41;i++){const x=90+i*22.5,e=Math.sin(Math.PI*i/40);const a=5+amp*e*(.35+.65*Math.abs(Math.sin(t*9+i*1.7)*Math.sin(t*5.3+i*.6)));c.strokeStyle=col(h+i*.8,62);c.beginPath();c.moveTo(x,y-a);c.lineTo(x,y+a);c.stroke()}}
function visual(id,t,d,h){const Y=1090;
 if(id=='n5'){const p=eo((t-5)/3.5);txt('OVER',540,Y-195,54,col(h,85),{w:700});txt('$'+(p*1.5).toFixed(2)+'B',540,Y-30,230,'#fff');c.fillStyle='#ffffff22';c.beginPath();c.roundRect(120,Y+125,840,40,20);c.fill();c.fillStyle=col(h);c.beginPath();c.roundRect(120,Y+125,Math.max(40,840*p),40,20);c.fill();txt('worldwide box office',540,Y+225,46,col(h,85),{w:600})}
 if(id=='n4'){for(let i=0;i<3;i++){const p=back((t-3.6-i*.35)/.6);if(t<3.6+i*.35)continue;const x=540+(i-1)*305,r=130*p,sq=Math.cos(Math.max(0,1-(t-3.6-i*.35)/1.4)*9);glow(x,Y-40,240,h,.35);c.save();c.translate(x,Y-40);c.scale(Math.max(.05,Math.abs(sq)),1);const g=c.createLinearGradient(-r,-r,r,r);g.addColorStop(0,'#fff3c4');g.addColorStop(.5,'#e0a526');g.addColorStop(1,'#8a5a0a');c.fillStyle=g;c.beginPath();c.arc(0,0,r,0,7);c.fill();c.strokeStyle='#fff6d6aa';c.lineWidth=6;c.beginPath();c.arc(0,0,r*.82,0,7);c.stroke();txt(i+1,0,6,130*p,'#4a2e00');c.restore();txt(['COSTUME','PRODUCTION','SCORE'][i],x,Y+150,44,'#fff',{w:800,max:285,a:cl(p)});}
  txt('3 OSCARS',540,Y+240,72,col(h,72),{a:cl((t-4.8)*2)})}
 if(id=='n3'){c.save();c.globalCompositeOperation='lighter';const p=eo((t-3.5)/2.5);[[-1,350],[0,45],[1,205]].forEach(([k,hh],i)=>{const x0=540+k*430,x1=540+k*(1-p)*330+Math.sin(t*1.5+i)*12*(1-p);const g=c.createLinearGradient(0,790,0,Y+200);g.addColorStop(0,col(hh,60,.75));g.addColorStop(1,col(hh,50,.12));c.fillStyle=g;c.beginPath();c.moveTo(x0-22,790);c.lineTo(x0+22,790);c.lineTo(x1+190,Y+180);c.lineTo(x1-190,Y+180);c.fill();c.fillStyle=col(hh,45,.4);c.beginPath();c.ellipse(x1,Y+180,190,50,0,0,7);c.fill()});c.restore();txt('3 GENERATIONS',540,Y+50,100,'#fff',{a:cl((t-5.8)*2)});txt('1 BIG SCREAM',540,Y+285,76,col(h,75),{a:cl((t-7)*2)})}
 if(id=='n2'){const a=t<4.2?170*eo(t/1):170*Math.exp(-(t-4.2)*2.2);wave(t,a,h,Y-20);txt('THEATERS WENT SILENT',540,Y+225,76,'#fff',{a:cl((t-6)*1.2)*.9})}
 if(id=='n1'){const a=30+190*eo((t-4)/3);wave(t,a,h,Y-10);txt('10+ YEARS. ONE CHEER.',540,Y+255,70,'#fff',{a:cl((t-6.5)*2)});}}
function frame(T0,TL,bgImg){const seg=TL.segs.find(s=>T0<s.end)||TL.segs.at(-1),id=seg.id,t=Math.max(0,T0-seg.start),d=seg.end-seg.start,o=D[id],h=o.h;
 const quiet=id=='n2'?cl((t-4.2)/2):0;
 c.globalAlpha=1;const bg=c.createLinearGradient(0,0,0,H);bg.addColorStop(0,`hsl(${h},60%,${9-quiet*4}%)`);bg.addColorStop(1,`hsl(${h+25},65%,4%)`);c.fillStyle=bg;c.fillRect(0,0,W,H);
 if(bgImg){const low=!['n5','n4','outro'].includes(id);c.save();c.globalAlpha=low?.95:id=='outro'?.4:.75;c.globalCompositeOperation='lighter';c.drawImage(bgImg,0,0);c.restore();
  if(low){const g=c.createLinearGradient(0,1015,0,1420);g.addColorStop(0,`hsl(${h+12},60%,6%)`);g.addColorStop(1,`hsla(${h+12},60%,6%,0)`);c.fillStyle=g;c.fillRect(0,1015,W,405)}
  c.save();c.globalCompositeOperation='color';c.fillStyle=col(h,45,id=='n4'?.9:.28);c.fillRect(0,0,W,H);c.restore()}
 glow(540+Math.sin(T0*.6)*160,800,950,h,.34*(1-quiet*.75));
 c.save();c.globalCompositeOperation='lighter';// projector beam from top
 for(let i=0;i<5;i++){const a=(i-2)*.2+Math.sin(T0*.5+i)*.07;const g=c.createLinearGradient(0,0,0,1700);g.addColorStop(0,col(h,75,.13*(1-quiet)));g.addColorStop(1,col(h,60,0));c.fillStyle=g;c.beginPath();c.moveTo(540,-60);c.lineTo(540+Math.tan(a-.045)*1700,1700);c.lineTo(540+Math.tan(a+.045)*1700,1700);c.fill()}
 for(let i=0;i<70;i++){const y=(R(i)*H-T0*(20+R(i+5)*50)*(1-quiet*.0))%H;c.fillStyle=col(h,80,.12+R(i+2)*.4);c.beginPath();c.arc(R(i+7)*W+Math.sin(T0+i)*25,(y+H)%H,1.5+R(i+4)*4,0,7);c.fill()}c.restore();
 let sh=o.n?Math.exp(-t*7)*22:0;c.save();c.translate(Math.sin(t*90)*sh,Math.cos(t*77)*sh);
 if(!bgImg)crowd(T0,id=='n1'?cl((t-4)/1.5):id=='n3'?cl((t-7)/1):id=='intro'?.45:id=='n2'?0:id=='outro'?.7:.12,h);
 if(id=='n1'&&t>4||id=='outro'){const tc=id=='n1'?t-4:t+8;for(let i=0;i<120;i++){const y=(R(i)*2200+tc*(260+R(i+1)*260))-2200;if(y<-20)continue;c.save();c.translate(R(i+3)*W+Math.sin(tc*2+i)*40,y%H);c.rotate(tc*4+i);c.fillStyle=col(R(i+8)*360,62,.9);c.scale(1,Math.cos(tc*6+i));c.fillRect(-10,-16,20,32);c.restore()}}
 if(o.n){const p=back(t/.45),mv=eo((t-.75)/.5);// number slams in, then docks
  c.save();c.translate(540+(-355)*mv,820+(-510)*mv);const z=(3-2*p)*(1-.62*mv);c.scale(z,z);c.globalAlpha=cl(t*8);txt('#'+o.n,0,0,560,col(h,64),{max:1400});c.restore();
  if(t<.9){c.strokeStyle=col(h,70,1-t/.9);c.lineWidth=14*(1-t/.9)+1;c.beginPath();c.arc(540,820,200+900*eo(t/.9),0,7);c.stroke()}
  const q=eo((t-.95)/.5);c.save();c.globalAlpha=q;txt(o.y,960,310,110,'#fff',{al:'right',w:800});o.t.forEach((s,i)=>txt(s,540+(1-q)*(i%2?-200:200),(o.t.length>1?475:530)+i*125,132,'#fff'));txt(o.s,540,725,56,col(h,78),{w:700});c.restore();
  if(t>1)visual(id,t,d,h)}
 else if(id=='intro'){const p=back(t/.5);c.save();c.translate(540,640);c.scale(p,p);txt('TOP',0,-250,190,'#fff');txt('5',0,30,480,col(h,68));c.restore();txt('MARVEL MOMENTS',540,960,112,'#fff',{a:cl((t-.4)*3)});txt('that shook movie theaters',540,1070,62,col(h,80),{w:700,a:cl((t-.8)*3)});
  c.save();c.globalAlpha=.9;[-1,1].forEach(k=>{for(let i=0;i<9;i++){const y=((i*130+T0*90)%1170)+120;c.fillStyle='#ffffff20';c.beginPath();c.roundRect(540+k*480-24,y,48,70,10);c.fill()}});c.restore()}
 else{txt("WHAT'S YOUR",540,560,130,'#fff',{a:cl(t*4)});c.save();c.translate(540,740);const p=back((t-.2)/.5)*(1+.03*Math.sin(t*9));c.scale(p,p);txt('TOP 5?',0,0,190,col(h,65));c.restore();txt('Comment below!',540,930,76,'#fff',{w:700,a:cl((t-1)*3)});txt('Fan commentary. Not affiliated with Marvel or Disney.',540,1090,34,'#ffffffaa',{w:500})}
 c.restore();
 // captions: groups of up to 4 words, split at punctuation
 const gs=TL.groups||(TL.groups=TL.words.reduce((G,w)=>{const g=G.at(-1);(!g||g.length>=4||g[0].seg!=w.seg||/[.,!?:]$/.test(g.at(-1).w))?G.push([w]):g.push(w);return G},[]));
 const gi=gs.findIndex((g,i)=>T0>=g[0].s-.05&&T0<Math.min(g.at(-1).e+.35,(gs[i+1]?.[0].s??1e9)-.05));
 if(gi>=0){const g=gs[gi];let S=74;const f=()=>c.font=`900 ${S}px "Inter Display",Inter`;f();const sp=.27;let m=g.reduce((a,w)=>a+c.measureText(w.w).width,0)+S*sp*(g.length-1);if(m>940){S*=940/m;f();m=940}let x=540-m/2;c.textAlign='left';c.textBaseline='middle';c.lineJoin='round';for(const w of g){c.lineWidth=16;c.strokeStyle='#000d';c.strokeText(w.w,x,1500);c.fillStyle=T0>=w.s-.03&&T0<w.e+.05?col(h,72):'#fff';c.fillText(w.w,x,1500);x+=c.measureText(w.w).width+S*sp}}
 if(id!='outro'){c.fillStyle='#ffffff22';c.fillRect(0,0,W,10);c.fillStyle=col(h);c.fillRect(0,0,W*T0/TL.T,10)}
 const fl=o.n&&t<.12?(1-t/.12)*.6:0;if(fl){c.fillStyle=`rgba(255,255,255,${fl})`;c.fillRect(0,0,W,H)}}
