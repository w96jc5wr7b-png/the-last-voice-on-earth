{
const $=i=>document.getElementById(i),game=$('game'),view=$('view'),peso=n=>'₱'+Math.round(n).toLocaleString('en-US');
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------- saved progress ----------
const KEY='kanto-driver-1';
let save={money:0,cars:['taxi'],car:'taxi',park:1,hi:1,trips:0,stars:0,mute:false};
try{Object.assign(save,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch{}
const store_=()=>{try{localStorage.setItem(KEY,JSON.stringify(save))}catch{}};

const CARS={
  taxi:{name:'Taxi',kind:'taxi',col:'#f6f6f2',price:0,acc:4.2,top:36,grip:7.5,fare:1,note:'Maaasahan sa siyudad'},
  sedan:{name:'Sedan',kind:'sedan',col:'#1f4e9c',price:1500,acc:4.9,top:40,grip:8.2,fare:1.15,note:'Mas mabilis, +15% pamasahe'},
  suv:{name:'SUV',kind:'suv',col:'#23262b',price:4000,acc:5.2,top:42,grip:8,fare:1.4,tough:.7,note:'Matibay, +40% pamasahe'},
  jeep:{name:'Jeepney',kind:'jeep',col:0,price:6500,acc:3.9,top:32,grip:6.8,fare:1.8,tough:.5,eyeZ:-2.15,note:'Mahaba at mabigat, +80% pamasahe'},
  sport:{name:'Sports car',kind:'sport',col:'#c81224',price:12000,acc:8.2,top:55,grip:10.5,fare:2,note:'Pinakamabilis, doble pamasahe'}};

// ---------- renderer ----------

const gl=new THREE.WebGLRenderer({canvas:$('gl'),antialias:true,powerPreference:'high-performance'});gl.autoClear=false;
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(62,1,.1,1600),back=new THREE.PerspectiveCamera(30,3.4,.1,1600);
const hemi=new THREE.HemisphereLight('#fff','#887',1),sun=new THREE.DirectionalLight('#fff',1),beam=new THREE.SpotLight('#fff1cf',0,65,.62,.6,.9);scene.add(hemi,sun,beam,beam.target);
const skyG=new THREE.SphereGeometry(1300,24,16),sky=new THREE.Group(),dome=new THREE.Mesh(skyG,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.BackSide,fog:false,depthWrite:false}));
skyG.setAttribute('color',new THREE.Float32BufferAttribute(new Float32Array(skyG.attributes.position.count*3),3));dome.renderOrder=-2;sky.add(dome);
const cloudMat=new THREE.MeshBasicMaterial({color:'#fff',fog:false,transparent:true,opacity:.85,depthWrite:false,map:canvasTex(256,96,g=>{for(let i=0;i<24;i++){const x=rnd(45,210),y=rnd(40,66),r=rnd(14,30),q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,'#fffb');q.addColorStop(1,'#fff0');g.fillStyle=q;g.fillRect(0,0,256,96)}})});
for(let k=0;k<14;k++){const c=new THREE.Mesh(new THREE.PlaneGeometry(420,150),cloudMat),a=k*.45+rnd(.2);c.position.set(Math.sin(a)*1000,rnd(190,520),Math.cos(a)*1000);c.lookAt(0,100,0);c.renderOrder=-1;sky.add(c)}
const orb=new THREE.Mesh(new THREE.CircleGeometry(48,32),new THREE.MeshBasicMaterial({fog:false,depthWrite:false}));orb.renderOrder=-1;sky.add(orb);scene.add(sky);
const SKIES=[
  {top:'#3f9be0',low:'#d3ecf7',sun:'#fff3d6',si:2.1,hi:1.75,g:'#a99f88',fog:'#cfe6f0',orb:'#fffbe0',cl:'#fff',o:[600,620,-700],night:0},
  {top:'#41539c',low:'#ffae66',sun:'#ffb46b',si:2.1,hi:1.35,g:'#8a6a66',fog:'#f3ae7c',orb:'#fff0b0',cl:'#ffd0b0',o:[-300,90,-1050],night:.45},
  {top:'#070c22',low:'#26325e',sun:'#8fa8e8',si:.5,hi:.85,g:'#39395a',fog:'#1b2445',orb:'#f4f1dc',cl:'#3c466f',o:[500,480,-800],night:1}];
let night=0;
function setSky(k,far){const s=SKIES[k%3],a=new THREE.Color(s.low),b=new THREE.Color(s.top),c=new THREE.Color(),p=skyG.attributes.position,q=skyG.attributes.color;
  for(let i=0;i<p.count;i++){c.lerpColors(a,b,clamp(p.getY(i)/800,0,1)**.7);q.setXYZ(i,c.r,c.g,c.b)}q.needsUpdate=true;
  hemi.color.set(k==2?'#9fb0ea':'#fff');hemi.groundColor.set(s.g);hemi.intensity=s.hi;sun.color.set(s.sun);sun.intensity=s.si;sun.position.set(s.o[0],Math.max(250,s.o[1]),-s.o[2]*.4);
  scene.fog=new THREE.Fog(s.fog,far*.25,far);orb.material.color.set(s.orb);orb.position.set(...s.o);orb.lookAt(0,0,0);cloudMat.color.set(s.cl);night=s.night;
  MAT.build.emissiveIntensity=s.night;MAT.sign.emissiveIntensity=.12+s.night*.8;beam.intensity=s.night*55}
// rear-view mirror: drawn small to a texture, shown flipped
const rt=new THREE.WebGLRenderTarget(420,124),hud=new THREE.Scene(),hcam=new THREE.OrthographicCamera(0,1,1,0,-1,1);
const frame=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({color:'#0b0d10'})),glassG=new THREE.PlaneGeometry(1,1),glass=new THREE.Mesh(glassG,new THREE.MeshBasicMaterial({map:rt.texture}));
for(let i=0;i<4;i++)glassG.attributes.uv.setX(i,1-glassG.attributes.uv.getX(i));glass.position.z=.1;hud.add(frame,glass);
let W=1,H=1;
function size(){W=view.clientWidth;H=view.clientHeight;gl.setPixelRatio(Math.min(devicePixelRatio,2));gl.setSize(W,H,false);cam.aspect=W/H;cam.fov=W<H?72:56;cam.updateProjectionMatrix();
  hcam.right=W;hcam.top=H;hcam.updateProjectionMatrix();const m=$('map'),s=Math.round(m.clientWidth*Math.min(devicePixelRatio,2))||224;m.width=m.height=s}
const ro=new ResizeObserver(size);ro.observe(view);

