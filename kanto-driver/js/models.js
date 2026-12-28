// Geometry builder, canvas textures and vehicle models. Forward is -z everywhere.
const rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a);
const pick=a=>a[Math.floor(Math.random()*a.length)];
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const lerp=(a,b,t)=>a+(b-a)*t;

// Collects many coloured shapes into one mesh, so a whole city is a few draw calls.
class Build{
  constructor(){this.p=[];this.n=[];this.c=[];this.u=[];this.i=[]}
  // Upright quad facing (nx,nz), or any quad from centre, right and up vectors.
  quad(c,r,up,w,h,col,uv=[0,0,0,0]){
    const k=new THREE.Color(col),b=this.p.length/3,n=[r[1]*up[2]-r[2]*up[1],r[2]*up[0]-r[0]*up[2],r[0]*up[1]-r[1]*up[0]];
    for(const[s,t,u,v]of[[-.5,-.5,uv[0],uv[1]],[.5,-.5,uv[2],uv[1]],[.5,.5,uv[2],uv[3]],[-.5,.5,uv[0],uv[3]]]){
      for(let a=0;a<3;a++)this.p.push(c[a]+r[a]*w*s+up[a]*h*t);
      this.n.push(...n);this.c.push(k.r,k.g,k.b);this.u.push(u,v)}
    this.i.push(b,b+1,b+2,b,b+2,b+3);return this}
  flat(x,z,w,d,y,col){return this.quad([x,y,z],[1,0,0],[0,0,-1],w,d,col)}
  wall(x,y,z,nx,nz,w,h,col,uv){return this.quad([x,y,z],[nz,0,-nx],[0,1,0],w,h,col,uv)}
  // Box standing on y. uvm > 0 repeats the window texture every uvm metres.
  box(x,y,z,w,h,d,col,uvm=0,top=col){
    const m=y+h/2,U=s=>uvm?[0,0,Math.max(1,Math.round(s/uvm)),Math.max(1,Math.round(h/uvm))]:undefined;
    this.wall(x,m,z+d/2,0,1,w,h,col,U(w)).wall(x,m,z-d/2,0,-1,w,h,col,U(w)).wall(x+w/2,m,z,1,0,d,h,col,U(d)).wall(x-w/2,m,z,-1,0,d,h,col,U(d));
    return this.flat(x,z,w,d,y+h,top)}
  add(g,col,x=0,y=0,z=0){
    const k=new THREE.Color(col),b=this.p.length/3,P=g.attributes.position,N=g.attributes.normal;
    for(let a=0;a<P.count;a++){this.p.push(P.getX(a)+x,P.getY(a)+y,P.getZ(a)+z);this.n.push(N.getX(a),N.getY(a),N.getZ(a));this.c.push(k.r,k.g,k.b);this.u.push(0,0)}
    if(g.index)for(const a of g.index.array)this.i.push(a+b);else for(let a=0;a<P.count;a++)this.i.push(a+b);
    return this}
  geo(){const g=new THREE.BufferGeometry(),f=(k,a,s)=>g.setAttribute(k,new THREE.Float32BufferAttribute(a,s));
    f('position',this.p,3);f('normal',this.n,3);f('color',this.c,3);f('uv',this.u,2);g.setIndex(this.i);return g}
  mesh(mat){return new THREE.Mesh(this.geo(),mat||MAT.plain)}
}

function canvasTex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'));
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t}

const SHOPS=[['Sari-Sari Store','#e4002b','#fff'],['Panaderya ni Aling Nena','#ffd21f','#7a1500'],['Botika','#fff','#0a8a3c'],['Karinderya','#ff7a00','#fff'],
 ['Lugawan 24 Oras','#1b3fa0','#ffd21f'],['Barberya','#fff','#d3122a'],['Vulcanizing Shop','#111','#ffd21f'],['Ukay-Ukay','#e23c9a','#fff'],
 ['Tubigan','#1aa7dd','#fff'],['Computer Shop','#3b2a8c','#7df9ff'],['Load Dito','#0b6b3a','#fff'],['Talyer','#2b2b2b','#ff7a00'],
 ['Bigasan','#f4f0dc','#7a3b00'],['Halo-Halo','#8a4fd0','#fff'],['Ihaw-Ihaw','#b01616','#ffe08a'],['Labahan','#dff4ff','#1b3fa0']];

