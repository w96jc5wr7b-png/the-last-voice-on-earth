// Realistic people for the story scenes: skinned bodies, morphing faces, dressed. Same controls as the block Char (arms, look, walk, sit, idle, face), so scenes stay functions of time.
import * as THREE from 'three';
import {clamp,lerp,rand} from '../blocky/engine.js';
const LIB={},TX={},DT={'<f4':Float32Array,'<u4':Uint32Array,'|u1':Uint8Array},B=new URL('./people/',import.meta.url).href;
export const HUMANS=[];
const img=async(f,srgb)=>{if(!f)return null;const k=f+(srgb?1:0);return TX[k]||=await new THREE.TextureLoader().loadAsync(B+'tex/'+f).then(t=>{t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t})};
const PIC={};export const still=f=>PIC[f]||(()=>{throw{load:'pic:'+f}})();       // a rendered picture of someone, for frames, phones and crowds
export async function load(n){if(LIB[n])return;if(n.startsWith('pic:')){const i=new Image();i.src=B+n.slice(4);await i.decode();PIC[n.slice(4)]=i;return}const b=await(await fetch(B+n+'.bin')).arrayBuffer(),l=new DataView(b).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,l)));
  for(const p of h.parts){const g=p.geo=new THREE.BufferGeometry(),a=k=>{const[t,o,c]=p.arrays[k];return new DT[t](b,4+l+o,c)};for(const[k,s]of[['position',3],['normal',3],['uv',2],['skinIndex',4],['skinWeight',4]])g.setAttribute(k,new THREE.BufferAttribute(a(k),s));g.setIndex(new THREE.BufferAttribute(a('index'),1));
    if(p.morphs.length){g.morphAttributes.position=p.morphs.map(m=>new THREE.BufferAttribute(a('m_'+m),3));g.morphAttributes.normal=p.morphs.map(m=>new THREE.BufferAttribute(a('n_'+m),3));g.morphTargetsRelative=true}
    g.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,3,0),6);p.map=await img(p.mat.map,1);p.nrm=await img(p.mat.normal,0)}
  LIB[n]=h}