// ---------- sound ----------
let ac,en;const sound={
  start(){if(ac){ac.resume();return}try{ac=new(window.AudioContext||webkitAudioContext)}catch{return}
    const out=ac.createGain();out.gain.value=save.mute?0:1;out.connect(ac.destination);
    const o=ac.createOscillator(),o2=ac.createOscillator(),f=ac.createBiquadFilter(),g=ac.createGain();o.type='sawtooth';o2.type='square';f.type='lowpass';f.frequency.value=300;g.gain.value=0;o.connect(f);o2.connect(f);f.connect(g);g.connect(out);o.start();o2.start();
    const b=ac.createBuffer(1,ac.sampleRate,ac.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
    const n=ac.createBufferSource(),nf=ac.createBiquadFilter(),ng=ac.createGain();n.buffer=b;n.loop=true;nf.type='bandpass';nf.frequency.value=1500;nf.Q.value=5;ng.gain.value=0;n.connect(nf);nf.connect(ng);ng.connect(out);n.start();en={out,o,o2,f,g,b,ng}},
  tone(fr,t0,d,v=.12,type='square'){if(!en)return;const o=ac.createOscillator(),g=ac.createGain(),t=ac.currentTime+t0;o.type=type;o.frequency.value=fr;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g);g.connect(en.out);o.start(t);o.stop(t+d)},
  noise(d,v,fr){if(!en)return;const n=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain(),t=ac.currentTime;n.buffer=en.b;f.type='lowpass';f.frequency.value=fr;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);n.connect(f);f.connect(g);g.connect(en.out);n.start();n.stop(t+d)},
  horn(v=.14,p=1){this.tone(415*p,0,.38,v);this.tone(523*p,0,.38,v)},good(){[660,880,1320].forEach((f,i)=>this.tone(f,i*.09,.2,.1,'triangle'))},ping(){[988,784,988].forEach((f,i)=>this.tone(f,i*.14,.18,.12,'triangle'))},bad(){this.tone(220,0,.18,.1);this.tone(160,.16,.28,.1)},
  crash(v){this.noise(.5,clamp(v/14,.15,.7),900);this.tone(70,0,.3,.3,'sine')},
  engine(v,gas,skid,on){if(!en)return;const r=v<.5?0:(v%9)/9*.55+Math.min(v/40,.6),f=48+r*95+gas*14,t=ac.currentTime;en.o.frequency.setTargetAtTime(f,t,.06);en.o2.frequency.setTargetAtTime(f/2,t,.06);en.f.frequency.setTargetAtTime(220+r*500+gas*350,t,.08);en.g.gain.setTargetAtTime(on?.05+gas*.035:0,t,.08);en.ng.gain.setTargetAtTime(on&&skid?.06:0,t,.05)}};

// ---------- input ----------
const inp={steer:0,drag:null,gas:0,brake:0,keys:{}};let gear=1,signal=0;
{const w=$('wheel');const ang=e=>{const r=w.getBoundingClientRect();return Math.atan2(e.clientY-r.top-r.height/2,e.clientX-r.left-r.width/2)};
  w.addEventListener('pointerdown',e=>{e.preventDefault();sound.start();w.setPointerCapture(e.pointerId);inp.drag={id:e.pointerId,a:ang(e),x:e.clientX}});
  w.addEventListener('pointermove',e=>{const d=inp.drag;if(!d||d.id!=e.pointerId)return;const a=ang(e);let q=a-d.a;if(q>Math.PI)q-=2*Math.PI;if(q<-Math.PI)q+=2*Math.PI;d.a=a;inp.steer=clamp(inp.steer+q/2.6,-1,1)});
  for(const t of['pointerup','pointercancel','lostpointercapture'])w.addEventListener(t,e=>{if(inp.drag?.id==e.pointerId)inp.drag=null});
  for(const k of['gas','brake']){const b=$(k),off=()=>{inp[k]=0;b.classList.remove('on')};b.addEventListener('pointerdown',e=>{e.preventDefault();sound.start();b.setPointerCapture(e.pointerId);inp[k]=1;b.classList.add('on')});for(const t of['pointerup','pointercancel','lostpointercapture'])b.addEventListener(t,off)}}
addEventListener('contextmenu',e=>e.preventDefault());
const setGear=g=>{if(Math.abs(P1.v)>1.5&&g!=gear)return toast('Huminto muna bago magkambyo');gear=g;$('gear').textContent=g>0?'D':'R';$('gear').classList.toggle('r',g<0)};
const setSig=s=>{signal=signal==s?0:s;$('sl').classList.toggle('on',signal<0);$('sr').classList.toggle('on',signal>0)};
const horn=()=>{sound.start();sound.horn()};
const press=(id,f)=>$(id).addEventListener('pointerdown',e=>{e.preventDefault();sound.start();f()});
press('gear',()=>setGear(-gear));press('sl',()=>setSig(-1));press('sr',()=>setSig(1));press('horn',horn);
$('cam').onclick=()=>{camMode=(camMode+1)%3};$('pause').onclick=()=>pause();
const MAPK={ArrowLeft:'l',a:'l',ArrowRight:'r',d:'r',ArrowUp:'g',w:'g',ArrowDown:'b',s:'b',' ':'b'};
addEventListener('keydown',e=>{const k=e.key.length==1?e.key.toLowerCase():e.key;if(!run){return}if(MAPK[k]){inp.keys[MAPK[k]]=1;e.preventDefault();sound.start()}if(e.repeat||paused)return;
  if(k=='r')setGear(-gear);if(k=='q')setSig(-1);if(k=='e')setSig(1);if(k=='h')horn();if(k=='c')$('cam').click();if(k=='p'||k=='Escape')pause();if(k=='Enter'&&run.offer){e.preventDefault();accept()}if(k=='x'&&run.offer)decline()});
addEventListener('keyup',e=>{const k=e.key.length==1?e.key.toLowerCase():e.key;if(MAPK[k])inp.keys[MAPK[k]]=0});
const release=()=>{inp.keys={};inp.gas=inp.brake=0;inp.drag=null;for(const k of['gas','brake'])$(k).classList.remove('on')};

