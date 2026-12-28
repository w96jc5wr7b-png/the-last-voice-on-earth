// People who can grow extra arms: lifelike hands, arms that swell under the surface, claw their way out, twitch, hold, and drop off; a puffer coat that bursts open.
import {THREE,tex,group,clamp,lerp,ease,rand,FONT} from './engine.js';
import {Man,two,add,V} from './stickman.js';
import {hand,FL} from './flesh.js';
const SP=new THREE.SphereGeometry(1,28,20),CY=new THREE.CylinderGeometry(1,1,1,18),M4=new THREE.Matrix4();
const basis=(o,d,z)=>{const y=d.clone().normalize(),w=z.clone();w.addScaledVector(y,-w.dot(y));if(w.lengthSq()<1e-4)w.set(y.y,-y.x,.01);w.normalize();o.quaternion.setFromRotationMatrix(M4.makeBasis(y.clone().cross(w),y,w));return w};
// a patch of flesh that swells through the surface while knuckles push and slide beneath it
function swell(p,cloth,col){const G=new THREE.SphereGeometry(1,48,36),B=G.attributes.position.array.slice(),m=cloth||new THREE.MeshStandardMaterial({roughness:.46,envMapIntensity:.6}),o=new THREE.Mesh(G,m),raw=new THREE.Color(col).multiply(new THREE.Color('#fbd2c4')),dk=new THREE.Color('#0c0c11');o.castShadow=o.receiveShadow=true;p.add(o);
  o.set=(a,to,bl,T,live,g)=>{o.visible=bl>.02;if(!o.visible)return;o.position.copy(a);const up=to.clone().normalize(),q=G.attributes.position,K=[0,1,2,3,4].map(j=>up.clone().multiplyScalar(1.1).add(V(.75*Math.sin(T*2.9+j*1.7),.6*Math.sin(T*3.7+j*2.3),.55+.45*Math.sin(T*2.3+j*2.9))).normalize()),R=lerp(.105,.135,live)*Math.min(1.15,bl);for(let i=0;i<q.count;i++){const X=B[i*3],Y=B[i*3+1],Z=B[i*3+2];let h=1;for(let j=0;j<5;j++){const c=X*K[j].x+Y*K[j].y+Z*K[j].z;h+=live*.62*Math.exp((c-1)*26)}h+=.35*Math.max(0,X*up.x+Y*up.y+Z*up.z)*(1-live);q.setXYZ(i,X*R*h,Y*R*h,Z*R*h)}q.needsUpdate=true;G.computeVertexNormals();if(!cloth)m.color.copy(dk).lerp(raw,ease(bl,.25,.85));else if(g>.3)o.scale.setScalar(Math.max(.01,1-ease(g,.3,.9)))};return o}
