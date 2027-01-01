// Shared kit: sky, stars, glow, ground, captions, titles, bloom. A scene file exports SHOTS (see wow-signal/scenes.js).
import * as THREE from 'three';
export {THREE};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ease=(x)=>{x=clamp(x);return x*x*(3-2*x)},out=x=>1-Math.pow(1-clamp(x),3),ramp=(t,a,b)=>clamp((t-a)/(b-a));
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const GOLD='#ffcf7a';
export const canvas=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
export const tex=(c,rep)=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep)}return t};
const soft=tex(canvas(128,128,(g)=>{const r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'#fff');r.addColorStop(.25,'rgba(255,255,255,.45)');r.addColorStop(.6,'rgba(255,255,255,.1)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,128,128)}));
export const glow=(color,size,opacity=1)=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:soft,color,opacity,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));s.scale.setScalar(size);return s};
export const mat=(color,roughness=.7,metalness=0,o={})=>new THREE.MeshStandardMaterial({color,roughness,metalness,...o});
export const mesh=(g,m,x=0,y=0,z=0)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;return o};
// painted sky dome, baked once: gradient, clouds, Milky Way
export function sky(R,{top,mid,low,milky=0,tilt=.6,clouds=0,cloud='#ffb0a0',seed=1}){
 const v=c=>{const q=new THREE.Color(c);return new THREE.Vector3(q.r,q.g,q.b)};
 const m=new THREE.ShaderMaterial({uniforms:{a:{value:v(top)},b:{value:v(mid)},c:{value:v(low)},cc:{value:v(cloud)},mw:{value:milky},cl:{value:clouds},tl:{value:tilt},sd:{value:seed}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 u;uniform vec3 a,b,c,cc;uniform float mw,cl,tl,sd;
 float h(vec3 p){p=fract(p*.3183+.1+sd*.013);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
 float fb(vec3 p){float s=0.,w=.5;for(int i=0;i<7;i++){s+=w*n(p);p=p*2.03+7.1;w*=.52;}return s;}
 void main(){float ph=u.x*6.28318,th=(u.y-.5)*3.14159;vec3 d=vec3(cos(ph)*cos(th),sin(th),sin(ph)*cos(th));
 float y=d.y;vec3 col=mix(c,b,smoothstep(-.02,.22,y));col=mix(col,a,smoothstep(.15,.85,y));
 if(mw>0.){vec3 q=vec3(d.x*cos(tl)-d.y*sin(tl),d.x*sin(tl)+d.y*cos(tl),d.z);float w=q.x+.25*(fb(q*3.)-.5);float band=exp(-w*w*9.),core=exp(-w*w*40.);
  float f=fb(q*5.+3.),dust=smoothstep(.42,.68,fb(q*7.+11.))*core;
  col+=.24*mw*(band*f*f*vec3(.20,.26,.55)+core*f*vec3(.75,.50,.42)*.8+pow(f,4.)*band*vec3(.9,.35,.6)*.8)*(1.-.82*dust);}
 if(cl>0.){vec3 q=vec3(d.x,d.y*4.5,d.z)*2.2;float f=smoothstep(.48,.78,fb(q+sd))*smoothstep(-.02,.1,y)*(1.-smoothstep(.35,.9,y));col=mix(col,cc,f*cl);}
 gl_FragColor=vec4(clamp(col,0.,1.),1.);}`,depthTest:false});
 const rt=new THREE.WebGLRenderTarget(4096,2048),s=new THREE.Scene(),q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m);q.frustumCulled=false;s.add(q);R.setRenderTarget(rt);R.render(s,new THREE.Camera());R.setRenderTarget(null);rt.texture.colorSpace=THREE.SRGBColorSpace;
 const dome=new THREE.Mesh(new THREE.SphereGeometry(400,48,32),new THREE.MeshBasicMaterial({map:rt.texture,side:THREE.BackSide,fog:false,toneMapped:false,depthWrite:false}));dome.scale.x=-1;dome.renderOrder=-5;return dome}
export function stars(n=3500,r=380,seed=4,min=-.05){const R=rng(seed),p=[],c=[],s=[];while(s.length<n){const y=R()*2-1,a=R()*6.283,q=Math.sqrt(1-y*y);if(y<min)continue;p.push(q*Math.cos(a)*r,y*r,q*Math.sin(a)*r);const k=R(),b=.35+.65*R();c.push(...(k<.2?[1,.8,.6]:k<.5?[.7,.82,1]:[1,1,1]).map(v=>v*b));s.push(R()<.03?7+R()*6:1.6+R()*R()*3.4)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setAttribute('sz',new THREE.Float32BufferAttribute(s,1));
 const m=new THREE.ShaderMaterial({uniforms:{map:{value:soft},t:{value:0},o:{value:1},k:{value:innerK()}},vertexColors:true,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:'attribute float sz;varying vec3 v;uniform float t,k;void main(){v=color*(.8+.2*sin(t*3.+position.x));gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=max(2.,sz*k*3.4);}',fragmentShader:'uniform sampler2D map;uniform float o;varying vec3 v;void main(){gl_FragColor=vec4(v*o*2.6,1.)*texture2D(map,gl_PointCoord).a;}'});
 const q=new THREE.Points(g,m);q.frustumCulled=false;return q}
const innerK=()=>window.PX||1;
// a field of real blades, mown or wild
export function grass(n,w,d,h,color,hole,seed=2){const R=rng(seed),g=new THREE.ConeGeometry(.5,1,3,1);g.translate(0,.5,0);const m=mat('#fff',.9),I=new THREE.InstancedMesh(g,m,n),o=new THREE.Object3D(),c=new THREE.Color();let i=0,g0=0;while(i<n&&g0++<n*9){const x=(R()-.5)*w,z=(R()-.5)*d;if(hole&&hole(x,z))continue;o.position.set(x,0,z);o.rotation.set((R()-.5)*.7,R()*6,(R()-.5)*.7);const s=h*(.5+R());o.scale.set(h*.13,s,h*.13);o.updateMatrix();I.setMatrixAt(i,o.matrix);c.set(color).offsetHSL((R()-.5)*.04,0,(R()-.5)*.09);I.setColorAt(i++,c)}I.count=i;I.receiveShadow=true;return I}
export function trees(list,color){const g=new THREE.Group(),R=rng(9);const leaf=new THREE.IcosahedronGeometry(1,0),o=new THREE.Object3D();const m=mat(color,1);for(const[x,z,s]of list){const t=new THREE.Group();t.add(mesh(new THREE.CylinderGeometry(.06,.1,1,7),mat('#2a1d14',1),0,.5,0));const I=new THREE.InstancedMesh(leaf,m,420),q=new THREE.Color();for(let i=0;i<420;i++){const a=R()*6.283,y=R(),r=.56*Math.sqrt(Math.sin(Math.PI*(.1+.86*y)))*(.72+.28*Math.sin(a*3+x)+.1*Math.sin(y*19))*Math.cbrt(R());o.position.set(Math.cos(a)*r,.62+y*1.35,Math.sin(a)*r);o.rotation.set(R()*6,R()*6,0);o.scale.setScalar(.045+R()*.075);o.updateMatrix();I.setMatrixAt(i,o.matrix);I.setColorAt(i,q.setScalar(.55+R()*.75))}I.castShadow=I.receiveShadow=true;t.add(I);t.position.set(x,0,z);t.scale.setScalar(s);g.add(t)}return g}
export const ground=(color,size=300)=>{const R=rng(5),c=canvas(512,512,(g)=>{g.fillStyle=color;g.fillRect(0,0,512,512);for(let i=0;i<9000;i++){g.fillStyle=`rgba(${R()<.5?'0,0,0':'255,255,220'},${R()*.09})`;g.fillRect(R()*512,R()*512,1+R()*4,1+R()*4)}});const m=mesh(new THREE.PlaneGeometry(size,size),new THREE.MeshStandardMaterial({map:tex(c,[size/8,size/8]),roughness:1}));m.rotation.x=-Math.PI/2;m.castShadow=false;return m};
// ---- 2D layer
export function captions(words){const g=[];let cur=[];words.forEach((w,i)=>{cur.push(w);if(/[.?!]$/.test(w[0])||/,$/.test(w[0])&&cur.length>1||i==words.length-1){const n=Math.ceil(cur.length/5),L=cur.length;for(let k=0;k<n;k++){const q=cur.slice(Math.round(L*k/n),Math.round(L*(k+1)/n));g.push({t0:q[0][1],tx:q.map(x=>x[0]).join(' ')})}cur=[]}});g.forEach((q,i)=>q.end=g[i+1]?g[i+1].t0:1e9);return g}
export const text=(g,s,x,y,size,{color='#fff',a=1,ls=0,font='Bebas',blur=18,align='center'}={})=>{if(a<=0)return;g.save();g.globalAlpha=a;g.font=`${size}px ${font}`;g.textAlign=align;g.textBaseline='middle';g.letterSpacing=ls+'px';g.fillStyle=color;g.shadowColor='rgba(0,0,0,.95)';g.shadowBlur=blur;g.shadowOffsetY=3;g.fillText(s,x,y);g.shadowBlur=6;g.fillText(s,x,y);g.restore()};
