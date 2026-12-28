// Roblox-proportioned (R15) characters whose parts can't pass through each other.
// Every joint is a half-cylinder turning inside its own slab: arms, legs and torso never share space, whatever the pose.
// Reaching sideways slides the shoulder outward, nodding lifts the head, leaning lifts the torso, by exactly what the corner needs.
import {THREE,box,cyl,group,mat,tex,rand,clamp} from './engine.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export const HIP=2.2,R=.46;
// a limb piece: round where it turns, square where it ends. Side view, extruded across the limb's width
function limb(p,w,len,m,endRound,r=R){const s=new THREE.Shape(),b=.05,q=r-b;s.absarc(0,0,q,0,Math.PI,false);if(endRound){s.lineTo(-q,-len);s.absarc(0,-len,q,Math.PI,Math.PI*2,false)}else{s.lineTo(-q,-len+b);s.lineTo(q,-len+b)}s.closePath();
  const g=new THREE.ExtrudeGeometry(s,{depth:w-2*b,bevelEnabled:true,bevelThickness:b,bevelSize:b,bevelSegments:3,curveSegments:18});g.translate(0,0,-(w-2*b)/2);g.rotateY(-Math.PI/2);const o=new THREE.Mesh(g,m);o.castShadow=o.receiveShadow=true;p.add(o);return o}