// ---------- state ----------
const P1={x:0,z:0,h:0,v:0,w:1.8,l:4.4,s:0,off:0,dmg:0,skid:0};
let spec=CARS.taxi,me,run=null,paused=false,camMode=0,world=null,T=0,shake=0,tt=0;
const camP=new THREE.Vector3(),camL=new THREE.Vector3();
const toast=(s,c='',d=1.9)=>{const t=$('toast');t.textContent=s;t.className='on '+c;tt=d};
let sayT=0;const say=(s,d=3.4)=>{$('say').textContent=s;$('say').hidden=false;sayT=d};
const sprite=(draw,s)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:canvasTex(128,128,draw),fog:false}));m.scale.set(s,s,1);m.visible=false;return m};
const arrowTex=turn=>g=>{g.fillStyle='#fff8e6';g.beginPath();g.arc(64,64,62,0,7);g.fill();g.fillStyle='#1b3fa0';g.beginPath();g.arc(64,64,54,0,7);g.fill();g.translate(64,64);if(turn<0)g.scale(-1,1);g.strokeStyle='#fff';g.lineWidth=15;g.lineJoin=g.lineCap='round';g.beginPath();g.moveTo(-20,32);g.lineTo(-20,-10);g.lineTo(26,-10);g.moveTo(8,-30);g.lineTo(29,-10);g.lineTo(8,11);g.stroke()};
const signs={1:sprite(arrowTex(1),4.6),'-1':sprite(arrowTex(-1),4.6)};
const pin=sprite(g=>{g.fillStyle='#c81224';g.beginPath();g.arc(64,46,42,.5,2.64,true);g.lineTo(64,126);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(64,46,18,0,7);g.fill()},4.4);
const spot=new THREE.Mesh(new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2));spot.visible=false;

function clearWorld(){for(const o of world?.objs||[])scene.remove(o);world=null;for(const o of[signs[1],signs[-1],pin,spot])o.visible=false}
function load(group,extra){const before=new Set(scene.children);scene.add(group);const r=extra?.();world={objs:scene.children.filter(o=>!before.has(o))};return r}
function useCar(id){if(me)scene.remove(me);spec=CARS[id];const K=KINDS[spec.kind];P1.w=K.w;P1.l=K.l;me=makeCar(spec.kind,spec.col);scene.add(me)}
function place(x,z,h){Object.assign(P1,{x,z,h,v:0,dmg:0,skid:0});inp.steer=0;gear=1;signal=1;setSig(1);setGear(1);camP.set(0,0,0)}
function begin(o){release();run={fine:0,earn:0,cool:0,log:{},...o};paused=false;$('over').hidden=$('home').hidden=true;$('load').hidden=true;game.classList.remove('menu');for(const i of['ride','say','turn','time'])$(i).hidden=true;$('map').style.display=o.mode=='ride'?'':'none';size()}

// ---------- ride-hailing ----------
const NAMES=['Liza','Mang Tomas','Aling Nena','Jun-jun','Ate Grace','Kuya Ben','Lola Remy','Paolo','Trisha','Bong','Tita Baby','Engr. Cruz','Nurse Joy','Mika','Dodong'];
const AVE=['Mabini','Rizal','Luna','Bonifacio','Del Pilar','Silang','Jacinto'],STR=['Sampaguita','Rosal','Ilang-Ilang','Camia','Santan','Gumamela','Dama de Noche'];
const FACE=['#c81224','#1b3fa0','#0b7a45','#8a4fd0','#d2600a'];
const SPOTS=['Palengke','Eskwelahan','Botika','Simbahan','Terminal','Munisipyo','Ospital','Mall','Karinderya','Bahay ni Lola','Opisina','Barangay hall'];
const TALK=['Traffic na naman, kuya.','Kuya, pa-aircon naman po.','Matagal na po kayong driver?','Galing po akong trabaho, pagod na.','Ang ganda po ng sasakyan n’yo!','May sukli po ba kayo sa isang libo?','Dito na lang po sa tabi… joke lang!','Kumain na po ba kayo?'];
const street=s=>s.d[0]?STR[s.j]+' St.':AVE[s.i]+' Ave.';
const stopPos=(s,o=5.3)=>{const r=rightOf(s.d);return[s.i*P+s.d[0]*P/2+r[0]*o,s.j*P+s.d[1]*P/2+r[1]*o]};
const dirOf=d=>DIRS.findIndex(q=>q[0]==d[0]&&q[1]==d[1]);
function seg(){                                         // which street the player is on, and which way
  const ix=Math.round(P1.x/P),iz=Math.round(P1.z/P),ox=Math.abs(P1.x-ix*P),oz=Math.abs(P1.z-iz*P),fx=-Math.sin(P1.h),fz=-Math.cos(P1.h),s=run.seg;
  run.inX=ox<R&&oz<R;if(run.inX&&s)return s;
  const d=ox<oz?[0,fz<0?-1:1]:[fx<0?-1:1,0],a=ox<oz?P1.z:P1.x,b=(d[0]+d[1])>0?Math.floor(a/P):Math.ceil(a/P);
  let i=ox<oz?ix:b,j=ox<oz?b:iz;return{i:clamp(i,0,N),j:clamp(j,0,N),d}}
function route(){const t=run.goal,s=run.seg;if(!t){run.path=[];return 0}
  const along=(P1.x-s.i*P)*s.d[0]+(P1.z-s.j*P)*s.d[1],same=s.i==t.i&&s.j==t.j&&dirOf(s.d)==dirOf(t.d);
  if(same&&along<P/2+6){run.path=[];return P/2-along}
  let n={i:s.i+s.d[0],j:s.j+s.d[1],d:dirOf(s.d)};if(!inGrid(n.i,n.j)){n={i:s.i,j:s.j,d:(dirOf(s.d)+2)%4}}
  const r=findRoute(n,{i:t.i,j:t.j,d:dirOf(t.d)});run.path=r.path;return Math.max(0,P-along)+(r.path.length-1)*P+P/2}
function randomStop(from,lo,hi){let best;for(let k=0;k<60;k++){const d=pick(DIRS),i=Math.floor(rnd(N+1)),j=Math.floor(rnd(N+1));if(!inGrid(i+d[0],j+d[1]))continue;const s={i,j,d};
    const r=findRoute({i:from.i+from.d[0],j:from.j+from.d[1],d:dirOf(from.d)},{i,j,d:dirOf(d)}),len=r.path.length*P;if(!r.path.length)continue;s.len=len;best??=s;if(len>=lo&&len<=hi)return s}return best}
function startRide(){
  clearWorld();const c=buildCity();useCar(save.car);let tr;load(c.group,()=>{tr=new CityTraffic(scene,innerWidth<700?24:30);scene.add(signs[1],signs[-1],pin,spot)});
  place(3*P+5.4,4*P+40,0);begin({mode:'ride',traffic:tr,city:c,seg:{i:3,j:5,d:[0,-1]},goal:null,path:[],wait:2.2,trips:0,stars:0,tod:0});camMode=0;setSky(0,330);tr.cars.forEach(q=>tr.spawn(q,P1,1));toast('Online ka na! Hintayin ang booking.','good',2.4)}
