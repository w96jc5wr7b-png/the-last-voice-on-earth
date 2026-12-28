// People for the human-character films: Microsoft Rocketbox avatars and motion capture (MIT), driven as pure functions of time.
import * as THREE from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';import {clone as cloneSk} from 'three/addons/utils/SkeletonUtils.js';
export {THREE};
const L=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),AV={},MO={};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,u)=>a+(b-a)*u,ease=(t,a=0,b=1)=>{const u=clamp((t-a)/(b-a));return u*u*(3-2*u)};
export const rand=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// the few face shapes the films use; the other ~160 are dropped, which makes skinning far cheaper
const KEEP={jaw:'AK_25_JawOpen',smL:'AK_44_MouthSmileLeft',smR:'AK_45_MouthSmileRight',frL:'AK_30_MouthFrownLeft',frR:'AK_31_MouthFrownRight',blL:'AK_09_EyeBlinkLeft',blR:'AK_10_EyeBlinkRight',wiL:'AK_21_EyeWideLeft',wiR:'AK_22_EyeWideRight',
 biu:'AK_03_BrowInnerUp',bdL:'AK_01_BrowDownLeft',bdR:'AK_02_BrowDownRight',boL:'AK_04_BrowOuterUpLeft',boR:'AK_05_BrowOuterUpRight',sqL:'AK_19_EyeSquintLeft',sqR:'AK_20_EyeSquintRight',o:'AA_VI_13_O',e:'AA_VI_11_E',
 lkL:'AU_61_EyesTurnLeft',lkR:'AU_62_EyesTurnRight',lkU:'AU_63_EyesUp',lkD:'AU_64_EyesDown'},KK=Object.keys(KEEP);
export async function load(ids,motions){
 await Promise.all([...new Set(ids)].map(async id=>{if(AV[id])return;const g=(await L.loadAsync(`/rb/av/${id}.glb`)).scene;
  g.traverse(o=>{if(!o.isMesh)return;o.castShadow=o.receiveShadow=true;o.frustumCulled=false;const d=o.morphTargetDictionary,a=o.geometry.morphAttributes;if(d){for(const k in a)a[k]=KK.map(n=>a[k][d[KEEP[n]]]);o.geometry.morphAttributes={position:a.position};o.updateMorphTargets();o.morphTargetInfluences=KK.map(()=>0)}
   const m=o.material;m.roughness=/head/.test(m.name)?.52:Math.max(.62,m.roughness*.9);m.metalness=0;if(m.map)m.map.anisotropy=8;if(m.alphaTest){m.side=THREE.DoubleSide;m.alphaTest=.42}});AV[id]=g}));
 await Promise.all([...new Set(motions)].map(async id=>{if(MO[id])return;const g=await L.loadAsync(`/rb/mo/${id}.glb`),c=g.animations[0],o={dur:c.duration,q:{},p:null};o.rest=g.scene.getObjectByName('Bip01_Pelvis').parent.position.y;
  for(const t of c.tracks){const[n,k]=t.name.split('.');if(/Eye|Lip|Cheek|Mouth|Jaw|Nose|brow|Tongue|Masseter|Caninus/.test(n))continue;if(k==='quaternion')o.q[n]=t.createInterpolant();else if(k==='position'&&n==='Bip01_Pelvis')o.p=t.createInterpolant()}MO[id]=o}))}
