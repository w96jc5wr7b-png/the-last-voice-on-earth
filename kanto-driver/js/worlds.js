// The three places to drive: city grid, parking lot, expressway.
const P=80,N=6,LW=3.6,HALF=7.2,SOLID=8.5,R=10.5;           // block pitch, blocks per side, lane, half road, wall line, stop line
const DIRS=[[0,-1],[1,0],[0,1],[-1,0]],rightOf=d=>[-d[1],d[0]],headOf=(dx,dz)=>Math.atan2(-dx,-dz);
const inGrid=(i,j)=>i>=0&&j>=0&&i<=N&&j<=N;
const AXIS=22;
// Light at node (i,j) for travel along x or z: 0 green, 1 yellow, 2 red.
function lightAt(i,j,alongX,t){t=(t+(i*7+j*5)%AXIS)%AXIS;if(alongX)t=(t+AXIS/2)%AXIS;return t<8?0:t<10?1:2}

function tree(b,x,z,s=1){b.box(x,0,z,.28*s,2.1*s,.28*s,'#6b4a2c');for(const[dx,y,dz,r,c]of[[0,3,0,1.5,'#3c8a3a'],[.7,2.5,.3,1,'#2f7432'],[-.6,2.6,-.4,1.05,'#4b9c42']])b.add(new THREE.IcosahedronGeometry(r*s,1),c,x+dx*s,y*s,z+dz*s)}
function palm(b,x,z,s=1){b.box(x,0,z,.25,5*s,.25,'#8a6a45');for(let k=0;k<7;k++){const a=k*.9,g=new THREE.ConeGeometry(.35,2.7,3);g.scale(1,1,.3);g.rotateZ(1.95);g.translate(1.15,-.3,0);g.rotateY(a);b.add(g,k%2?'#3f8f3a':'#2f7a34',x,5.1*s,z)}}
function store(bb,bp,bs,x,z,nx,nz,w,d){                 // front centre at x,z facing nx,nz
  const h=pick([6,6,9,9,12,15,21]),c=pick(['#f2d7a6','#e9b89a','#cfe0e4','#f3efe2','#e7c65b','#a9c9b0','#d98f7a','#b9c4dd','#f0b7b7']);
  const cx=x-nx*d/2,cz=z-nz*d/2,W=nx?d:w,D=nx?w:d,s=(dx,out)=>[x+nz*dx+nx*out,z-nx*dx+nz*out];
  bp.box(cx,0,cz,W,3.4,D,'#8d8f8f');bb.box(cx,3.4,cz,W,h,D,c,3,'#8b8780');bp.box(cx,3.4+h,cz,W+.3,.35,D+.3,'#e9e4d8');
  const k=Math.floor(rnd(SHOPS.length)),q=(o,y,w,h,out,col)=>{const[a,b]=s(o,out);bp.wall(a,y,b,nx,nz,w,h,col)};
  q(0,1.5,w-1,2.6,.03,'#2a2f33');const n=Math.max(2,Math.floor(w/2.6));
  for(let i=0;i<n;i++){const o=(i+.5)*(w-1.4)/n-(w-1.4)/2;q(o,1.55,(w-1.4)/n-.25,2.2,.05,i==(k%n)?'#5a3b22':pick(['#ffe2a0','#bfe2ea','#e8d2a8']));if(k%3==0)q(o,.7,(w-1.4)/n-.4,.7,.07,pick(['#e4002b','#ffb000','#0a8a3c']))}
  const[ax,az]=s(0,.65);bp.box(ax,2.75,az,nx?1.3:w-.5,.12,nx?w-.5:1.3,pick(['#c81224','#1b3fa0','#0f7a4a','#ff7a00']));
  const sw=Math.min(w-1,8),[sx,sz]=s(0,.2);bs.wall(sx,3.75,sz,nx,nz,sw,sw/4.4,'#fff',signUV(k));
  if(h>10&&rnd()<.5){bp.add(new THREE.CylinderGeometry(1,1,1.6,10),'#5b86a8',cx,4.6+h,cz)}}