function makeOffer(){const from=run.seg,a=randomStop(from,80,240),b=randomStop(a,240+Math.min(save.trips,10)*12,640+Math.min(save.trips,12)*25),rush=rnd()<.22;
  run.offer={who:pick(NAMES),col:pick(FACE),rate:rnd(4.1,5).toFixed(1),a,b,place:pick(SPOTS),rush,fare:Math.round((45+b.len*.32)*spec.fare*(rush?1.5:1)),t:14};
  const o=run.offer,e=$('ride');e.className='hud';e.hidden=false;
  e.innerHTML=`<div class="row"><div class="face big" style="background:${o.col}">${o.who.split(' ').pop()[0]}</div><div>${o.who}<small>Rating ${o.rate}${rush?' · Rush hour, 1.5x bayad':''}</small></div><div class="big" style="font-size:24px">${peso(o.fare)}</div></div><p><b>Sundo:</b> ${street(a)}, ${a.len} m<br><b>Hatid:</b> ${o.place}, ${street(b)}, ${b.len} m</p><div class="acts"><button id="no">Tanggihan</button><button class="yes" id="yes">Tanggapin<i></i></button></div>`;
  $('yes').onclick=accept;$('no').onclick=decline;sound.ping()}
function decline(){run.offer=null;$('ride').hidden=true;run.wait=rnd(2,4)}
function setGoal(s){run.goal=s;const len=route();run.limit=run.left=len/6.2+run.path.length*4+16;const[x,z]=stopPos(s);spot.position.set(x,.05,z);spot.scale.set(s.d[0]?13:3.4,1,s.d[0]?3.4:13);spot.visible=true;pin.position.set(x+rightOf(s.d)[0]*2.6,5,z+rightOf(s.d)[1]*2.6);pin.visible=true;$('time').hidden=false}
function strip(html){const e=$('ride');e.className='hud slim';e.hidden=false;e.innerHTML=html}
function accept(){const o=run.offer;if(!o)return;run.offer=null;run.job=o;o.phase=0;setGoal(o.a);o.man=person(o.col);const[x,z]=stopPos(o.a,8.1);o.man.position.set(x,.16,z);o.man.rotation.y=headOf(...rightOf(o.a.d))+Math.PI;o.man.rotation.y+=Math.PI;scene.add(o.man);world.objs.push(o.man);sound.good();toast('Sunduin si '+o.who,'good')}
function atStop(){const o=run.job;sound.good();
  if(!o.phase){o.phase=1;o.man.visible=false;o.wait=run.left<0?-run.left:0;o.hits=0;o.vio=0;o.talk=rnd(6,10);setGoal(o.b);say(`Magandang araw po! Sa ${o.place} po tayo.`);return}
  const late=Math.max(0,-run.left)+o.wait*.5,rate=clamp(5-o.hits*.8-o.vio*.6-late/14,1,5),st=Math.round(rate),tip=st>=5?Math.round(o.fare*.3):st==4?Math.round(o.fare*.1):0;
  save.money+=o.fare+tip;save.trips++;save.stars+=rate;run.trips++;run.stars+=rate;P1.dmg=Math.max(0,P1.dmg-12);run.earn+=o.fare+tip;store_();
  const[x,z]=stopPos(o.b,8.1);o.man.position.set(x,.16,z);o.man.visible=true;const m=o.man;setTimeout(()=>scene.remove(m),9000);
  run.goal=null;run.job=null;run.path=[];spot.visible=pin.visible=false;$('time').hidden=$('ride').hidden=$('turn').hidden=true;run.wait=4.5;
  toast(`${peso(o.fare)}${tip?' + '+peso(tip)+' tip':''} · ${rate.toFixed(1)} na rating`,'good',3.4);say(st>=5?'Salamat po! Ang galing n’yong magmaneho.':st>=4?'Salamat po, ingat!':st>=3?'Medyo maalog ang biyahe…':'Hay, nakakatakot kayong magmaneho!');
  if(run.trips%2==0){run.tod++;setSky(run.tod,330)}}
function fine(s,n,key){if(run.log[key]>T)return;run.log[key]=T+4;const paid=Math.min(save.money,n);save.money-=paid;run.fine+=paid;if(run.job)run.job.vio++;sound.bad();toast(`${s}${paid?' −'+peso(paid):''}`,'bad');if(run.job?.phase)say(pick(['Kuya, bawal po ’yon!','Naku, baka mahuli tayo!']))}
function rideTick(dt){
  const old=run.seg,was=run.inX;run.seg=seg();
  if(run.inX&&!was&&P1.v>1){run.sigIn=signal;const i=old.i+old.d[0],j=old.j+old.d[1];if(lightAt(i,j,old.d[0]!=0,T)==2)fine('Beating the red light!',60,'red')}
  if(!run.inX&&was){const a=dirOf(old.d),b=dirOf(run.seg.d);if(a!=b&&(b-a)%2){const t=b==(a+1)%4?1:-1;if(run.sigIn==t){save.money+=5;run.earn+=5;toast('Tamang signal +₱5','good',1.1)}if(signal)setSig(signal)}}
  if(!run.inX){const s=run.seg,r=rightOf(s.d),o=(P1.x-s.i*P)*r[0]+(P1.z-s.j*P)*r[1];run.wrong=o<-1.3&&P1.v>2?(run.wrong||0)+dt:0;if(run.wrong>1.6){run.wrong=0;fine('Counterflow!',40,'counter')}}
  const dist=route();
  if(!run.goal){if(run.offer){run.offer.t-=dt;const i=$('yes')?.lastChild;if(i)i.style.transform=`scaleX(${Math.max(0,run.offer.t/14)})`;if(run.offer.t<0)decline()}else if((run.wait-=dt)<0)makeOffer()}
  else{run.left-=dt;const o=run.job,g=run.goal,l=run.left,label=o.phase?`Ihatid si ${o.who} sa ${o.place}`:`Sunduin si ${o.who}`,txt=label+' · '+Math.max(0,Math.round(dist/5)*5)+' m';
    $('time').textContent=l>=0?`${Math.floor(l/60)}:${String(Math.floor(l%60)).padStart(2,0)}`:'Late na!';$('time').classList.toggle('late',l<10);
    if(run.txt!=txt||$('ride').hidden){run.txt=txt;strip(txt)}
    const[x,z]=stopPos(g),dx=P1.x-x,dz=P1.z-z,al=Math.abs(dx*g.d[0]+dz*g.d[1]),la=Math.abs(dx*g.d[1]-dz*g.d[0]);
    if(al<6.5&&la<2.6){if(Math.abs(P1.v)<.5){run.stay=(run.stay||0)+dt;if(run.stay>.5){run.stay=0;atStop();return}}else if(P1.v<6&&!(run.log.stop>T)){run.log.stop=T+5;toast('Huminto rito')}}
    if(!o.phase){o.man.userData.arm.rotation.z=calm?2.6:2.6+Math.sin(T*7)*.35}else if((o.talk-=dt)<0){o.talk=rnd(12,20);say(P1.v>17?'Kuya, dahan-dahan lang po!':pick(TALK))}}
  // next turn on the route
  const n=run.path.find(q=>q.turn),tn=$('turn');signs[1].visible=signs[-1].visible=false;
  if(n){const m=Math.hypot(n.i*P-P1.x,n.j*P-P1.z),s=signs[n.turn];s.visible=true;const pd=run.path.indexOf(n)?DIRS[run.path[run.path.indexOf(n)-1].d]:run.seg.d;s.position.set(n.i*P+pd[0]*9.5+rightOf(pd)[0]*1.8,3.6+(calm?0:Math.sin(T*4)*.2),n.j*P+pd[1]*9.5+rightOf(pd)[1]*1.8);
    const k=n.turn+','+Math.round(m/10);if(run.tk!=k||tn.hidden){run.tk=k;tn.hidden=false;tn.innerHTML=`<svg viewBox="0 0 24 24"><path d="${n.turn>0?'M6 20V10h12M13 5l5 5-5 5':'M18 20V10H6M11 5l-5 5 5 5'}"/></svg><span>${n.turn>0?'Kanan':'Kaliwa'}<br>${Math.max(0,Math.round((m-8)/10)*10)} m</span>`}}else tn.hidden=true}