// light sinks a little into skin: the shadow edge goes soft and warm
const flesh=m=>{m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <lights_physical_pars_fragment>',THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;','vec3 wr=vec3(.17,.08,.05);vec3 irradiance=clamp((dot(geometryNormal,directLight.direction)+wr)/(1.+wr),0.,1.)*directLight.color;'))};return m};
const V=(...a)=>new THREE.Vector3(...a),Q=()=>new THREE.Quaternion(),M4=()=>new THREE.Matrix4(),I=Q(),Z=V(0,0,1),Y=V(0,1,0),X=V(1,0,0),ONE=V(1,1,1);
const drop=new THREE.SphereGeometry(.0165,12,10);
export class Human{
  constructor(p,k){if(typeof k==='string')k={who:k};const h=LIB[k.who];if(!h)throw{load:k.who};this.k=k;this.lib=h;HUMANS.push(this);const J=this.J=Object.fromEntries(Object.entries(h.joints).map(([n,q])=>[n,V(...q)])),gr=(p,v)=>{const g=new THREE.Group();g.position.copy(v);p.add(g);return g},sub=(a,b)=>a.clone().sub(b);
    this.root=gr(p,V());this.root.userData.char=1;this.hip0=V(0,(J.legL.y+J.legR.y)/2,J.legL.z);this.hipY=this.hip0.y;this.hips=gr(this.root,this.hip0);this.torso=gr(this.hips,sub(J.spine,this.hip0));this.neck=gr(this.torso,sub(J.neckLow,J.spine));this.head=gr(this.neck,sub(J.head,J.neckLow));this.hair=new THREE.Group();
    this.A={};this.ctl={};
    for(const s of['L','R']){const d=sub(J['fore'+s],J['arm'+s]).normalize(),q=Q().setFromUnitVectors(d,V(0,-1,0)),f=sub(J['hand'+s],J['fore'+s]).normalize(),q2=Q().setFromUnitVectors(f.applyQuaternion(q),V(0,-1,0)).multiply(q),sg=s==='L'?1:-1;
      q.premultiply(Q().setFromAxisAngle(Y,sg*(k.armTwist??0)));q2.premultiply(Q().setFromAxisAngle(Y,sg*(k.foreTwist??0)));
      const a=this['a'+s]=gr(this.torso,sub(J['arm'+s],J.spine)),e=this['e'+s]=gr(a,V(0,-J['fore'+s].distanceTo(J['arm'+s]),0)),w=this['w'+s]=gr(e,V(0,-J['hand'+s].distanceTo(J['fore'+s]),0));a.home=a.position.clone();this.A['arm'+s]=q;this.A['fore'+s]=q2;
      const palm=sub(V(...h.tips['hand'+s]),J['hand'+s]).applyQuaternion(q2);this['h'+s]=gr(w,palm.add(V(-sg*.09,-.05,.02)));this['grip'+s]=.22;
      const l=this['l'+s]=gr(this.hips,sub(J['leg'+s],this.hip0)),n=this['n'+s]=gr(l,sub(J['shin'+s],J['leg'+s])),o=this['o'+s]=gr(n,sub(J['foot'+s],J['shin'+s]));void o}
    this.bones=h.bones.map(n=>{const b=new THREE.Bone();b.name=n;b.matrixAutoUpdate=false;return b});this.by=Object.fromEntries(this.bones.map(b=>[b.name,b]));const sk=this.skel=new THREE.Skeleton(this.bones,this.bones.map(()=>M4()));
    this.parts=h.parts.filter(q=>!(k.hide||[]).includes(q.name)).map(q=>{const t=q.mat,kd=t.kind,col=k.colors?.[q.name]||t.color||'#fff',o={map:q.map,normalMap:q.nrm,color:col,roughness:.85};let m;
      if(kd==='skin')m=flesh(new THREE.MeshPhysicalMaterial({...o,roughness:.52,color:k.tone||col,sheen:.25,sheenRoughness:.5,sheenColor:'#ff9a78',specularIntensity:.6}));
      else if(kd==='eye')m=new THREE.MeshPhysicalMaterial({...o,roughness:.18,clearcoat:1,clearcoatRoughness:.03,transparent:false,alphaTest:.5});
      else if(kd==='eyelashes'||kd==='eyebrows')m=new THREE.MeshStandardMaterial({...o,color:kd==='eyelashes'?'#120c0a':col,transparent:true,opacity:kd==='eyelashes'?(k.lash??.55):.85,depthWrite:false,roughness:.9,side:2});
      else if(kd==='hair')m=new THREE.MeshPhysicalMaterial({...o,roughness:.48,side:2,alphaTest:k.hairCut??.42,alphaToCoverage:true,sheen:.4,sheenRoughness:.35,sheenColor:col});
      else if(kd==='teeth')m=new THREE.MeshStandardMaterial({...o,roughness:.3,alphaTest:.3,color:'#fff6ea',emissive:'#fff0e0',emissiveIntensity:.12,emissiveMap:q.map});
      else m=new THREE.MeshStandardMaterial({...o,roughness:k.rough?.[q.name]??.86,side:t.two?2:0,metalness:k.metal?.[q.name]||0,alphaTest:t.alpha&&t.alpha!=='opaque'?.45:0});
      const s=new THREE.SkinnedMesh(q.geo,m);s.name=q.name;s.bind(sk,M4());s.castShadow=!['eyes','eyebrows','eyelashes','teeth'].includes(kd)&&kd!=='eye';s.receiveShadow=true;s.frustumCulled=false;this.root.add(s);s.ix=Object.fromEntries(q.morphs.map((x,i)=>[x,i]));return s});
    this.part=n=>this.parts.find(s=>s.name===n);this.tears=[1,-1].map(s=>{const m=new THREE.Mesh(drop,new THREE.MeshPhysicalMaterial({color:'#eaf6ff',roughness:.04,clearcoat:1,transparent:true,opacity:.42}));m.visible=false;this.head.add(m);m.s=s;return m});
    this.e={eye:1,px:0,py:0,brow:0,bh:0,mouth:0,curve:0,tear:0,wide:0,grin:0};this.arms(0,-.15,0,-.15)}
  at(x,y,z,ry=0){this.root.position.set(x,y,z);this.root.rotation.y=ry;return this}
  arms(l,le,r,re,lz=.1,rz=.1){this.ik=null;this.wL.rotation.set(0,0,0);this.wR.rotation.set(0,0,0);this.aL.rotation.set(l,0,Math.max(lz,-.9));this.eL.rotation.set(le,0,0);this.aR.rotation.set(r,0,-rz);this.eR.rotation.set(re,0,0);return this}
  // put a hand on a point in the scene; pole = where the elbow points, seen from the chest
  reach(s,p,pole,tw){this.ik??={};this.ik[s]={p:p.isVector3?p:V(...p),pole:pole&&V(...pole),tw};return this}
  solveArm(s){const k=this.ik?.[s];if(!k)return;const g=s==='L'?1:-1,a=this['a'+s],e=this['e'+s],w=this['w'+s],h=this['h'+s].position,L1=-e.position.y,L2=-w.position.y-h.y*.85,v=this.torso.worldToLocal(k.p.clone()).sub(a.position),d=clamp(v.length(),.5,(L1+L2)*.995),th=Math.PI-Math.acos(clamp((L1*L1+L2*L2-d*d)/(2*L1*L2),-1,1));
    const p=V(0,-L1-L2*Math.cos(th),L2*Math.sin(th)).normalize(),basis=(d,u)=>{const y=u.clone().addScaledVector(d,-u.dot(d)).normalize();return M4().makeBasis(d,y,d.clone().cross(y))},P=k.pole||V(g*.55,-1,-.35);v.normalize();a.quaternion.setFromRotationMatrix(basis(v,P).multiply(basis(p,V(0,-1,-.001)).transpose()));e.rotation.set(-th,0,0);w.rotation.set(0,k.tw||0,0)}
  hands(l,r=l){this.gripL=l;this.gripR=r;return this}
  look(x,y,z=0){this.neck.rotation.set(x,y,z);return this}
  // drop the hips until the lower foot stands on the floor
  plant(){const f=s=>{const a=this['l'+s].rotation.x,b=a+this['n'+s].rotation.x,l=this['n'+s].position,m=this['o'+s].position;return l.y*Math.cos(a)-l.z*Math.sin(a)+m.y*Math.cos(b)-m.z*Math.sin(b)};const g=this.J.footL.y+(this.lift||0);this.hips.position.y=g-Math.min(f('L'),f('R'));return this}
  walk(ph,a=.55){if(!a)return this.stand();this.ik=null;const k=a/.55;for(const[s,q]of[['L',ph],['R',ph+Math.PI]]){const w=Math.sin(q),c=Math.cos(q);this['l'+s].rotation.set(-.08*k-w*.46*k,0,0);this['n'+s].rotation.x=(.1+Math.max(0,c)**1.5*1.0+Math.max(0,-w)*.18)*k;this['o'+s].rotation.x=(w>0?-.08:.22*-w)*k-Math.max(0,c)*.1*k;const A=this['a'+s];A.rotation.set(w*.42*k+.04,0,(s==='L'?1:-1)*.1);this['e'+s].rotation.x=-.28-.22*Math.max(0,-w)*k}
    this.plant();const s=Math.sin(ph);this.hips.rotation.set(.04*k,-s*.09*k,.03*Math.cos(ph)*k);this.torso.rotation.set(.03,s*.17*k,-.03*Math.cos(ph)*k);return this}
  stand(w=-.07){for(const[s,g]of[['L',1],['R',-1]]){this['l'+s].rotation.set(0,g*.12,g*w);this['n'+s].rotation.set(.03,0,0);this['o'+s].rotation.set(0,0,-g*w)}this.hips.rotation.set(0,0,0);return this.plant()}
  sit(sp=.12,kn=1.5){for(const[s,g]of[['L',1],['R',-1]]){this['l'+s].rotation.set(-1.5,g*sp,0);this['n'+s].rotation.set(kn,0,0);this['o'+s].rotation.set(0,0,0)}return this}
  idle(t,g=1){const b=Math.sin(t*2.1)*g;this.torso.rotation.set(.012*b+(this.lean||0),.02*Math.sin(t*.7)*g,.014*Math.sin(t*.9)*g);this.breath=b;return this}
  face(t,o={}){const e=Object.assign(this.e,o),cy=(t*.31+(this.k.seed||0))%1,bl=cy<.035?1-Math.abs(cy/.0175-1):0,m={},lid=clamp(1-e.eye,0,1),dn=clamp(e.py)*.22,g=clamp(e.grin),mo=clamp(e.mouth),vis=.5+.5*Math.sin(t*17+Math.sin(t*7.3)*2);
    m.blink=Math.max(bl,clamp(lid*.95+dn));m.wide=clamp(.12+e.wide*.75)*(1-m.blink);m.slit=g*.45*(1-e.wide*.6);m.browUp=clamp(e.bh*.85);m.browIn=clamp(-e.brow*.95);m.browDown=clamp(e.brow);
    const c=clamp(e.curve,-1.5,1.5);m.smile=clamp(Math.max(0,c)*.55+g*.35);m.stretch=g*.12;m.laugh=g*.34;m.sad=clamp(-c*.85)*(1-.55*Math.min(1,mo*2.5));m.open=clamp(mo*.5+g*.08)*(this.k.jaw??1);m.part=clamp(g*.3+(mo>.05?.12:0));m.purse=g>.2?0:mo*vis*.55;m.flare=clamp(e.wide*.2+Math.max(0,e.tear)*.5);m.press=0;
    for(const s of this.parts)if(s.morphTargetInfluences)for(const n in s.ix)s.morphTargetInfluences[s.ix[n]]=m[n]||0;this.gx=clamp(e.px,-1,1)*.42;this.gy=clamp(e.py,-1,1)*.3;
    const E=this.J.eyeL.clone().sub(this.J.head);for(const d of this.tears){d.visible=e.tear>0;const u=(t*.45+(d.s>0?.4:0))%1;d.position.set(d.s*(E.x*1.02+.02*u),E.y-.07-u*.22*e.tear,E.z+.1+.02*Math.sin(u*3)-.05*u);d.scale.set(.42,.9+u*.6,.35)}return this}
  solve(){const J=this.J,by=this.by,T=(v)=>M4().makeTranslation(-v.x,-v.y,-v.z),R=q=>M4().makeRotationFromQuaternion(q),pv=(v,q)=>M4().makeTranslation(v.x,v.y,v.z).multiply(R(q)).multiply(T(v)),el={},set=(n,...m)=>{const o=by[n].matrixWorld.copy(m[0]);for(let i=1;i<m.length;i++)o.multiply(m[i])};
    // raised arms bring the shoulders with them
    if(this.ik){this.root.updateWorldMatrix(true,true);for(const s of['L','R'])this.solveArm(s)}
    for(let n=0;n<(this.ik?2:1);n++)for(const s of['L','R']){const g=s==='L'?1:-1,d=V(0,-1,0).applyEuler(this['a'+s].rotation),up=clamp((d.y+.35)/1.35),q=Q().setFromAxisAngle(Z,g*(up*.42-.03)).premultiply(Q().setFromAxisAngle(Y,-g*clamp(d.z)*.18));el[s]=q;const c=J['clav'+s].clone().sub(J.spine);this['a'+s].position.copy(this['a'+s].home).sub(c).applyQuaternion(q).add(c);if(this.ik)this.solveArm(s)}
    this.root.updateWorldMatrix(true,true);const H=this.hips.matrixWorld,To=this.torso.matrixWorld,h2=this.hip0;set('hips',H,T(h2));const half=Q().slerpQuaternions(I,this.torso.quaternion,.5),ts=this.torso.position;set('spine',H,M4().compose(ts,half,ONE),T(J.spine));set('chest',To,T(J.spine));
    const np=this.neck.position,nq=this.neck.quaternion;set('neckLow',To,M4().compose(np,Q().slerpQuaternions(I,nq,.4),ONE),T(J.neckLow));set('neck',To,M4().compose(np,Q().slerpQuaternions(I,nq,.75),ONE),T(J.neckLow));set('head',this.head.matrixWorld,T(J.head));
    for(const s of['L','R']){const g=s==='L'?1:-1;set('eye'+s,this.head.matrixWorld,T(J.head),pv(J['eye'+s],Q().setFromEuler(new THREE.Euler(this.gy||0,this.gx||0,0))));set('clav'+s,To,T(J.spine),pv(J['clav'+s],el[s]));set('arm'+s,this['a'+s].matrixWorld,R(this.A['arm'+s]),T(J['arm'+s]));
      const f=R(this.A['fore'+s]),E=this['e'+s].matrixWorld,W=this['w'+s].matrixWorld,ty=this['w'+s].rotation.y;set('fore'+s,E,f,T(J['fore'+s]));set('twist'+s,E,M4().makeRotationY(ty*.5),f,T(J['fore'+s]));const hb=f.clone().multiply(T(J['hand'+s]));set('hand'+s,W,hb);const gp=this['grip'+s],pt=this['point'+s]||0;
      for(let i=1;i<6;i++){let m=W.clone();for(let j=1;j<4;j++){const p=J[`f${i}${j}${s}`].clone().sub(J['hand'+s]).applyQuaternion(this.A['fore'+s]),c=i===2?gp*(1-pt):i===1?gp*.4:gp,q=i===1?Q().setFromEuler(new THREE.Euler(c*.5,0,-g*c*.9)):Q().setFromEuler(new THREE.Euler((i-3)*-.11,0,-g*c*[0,1.35,1.6,1.1][j]));m=m.multiply(M4().makeTranslation(p.x,p.y,p.z)).multiply(R(q)).multiply(T(p));by[`f${i}${j}${s}`].matrixWorld.copy(m).multiply(hb)}}
      set('leg'+s,this['l'+s].matrixWorld,T(J['leg'+s]));set('shin'+s,this['n'+s].matrixWorld,T(J['shin'+s]));set('foot'+s,this['o'+s].matrixWorld,T(J['foot'+s]))}
    this.skel.update()}
}
export const solveAll=()=>HUMANS.forEach(h=>h.solve());