function posts(b,x,z,ax,len,off){                       // utility posts with sagging wires, running along ax
  for(let k=0;k*26<=len;k++){const px=ax?x+k*26:x,pz=ax?z:z+k*26;b.box(px,0,pz,.24,8.6,.24,'#8d8779').box(px,7.7,pz,ax?.12:1.8,.14,ax?1.8:.12,'#6b665c').box(px+.25,6.3,pz,.4,.8,.4,'#9aa0a3');
    if((k+1)*26<=len)for(const o of[-.7,-.2,.3,.75])for(let q=0;q<4;q++){const y=t=>7.7-o*.35-4*t*(1-t)*(.7+o*.4),t0=q/4,t1=t0+.25,m=(t0+t1)/2*26,dy=y(t1)-y(t0),l=Math.hypot(6.5,dy),u=ax?[6.5/l,dy/l,0]:[0,dy/l,6.5/l],yy=(y(t0)+y(t1))/2;
      const c=ax?[px+m,yy,pz+o]:[px+o,yy,pz+m];b.quad(c,u,[0,1,0],l,.05,'#1b1b1b');b.quad(c,u.map(v=>-v),[0,1,0],l,.05,'#1b1b1b')}}}

let city;
function buildCity(){
  if(city)return city;
  const g=new THREE.Group(),bb=new Build(),bp=new Build(),bs=new Build(),rd=new Build(),S=N*P;
  rd.flat(S/2,S/2,S+400,S+400,-.06,'#8f8a7c').flat(S/2,S/2,S+2*HALF,S+2*HALF,0,'#4b4e53');
  const line='#e9e6da',yel='#f2b90f';
  for(let i=0;i<=N;i++)for(let j=0;j<N;j++)for(const v of[0,1]){
    const q=(off,mid,w,l,c)=>v?rd.flat(j*P+mid,i*P+off,l,w,.02,c):rd.flat(i*P+off,j*P+mid,w,l,.02,c);
    q(-.14,P/2,.12,P-2*R,yel);q(.14,P/2,.12,P-2*R,yel);
    for(let s=R+2;s<P-R-1;s+=6)for(const o of[-LW,LW])q(o,s+1.3,.13,2.6,line);
    q(3.6,R,6.8,.4,line);q(-3.6,P-R,6.8,.4,line);
    for(let o=-6.4;o<6.8;o+=1.28)for(const m of[R-1.7,P-R+1.7])q(o,m,.65,2.2,line)}
  for(let i=0;i<N;i++)for(let j=0;j<N;j++){
    const x=i*P,z=j*P,c=P/2,L=P-2*HALF;bp.box(x+c,-.1,z+c,L,.26,L,'#b9b3a5');
    if((i*3+j*5)%11==4){                                 // plaza with a court
      bp.box(x+c,.1,z+c,L-8,.1,L-8,'#5f9e4b').box(x+c,.18,z+c,30,.06,17,'#c2603c').box(x+c,.22,z+c,.15,.03,17,'#fff').box(x+c,.22,z+c,28,.03,.15,'#fff');
      for(const s of[-1,1])bp.box(x+c+s*15,0,z+c,.2,3.6,.2,'#777').box(x+c+s*14.7,2.8,z+c,.1,1.2,1.9,'#fff').box(x+c+s*14.3,2.9,z+c,.7,.06,.6,'#ff5a1f');
      for(let k=0;k<22;k++){const a=rnd(-26,26),e=pick([-1,1])*rnd(14,27);(k%4?tree:palm)(bp,k%2?x+c+a:x+c+e,k%2?z+c+e:z+c+a,rnd(.9,1.4))}
    }else for(const[nx,nz]of[[0,-1],[0,1],[-1,0],[1,0]]){
      const side=nx!=0,len=side?30:58;let a=-len/2;while(a<len/2-4){let w=Math.min(rnd(8,15),len/2-a);if(len/2-a-w<6)w=len/2-a;const m=a+w/2;
        store(bb,bp,bs,x+c+(side?nx*29:m),z+c+(side?m:nz*29),nx,nz,w-.15,side?14:14);a+=w}}
    posts(bp,x+R,z+HALF+1.7,1,58,0);posts(bp,x+P-HALF-1.7,z+R+4,0,52,0);
    for(let k=0;k<3;k++){tree(bp,x+R+8+k*19,z+P-9.1,.75)}
  }
  for(let k=0;k<4;k++){                                  // buildings and a low wall around the edge of town
    const[nx,nz]=DIRS[k],side=nx!=0;let a=-30;while(a<S+30){const w=rnd(9,16),e=nx+nz>0?-10.5:S+10.5;store(bb,bp,bs,side?e:a+w/2,side?a+w/2:e,nx,nz,w-.2,13);a+=w}
    const e=nx+nz>0?-HALF-1.6:S+HALF+1.6;bp.box(side?e:S/2,0,side?S/2:e,side?3:S+20,.17,side?S+20:3,'#b9b3a5')}
  const lampPos=[];
  for(let i=0;i<=N;i++)for(let j=0;j<=N;j++)DIRS.forEach(d=>{
    if(!inGrid(i-d[0],j-d[1]))return;const r=rightOf(d),at=(f,o)=>[i*P+d[0]*f+r[0]*o,j*P+d[1]*f+r[1]*o],[px,pz]=at(8.9,8.9);
    bp.box(px,0,pz,.22,6.2,.22,'#5a5f64');const[ax,az]=at(8.9,6.4);bp.box(ax,6,az,r[0]?5:.16,.16,r[0]?.16:5,'#5a5f64');
    const[lx,lz]=at(8.9,4.4);bp.box(lx,5,lz,r[0]?.6:.4,1.6,r[0]?.4:.6,'#17191c');
    for(let k=0;k<3;k++)lampPos.push({i,j,x:d[0]!=0,k,p:[lx-d[0]*.22,6.32-k*.5,lz-d[1]*.22]})});
  const lamps=new THREE.InstancedMesh(new THREE.SphereGeometry(.2,8,6),new THREE.MeshBasicMaterial({fog:false}),lampPos.length),m=new THREE.Matrix4();
  lampPos.forEach((l,k)=>{lamps.setMatrixAt(k,m.makeTranslation(...l.p));lamps.setColorAt(k,new THREE.Color('#222'))});lamps.frustumCulled=false;
  g.add(rd.mesh(),bp.mesh(),bb.mesh(MAT.build),bs.mesh(MAT.sign),lamps);
  const on=['#ff2323','#ffc400','#25f06e'].map(c=>new THREE.Color(c)),off=new THREE.Color('#1f2022');let last=-1;
  return city={group:g,lights(t){const q=Math.floor(t*4);if(q==last)return;last=q;lampPos.forEach((l,k)=>lamps.setColorAt(k,2-lightAt(l.i,l.j,l.x,t)==l.k?on[l.k]:off));lamps.instanceColor.needsUpdate=true}}}