// round map: heading up, route in blue
function drawMap(){const c=$('map'),g=c.getContext('2d'),S=c.width,k=S/170;g.setTransform(1,0,0,1,0,0);g.save();g.beginPath();g.arc(S/2,S/2,S/2,0,7);g.clip();g.fillStyle=night==1?'#253043':'#d9dfcf';g.fillRect(0,0,S,S);
  g.translate(S/2,S*.62);g.scale(k,k);g.rotate(P1.h);g.translate(-P1.x,-P1.z);const E=N*P;
  g.fillStyle=night==1?'#33415a':'#c3cbb6';for(let i=0;i<N;i++)for(let j=0;j<N;j++)g.fillRect(i*P+12,j*P+12,P-24,P-24);
  g.strokeStyle=night==1?'#7f8da6':'#fff';g.lineWidth=14;g.beginPath();for(let i=0;i<=N;i++){g.moveTo(i*P,0);g.lineTo(i*P,E);g.moveTo(0,i*P);g.lineTo(E,i*P)}g.stroke();
  for(let i=0;i<=N;i++)for(let j=0;j<=N;j++){const q=lightAt(i,j,run.seg.d[0]!=0,T);g.fillStyle=['#12a150','#f0a800','#d3122a'][q];g.beginPath();g.arc(i*P,j*P,4,0,7);g.fill()}
  if(run.goal){const[x,z]=stopPos(run.goal,0);g.strokeStyle='#1c62ff';g.lineWidth=8;g.lineJoin=g.lineCap='round';g.beginPath();g.moveTo(P1.x,P1.z);if(run.path.length)for(const q of run.path)g.lineTo(q.i*P,q.j*P);g.lineTo(x,z);g.stroke();
    // keep the destination on the rim when it is far away
    let dx=x-P1.x,dz=z-P1.z;const m=Math.hypot(dx,dz),f=Math.min(1,58/m);g.fillStyle='#c81224';g.strokeStyle='#fff';g.lineWidth=3;g.beginPath();g.arc(P1.x+dx*f,P1.z+dz*f,8,0,7);g.fill();g.stroke()}
  g.fillStyle='#777';for(const q of run.traffic.cars)if(!q.fresh&&Math.abs(q.x-P1.x)+Math.abs(q.z-P1.z)<130){g.beginPath();g.arc(q.x,q.z,2.6,0,7);g.fill()}
  g.restore();g.save();g.translate(S/2,S*.62);g.scale(k,k);g.fillStyle='#ffc915';g.strokeStyle='#15181d';g.lineWidth=2.5;g.beginPath();g.moveTo(0,-13);g.lineTo(9,10);g.lineTo(0,5);g.lineTo(-9,10);g.closePath();g.fill();g.stroke();g.restore()}

// ---------- parking ----------
function startPark(l){clearWorld();useCar(save.car);const lot=buildLot(KINDS[spec.kind],l);load(lot.group);place(lot.start.x,lot.start.z,lot.start.h);begin({mode:'park',lvl:l,lot,left:Math.max(45,80-l*2),hold:0,hits:0});camMode=2;setSky(l%5==4?1:l%5==0?2:0,330);$('time').hidden=false;toast(lot.par?'Parallel parking: isuksok sa berdeng guhit':'Iparada sa berdeng guhit','',2.8)}
function parkTick(dt){const t=run.lot.target;run.left-=dt;$('time').textContent=Math.max(0,Math.ceil(run.left))+' s';$('time').classList.toggle('late',run.left<10);if(run.left<0)return fail('Ubos na ang oras');
  const ok=corners(P1).every(([x,z])=>Math.abs(x-t.x)<t.w/2+.12&&Math.abs(z-t.z)<t.d/2+.12);MAT.glow.color.set(ok?'#ffe14a':'#29e07a');
  if(ok&&Math.abs(P1.v)<.2){run.hold+=dt;if(run.hold>.9)win()}else run.hold=0}
// ---------- expressway ----------
function startHi(l){clearWorld();useCar(save.car);const D=1200+Math.min(l,20)*140,h=buildHighway(D);let tr;load(h.group,()=>{tr=new HighwayTraffic(scene,Math.min(26,13+l),l)});place(...hAt(0,1.8));
  begin({mode:'hi',lvl:l,D,traffic:tr,left:D/Math.min(26,18+l*.5)+15,over:0,combo:0});camMode=0;setSky(l%3==2?1:l%3==0?2:0,900);$('time').hidden=false;toast('Marating ang finish bago maubos ang oras!','',2.4)}
function hiTick(dt){run.left-=dt;$('time').textContent=Math.max(0,Math.ceil(run.left))+' s';$('time').classList.toggle('late',run.left<8);strip(`${Math.max(0,Math.round((run.D-P1.s)/10)*10)} m pa · ${run.over} na lampasan`);
  for(const c of run.traffic.cars){if(c.opp)continue;if(!c.passed&&c.s<P1.s-1&&c.s>P1.s-9&&P1.v>c.v){c.passed=1;run.over++;if(Math.abs(c.off-P1.off)<2.7&&P1.v-c.v>5){run.combo++;run.earn+=15;toast('Muntik na! +₱15','good',.9)}}}
  if(P1.s>=run.D)return win();if(run.left<0)fail('Ubos na ang oras')}