export class Many extends Man{
  constructor(p,k={}){super(p,k);const col=k.skin||'#f8d4b8';this.T=0;this.A.forEach((a,i)=>{a.e.clear();a.h=hand(a.e,i?-1:1,col,{h:.0155,seed:i})});this.X=[];const n=k.extra||0,big=n>12,cl=k.top,bm=cl?two(k.coat?k.top:k.top):this.A[0].u.material;for(let i=0;i<n;i++){const q=i%2?-1:1,h=group(this.root),hd=hand(h,q,col,{arm:1,h:big?.024:.0155,seed:i+2});
      const lump=(!big||i===n-1)?swell(h,cl?bm:null,col):null;this.X.push({i,q,h,e:hd.H,hd,lump,g:0,bl:0,an:V(q*(.075+.02*(i%3)),-.03-.11*(i>>1)*(n>8?.55:1),-.045),to:V(q*.6,.6,.1),pole:V(q,-.6,-.4),dir:null,z:null,drop:0,L:.5})}
    if(k.coat)this.coat=coat(this,k.coat);if(k.glasses){for(const s of[-1,1]){const g=add(this.head,new THREE.TorusGeometry(.15,.017,10,32),'#2c2430',s*.185,.02,.47,0);g.rotation.y=s*.36}add(this.head,new THREE.CapsuleGeometry(.014,.07,4,8),'#2c2430',0,.04,.505,0).rotation.z=1.571}
    this.solve()}
  solve(){super.solve();if(!this.X)return this;const s=this.s,T=this.T;this.A.forEach((a,i)=>{a.h.apply(T);if(this.P.z&&this.P.z[i])basis(a.e,this.P.hd[i]||a.ep.clone().sub(a.jp),this.P.z[i])});
    this.X.forEach(x=>{const g=Math.max(0,x.g),on=g>.004&&x.drop<1.2;x.h.visible=on||x.bl>.02;x.hd.mesh.visible=on;if(!x.h.visible)return;const a=s.clone().add(x.an);
      // the swelling under the surface, with knuckles pushing about inside it
      const bl=x.bl*(x.drop>0?0:1);if(x.lump)x.lump.set(a,x.to,bl,T+x.i*3,on?clamp(1-g*1.1,.0,1):1,g);
      if(!on)return;const l=x.L*Math.max(.07,Math.min(1.15,g)),b=a.clone().lerp(s.clone().add(x.to),Math.min(1,g)),d=b.clone().sub(a),D=Math.min(d.length(),2*l-.002);d.normalize();const hh=Math.sqrt(Math.max(0,l*l-D*D/4)),q=x.pole.clone().addScaledVector(d,-x.pole.dot(d)).normalize(),j=a.clone().addScaledVector(d,D/2).addScaledVector(q,hh),e=a.clone().addScaledVector(d,D);
      const H=x.hd,S=H.S*Math.min(1.05,.3+.72*Math.pow(clamp(g),.6)),fa=e.clone().sub(j).normalize(),dr=(x.dir||fa).clone().normalize();x.hd.apply(T);H.H.position.copy(e);H.H.scale.setScalar(S);const z=basis(H.H,dr,x.z||V(0,-.1,1));
      const w=lerp(.55,1,clamp(g*1.3));H.F.position.copy(e);H.F.scale.set(S*w,l/FL,S*w);const zf=basis(H.F,fa,z);H.U.position.copy(j);H.U.scale.set(S*w,l/FL,S*w);basis(H.U,j.clone().sub(a),zf);
      const u=x.drop;if(u>0){const f=u*u*7;x.h.position.set(x.q*u*.5,.5*u-f,.35*Math.min(u*2,1));x.h.rotation.set(0,0,-x.q*u*2.2)}else{x.h.position.set(0,0,0);x.h.rotation.set(0,0,0)}});
    if(this.coat)this.coat.place();return this}
}
// growing: swells for about a second, fingers push through one by one, then the arm drags itself out in jerks
export function sprout(x,T,t0,d=1.5){const a=T-t0,u=a/d;x.bl=a<0?ease(a,-1,-.1)*(1+.2*Math.sin(a*19)*ease(a,-1,-.4)):lerp(1.1,.4,ease(u,.35,1));x.hd.fi=a<0?0:u<.6?ease(u,0,.42):null;x.hd.claw=1-ease(u,.85,1.35);x.hd.tw=a<0?0:lerp(1,.0,ease(a,d*.9,d*.9+2.2));if(a<0)return 0;const o=u>.62?1-Math.exp(-(u-.62)*7)*Math.cos((u-.62)*13):0;return .1*ease(u,0,.2)+.1*ease(u,.26,.36)+.12*ease(u,.44,.54)+.68*o}
export const pop=(T,t0,k=1)=>T<t0?0:1-Math.exp(-(T-t0)*11*k)*Math.cos((T-t0)*21*k);
// how it feels: s = strain 0..1, j = shudder, af = shock afterwards
export const feel=(T,t0,d=1.5)=>{const a=T-t0,s=ease(a,-1,-.45)*(1-ease(a,d*.75,d*1.1)),w=.45+.55*Math.max(0,Math.sin(a*6.5+.6))+.6*Math.exp(-Math.pow((a-d*.66)/.12,2));return{s,j:s*w*Math.sin(a*52)*.022,k:s*w,af:ease(a,d*.85,d*1.2)}};
// puffer coat: two quilted halves hinged at the back
function coat(man,c){const g=group(man.root),m=two(c,{side:THREE.DoubleSide}),P=[];const n=60;for(let i=0;i<=n;i++){const u=i/n,y=lerp(-.62,.86,u);P.push(new THREE.Vector2(lerp(.47,.235,Math.pow(u,1.25))+.04*Math.abs(Math.sin(u*Math.PI*6)),y))}
  const half=[-1,1].map(s=>{const h=group(g,0,0,-.2),b=add(h,new THREE.LatheGeometry(P,30,s>0?0:Math.PI,Math.PI),m,0,0,.2,2);const bumps=[0,1,2,3].map(i=>{const q=group(h,s*(.33-.03*i),-.32+i*.3,.3+.05*(i%2));q.rotation.set(1.15,0,-s*(.5+i*.5));q.k=[-1,0,1,2].map(f=>add(q,new THREE.CapsuleGeometry(.034,.13,6,12),m,(f-.5)*.075,.13-.02*Math.abs(f-.5),0,2)).concat([add(q,SP,m,0,-.02,0,2)]);q.k[4].scale.set(.15,.12,.08);return q});return{h,b,bumps,s}});
  const buttons=[0,1,2,3].map(i=>{const b=add(g,CY,'#ffd36a',.0,-.42+i*.33,lerp(.5,.3,i/3)+.03);b.scale.set(.036,.03,.036);b.rotation.x=1.571;return b});const fur=group(g);for(let i=0;i<13;i++){const a=i/13*6.283;add(fur,SP,'#fff1dc',Math.sin(a)*.215,.86+.02*(i%2),Math.cos(a)*.2).scale.setScalar(.088)}
  const sl=man.A.map(()=>[0,1,2,3,4,5,6].map(i=>add(man.root,SP,m,0,0,0,2)));
  const C={g,half,buttons,fur,open:0,bulge:[0,0,0,0,0,0,0,0],place(){const T=man.T;g.position.copy(man.P.hip);g.rotation.set(man.P.lean.z*.9,0,-man.P.lean.x*.9);half.forEach(({h,bumps,s},k)=>{h.rotation.y=s*this.open*1.35;h.position.x=s*this.open*.1;bumps.forEach((b,i)=>{const v=this.bulge[k*4+i],w=k*4+i;b.visible=v>.02;b.scale.setScalar(Math.max(.001,1.15*Math.min(1.1,v)));b.k.forEach((f,n)=>{if(n<4){f.rotation.x=.35*Math.sin(T*7+n*1.3+w);f.position.z=.03+.025*Math.sin(T*9+n*1.7+w)}})})});buttons.forEach(b=>b.visible=this.open<.02&&!b.gone);
    man.A.forEach((a,i)=>{const sh=man.s.clone().add(V((i?-1:1)*.17,-.03,0));sl[i].forEach((q,k)=>{const u=k/6*1.78;q.position.copy(u<1?sh.clone().lerp(a.jp,u):a.jp.clone().lerp(a.ep,u-1));q.scale.setScalar(.128-.004*k)})})}};return C}
export {two,add,V,hand};