// Shortest legal way (no U-turns) from arriving at node with heading d to entering the target street.
function findRoute(from,to){
  const key=s=>s.i+','+s.j+','+s.d,start={i:from.i,j:from.j,d:from.d,cost:0,path:[]},open=[start],done=new Set;
  while(open.length){let b=0;for(let k=1;k<open.length;k++)if(open[k].cost<open[b].cost)b=k;
    const s=open.splice(b,1)[0];if(s.end)return s;if(done.has(key(s)))continue;done.add(key(s));
    for(let nd=0;nd<4;nd++){if(nd==(s.d+2)%4)continue;const i=s.i+DIRS[nd][0],j=s.j+DIRS[nd][1];if(!inGrid(i,j))continue;
      const n={i,j,d:nd,cost:s.cost+P+(nd==s.d?0:25),path:[...s.path,{i:s.i,j:s.j,d:nd,turn:nd==s.d?0:nd==(s.d+1)%4?1:-1}]};
      if(s.i==to.i&&s.j==to.j&&nd==to.d)n.end=1;open.push(n)}}
  return{cost:0,path:[]}}

class CityTraffic{
  constructor(scene,n){this.cars=[];for(let k=0;k<n;k++){const[kind,col]=randomCar(),K=KINDS[kind],o=makeCar(kind,col);scene.add(o);this.cars.push({o,w:K.w,l:K.l,kind,v:0,vt:rnd(7,11.5),stuck:0,hold:0,x:1e4,z:1e4,h:0,lane:0,fresh:1})}}
  choose(c){const i=c.i+c.d[0],j=c.j+c.d[1],k=DIRS.indexOf(c.d),o=[k,k,k,c.lane?(k+1)%4:(k+3)%4].filter(q=>inGrid(i+DIRS[q][0],j+DIRS[q][1]));
    if(o.length)c.nd=DIRS[pick(o)];else{const q=[(k+1)%4,(k+3)%4].find(q=>inGrid(i+DIRS[q][0],j+DIRS[q][1]));c.nd=DIRS[q]}
    c.turn=c.nd==c.d?0:c.nd==DIRS[(k+1)%4]?1:-1;const f=LW*(c.lane+.5);c.leg=c.turn>0?R-f:R+f;c.L=c.turn?1.62*c.leg:2*R}
  spawn(c,pl,near){for(let t=0;t<30;t++){const d=pick(DIRS),i=Math.floor(rnd(N+1)),j=Math.floor(rnd(N+1));if(!inGrid(i+d[0],j+d[1]))continue;
      Object.assign(c,{i,j,d,lane:c.kind=='trike'||c.kind=='jeep'?1:Math.floor(rnd(2)),s:rnd(R+4,P-R-8),v:5,stuck:0,hold:0,ghost:0});this.choose(c);this.place(c);const q=Math.hypot(c.x-pl.x,c.z-pl.z);
      if(q>(near?28:95)&&q<190&&!this.cars.some(o=>o!=c&&Math.hypot(o.x-c.x,o.z-c.z)<13)){c.fresh=0;return}}c.x=1e4;c.fresh=1}
  place(c){const f=LW*(c.lane+.5),r=rightOf(c.d),nx=(c.i+c.d[0])*P,nz=(c.j+c.d[1])*P;
    if(c.s<=P-R||!c.turn){c.x=c.i*P+c.d[0]*c.s+r[0]*f;c.z=c.j*P+c.d[1]*c.s+r[1]*f;c.h=headOf(...c.d);return}
    const q=rightOf(c.nd),cx=nx+(r[0]+q[0])*f,cz=nz+(r[1]+q[1])*f,t=(c.s-P+R)/c.L,a=(1-t)*c.leg,b=t*c.leg;
    c.x=cx-c.d[0]*a*(1-t)+c.nd[0]*b*t;c.z=cz-c.d[1]*a*(1-t)+c.nd[1]*b*t;c.h=headOf(c.d[0]*a+c.nd[0]*b,c.d[1]*a+c.nd[1]*b)}
  update(dt,t,pl,blink,honk){
    for(const c of this.cars){
      if(c.fresh||Math.hypot(c.x-pl.x,c.z-pl.z)>200){this.spawn(c,pl);c.o.visible=!c.fresh;if(c.fresh)continue}
      const fx=-Math.sin(c.h),fz=-Math.cos(c.h);let gap=60,byPl=0;
      for(const o of[pl,...this.cars]){if(o==c||(c.ghost>0&&o!=pl))continue;const rx=o.x-c.x,rz=o.z-c.z,f=rx*fx+rz*fz;if(f<=0||f>36)continue;
        const co=Math.abs(Math.cos(o.h-c.h)),si=Math.abs(Math.sin(o.h-c.h)),side=Math.abs(-rx*fz+rz*fx);if(side>c.w/2+(co*o.w+si*o.l)/2+.3)continue;
        const q=f-c.l/2-(co*o.l+si*o.w)/2;if(q<gap){gap=q;byPl=o==pl}}
      const stop=P-R-1.2-c.l/2-c.s,nx=c.i+c.d[0],nz=c.j+c.d[1],li=lightAt(nx,nz,c.d[0]!=0,t);let red=0;
      if(stop>-1.5&&stop<40){let w=li==2||(li==1&&stop>6);
        if(!w&&c.turn<0&&stop<8)w=this.cars.concat(pl).some(o=>{const rx=o.x-nx*P,rz=o.z-nz*P,a=rx*c.d[0]+rz*c.d[1];return a>-2&&a<26&&Math.abs(rx*c.d[1]-rz*c.d[0])<8&&-(Math.sin(o.h)*c.d[0]+Math.cos(o.h)*c.d[1])<-.7&&o.v>2&&!(o.turn<0)});
        if(w){red=1;gap=Math.min(gap,stop+2)}}
      let want=Math.min(c.vt*(c.turn&&c.s>P-R-12?.55:1),Math.sqrt(8*Math.max(0,gap-2)));
      if(c.hold>0){c.hold-=dt;want=0}
      const old=c.v;c.v+=clamp(want-c.v,-9*dt,3.2*dt);if(c.v<.05&&want<.1)c.v=0;
      if(c.v<.3&&!red){c.stuck+=dt;if(byPl&&c.stuck>3.5&&gap<8){honk(c);c.stuck=-2}if(!byPl&&c.stuck>7){c.stuck=0;if(Math.hypot(c.x-pl.x,c.z-pl.z)>70)c.fresh=1;else c.ghost=3}}else if(c.v>1)c.stuck=0;
      if(c.ghost>0)c.ghost-=dt;
      c.s+=c.v*dt;if(c.s>=P-R+c.L){const over=c.s-(P-R+c.L);c.i=nx;c.j=nz;c.d=c.nd;c.s=R+over;this.choose(c)}
      this.place(c);c.o.position.set(c.x,0,c.z);c.o.rotation.y=c.h;c.o.userData.set(want<old-.4||c.v<.3,c.s>P-R-32?c.turn:0,blink)}}}