// ---------- endings ----------
const star=n=>`<div class="stars" role="img" aria-label="${n} sa 3 bituin">${[0,1,2].map(i=>`<svg viewBox="0 0 24 24" class="${i<n?'on':''}"><path d="M12 2.500l3 6.300 6.800.900-5 4.800 1.300 6.900L12 18l-6.100 3.400 1.300-6.900-5-4.800 6.800-.900z"/></svg>`).join('')}</div>`;
function panel(html,acts){$('panel').innerHTML=html;$('over').hidden=false;for(const k in acts)$(k).onclick=acts[k]}
function stop(){paused=true;release();sound.engine(0,0,0,0)}
function win(){stop();sound.good();const m=run.mode,s=1+(P1.dmg<8)+(run.left>(m=='park'?25:6)),base=80+run.lvl*20,tb=Math.round(run.left)*2,tot=base+tb+run.earn+(m=='hi'?run.over*4:0);save.money+=tot;const k=m=='park'?'park':'hi';save[k]=Math.max(save[k],run.lvl+1);store_();const l=run.lvl;
  panel(`<h2>${m=='park'?'Ang galing pumarada!':'Nakarating ka!'}</h2>${star(s)}<dl><dt>Level ${l}</dt><dd>${peso(base)}</dd><dt>Natirang oras</dt><dd>${peso(tb)}</dd>${m=='hi'?`<dt>Lampas at dikitan</dt><dd>${peso(run.over*4+run.earn)}</dd>`:''}<dt class="sum">Kita</dt><dd class="sum">${peso(tot)}</dd></dl><button class="main" id="nx">Level ${l+1}</button><button id="hm">Bumalik sa home</button>`,{nx:()=>m=='park'?startPark(l+1):startHi(l+1),hm:home})}
function fail(why){stop();sound.bad();const{mode:m,lvl:l}=run;panel(`<h2>${why}</h2><p style="margin:0;font-weight:500">${m=='park'?'Mabagal lang, at gamitin ang R para umatras.':'Tumingin sa malayo at lumipat ng lane nang maaga.'}</p><button class="main" id="nx">Ulitin ang level ${l}</button><button id="hm">Bumalik sa home</button>`,{nx:()=>m=='park'?startPark(l):startHi(l),hm:home})}
function endShift(wreck){stop();let fee=0;if(wreck){fee=Math.min(save.money,150);save.money-=fee;sound.bad()}store_();const n=run.trips;
  panel(`<h2>${wreck?'Nasira ang sasakyan':'Tapos ang pasada'}</h2><dl><dt>Mga naihatid</dt><dd>${n}</dd><dt>Rating mo</dt><dd>${n?(run.stars/n).toFixed(1)+' / 5':'wala pa'}</dd><dt>Kinita</dt><dd>${peso(run.earn)}</dd><dt>Multa</dt><dd>−${peso(run.fine)}</dd>${wreck?`<dt>Hatak at talyer</dt><dd>−${peso(fee)}</dd>`:''}<dt class="sum">Net</dt><dd class="sum">${run.earn-run.fine-fee<0?'−':''}${peso(Math.abs(run.earn-run.fine-fee))}</dd></dl><button class="main" id="nx">Mamasada ulit</button><button id="hm">Bumalik sa home</button>`,{nx:startRide,hm:home})}
function pause(){if(!run||paused)return;stop();const r=run.mode=='ride';panel(`<h2>Naka-pause</h2><button class="main" id="nx">Ituloy</button><button id="mu">${save.mute?'Buksan ang tunog':'Patayin ang tunog'}</button><button id="hm">${r?'Tapusin ang pasada':'Bumalik sa home'}</button>`,{nx:()=>{$('over').hidden=true;paused=false},mu:()=>{save.mute=!save.mute;if(en)en.out.gain.value=save.mute?0:1;store_();$('mu').textContent=save.mute?'Buksan ang tunog':'Patayin ang tunog'},hm:()=>r?endShift():home()})}
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
function home(){run=null;paused=false;clearWorld();sound.engine(0,0,0,0);useCar(save.car);const c=buildCity();load(c.group,()=>{});world.city=c;me.position.set(3*P+5.4,0,3*P+34);me.rotation.y=0;me.visible=true;me.userData.set(0,0,0);setSky(1,330);game.classList.add('menu');$('over').hidden=true;$('home').hidden=false;$('load').hidden=true;
  $('purse').textContent=peso(save.money);$('rideSub').textContent=save.trips?`${save.trips} na naihatid · ${(save.stars/save.trips).toFixed(1)} rating`:'Sumundo, maghatid, kumita';$('goPark').lastChild.textContent='Level '+save.park;$('goHi').lastChild.textContent='Level '+save.hi;$('carSub').textContent=CARS[save.car].name;size()}
const pics={};
function snap(id){if(pics[id])return pics[id];const s=new THREE.Scene(),c=new THREE.PerspectiveCamera(24,1.6,.1,60),o=makeCar(CARS[id].kind,CARS[id].col),L=KINDS[CARS[id].kind].l;s.add(o,new THREE.HemisphereLight('#fff','#aaa',2.4));const d=new THREE.DirectionalLight('#fff',2);d.position.set(-4,6,-3);s.add(d);c.position.set(-L*1.35,L*.62,-L*1.75);c.lookAt(0,.6,0);
  const t=new THREE.WebGLRenderTarget(320,200,{samples:4});t.texture.colorSpace=THREE.SRGBColorSpace;gl.setRenderTarget(t);gl.setClearColor(0,0);gl.clear();gl.render(s,c);const b=new Uint8Array(256000);gl.readRenderTargetPixels(t,0,0,320,200,b);gl.setRenderTarget(null);t.dispose();
  const v=document.createElement('canvas');v.width=320;v.height=200;const g=v.getContext('2d'),im=g.createImageData(320,200);for(let y=0;y<200;y++)im.data.set(b.subarray((199-y)*1280,(200-y)*1280),y*1280);g.putImageData(im,0,0);return pics[id]=v.toDataURL()}
