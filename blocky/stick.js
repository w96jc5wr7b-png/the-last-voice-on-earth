// Toon stick-figure rig: round inked heads, thin posable bodies, cel shading and outlines. Poses are functions of time.
import {THREE,tex,clamp,group,sprite,rand,FONT} from './engine.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const ramp=(()=>{const d=new Uint8Array([95,95,120,205,235,255,255,255]),t=new THREE.DataTexture(d,8,1,THREE.RedFormat);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t})();
export const toon=(c,o={})=>new THREE.MeshToonMaterial({color:c,gradientMap:ramp,...o});
const inkMat=w=>{const m=new THREE.MeshBasicMaterial({color:'#07070b',side:THREE.BackSide});m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvec3 nn=normalize(normalMatrix*normal);mvPosition.xyz+=nn*'+w.toFixed(5)+'*(-mvPosition.z);gl_Position=projectionMatrix*mvPosition;')};m.customProgramCacheKey=()=>'ink'+w;return m};
const INK=inkMat(.0026),THIN=inkMat(.0014);
export function ink(o,thin){const k=new THREE.Mesh(o.geometry,thin?THIN:INK);k.userData.ink=1;o.add(k);return o}
export function mesh(p,g,m,x=0,y=0,z=0,line=1){const o=new THREE.Mesh(g,typeof m==='string'?toon(m):m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);if(line)ink(o,line===2);return o}
const CY=new THREE.CylinderGeometry(1,1,1,18),SP=new THREE.SphereGeometry(1,28,20),UP=V(0,1,0);
const span=(o,a,b,r)=>{const d=b.clone().sub(a),l=d.length()||.001;o.position.copy(a).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(UP,d.divideScalar(l));o.scale.set(r,l,r)};
export class Stick{
  constructor(p,k={}){this.k=k={skin:'#f7f4ee',body:'#15151b',...k};this.root=group(p);const b=toon(k.body),s=toon(k.top||k.body),R=this.root;
    this.torso=mesh(R,new THREE.CylinderGeometry(k.top?.29:.19,k.top?.25:.15,1,20),s);this.neck=mesh(R,CY,b);this.pel=mesh(R,SP,b);this.pel.scale.set(.19,.17,.17);
    this.sh=mesh(R,SP,s);this.sh.scale.set(.33,.17,.21);
    const limb=(m1,m2,r,end)=>({r,u:mesh(R,CY,m1),j:mesh(R,SP,m1),l:mesh(R,CY,m2),e:mesh(R,SP,end)});
    this.A=[1,-1].map(()=>limb(s,b,k.top?.115:.085,b));this.L=[1,-1].map(()=>limb(b,b,.095,toon(k.shoe||k.body)));
    this.head=group(R);const r=.6;mesh(this.head,new THREE.SphereGeometry(r,48,36),k.skin);
    this.fc=tex(768,768,()=>{});const f=new THREE.Mesh(new THREE.SphereGeometry(r*1.006,48,36,Math.PI/2-1.05,2.1,Math.PI/2-1.0,2.0),new THREE.MeshToonMaterial({map:this.fc,transparent:true,gradientMap:ramp}));this.head.add(f);
    k.hair&&k.hair(this.head);
    if(k.hood){const h=mesh(R,new THREE.TorusGeometry(.25,.1,12,28),s);this.hd=h}
    if(k.word){this.band=group(R);const B=mesh(this.band,new THREE.CylinderGeometry(.125,.125,.3,20),'#23232c',0,0,0,2);this.ws=tex(512,224,(g,w,h)=>{});this.wm=new THREE.MeshBasicMaterial({map:this.ws,toneMapped:false});const q=new THREE.Mesh(new THREE.PlaneGeometry(.42,.184),this.wm);this.plate=mesh(this.band,new THREE.BoxGeometry(.47,.235,.07),'#30303c',0,0,.13,2);q.position.z=.038;this.plate.add(q);this.word(k.word,k.wc||'#5fe3ff')}
    this.P={hip:V(0,1.3,0),lean:V(0,0,.04),hands:[V(.38,1.32,.1),V(-.38,1.32,.1)],feet:[V(.2,.09,0),V(-.2,.09,0)],poleA:[V(.5,-.1,-1),V(-.5,-.1,-1)]};
    this.e={lid:.2,px:0,py:0,brow:0,bh:0,mouth:0,curve:0,wide:0};this.solve()}
  word(w,c){const g=this.ws.ctx;g.fillStyle='#070a10';g.fillRect(0,0,512,224);g.shadowColor=c;g.shadowBlur=26;g.fillStyle=c;g.textAlign='center';g.textBaseline='middle';g.font=`900 ${w.length>5?100:142}px ${FONT}`;g.fillText(w,256,118);g.shadowBlur=0;this.ws.needsUpdate=true}
  at(x,y,z,ry=0,s=1){this.root.position.set(x,y,z);this.root.rotation.y=ry;this.root.scale.setScalar(s);return this}
  bone(o,a,b,l1,l2,pole){const d=b.clone().sub(a),D=Math.min(d.length(),l1+l2-.002);d.normalize();const x=(l1*l1-l2*l2+D*D)/(2*D),h=Math.sqrt(Math.max(0,l1*l1-x*x)),q=pole.clone().addScaledVector(d,-pole.dot(d)).normalize(),j=a.clone().addScaledVector(d,x).addScaledVector(q,h),e=a.clone().addScaledVector(d,D);span(o.u,a,j,o.r);span(o.l,j,e,o.r*.92);o.j.position.copy(j);o.j.scale.setScalar(o.r*1.01);o.e.position.copy(e);o.jp=j;o.ep=e}
  solve(){const P=this.P,h=P.hip,s=h.clone().add(V(P.lean.x,.9,P.lean.z));this.pel.position.copy(h);this.sh.position.copy(s);span(this.torso,h,s,1);const nk=s.clone().add(V(P.lean.x*.25,.26,P.lean.z*.25));span(this.neck,s,nk,.085);this.head.position.copy(nk).add(V(0,.5,.03));
    [1,-1].forEach((q,i)=>{this.bone(this.A[i],s.clone().add(V(q*.27,-.02,0)),P.hands[i],.52,.52,P.poleA[i]);this.A[i].e.scale.setScalar(this.k.fist||.145);this.bone(this.L[i],h.clone().add(V(q*.1,-.04,0)),P.feet[i],.66,.64,V(q*.15,0,1));this.L[i].e.scale.set(.13,.09,.22);this.L[i].e.position.z+=.08});
    if(this.hd){this.hd.position.copy(s).add(V(0,.13,-.06));this.hd.rotation.x=1.35}
    if(this.band){const a=this.A[0],d=a.ep.clone().sub(a.jp).normalize();this.band.position.copy(a.jp).lerp(a.ep,.62);const z=(this.P.face||V(0,0,1)).clone();z.addScaledVector(d,-z.dot(d)).normalize();const x=d.clone(),y=z.clone().cross(x);this.band.children[0].quaternion.setFromUnitVectors(UP,d);this.plate.position.copy(z).multiplyScalar(.12);this.plate.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x.negate(),y.negate(),z))}
    return this}
  face(t,o={}){const e=Object.assign(this.e,o),g=this.fc.ctx,I='#0c0b10';g.clearRect(0,0,768,768);const bl=(t*.29+(this.k.seed||0))%1,b=bl<.03?1-Math.abs(bl/.015-1):0,lid=clamp(Math.max(e.lid,b),0,1);g.lineCap=g.lineJoin='round';
    for(const s of[-1,1]){const x=384+s*128,y=350,w=88*(1+.1*e.wide),h=92*(1+.22*e.wide);
      if(lid>.93){g.strokeStyle=I;g.lineWidth=17;g.beginPath();g.moveTo(x-w,y+12);g.quadraticCurveTo(x,y+48,x+w,y+12);g.stroke()}
      else{g.save();g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.clip();g.fillStyle='#fff';g.fillRect(x-w,y-h,w*2,h*2);g.fillStyle=I;const r=39*(1-.42*e.wide),X=x+e.px*42,Y=y+10+e.py*40;g.beginPath();g.arc(X,Y,r,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(X+r*.35,Y-r*.4,r*.27,0,7);g.fill();
        const ly=y-h+lid*h*1.75,tl=e.brow*20*s;g.fillStyle=this.k.lidc||this.k.skin;g.beginPath();g.moveTo(x-w-9,y-h-9);g.lineTo(x+w+9,y-h-9);g.lineTo(x+w+9,ly-tl);g.lineTo(x-w-9,ly+tl);g.fill();g.strokeStyle=I;g.lineWidth=15;if(lid>.04){g.beginPath();g.moveTo(x-w-9,ly+tl);g.lineTo(x+w+9,ly-tl);g.stroke()}g.restore();g.strokeStyle=I;g.lineWidth=10;g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.stroke()}
      const by=y-122-e.bh*44+lid*18,k=e.brow*34;g.strokeStyle=this.k.brow||I;g.lineWidth=30;g.beginPath();g.moveTo(x-s*72,by+k);g.quadraticCurveTo(x+s*8,by-20,x+s*82,by-k*.7);g.stroke()}
    const my=560,m=clamp(e.mouth);if(m>.06){g.fillStyle='#4b0f18';g.strokeStyle=I;g.lineWidth=12;g.beginPath();const w=82+e.curve*30;g.moveTo(384-w,my-e.curve*18);g.quadraticCurveTo(384,my-e.curve*8-m*18*(1-e.curve),384+w,my-e.curve*18);g.quadraticCurveTo(384+w*.75,my+m*120,384,my+m*124);g.quadraticCurveTo(384-w*.75,my+m*120,384-w,my-e.curve*18);g.closePath();g.fill();g.save();g.clip();g.fillStyle='#fff';g.fillRect(200,my-40,370,40+m*20);g.fillStyle='#e0636e';g.beginPath();g.ellipse(384,my+m*122,w*.6,m*42,0,0,7);g.fill();g.restore();g.stroke()}
    else{g.strokeStyle=I;g.lineWidth=14;g.beginPath();g.moveTo(318,my-e.curve*14+(e.skew||0)*18);g.quadraticCurveTo(384,my+e.curve*34,450,my-e.curve*14-(e.skew||0)*18);g.stroke()}
    this.fc.needsUpdate=true;return this}
  hand(i){this.root.updateMatrixWorld(true);return this.A[i].e.getWorldPosition(V())}
}
// Cartoon fire: rising blobs that run from yellow to red. power 0..1
export function fire(S,n=34,size=1){const r=rand(9),G=new THREE.IcosahedronGeometry(1,2),C=['#fff3a8','#ffc531','#ff8a1c','#f0461a','#b3201a'].map(c=>new THREE.MeshBasicMaterial({color:c,toneMapped:false}));const B=[...Array(n)].map(()=>{const m=new THREE.Mesh(G,C[0]);S.add(m);return[m,r(),r(),r()]}),L=new THREE.PointLight('#ff8a30',0,9,1.6);S.add(L);const gl=sprite(S,'#ff7a1e',2.6*size,0,0,0,0,1);
  return(p,t,pow,dir=V(0,1,0),vel=V())=>{B.forEach(([m,a,b,c],i)=>{const u=(a+t*(1.5+b*.9))%1;m.visible=pow>.02;m.material=C[Math.min(4,u*5.2|0)];const an=c*6.28+t*2,sp=.17*size*(1-u*.7);m.position.copy(p).addScaledVector(dir,u*1.05*size*pow).addScaledVector(vel,-u).add(V(Math.cos(an)*sp,0,Math.sin(an)*sp));m.scale.setScalar(Math.max(.001,size*pow*.23*(1-u)*(.7+.6*b)))});L.position.copy(p);L.intensity=pow*(15+3*Math.sin(t*31));gl.position.copy(p);gl.material.opacity=.6*pow}}
// Cartoon puff
export function puff(S,n=9,c='#c9c6cf'){const G=new THREE.SphereGeometry(1,18,14),r=rand(5),B=[...Array(n)].map(()=>[mesh(S,G,toon(c),0,0,0,2),r(),r(),r()]);return(p,u)=>B.forEach(([m,a,b,d])=>{const v=clamp(u*1.15-a*.15);m.visible=v>0&&v<1;m.position.copy(p).add(V((b-.5)*1.1*v,v*(.35+a*.9),(d-.5)*.7*v));m.scale.setScalar(Math.max(.001,.24*Math.sin(Math.min(1,v*1.02)*3.1)*(.5+b*.7)))})}