export class Rbx{
  constructor(p,k){this.k=k;this.root=group(p);this.root.userData.char=1;const M=c=>mat(c,{roughness:.42}),skin=M(k.skin),top=M(k.top),leg=M(k.legs),shoe=M(k.shoe||'#22242a');this.e={eye:1,px:0,py:0,brow:0,bh:0,mouth:0,curve:0,tear:0,wide:0};
    this.hips=group(this.root,0,HIP,0);this.torso=group(this.hips);const tag=(o,n)=>{o.traverse(q=>{q.userData.part=n});return o};
    tag(box(this.torso,2,2,.96,top,0,1,0,.09),'torso');if(k.front){const f=new THREE.Mesh(new THREE.PlaneGeometry(1.86,1.86),mat('#fff',{map:tex(372,372,k.front),transparent:true,roughness:.5}));f.position.set(0,1,.486);f.receiveShadow=true;this.torso.add(f)}
    this.neck=group(this.torso,0,2.02,0);this.head=group(this.neck);const h=new THREE.Mesh(new RoundedBoxGeometry(1.3,1.24,1.22,6,.34),skin);h.position.y=.63;h.castShadow=h.receiveShadow=true;h.userData.part='head';this.head.add(h);
    this.fc=tex(320,320,()=>{});this.fp=new THREE.Mesh(new THREE.PlaneGeometry(1.06,1.06),mat('#fff',{map:this.fc,transparent:true,roughness:.5}));this.fp.position.set(0,.62,.617);this.head.add(this.fp);
    this.hair=group(this.head);k.hair&&k.hair(this.hair);tag(this.hair,'head');
    const arm=s=>{const a=group(this.torso,s*1.49,1.52,0),n=s>0?'armL':'armR';tag(limb(a,.92,.72,k.short?skin:top,true),n);if(k.short)tag(box(a,.95,.62,.95,top,0,.1,0,.12),n);const e=group(a,0,-.72,0);tag(limb(e,.92,.62,k.short?skin:top,false),n);const w=group(e,0,-.62,0);tag(box(w,.84,.36,.84,skin,0,-.17,0,.13),n);return[a,e,w]};
    [this.aL,this.eL,this.hL]=arm(1);[this.aR,this.eR,this.hR]=arm(-1);
    const lg=s=>{const a=group(this.hips,s*.5,-R-.02,0),n=s>0?'legL':'legR';tag(limb(a,.95,.74,leg,true),n);const q=group(a,0,-.74,0);tag(limb(q,.95,.68,leg,false),n);tag(box(q,.95,.3,1.06,shoe,0,-.83,.06,.08),n);return[a,q]};
    [this.lL,this.nL]=lg(1);[this.lR,this.nR]=lg(-1);this.arms(0,0,0,0);this.face(0)}
  at(x,y,z,ry=0){this.root.position.set(x,y,z);this.root.rotation.y=ry;return this}
  // shoulder swing, elbow bend, and how far out to the side; negative x = forward. An arm above the head tilts away from it too
  arms(l,le,r,re,lz=0,rz=0){const set=(a,e,x,b,z,s)=>{z=Math.max(0,z);const q=z*clamp(Math.cos(x)*4,-1,1);a.rotation.set(x,0,s*q,'ZXY');e.rotation.x=Math.min(0,b);a.position.x=s*(1.03+.46*Math.cos(z)+.47*Math.sin(z))};set(this.aL,this.eL,l,le,lz,1);set(this.aR,this.eR,r,re,rz,-1);return this}
  look(x,y=0,z=0){this.neck.rotation.set(x,y,z,'YXZ');this.neck.position.y=2.02+Math.abs(Math.sin(x))*.5+Math.abs(Math.sin(z))*.5;return this}
  lean(x){this.torso.rotation.x=x;this.torso.position.y=Math.abs(Math.sin(x))*.48;return this}
  legs(l,ln,r,rn){this.lL.rotation.x=l;this.nL.rotation.x=ln;this.lR.rotation.x=r;this.nR.rotation.x=rn;return this}
  walk(ph,a=.55){const s=Math.sin(ph);this.legs(-s*a,Math.max(0,Math.cos(ph))*a*1.2,s*a,Math.max(0,-Math.cos(ph))*a*1.2);this.arms(s*a*.8,-.22,-s*a*.8,-.22);this.hips.position.y=HIP-.06*Math.abs(s);return this}
  stand(){this.hips.position.y=HIP;return this.legs(0,0,0,0)}
  sit(){this.hips.position.y=HIP;return this.legs(-1.5708,1.5708,-1.5708,1.5708)}
  idle(t,g=1){this.torso.scale.y=1+.007*Math.sin(t*2.1)*g;return this}
  face(t,o={}){const e=Object.assign(this.e,o),g=this.fc.ctx,k=this.k;g.clearRect(0,0,320,320);const cy=(t*.29+(k.seed||0))%1,bl=cy<.03?Math.abs(cy/.015-1):1,op=clamp(e.eye*bl,.04,1.2),ink='#15110f';
    for(const s of[-1,1]){const x=160+s*56+e.px*13,y=146+e.py*12,h=33*op*(1+.2*e.wide),w=17*(1+.1*e.wide);g.fillStyle=ink;g.beginPath();g.ellipse(x,y,w,Math.max(3.5,h),0,0,7);g.fill();if(op>.4){g.fillStyle='#fff';g.beginPath();g.ellipse(x+5+e.px*2,y-h*.42,5.5,8*op,0,0,7);g.fill();g.fillStyle='rgba(255,255,255,.28)';g.beginPath();g.ellipse(x-4,y+h*.5,5,5*op,0,0,7);g.fill()}
      if(k.lash){g.strokeStyle=ink;g.lineWidth=6;g.lineCap='round';g.beginPath();g.moveTo(x+s*13,y-h*.6);g.lineTo(x+s*27,y-h*.6-9);g.stroke()}
      g.strokeStyle=k.brow||'#1a1412';g.lineWidth=9;g.lineCap='round';const bx=160+s*56,by=88-e.bh*14,q=-e.brow*13;g.beginPath();g.moveTo(bx-s*24,by-q);g.quadraticCurveTo(bx+s*2,by-7,bx+s*25,by+q*.7);g.stroke();
      if(k.old){g.strokeStyle='rgba(60,30,20,.28)';g.lineWidth=4;g.beginPath();g.arc(bx+s*8,190,20,.5,2.6);g.stroke()}
      if(k.glasses){g.strokeStyle='#3a2d28';g.lineWidth=6;g.beginPath();g.roundRect(bx-36,106,72,76,22);g.stroke();if(s>0){g.beginPath();g.moveTo(140,138);g.lineTo(180,138);g.stroke()}}
      if(e.tear>0){const ty=186+((t*.5+(s>0?.4:0))%1)*90*e.tear;g.fillStyle='rgba(170,225,255,.35)';g.fillRect(bx-3,180,7,ty-180);g.fillStyle='rgba(190,235,255,.95)';g.beginPath();g.ellipse(bx,ty,7,12,0,0,7);g.fill()}}
    const mo=clamp(e.mouth),my=226;if(mo>.08){g.fillStyle='#3a0f12';g.beginPath();const w=30+e.curve*12;if(e.curve>.45){g.moveTo(160-w,my-8);g.quadraticCurveTo(160,my-2,160+w,my-8);g.quadraticCurveTo(160,my+38+mo*62,160-w,my-8)}else g.ellipse(160,my,22-mo*3,5+mo*22,0,0,7);g.fill();g.save();g.clip();g.fillStyle='#fff';if(e.curve>.45)g.fillRect(110,my-14,100,16);g.fillStyle='#d1575c';g.beginPath();g.ellipse(160,my+14+mo*30,18,10,0,0,7);g.fill();g.restore()}
    else{g.strokeStyle=ink;g.lineWidth=8;g.lineCap='round';g.beginPath();g.moveTo(130,my-e.curve*8);g.quadraticCurveTo(160,my+e.curve*20,190,my-e.curve*8);g.stroke()}this.fc.needsUpdate=true;return this}
  // see-through, but only the outer surface shows: a depth pass first, so no part ever appears inside another
  ghost(c='#bfe6ff'){if(this.gm)return this;this.gm=[];const L=[];this.root.traverse(o=>{if(o.isMesh)L.push(o)});for(const o of L){o.castShadow=false;const d=new THREE.Mesh(o.geometry,new THREE.MeshBasicMaterial({colorWrite:false}));if(o.material.map)d.visible=false;d.renderOrder=5;d.userData.part='x';o.add(d);const m=o.material=o.material.clone();m.transparent=true;m.depthWrite=false;m.depthFunc=THREE.LessEqualDepth;o.renderOrder=m.map?7:6;
      const u={uR:{value:new THREE.Color(c)},uG:{value:1}};m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uR;uniform float uG;').replace('#include <dithering_fragment>','#include <dithering_fragment>\n'+(m.map?'':'float fr=pow(1.-abs(dot(normalize(vViewPosition),normalize(vNormal))),2.2);gl_FragColor.rgb+=uR*fr*uG*.9;gl_FragColor.a=clamp(gl_FragColor.a+fr*uG*.55*step(.004,gl_FragColor.a),0.,1.);'))};m.customProgramCacheKey=()=>m.map?'gm':'gg';this.gm.push([m,u,d,!!m.map])}return this}
  // a: how solid, rim: how strong the light along the edges is, c: its colour
  fade(a,rim=1,c){this.ghost();for(const[m,u,d,f]of this.gm){m.opacity=f?Math.min(1,a*2.1):a;u.uG.value=a>.97?0:rim;if(c)u.uR.value.set(c);d.visible=!f&&a>.004}this.root.visible=a>.004;return this}
}
// ---- hair, all of it clear of the shoulders
const hm=c=>mat(c,{roughness:.5});
export const HAIR={
  short:c=>h=>{const m=hm(c),r=rand(8);box(h,1.4,.5,1.34,m,0,1.12,-.05,.2);box(h,1.38,.72,.34,m,0,.82,-.54,.14);for(const s of[-1,1])box(h,.16,.5,.7,m,s*.66,.86,-.18,.07);for(let i=0;i<9;i++){const o=box(h,.34+r()*.12,.3,.4,m,-.52+i*.13,1.32+r()*.1,.42-(i%3)*.3,.1);o.rotation.set(-.35-r()*.3,(r()-.5)*.9,(r()-.5)*.6)}for(let i=0;i<4;i++){const o=box(h,.32,.3,.16,m,-.45+i*.3,1.12-(i%2)*.05,.61,.07);o.rotation.z=(i-1.2)*.16}},
  flat:c=>h=>{const m=hm(c);box(h,1.38,.42,1.32,m,0,1.17,-.02,.16);box(h,1.38,.7,.3,m,0,.8,-.54,.12);for(const s of[-1,1])box(h,.14,.42,.8,m,s*.66,.9,-.12,.06)},
  bob:c=>h=>{const m=hm(c);box(h,1.46,.46,1.4,m,0,1.18,-.03,.2);box(h,1.46,1.14,.42,m,0,.68,-.58,.16);for(const s of[-1,1])box(h,.22,1.08,.9,m,s*.71,.66,-.14,.1);const a=box(h,.86,.28,.18,m,-.22,1.08,.62,.08);a.rotation.z=.18;const b=box(h,.5,.28,.18,m,.42,1.06,.62,.08);b.rotation.z=-.32},
  bun:c=>h=>{const m=hm(c);box(h,1.42,.44,1.36,m,0,1.15,-.03,.2);box(h,1.4,.75,.36,m,0,.82,-.54,.15);for(const s of[-1,1])box(h,.16,.5,.7,m,s*.67,.92,-.1,.07);box(h,.62,.56,.56,m,0,1.42,-.55,.24)},
  tail:c=>h=>{const m=hm(c);box(h,1.42,.44,1.36,m,0,1.15,-.03,.2);box(h,1.4,.75,.36,m,0,.82,-.54,.15);for(const s of[-1,1])box(h,.16,.42,.7,m,s*.67,.95,-.1,.07);box(h,.4,.4,.3,'#c9564a',0,1.05,-.84,.1);const q=box(h,.42,.95,.36,m,0,.62,-1.02,.16);q.rotation.x=.22;const a=box(h,.9,.24,.16,m,-.15,1.1,.62,.07);a.rotation.z=.14},
  cap:c=>h=>{const m=hm(c);box(h,1.38,.44,1.34,m,0,1.17,-.02,.18);box(h,1.1,.1,.55,m,0,1.0,.82,.05);box(h,1.34,.4,.3,'#1a1614',0,.78,-.52,.1)}};
// ---- clothes painted on the chest
const F={hoodie:(c,d)=>(g,w,h)=>{g.fillStyle='#f3f1ec';g.beginPath();g.moveTo(130,0);g.lineTo(242,0);g.lineTo(186,120);g.fill();g.strokeStyle=d;g.lineWidth=7;g.beginPath();g.moveTo(186,116);g.lineTo(186,h);g.stroke();g.lineWidth=16;g.beginPath();g.moveTo(122,0);g.lineTo(186,128);g.lineTo(250,0);g.stroke();g.strokeStyle='#e8e6e0';g.lineWidth=6;for(const s of[-1,1]){g.beginPath();g.moveTo(186+s*40,54);g.lineTo(186+s*42,140);g.stroke()}g.strokeStyle=d;g.lineWidth=6;g.beginPath();g.moveTo(70,h-20);g.lineTo(104,235);g.lineTo(268,235);g.lineTo(302,h-20);g.stroke()},
  suit:(t='#8a2f34')=>(g,w,h)=>{g.fillStyle='#f0eee8';g.beginPath();g.moveTo(120,0);g.lineTo(252,0);g.lineTo(186,210);g.fill();g.fillStyle=t;g.beginPath();g.moveTo(172,8);g.lineTo(200,8);g.lineTo(206,150);g.lineTo(186,185);g.lineTo(166,150);g.fill();g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=6;g.beginPath();g.moveTo(112,0);g.lineTo(186,214);g.lineTo(260,0);g.moveTo(186,214);g.lineTo(186,h);g.stroke()},
  shirt:(a='rgba(255,255,255,.75)')=>(g,w,h)=>{g.strokeStyle=a;g.lineWidth=6;g.beginPath();g.moveTo(130,0);g.lineTo(186,60);g.lineTo(242,0);g.moveTo(186,60);g.lineTo(186,h);g.stroke();g.fillStyle=a;for(let i=0;i<4;i++){g.beginPath();g.arc(186,110+i*66,6,0,7);g.fill()}},
  tee:(a='#fff',txt)=>(g,w,h)=>{g.strokeStyle=a;g.lineWidth=8;g.beginPath();g.arc(186,-10,58,.2,2.94);g.stroke();if(txt){g.fillStyle=a;g.font='800 56px Inter';g.textAlign='center';g.fillText(txt,186,190)}},
  guard:()=>(g,w,h)=>{g.fillStyle='#f2c14e';g.beginPath();g.moveTo(250,90);g.lineTo(300,90);g.lineTo(296,140);g.lineTo(275,160);g.lineTo(254,140);g.fill();g.fillStyle='#0f1520';g.fillRect(172,0,28,190);g.fillRect(0,h-34,w,34);g.fillStyle='#c9ccd0';g.fillRect(160,h-32,52,28)},
  stripe:(a)=>(g,w,h)=>{g.fillStyle=a;for(let i=0;i<5;i++)g.fillRect(0,30+i*74,w,30)}};
export const FRONT=F;
export const YOU={skin:'#d9a27c',top:'#3f4a5a',legs:'#27303f',shoe:'#eceae6',hair:HAIR.short('#17141a'),front:F.hoodie('#3f4a5a','#222b38'),seed:.3};
const S=['#d9a27c','#c48a62','#8d5c3e','#efc6a2','#b67a52'],C=['#7d3b3b','#2f5d73','#b5873e','#47694f','#6a4d78','#c7bca6','#33415f','#a5533a'];
export const npc=i=>{const w=i%2,r=rand(i*13+5),c=C[(i*3+(i>>2))%8];return{skin:S[(i*2+(i>>1))%5],top:c,legs:['#2a2f3b','#4b3d33','#394a56','#1f2229'][i%4],hair:w?[HAIR.bob,HAIR.tail,HAIR.bun][(i>>1)%3](['#17141b','#4a2c1c','#6b3f22'][i%3]):[HAIR.flat,HAIR.short,HAIR.cap][(i>>1)%3](['#17141b','#2b1d16','#23416b'][(i>>1)%3]),lash:w,front:[F.suit(C[(i+2)%8]),F.shirt(),F.tee('#f0ede4'),F.stripe('rgba(255,255,255,.22)')][(i*5+(i>>1))%4],seed:r()}};
export const MOM={skin:'#cf9a74',top:'#3f6b58',legs:'#4a3f3a',shoe:'#7a5a48',hair:HAIR.bun('#6e6664'),front:F.shirt('rgba(235,225,200,.6)'),lash:1,old:1,brow:'#5a504c',seed:.55},DAD={skin:'#c08a64',top:'#8a5a3a',legs:'#33363d',hair:HAIR.flat('#8f8b88'),front:F.shirt('rgba(255,235,200,.5)'),old:1,glasses:1,brow:'#77726f',seed:.1},SIS={skin:'#dba47e',top:'#d9a13b',legs:'#3a4b66',hair:HAIR.tail('#1b161a'),front:F.tee('#fff5df'),lash:1,seed:.8};
export const GRAN={skin:'#d6a684',top:'#7d5a8c',legs:'#5a4a5c',shoe:'#6b4a3a',hair:HAIR.bun('#e9e6e1'),front:F.shirt('rgba(255,240,220,.65)'),lash:1,old:1,glasses:1,brow:'#cfcac4',seed:.4},GUARD={skin:'#b67a52',top:'#24324a',legs:'#171d29',shoe:'#0f1115',hair:HAIR.cap('#1a2538'),front:F.guard(),seed:.7},CREW={skin:'#e0ad88',top:'#27406b',legs:'#1c2c4a',hair:HAIR.bun('#2b1a14'),front:F.suit('#c9564a'),lash:1,seed:.25};