function shop(){panel(`<div style="display:flex;justify-content:space-between;gap:10px;align-items:center"><h2>Garahe</h2><span class="purse big">${peso(save.money)}</span></div>${Object.entries(CARS).map(([k,c])=>{const own=save.cars.includes(k);return`<div class="car"><img src="${snap(k)}" alt=""><div>${c.name}<small>${c.note}</small></div><button id="c-${k}" class="${own?'own':''}" ${save.car==k||(!own&&save.money<c.price)?'disabled style="opacity:.55"':''}>${save.car==k?'Gamit':own?'Gamitin':peso(c.price)}</button></div>`}).join('')}<button class="main" id="hm">Bumalik</button>`,
  {hm:home,...Object.fromEntries(Object.keys(CARS).map(k=>['c-'+k,()=>{if(!save.cars.includes(k)){if(save.money<CARS[k].price)return;save.money-=CARS[k].price;save.cars.push(k);sound.start();sound.good()}save.car=k;store_();shop()}]))})}
$('goRide').onclick=()=>{sound.start();startRide()};$('goPark').onclick=()=>{sound.start();startPark(save.park)};$('goHi').onclick=()=>{sound.start();startHi(save.hi)};$('goShop').onclick=shop;
$('goHelp').onclick=()=>panel(`<h2>Paano maglaro</h2><ul><li>Tanggapin ang booking, sundan ang asul na linya sa bilog na mapa, at huminto sa berdeng guhit sa tabi ng kalsada.</li><li>I-drag paikot ang manibela. Pindutin nang matagal ang Gas at Preno.</li><li>D ang abante, R ang atras. Huminto muna bago magkambyo.</li><li>Huminto sa pula, manatili sa kanan, at mag-signal bago lumiko. May multa kapag lumabag.</li><li>Mas maingat at mas maaga, mas mataas ang rating at tip.</li><li>Sa keyboard: arrow keys o WASD, R kambyo, Q at E signal, H busina, C camera, P pause, Enter tanggapin.</li></ul><button class="main" id="hm">Sige</button>`,{hm:()=>$('over').hidden=true});

// ---------- physics and collisions ----------
const corners=c=>{const s=Math.sin(c.h),k=Math.cos(c.h),w=c.w/2,l=c.l/2;return[[-w,-l],[w,-l],[w,l],[-w,l]].map(([a,b])=>[c.x+a*k+b*s,c.z-a*s+b*k])};
function sat(a,b){if(Math.hypot(a.x-b.x,a.z-b.z)>(a.l+b.l+a.w+b.w)/2)return null;const A=corners(a),B=corners(b);let best=1e9,n;
  for(const h of[a.h,a.h+Math.PI/2,b.h,b.h+Math.PI/2]){const x=Math.cos(h),z=-Math.sin(h),p=A.map(q=>q[0]*x+q[1]*z),r=B.map(q=>q[0]*x+q[1]*z),d1=Math.max(...r)-Math.min(...p),d2=Math.max(...p)-Math.min(...r);if(d1<=0||d2<=0)return null;const d=Math.min(d1,d2);if(d<best){best=d;n=d1<d2?[x,z]:[-x,-z]}}return{d:best,n}}
function hit(n,depth,ov=[0,0]){P1.x+=n[0]*depth;P1.z+=n[1]*depth;const fx=-Math.sin(P1.h),fz=-Math.cos(P1.h),rel=-((fx*P1.v-ov[0])*n[0]+(fz*P1.v-ov[1])*n[1]);if(rel<=.3)return 0;
  const head=Math.abs(fx*n[0]+fz*n[1]);P1.v*=1-head*.85-.05;if(ov[0]||ov[1])P1.v=lerp(P1.v,ov[0]*fx+ov[1]*fz,.5*head);
  if(run.cool<=0){run.cool=.55;const d=(rel*1.6+rel*rel*.16)*(spec.tough||1);P1.dmg+=d;shake=calm?0:Math.min(.5,rel*.05);sound.crash(rel);if(run.job?.phase&&rel>1.5){run.job.hits++;say(pick(['Aray! Dahan-dahan po!','Kuya, ingat naman!','Diyos ko po!']))}}return rel}
function drive(dt){
  const k=inp.keys,gas=Math.max(inp.gas,k.g||0),br=Math.max(inp.brake,k.b||0);
  const ks=(k.r||0)-(k.l||0);if(ks)inp.steer=clamp(inp.steer+ks*dt*(Math.sign(ks)!=Math.sign(inp.steer)?4.5:1.9),-1,1);else if(!inp.drag)inp.steer-=clamp(inp.steer,-dt*3.2,dt*3.2);
  const dir=gear,sp=Math.abs(P1.v),top=dir>0?spec.top:5.5;let a=0;if(gas&&!br)a=dir*spec.acc*Math.max(0,1-(P1.v*dir)/top);P1.v+=a*dt;
  const drag=(br?10.5:gas?0:1.1+sp*.03)*dt;P1.v=Math.abs(P1.v)<=drag?0:P1.v-Math.sign(P1.v)*drag;
  const L=P1.l*.6,st=Math.sign(inp.steer)*Math.abs(inp.steer)**1.35*.62;let yaw=P1.v*Math.tan(st)/L;const lim=spec.grip/Math.max(1,sp);P1.skid=(Math.abs(yaw)>lim*1.25&&sp>7)||(br&&sp>12);yaw=clamp(yaw,-lim,lim);
  const b=L/2;let rx=P1.x+Math.sin(P1.h)*b,rz=P1.z+Math.cos(P1.h)*b;rx-=Math.sin(P1.h)*P1.v*dt;rz-=Math.cos(P1.h)*P1.v*dt;P1.h-=yaw*dt;P1.x=rx-Math.sin(P1.h)*b;P1.z=rz-Math.cos(P1.h)*b;P1.brake=br;P1.gas=gas;run.cool-=dt;
  if(run.mode=='ride'){const q=corners(P1);for(let i=0;i<4;i++)q.push([(q[i][0]+q[(i+1)%4][0])/2,(q[i][1]+q[(i+1)%4][1])/2]);const E=N*P+SOLID;let best=0,bn;
    const t=(d,n)=>{if(d>best){best=d;bn=n}};for(const[x,z]of q){t(-SOLID-x,[1,0]);t(x-E,[-1,0]);t(-SOLID-z,[0,1]);t(z-E,[0,-1]);const i=Math.floor(x/P),j=Math.floor(z/P);if(i<0||j<0||i>=N||j>=N)continue;const lx=x-i*P,lz=z-j*P,d=[lx-SOLID,P-SOLID-lx,lz-SOLID,P-SOLID-lz],m=Math.min(...d);if(m>0)t(m,[[-1,0],[1,0],[0,-1],[0,1]][d.indexOf(m)])}if(bn)hit(bn,best)}
  if(run.mode=='park'){const o=run.lot;for(const[x,z]of corners(P1)){if(x<-o.X)hit([1,0],-o.X-x);if(x>o.X)hit([-1,0],x-o.X);if(z<-o.Z)hit([0,1],-o.Z-z);if(z>o.Z)hit([0,-1],z-o.Z)}for(const q of o.obs){const s=sat(P1,q);if(s)hit(s.n,s.d)}}
  if(run.mode=='hi'){let s=-P1.z;for(let i=0;i<2;i++){const[x,z,h]=hAt(s,0),dx=P1.x-x,dz=P1.z-z;s+=-dx*Math.sin(h)-dz*Math.cos(h);P1.off=dx*Math.cos(h)-dz*Math.sin(h);P1.rh=h}P1.s=s;const e=P1.w/2+Math.abs(Math.sin(P1.h-P1.rh))*P1.l/2,r=[Math.cos(P1.rh),-Math.sin(P1.rh)];
    if(P1.off<-8.7+e)hit(r,-8.7+e-P1.off);if(P1.off>8.7-e)hit([-r[0],-r[1]],P1.off-8.7+e);if(s<-60)hit([0,-1],.2)}
  if(run.traffic)for(const c of run.traffic.cars){if(c.opp||c.fresh)continue;const s=sat(P1,c);if(s){if(hit(s.n,s.d,[-Math.sin(c.h)*c.v,-Math.cos(c.h)*c.v])>.5){c.v*=.3;c.hold=1.6}}}
  if(P1.dmg>=100){P1.dmg=100;run.mode=='ride'?endShift(true):fail('Nasira ang sasakyan')}}