function buildLot(car,lvl){
  const g=new THREE.Group(),b=new Build(),bb=new Build(),bs=new Build(),obs=[],n=9,par=lvl%3==0;
  const bw=car.w+Math.max(.8,1.45-lvl*.06),bl=Math.max(5.2,car.l+.7),ai=Math.max(4,5.4-lvl*.12)+(car.l>5?1.6:0),W=Math.max(n*bw,30),X=W/2+15,Z=ai+bl+1.2;
  b.flat(0,0,300,300,-.05,'#9b9484').flat(0,0,2*X,2*Z,0,'#54575c');
  for(const s of[-1,1])b.box(0,0,s*(Z+.4),2*X+1.6,.9,.8,'#d8d3c6').box(s*(X+.4),0,0,.8,.9,2*Z,'#d8d3c6').box(0,.9,s*(Z+.4),2*X+1.6,.12,.82,'#ffc915');
  const park=(x,z,h)=>{const[k,c]=pick([['sedan',pick(PAINT)],['suv',pick(PAINT)],['taxi','#f6f6f2'],['sedan',pick(PAINT)]]),o=makeCar(k,c);o.position.set(x,0,z);o.rotation.y=h;g.add(o);obs.push({x,z,h,w:KINDS[k].w,l:KINDS[k].l,car:1})};
  const ln='#f1ede0',ts=par?-1:pick([-1,1]);let target;
  for(const s of[-1,1]){
    if(s==-1&&par){const L=car.l+Math.max(1.7,2.9-lvl*.06),m=Math.floor(W/L),ti=Math.max(1,Math.floor(m/2)),w=car.w+.75;
      b.box(0,0,-ai-w-(bl-w)/2-.3,2*X,.16,bl-w+1,'#b9b3a5');obs.push({x:0,z:-ai-w-3.2,h:0,w:2*X,l:5.8});
      for(let k=0;k<=m;k++)b.flat((k-m/2)*L,-ai-w/2,.12,w,.02,ln);b.flat(0,-ai,m*L,.12,.02,ln);
      for(let k=0;k<m;k++){const x=(k+.5-m/2)*L;if(k==ti)target={x,z:-ai-w/2,w:L,d:w};else if(Math.abs(k-ti)<2||rnd()<.7)park(x,-ai-w/2,-Math.PI/2)}
      for(let x=-X+6;x<X;x+=8)palm(b,x,-ai-w-3,.8);continue}
    const ti=2+Math.floor(rnd(n-3));
    for(let k=0;k<=n;k++)b.flat((k-n/2)*bw,s*(ai+bl/2),.12,bl,.02,ln);
    for(let k=0;k<n;k++){const x=(k+.5-n/2)*bw,z=s*(ai+bl/2);b.box(x,0,s*(ai+bl-.35),1.7,.13,.18,'#ffc915');
      if(s==ts&&k==ti)target={x,z,w:bw,d:bl};else if((s==ts&&Math.abs(k-ti)<2)||rnd()<.78)park(x+rnd(-.1,.1),z,rnd()<.5?0:Math.PI)}
    if(lvl>3)for(const k of[0,n])obs.push({x:(k-n/2)*bw,z:s*(ai+.3),h:0,w:.5,l:.5}),b.box((k-n/2)*bw,0,s*(ai+.3),.5,3,.5,'#ffc915').box((k-n/2)*bw,.7,s*(ai+.3),.52,.5,.52,'#222')}
  b.box(0,0,-Z-26,90,14,30,'#f0e6d2').box(0,14,-Z-26,92,1,31,'#c81224').box(0,0,-Z-10.6,24,6,1,'#ffc915').box(0,.3,-Z-10,18,4.4,.4,'#39505e');
  for(let k=0;k<6;k++)bs.wall(-37+k*15,9.6,-Z-10.8,0,1,12,2.8,'#fff',signUV((k*3+lvl)%16));
  for(let k=0;k<9;k++){store(bb,b,bs,-60+k*15,Z+14,0,-1,14,13)}for(const s of[-1,1])for(let k=0;k<5;k++)store(bb,b,bs,s*(X+12),-30+k*14,-s,0,13.6,13);
  for(let x=-X+4;x<=X;x+=11)tree(b,x,Z+5,1),tree(b,x+4,-Z-5,1);
  const pad=new THREE.Mesh(new THREE.PlaneGeometry(target.w-.2,target.d-.2).rotateX(-Math.PI/2),MAT.glow);pad.position.set(target.x,.04,target.z);g.add(pad);
  g.add(b.mesh(),bb.mesh(MAT.build),bs.mesh(MAT.sign));return{group:g,obs,target,X,Z,par,start:{x:-X+5,z:0,h:-Math.PI/2}}}