const MAT={};
function makeMaterials(){
  const win=lit=>canvasTex(256,256,g=>{
    g.fillStyle=lit?'#000':'#fff';g.fillRect(0,0,256,256);
    for(let i=0;i<4;i++)for(let j=0;j<4;j++){const x=i*64+14,y=j*64+13;
      if(lit){if((i*7+j*5+i*j)%3){g.fillStyle=['#ffd98a','#ffe9bd','#ffc46b'][(i+j)%3];g.fillRect(x,y,36,36)}continue}
      g.fillStyle='#d9d9d9';g.fillRect(x-4,y-4,44,46);
      const q=g.createLinearGradient(x,y,x+20,y+36);q.addColorStop(0,'#9cc4d8');q.addColorStop(1,'#3b5a70');g.fillStyle=q;g.fillRect(x,y,36,36);
      g.fillStyle='#eee';g.fillRect(x+17,y,2,36);
      if((i+j)%4==1){g.fillStyle='#bfc4c8';g.fillRect(x+4,y+24,18,13);g.fillStyle='#777';g.fillRect(x+7,y+27,12,7)}}
  });
  const rep=t=>{t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(.25,.25);return t};
  MAT.plain=new THREE.MeshLambertMaterial({vertexColors:true});
  MAT.car=new THREE.MeshPhongMaterial({vertexColors:true,shininess:70,specular:'#555'});
  MAT.build=new THREE.MeshLambertMaterial({vertexColors:true,map:rep(win(0)),emissiveMap:rep(win(1)),emissive:'#fff',emissiveIntensity:0});
  const signs=canvasTex(1024,1024,g=>{SHOPS.forEach(([t,bg,fg],k)=>{const x=k%2*512,y=(k>>1)*128;
    g.fillStyle=bg;g.fillRect(x,y,512,128);g.strokeStyle=fg;g.lineWidth=6;g.strokeRect(x+9,y+9,494,110);
    g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';let s=74;do g.font=`${s-=2}px Bungee, Impact, sans-serif`;while(g.measureText(t).width>455);g.fillText(t,x+256,y+68)})});
  MAT.sign=new THREE.MeshLambertMaterial({map:signs,emissiveMap:signs,emissive:'#fff',emissiveIntensity:.15});
  MAT.shadow=new THREE.MeshBasicMaterial({transparent:true,depthWrite:false,opacity:.55,map:canvasTex(64,64,g=>{
    const q=g.createRadialGradient(32,32,12,32,32,32);q.addColorStop(0,'#000');q.addColorStop(1,'#0000');g.fillStyle=q;g.fillRect(0,0,64,64)})});
  MAT.glow=new THREE.MeshBasicMaterial({color:'#29e07a',transparent:true,opacity:.45,depthWrite:false,side:THREE.DoubleSide});
}
const signUV=k=>[k%2*.5,1-((k>>1)+1)/8,k%2*.5+.5,1-(k>>1)/8];

// Side profile [forward, up] pulled across the width of the car.
function profile(pts,w,bevel=.05){
  const s=new THREE.Shape(pts.map(p=>new THREE.Vector2(...p)));
  const g=new THREE.ExtrudeGeometry(s,{depth:w-2*bevel,bevelEnabled:true,bevelSize:bevel,bevelThickness:bevel,bevelSegments:2,steps:1});
  g.translate(0,0,-(w-2*bevel)/2);g.rotateY(Math.PI/2);return g}
function wheels(b,x,zs,r=.34,w=.24){
  for(const z of zs)for(const s of[-1,1]){
    let g=new THREE.CylinderGeometry(r,r,w,14);g.rotateZ(Math.PI/2);b.add(g,'#17181a',s*x,r,z);
    g=new THREE.CylinderGeometry(r*.58,r*.58,w+.03,10);g.rotateZ(Math.PI/2);b.add(g,'#b9bec4',s*x,r,z)}}

// w,l: footprint. eye: driver's height. tail: tail lights [x, y].
const KINDS={
  sedan:{w:1.8,l:4.4,eye:1.28,tail:[.68,.8]}, taxi:{w:1.8,l:4.4,eye:1.28,tail:[.68,.8]},
  suv:{w:1.92,l:4.7,eye:1.6,tail:[.76,1.02]}, sport:{w:1.9,l:4.4,eye:1.12,tail:[.62,.74]},
  jeep:{w:2.05,l:6.2,eye:1.75,tail:[.85,.8]}, bus:{w:2.5,l:10.4,eye:2.2,tail:[1,1]}, trike:{w:1.75,l:2.6,eye:1.4,tail:[.3,.75]}};
const PAINT=['#d8dade','#f3f3f0','#23262b','#a3121f','#1f4e9c','#6d7680','#c9a227','#2f6f63'];
const JEEP=[['#c81224','#ffd21f','#1b3fa0'],['#1b3fa0','#ffd21f','#e4002b'],['#0f7a4a','#fff','#ff7a00'],['#5b2a9c','#ffd21f','#19b5d8']];
const geoCache={};
function bodyGeo(kind,col){
  const key=kind+col;if(geoCache[key])return geoCache[key];
  const b=new Build(),glass='#25323d';
  if(kind=='sedan'||kind=='taxi'){
    b.add(profile([[-2.12,.36],[2.08,.32],[2.15,.62],[1.98,.8],[.95,.95],[-1.55,1],[-2.1,.95]],1.76,.07),col);
    b.add(profile([[1.0,.93],[.3,1.4],[-1.0,1.42],[-1.72,.97]],1.5),glass);
    b.add(profile([[.32,1.38],[.2,1.45],[-.95,1.47],[-1.06,1.4]],1.46,.03),col);
    if(kind=='taxi')b.box(0,1.47,-.0,.7,.2,.24,'#ffd21f').box(0,.62,.2,1.8,.13,2,'#ffd21f');
  }else if(kind=='sport'){
    b.add(profile([[-2.1,.32],[2.12,.24],[2.17,.45],[1.7,.68],[.8,.82],[-1.6,.92],[-2.12,.88]],1.86,.08),col);
    b.add(profile([[.9,.8],[0,1.2],[-.7,1.21],[-1.7,.88]],1.46),glass);
    b.add(profile([[.05,1.18],[-.05,1.24],[-.68,1.25],[-.9,1.18]],1.36,.03),col);
    b.box(0,1.02,2.0,1.7,.05,.3,col).box(.6,.88,2,.06,.15,.1,'#111').box(-.6,.88,2,.06,.15,.1,'#111').box(.22,.8,-.9,.14,.03,1.7,'#fff').box(-.22,.8,-.9,.14,.03,1.7,'#fff');
  }else if(kind=='suv'){
    b.add(profile([[-2.27,.45],[2.22,.42],[2.28,.85],[2.1,1.05],[1.05,1.12],[-2.2,1.18]],1.88,.07),col);
    b.add(profile([[1.15,1.1],[.55,1.68],[-2.0,1.7],[-2.2,1.15]],1.64),glass);
    b.add(profile([[.55,1.66],[.4,1.76],[-1.95,1.78],[-2.08,1.68]],1.62,.04),col).box(0,.36,0,1.94,.16,4.5,'#222');
  }else if(kind=='jeep'){
    const[c1,c2,c3]=JEEP[col]||JEEP[0],si='#cfd4d9';
    b.box(0,.45,.85,2,.75,4.3,c1).box(0,.72,.85,2.03,.14,4.32,c2).box(0,1.0,.85,2.03,.1,4.32,c3);
    b.box(0,.5,-2.15,1.5,.72,1.75,si).box(0,.45,-2.2,2,.4,1.2,c1).box(0,.42,-3.0,1.9,.2,.2,'#e8ecef');
    b.box(0,.68,-3.03,1.1,.45,.05,'#30363b');for(let i=-2;i<3;i++)b.box(i*.2,.68,-3.06,.06,.45,.04,si);
    b.box(0,1.2,.85,1.9,.62,4.2,'#1d2226').box(0,1.82,.75,2.05,.16,4.7,c1).box(0,1.98,.75,1.8,.06,4.2,si);
    for(const z of[-1.2,0,1.1,2.1,2.95])b.box(0,1.2,z,2.0,.62,.1,c2);
    b.box(0,1.98,-1.5,1.7,.32,.1,c3).box(0,2.05,-1.56,1.45,.18,.03,'#fff').box(.0,1.22,-3.0,.07,.2,.25,si);
    for(const s of[-1,1])b.box(s*1.1,1.25,-1.35,.2,.25,.08,si).box(s*.4,1.21,-2.9,.05,.16,.22,si);
  }else if(kind=='bus'){
    b.box(0,.45,0,2.46,2.6,10.3,col).box(0,1.55,0,2.5,.95,9.7,glass).box(0,1.4,-5.12,2.2,1.25,.1,glass).box(0,1.0,0,2.5,.25,10.32,'#ffd21f');
    b.box(0,2.72,-5.16,1.7,.26,.06,'#ff9a1f').box(0,3.05,1,1.7,.22,3,'#ddd').box(0,1.7,5.13,1.9,.8,.06,glass);
    for(let i=-3;i<4;i++)b.box(0,1.55,i*1.4,2.52,.95,.09,col);
  }else if(kind=='trike'){
    b.box(-.45,.4,.1,.22,.45,1.5,col).box(-.45,.85,.35,.26,.12,.8,'#222').box(-.45,.95,-.5,.75,.06,.06,'#333').box(-.45,.6,-.6,.1,.4,.1,'#888');
    b.box(-.45,.95,.3,.42,.55,.26,'#e8e8e8').box(-.45,1.52,.28,.24,.26,.24,'#c81224').box(-.45,.75,.12,.4,.22,.5,'#2b3a67');
    b.box(.4,.32,.05,.95,.62,1.7,col).box(.4,.94,.75,.9,.6,.1,col).box(.4,.94,-.1,.92,.5,.06,'#9fc3d1').box(0,1.62,.1,1.7,.1,2,col).box(0,1.72,.1,1.4,.04,1.7,'#ffd21f').box(.4,.55,.05,.98,.12,1.72,'#ffd21f');
    for(const[x,z]of[[-.8,.9],[.82,.9],[.82,-.75]])b.box(x,.6,z,.05,1.05,.05,'#ccc');
    for(const[x,z]of[[-.45,.95],[-.45,-.8],[.7,.35]]){const g=new THREE.CylinderGeometry(.27,.27,.12,12);g.rotateZ(Math.PI/2);b.add(g,'#17181a',x,.27,z)}
  }
  const K=KINDS[kind];
  if(kind=='bus')wheels(b,1.12,[-3.3,3.2],.48,.3);else if(kind=='jeep')wheels(b,.9,[-2.1,2],.4,.26);else if(kind!='trike')wheels(b,K.w/2-.1,[-1.34,1.32],kind=='suv'?.4:.34);
  const[tx,ty]=K.tail,hz=-K.l/2-(kind=='trike'?-.35:.0);
  if(kind=='trike')b.box(-.45,.85,-.72,.2,.2,.1,'#fff8d8');else for(const s of[-1,1])b.box(s*tx,ty-(kind=='sport'?.2:.16),hz+.02,.34,.15,.1,'#fff8d8');
  if(kind!='trike'){b.box(0,.42,K.l/2-.03,.5,.16,.08,'#f4f4f4');b.box(0,kind=='jeep'?.42:.3,K.l/2-.12,K.w-.14,.2,.18,'#2c2f33')}
  return geoCache[key]=b.geo()}

const boxG=new Map();const box=(w,h,d)=>{const k=[w,h,d].join();if(!boxG.has(k))boxG.set(k,new THREE.BoxGeometry(w,h,d));return boxG.get(k)};
let shadowGeo;
function makeCar(kind,col){
  const K=KINDS[kind],g=new THREE.Group();g.add(new THREE.Mesh(bodyGeo(kind,col),MAT.car));
  shadowGeo??=new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2);
  const sh=new THREE.Mesh(shadowGeo,MAT.shadow);sh.scale.set(K.w*1.45,1,K.l*1.22);sh.position.y=.07;g.add(sh);
  const red=new THREE.MeshBasicMaterial({color:'#7a0a10'}),sig=[-1,1].map(()=>new THREE.MeshBasicMaterial({color:'#ff9d00'}));
  const[tx,ty]=K.tail,z=K.l/2,side=[[],[]];
  for(const s of[-1,1]){
    const t=new THREE.Mesh(box(.3,.16,.08),red);t.position.set(kind=='trike'?-.45+s*.12:s*tx,ty,z);g.add(t);
    for(const f of[-1,1]){const o=new THREE.Mesh(box(.16,.13,.1),sig[0]);o.position.set(s*(kind=='trike'?.75:tx+.1),ty-(f>0?.17:.02),f*(z+.01));o.visible=false;g.add(o);side[(s+1)/2].push(o)}}
  g.userData={red,set(brake,signal,blink){red.color.set(brake?'#ff2a2a':'#7a0a10');side[0].forEach(o=>o.visible=signal<0&&blink);side[1].forEach(o=>o.visible=signal>0&&blink)}};
  return g}
const randomCar=()=>{const k=pick(['sedan','sedan','suv','taxi','jeep','jeep','trike','bus','sedan']);
  return[k,k=='jeep'?Math.floor(rnd(4)):k=='taxi'?'#f6f6f2':k=='bus'?pick(['#1f7a4d','#a3121f','#f0f0ea']):k=='trike'?pick(['#1b3fa0','#0f7a4a','#c81224']):pick(PAINT)]};

function person(shirt='#ffd21f'){
  const g=new THREE.Group(),b=new Build();
  b.box(-.11,0,0,.17,.75,.2,'#2b3a67').box(.11,0,0,.17,.75,.2,'#2b3a67').box(0,.75,0,.46,.6,.26,shirt).box(-.3,.8,0,.13,.55,.16,'#b87c4f');
  b.add(new THREE.SphereGeometry(.17,12,10),'#c98d5e',0,1.53,0);b.add(new THREE.SphereGeometry(.18,12,8,0,7,0,1.4),'#1c1410',0,1.56,0);
  g.add(b.mesh());const arm=new Build().box(0,0,0,.13,.6,.16,'#c98d5e').mesh();arm.position.set(.28,1.28,0);g.add(arm);g.userData.arm=arm;return g}