// ---------- camera and frame ----------
const v3=new THREE.Vector3();
function camera(dt){const s=Math.sin(P1.h),c=Math.cos(P1.h),K=KINDS[spec.kind];shake*=.9;const j=()=>(Math.random()-.5)*shake;
  if(camMode==0){const e=spec.eyeZ??-1.25;cam.position.set(P1.x+s*e+j(),K.eye+j(),P1.z+c*e+j());cam.rotation.set(-.075,P1.h-inp.steer*.12,0,'YXZ');camP.set(0,0,0);return}
  const[d,h,f]=camMode==1?[P1.l+4.6,3.7,5]:[P1.l*.5+4.5,14.5+P1.l*.4,run.mode=='park'?5.5:3];v3.set(P1.x+s*d,h,P1.z+c*d);if(!camP.y)camP.copy(v3);else camP.lerp(v3,1-Math.exp(-dt*(camMode==1?7:9)));cam.position.copy(camP);cam.position.x+=j();cam.position.y+=j();cam.lookAt(P1.x-s*f,camMode==1?1.1:0,P1.z-c*f)}
let last=0,fr=0,shown='';
function step(dt){T+=dt;const blink=(T*2.6)%1<.5;drive(dt);if(!run||paused)return;
  if(run.mode=='ride'){run.traffic.update(dt,T,P1,blink,()=>sound.horn(.06,.8));run.city.lights(T);rideTick(dt)}else if(run.mode=='park')parkTick(dt);else{run.traffic.update(dt,T,P1,blink);hiTick(dt)}
  if(signal&&Math.floor(T*5.2)!=run.tick){run.tick=Math.floor(T*5.2);sound.tone(run.tick%2?1500:1200,0,.03,.03)}
  if(sayT>0&&(sayT-=dt)<=0)$('say').hidden=true}
function draw(now){requestAnimationFrame(draw);let dt=Math.min(.05,(now-last)/1000||0);last=now;fr++;
  if(tt>0&&(tt-=dt)<=0)$('toast').className='';
  if(run&&!paused)step(dt);
  let mirror=0;
  if(run){me.position.set(P1.x,0,P1.z);me.rotation.y=P1.h;const bl=(T*2.6)%1<.5;me.userData.set(P1.brake,signal,bl);camera(dt);mirror=camMode==0;
    const s=Math.sin(P1.h),c=Math.cos(P1.h);beam.position.set(P1.x-s*P1.l*.4,1.3,P1.z-c*P1.l*.4);beam.target.position.set(P1.x-s*24,0,P1.z-c*24);
    if(!paused){sound.engine(Math.abs(P1.v),P1.gas||0,P1.skid,1);$('wheel').firstElementChild.style.transform=`rotate(${inp.steer*150}deg)`;
      const kmh=Math.round(Math.abs(P1.v)*3.6)+'';if(kmh!=shown)$('sp').firstChild.textContent=shown=kmh;$('dmg').style.width=P1.dmg+'%';$('cash').textContent=peso(save.money+(run.mode=='hi'?run.earn:0));
      for(const i of['sl','sr'])$(i).style.opacity=$(i).classList.contains('on')&&!bl?.55:1;if(run.mode=='ride'&&fr%2)drawMap()}
  }else if(world?.city){T+=dt;world.city.lights(T);const a=calm?.75:.75+Math.sin(T*.12)*.5,o=me.position,L=KINDS[spec.kind].l;cam.position.set(o.x-Math.sin(a)*(L+3.4),2.1,o.z-Math.cos(a)*(L+3.4));cam.lookAt(o.x,W<H?.4:1.2,o.z);beam.position.set(o.x,1.2,o.z-2);beam.target.position.set(o.x,0,o.z-24)}
  else return;
  sky.position.copy(cam.position);
  if(mirror&&fr%2){const s=Math.sin(P1.h),c=Math.cos(P1.h),z=P1.l/2+.05;back.position.set(P1.x+s*z,KINDS[spec.kind].eye+.1,P1.z+c*z);back.rotation.set(-.09,P1.h+Math.PI,0,'YXZ');sky.position.copy(back.position);gl.setRenderTarget(rt);gl.clear();gl.render(scene,back);gl.setRenderTarget(null);sky.position.copy(cam.position)}
  gl.clear();gl.render(scene,cam);
  if(mirror){const w=Math.min(W-262,W*.3,330),h=w/3.4,sa=parseFloat(getComputedStyle($('map')).top)||10;if(w>60){frame.scale.set(w+9,h+9,1);glass.scale.set(w,h,1);const y=H-h/2-(run.mode=='ride'?sa:10)-5;frame.position.set(W/2,y,0);glass.position.set(W/2,y,.1);gl.clearDepth();gl.render(hud,hcam)}}}
window.KD={P1,inp,save,step,get run(){return run},get T(){return T},home,startRide,startPark,startHi,accept,setGear,setCam:k=>camMode=k,setSky};
const boot=()=>{makeMaterials();spot.material=MAT.glow;home();requestAnimationFrame(draw)};       // sign lettering needs the font first
Promise.race([document.fonts?.load?document.fonts.load('40px Bungee'):0,new Promise(r=>setTimeout(r,2500))]).catch(()=>0).then(()=>setTimeout(boot,30));
}