const hx=s=>30*Math.sin(s/180)+10*Math.sin(s/95),hd=s=>30/180*Math.cos(s/180)+10/95*Math.cos(s/95);
function hAt(s,off){const k=hd(s),q=Math.hypot(1,k);return[hx(s)+off/q-hx(0),-s+off*k/q,headOf(k,-1)]}
function buildHighway(D){
  const g=new THREE.Group(),b=new Build(),bs=new Build(),len=D+700,st=10;
  const seg=(s,off,w,y,c,l=st)=>{const[x,z,h]=hAt(s+l/2,off);b.quad([x,y,z],[Math.cos(h),0,-Math.sin(h)],[-Math.sin(h),0,-Math.cos(h)],w,l*1.035+.12,c)};
  const up=(s,off,y,h,w,c)=>{const[x,z,a]=hAt(s+st/2,off),r=[Math.cos(a),0,-Math.sin(a)],f=[-Math.sin(a),0,-Math.cos(a)],L=st*1.04;
    b.quad([x-r[0]*w/2,y+h/2,z-r[2]*w/2],f.map(v=>-v),[0,1,0],L,h,c).quad([x+r[0]*w/2,y+h/2,z+r[2]*w/2],f,[0,1,0],L,h,c).quad([x,y+h,z],r,f,w,L,c)};
  b.flat(0,-len/2,2600,len+1600,-.35,'#79a848');
  for(let s=-150;s<len;s+=st){const k=Math.round(s/st);
    seg(s,-5.5,38,-.06,'#8d9a63');seg(s,0,17.4,0,'#4b4e53');seg(s,-20,16.4,0,'#4b4e53');seg(s,-7.3,.16,.02,'#f2b90f');seg(s,7.3,.16,.02,'#eee');seg(s,-12.7,.16,.02,'#f2b90f');
    for(const o of[-3.6,0,3.6])seg(s,o,.15,.02,'#f1ede0',4);for(const o of[-23.6,-20,-16.4])seg(s,o,.15,.02,'#f1ede0',4);
    up(s,-9,0,.85,.4,'#c9c5b8');up(s,8.9,0,.75,.3,k%2?'#d9d5c8':'#c81224');up(s,-28.4,0,.7,.3,'#c9c5b8');
    for(const sd of[-1,1])for(let q=0;q<2;q++)if((k+q)%3==0)seg(s,sd*(sd<0?62+q*48:44+q*48),44,-.3+q*.02,pick(['#8fc04b','#6fa53c','#b7c452','#5d9a55']),st*3-1);
    if(k%4==0){const[x,z]=hAt(s,-10.1);b.box(x,0,z,.2,9,.2,'#a3a8ab').box(x,9,z,5,.14,.14,'#a3a8ab').box(x+2.4,8.9,z,.9,.1,.3,'#fff6d0').box(x-2.4,8.9,z,.9,.1,.3,'#fff6d0')}
    if(rnd()<.55){const[x,z]=hAt(s,pick([-1,1])*rnd(33,95)+(rnd()<.5?0:0));(rnd()<.6?palm:tree)(b,x,z,rnd(1,1.6))}
    if(k%17==9){const[x,z,h]=hAt(s,17);b.box(x,0,z,.6,8,.6,'#777');const r=[Math.cos(h),0,-Math.sin(h)];b.quad([x,9.5,z-.4],r.map(v=>-v),[0,1,0],14,4,'#777').quad([x,9.5,z],r,[0,1,0],14.4,4.2,'#fff');bs.quad([x,9.5,z+.35],r,[0,1,0],14,3.7,'#fff',signUV(k%16))}
    if(k%60==30){const[x,z]=hAt(s,-5);b.box(x-6,0,z,.5,8,.5,'#889').box(x+14.6,0,z,.5,8,.5,'#889').box(x+4.4,7.4,z,21.5,2.4,.5,'#0b6b3a').box(x+4.4,8.3,z+.27,18,.18,.05,'#fff')}}
  const v=new THREE.ConeGeometry(420,330,40,1,true);b.add(v,'#7f93b8',330,150,-len-500);b.add(new THREE.ConeGeometry(84,66,40,1,true),'#e8eef5',330,283,-len-499);
  for(let k=0;k<7;k++)b.add(new THREE.ConeGeometry(rnd(140,240),rnd(50,95),9),'#7c9d86',(k%2?1:-1)*rnd(420,600),20,-k*len/6);
  const[fx,fz,fh]=hAt(D,0),fin=new THREE.Group();const c=new Build();c.box(-9.4,0,0,.6,8,.6,'#c81224').box(9.4,0,0,.6,8,.6,'#c81224');for(let i=0;i<20;i++)for(let j=0;j<2;j++)c.box(-9+i*.947,6+j*.95,0,.947,.95,.4,(i+j)%2?'#111':'#fff');
  for(let i=0;i<17;i++)for(let j=0;j<3;j++)c.flat(-8+i,j-1,1,1,.03,(i+j)%2?'#111':'#fff');fin.add(c.mesh());fin.position.set(fx,0,fz);fin.rotation.y=fh;
  g.add(b.mesh(),bs.mesh(MAT.sign),fin);return{group:g,D}}