export const DUR=m=>MO[m].dur;
const Q=new THREE.Quaternion(),Q2=new THREE.Quaternion(),Q3=new THREE.Quaternion(),V=new THREE.Vector3(),X=new THREE.Vector3(1,0,0),Y=new THREE.Vector3(0,1,0),Z=new THREE.Vector3(0,0,1),D=Math.PI/180;
const curve=(p,pts)=>{p=((p%1)+1)%1;for(let i=1;i<pts.length;i++)if(p<=pts[i][0]){const u=(p-pts[i-1][0])/(pts[i][0]-pts[i-1][0]),s=u*u*(3-2*u);return lerp(pts[i-1][1],pts[i][1],s)}return pts[0][1]};
const KNEE=[[0,4],[.14,17],[.4,5],[.6,38],[.72,60],[.88,24],[1,4]],HIP=[[0,27],[.5,-13],[.6,-6],[.86,30],[1,27]],ANK=[[0,2],[.08,-6],[.45,9],[.62,-17],[.8,2],[1,2]];
export const PEOPLE=[];
export class Person{
 constructor(S,id,o={}){this.id=id;PEOPLE.push(this);this.root=new THREE.Group();this.body=cloneSk(AV[id]);this.root.add(this.body);S.add(this.root);this.b={};this.meshes=[];this.body.traverse(q=>{if(q.isBone)this.b[q.name.replace('Bip01_','')]=q;if(q.isMesh)this.meshes.push(q)});this.hip=this.body.getObjectByName('Bip01_Pelvis').parent.position.y;
  this.seed=o.seed??(id.length*7+id.charCodeAt(id.length-1))*.37%5;this.scale=o.scale||1;this.root.scale.setScalar(this.scale);for(const m of this.meshes)m.morphTargetInfluences&&(m.morphTargetInfluences=m.morphTargetInfluences.slice());if(o.ghost)this.makeGhost(o);if(o.mat)for(const m of this.meshes){m.material=o.mat}if(o.tint)for(const m of this.meshes)if(/body/.test(m.material.name)){m.material=m.material.clone();m.material.color.set(o.tint)}}
 at(x,y,z,ry=0){this.root.position.set(x,y,z);this.root.rotation.y=ry;return this}
 // pose(['motion',time,weight],...)  weighted blend of motion capture; time wraps back and forth so there is never a jump
 pose(...L){let w=0;for(const[id,t,k=1]of L){if(k<=0)continue;const m=MO[id];if(!m)throw Error('motion '+id);let s=((t%(2*m.dur))+2*m.dur)%(2*m.dur);if(s>m.dur)s=2*m.dur-s;w+=k;const u=k/w;
   for(const n in m.q){const b=this.b[n.replace('Bip01_','')];if(!b)continue;const v=m.q[n].evaluate(s);Q.set(v[0],v[1],v[2],v[3]).normalize();if(u>=.999)b.quaternion.copy(Q);else b.quaternion.slerp(Q,u)}
   if(m.p){const v=m.p.evaluate(s),r=this.hip/m.rest;V.set(v[0],v[1],v[2]).multiplyScalar(r);const b=this.b.Pelvis;if(u>=.999)b.position.copy(V);else b.position.lerp(V,u)}}return this}
 // turn one bone about an axis given in the character's own space (x to his left, y up, z forward)
 rot(n,axis,deg){const b=this.b[n];if(!b)throw Error('bone '+n);Q.identity();for(let p=b.parent;p&&p!==this.root;p=p.parent)Q.premultiply(p.quaternion);Q2.setFromAxisAngle(axis,deg*D);Q3.copy(Q).invert().multiply(Q2).multiply(Q);b.quaternion.premultiply(Q3);return this}
 x(n,d){return this.rot(n,X,d)}y(n,d){return this.rot(n,Y,d)}z(n,d){return this.rot(n,Z,d)}
 lift(d){const b=this.b.Pelvis;V.set(0,d/.01,0);Q.identity();for(let p=b.parent;p&&p!==this.root;p=p.parent)Q.premultiply(p.quaternion);b.position.add(V.applyQuaternion(Q.invert()));return this}
 // measured human walking angles on top of the current pose. ph: 1 = two steps. a: size of step. arms: 0 when the hands are busy
 walk(ph,a=1,arms=1){const L=ph,R=ph+.5,c=Math.cos(2*Math.PI*ph);this.lift(-.028*a+.016*a*Math.cos(4*Math.PI*ph+Math.PI*1.2));this.y('Pelvis',4*a*c*-1);this.y('Spine1',7*a*c);this.x('Spine',2.5*a);
  for(const[s,p]of[['L',L],['R',R]]){const h=curve(p,HIP)*a,k=curve(p,KNEE)*(.25+.75*a);this.x(s+'_Thigh',-h);this.x(s+'_Calf',k);this.x(s+'_Foot',-(curve(p,ANK)*a));if(arms){const w=Math.cos(2*Math.PI*p);this.x(s+'_UpperArm',(w*20-1)*a*arms);this.x(s+'_Forearm',(-13+w*9)*a*arms);this.z(s+'_UpperArm',(s==='L'?6:-6)*a*arms)}}return this}
 look(yaw,pitch=0,tilt=0){this.y('Neck',yaw*.4).y('Head',yaw*.6).x('Neck',pitch*.4).x('Head',pitch*.6);if(tilt)this.z('Head',tilt);return this}
 face(t,f={}){const v={};for(const k of KK)v[k]=0;const c=(t*.29+this.seed)%1,bl=f.noblink?0:c<.045?1-Math.abs(c/.0225-1):0,s=f.smile||0,q=f.sad||0;v.smL=v.smR=s*1.75;v.sqL=v.sqR=s*.5+(f.squint||0);v.frL=v.frR=q*1.3;v.biu=q*1.2+(f.brow||0)*.8;v.boL=v.boR=(f.brow||0)*.8;v.bdL=v.bdR=f.angry||0;v.wiL=v.wiR=f.wide||0;v.jaw=f.jaw||0;v.o=f.o||0;
  if(f.talk){const n=Math.sin(t*17+this.seed)*.5+Math.sin(t*26.3+this.seed*3)*.5;v.jaw+=f.talk*clamp(.22+.3*n);v.o+=f.talk*clamp(.3*Math.sin(t*9.1+this.seed));v.e+=f.talk*clamp(.3*Math.sin(t*12.7))}
  v.blL=v.blR=Math.max(bl,f.shut||0);v.lkL=clamp(f.ex||0);v.lkR=clamp(-(f.ex||0));v.lkU=clamp(f.ey||0);v.lkD=clamp(-(f.ey||0));for(const m of this.meshes)if(m.morphTargetInfluences)KK.forEach((k,i)=>m.morphTargetInfluences[i]=v[k]);return this}
 head(out=new THREE.Vector3()){this.root.updateMatrixWorld(true);return this.b.Head.getWorldPosition(out)}
 bone(n,out=new THREE.Vector3()){this.root.updateMatrixWorld(true);return this.b[n].getWorldPosition(out)}
 // glass look. Depth is laid down first, so only his outer surface is ever drawn: no limb shows through another
 makeGhost(o={}){const U=this.U={g:{value:o.g??1},y:{value:-9},op:{value:o.op??.42},rim:{value:new THREE.Color(o.rim||'#7fe3ff')},all:{value:1},t:{value:0}},pre=[];
  for(const m of this.meshes){const s=m.material,n=s.clone();n.transparent=true;n.depthWrite=true;n.onBeforeCompile=h=>{Object.assign(h.uniforms,{uG:U.g,uY:U.y,uOp:U.op,uRim:U.rim,uAll:U.all,uT:U.t});
    h.vertexShader=h.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;').replace('#include <project_vertex>','#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;');
    h.fragmentShader=h.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;uniform float uG,uY,uOp,uAll,uT;uniform vec3 uRim;').replace('#include <opaque_fragment>',`#include <opaque_fragment>
     float wob=sin(vWp.x*31.+uT*5.)*.02+sin(vWp.z*27.-uT*4.)*.02+sin(vWp.y*60.)*.008;float gh=uY<-5.?uG:uG*smoothstep(uY-.02,uY+.02,vWp.y+wob);float edge=uY<-5.?0.:uG*exp(-pow((vWp.y+wob-uY)*26.,2.));
     float fr=pow(1.-clamp(abs(dot(normalize(vViewPosition),normal)),0.,1.),2.1);vec3 gc=mix(gl_FragColor.rgb,uRim*.55,.34)+uRim*(fr*1.15+.03);
     gl_FragColor.rgb=mix(gl_FragColor.rgb,gc,gh)+uRim*edge*3.;gl_FragColor.a=mix(1.,clamp(uOp+fr*.75,0.,1.),gh)*uAll;`)};n.customProgramCacheKey=()=>'ghost';m.material=n;m.renderOrder=6;m.castShadow=!!o.shadow;
   const d=new THREE.MeshBasicMaterial({colorWrite:false,alphaTest:s.alphaTest,map:s.alphaTest?s.map:null,side:s.side}),c=new THREE.SkinnedMesh(m.geometry,d);c.bind(m.skeleton,m.bindMatrix);c.morphTargetInfluences=m.morphTargetInfluences;c.morphTargetDictionary=m.morphTargetDictionary;c.frustumCulled=false;c.renderOrder=5;m.parent.add(c);c.position.copy(m.position);c.quaternion.copy(m.quaternion);c.scale.copy(m.scale);pre.push(c)}
  this.pre=pre;return this}
 layer(n){this.root.traverse(o=>o.layers.set(n));return this}
}

// Does anyone go through himself or someone else? Hands and forearms against the trunk and head (real skinned surface, slice by slice), and body against body. Returns depths in cm.
export function clash(){const out={},v=new THREE.Vector3(),T=/Pelvis|Spine|Clavicle|Neck|Head$/;const D=PEOPLE.filter(p=>{for(let o=p.root;o;o=o.parent)if(!o.visible)return 0;return 1}).map(p=>{p.root.updateMatrixWorld(true);const tr=[],hd=[];for(const m of p.meshes){const g=m.geometry.attributes,sk=g.skinIndex,w=g.skinWeight,B=m.skeleton.bones;for(let i=0;i<g.position.count;i++){let b=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,b))b=j;const n=B[sk.getComponent(i,b)].name,a=T.test(n),h=/Hand|Finger/.test(n);if(!a&&!h)continue;v.fromBufferAttribute(g.position,i);m.applyBoneTransform(i,v);v.applyMatrix4(m.matrixWorld);(a?tr:hd).push([v.x,v.y,v.z])}}return{p,tr,hd}});
 const deep=(pt,tr)=>{const s=tr.filter(q=>Math.abs(q[1]-pt[1])<.035);if(s.length<10)return 0;let cx=0,cz=0;for(const q of s){cx+=q[0]/s.length;cz+=q[2]/s.length}const a=Math.atan2(pt[2]-cz,pt[0]-cx),r=Math.hypot(pt[0]-cx,pt[2]-cz);if(r>.5)return 0;let R=0,n=0;for(const q of s){let d=Math.abs(Math.atan2(q[2]-cz,q[0]-cx)-a);if(d>Math.PI)d=2*Math.PI-d;if(d<.22){R=Math.max(R,Math.hypot(q[0]-cx,q[2]-cz));n++}}return n?R-r:0};
 for(const A of D)for(const B of D){let m=0;for(let i=0;i<A.hd.length;i+=5)m=Math.max(m,deep(A.hd[i],B.tr));if(m>.025)out[(A===B?'self ':'hand ')+A.p.id+(A===B?'':'>'+B.p.id)]=+(m*100).toFixed(1);if(A!==B&&A.p.id<B.p.id){const d=Math.hypot(A.p.bone('Spine1').x-B.p.bone('Spine1').x,A.p.bone('Spine1').z-B.p.bone('Spine1').z);if(d<.42&&Math.abs(A.p.root.position.y-B.p.root.position.y)<.5)out['near '+A.p.id+'|'+B.p.id]=+(d*100).toFixed(0)}}return out}