class HighwayTraffic{
  constructor(scene,n,lvl){this.lvl=lvl;this.cars=[];for(let k=0;k<n+6;k++){let[kind,col]=randomCar();if(kind=='trike')[kind,col]=['suv',pick(PAINT)];const K=KINDS[kind],o=makeCar(kind,col);scene.add(o);
    const opp=k>=n,lane=k%4;this.cars.push({o,kind,opp,w:K.w,l:K.l,lane,off:0,s:opp?rnd(0,400):50+k*22+rnd(6),v:15,vt:0,sig:0,wait:rnd(3,9),hold:0,x:0,z:0,h:0})}
    for(const c of this.cars)this.init(c)}
  init(c){c.lane=c.opp?Math.floor(rnd(4)):c.lane;c.off=(c.lane-1.5)*LW;c.vt=c.kind=='bus'||c.kind=='jeep'?rnd(13,17):rnd(15,21)+(1.5-c.lane)*1.3;c.v=c.vt;c.passed=0;c.sig=0;c.hold=0}
  update(dt,t,pl,blink){
    for(const c of this.cars){
      if(c.opp){c.s-=c.v*1.3*dt;if(c.s<pl.s-60){c.s=pl.s+rnd(330,430);this.init(c)}const[x,z,h]=hAt(c.s,c.off-20);c.o.position.set(x,0,z);c.o.rotation.y=h+Math.PI;continue}
      if(c.s<pl.s-70||c.s>pl.s+430){const s=pl.s+(c.s<pl.s?rnd(260,400):rnd(230,330)),l=Math.floor(rnd(4));if(!this.cars.some(o=>!o.opp&&o!=c&&o.lane==l&&Math.abs(o.s-s)<20)){c.lane=l;c.s=s;this.init(c)}}
      let gap=80;const see=o=>{const d=o.s-c.s-(o.l+c.l)/2;if(o.s>c.s&&d<gap&&Math.abs(o.off-c.off)<(o.w+c.w)/2+.3)gap=d};see(pl);for(const o of this.cars)if(o!=c&&!o.opp)see(o);
      c.wait-=dt;if(c.wait<0&&this.lvl>1){c.wait=rnd(5,14)/Math.min(2.2,1+this.lvl*.1);if(c.sig){c.lane+=c.sig;c.going=1}else{const d=pick([-1,1]),l=c.lane+d;
          if(l>=0&&l<4&&![pl,...this.cars].some(o=>!o.opp&&o!=c&&Math.abs(o.off-(l-1.5)*LW)<2.4&&o.s-c.s>-26&&o.s-c.s<16)){c.sig=d;c.wait=1.3}}}
      const to=(c.lane-1.5)*LW;c.off+=clamp(to-c.off,-1.5*dt,1.5*dt);if(c.going&&Math.abs(to-c.off)<.05){c.going=0;c.sig=0}
      let want=Math.min(c.vt,Math.sqrt(10*Math.max(0,gap-3)));if(c.hold>0){c.hold-=dt;want=0}const old=c.v;c.v+=clamp(want-c.v,-9*dt,3*dt);c.s+=c.v*dt;
      const[x,z,h]=hAt(c.s,c.off);c.x=x;c.z=z;c.h=h-(c.going?Math.sign(to-c.off)*.06:0);c.o.position.set(x,0,z);c.o.rotation.y=c.h;c.o.userData.set(want<old-.4,c.sig,blink)}}}
