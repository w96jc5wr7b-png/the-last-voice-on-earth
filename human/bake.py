"""Build realistic, rigged people from MakeHuman's CC0 data. Our own code: it only reads the data files.
usage: python bake.py ASSETS_DIR OUT_DIR [name ...]     ASSETS_DIR = "assets" folder of the ara3d-data npm package (CC0 MakeHuman meshes, targets, skins)
Writes OUT_DIR/<name>.bin (json header + arrays) and the textures it needs. people.py says who they are."""
import sys,os,gzip,json,struct,shutil,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import people
A,OUT=sys.argv[1:3]; os.makedirs(OUT+'/tex',exist_ok=True); TEX=A+'/textures/'
DT={'Float32Array':'<f4','Uint32Array':'<u4','Uint16Array':'<u2','Uint8Array':'u1','Int16Array':'<i2','Int8Array':'i1','Int32Array':'<i4'}
def load(f):
    b=gzip.decompress(open(f'{A}/{f}','rb').read()); assert b[:4]==b'MHP1'; n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); o=8+n
    return h['meta'],{a['name']:np.frombuffer(b,DT[a['type']],a['length'],o+a['offset']) for a in h['arrays']}
BM,BA=load('base.pack'); CAT=json.load(open(A+'/catalog.json')); TI=json.load(open(A+'/web/index.json'))['targets']; NV=BM['vertexCount']; BASE=BA['positions'].reshape(-1,3).astype(np.float64)
def target(name):
    m,a=load('web/targets/'+TI[name]); o,n,sc=m['targets'][name]; ix=np.cumsum(a['idx'][o:o+n].astype(np.int64)) if m.get('format')==2 else a['idx']
    d=np.stack([a[c+'lo'][o:o+n].astype(np.uint16)|a[c+'hi'][o:o+n].astype(np.uint16)<<8 for c in 'xyz'],1)      # stored as differences from the row before
    return ix,np.cumsum(d,0,dtype=np.uint16).astype(np.int16)*sc
def shape(p):
    """MakeHuman's macro blend: gender, age, muscle, weight, height, proportions, ancestry (all 0..1), then single details"""
    v=BASE.copy(); add=lambda n,w:(lambda t:np.add.at(v,t[0],t[1]*w))(target(n)) if w>1e-4 and n in TI else None
    lv=lambda x,k:{f'min{k}':max(0,1-2*x),f'average{k}':1-abs(2*x-1),f'max{k}':max(0,2*x-1)}
    ge={'male':p['gender'],'female':1-p['gender']}; ag=p.get('age',25); ages={'child':max(0,min(1,(25-ag)/13)),'young':min(1,max(0,(ag-12)/13)) if ag<25 else max(0,1-(ag-25)/65),'old':max(0,(ag-25)/65)}
    mu,we,he=lv(p.get('muscle',.5),'muscle'),lv(p.get('weight',.5),'weight'),lv(p.get('height',.5),'height')
    for g,wg in ge.items():
        for a,wa in ages.items():
            if wg*wa<=0: continue
            for r,wr in p['race'].items(): add(f'macrodetails/{r}-{g}-{a}',wg*wa*wr)
            for m,wm in mu.items():
                for w,ww in we.items():
                    q=wg*wa*wm*ww
                    if q<=0: continue
                    add(f'macrodetails/universal-{g}-{a}-{m}-{w}',q)
                    for h,wh in he.items(): add(f'macrodetails/height/{g}-{a}-{m}-{w}-{h}',q*wh)
                    add(f'macrodetails/proportions/{g}-{a}-{m}-{w}-idealproportions',q*p.get('ideal',.6))
    for n,w in p.get('details',{}).items():
        ns=[n.replace('*',s) for s in 'lr'] if '*' in n else [n]
        for q in ns:
            if q not in TI: print('  no target',q)
            add(q,w)
    return v
U={'blink':['eye-left-closure','eye-right-closure'],'wide':['eye-left-opened-up','eye-right-opened-up'],'slit':['eye-left-slit','eye-right-slit'],'browDown':['eyebrows-left-down','eyebrows-right-down'],'browUp':['eyebrows-left-up','eyebrows-right-up'],'browIn':['eyebrows-left-inner-up','eyebrows-right-inner-up'],
   'smile':['mouth-corner-puller'],'laugh':['mouth-upward-retraction'],'stretch':['mouth-retraction'],'open':['mouth-open'],'part':['mouth-part-later'],'sad':['mouth-depression'],'press':['mouth-compression'],'purse':['mouth-pursing'],'flare':['nose-left-dilatation','nose-right-dilatation']}
def morphs(p):
    out={}
    for k,ns in U.items():
        d=np.zeros((NV,3))
        for n in ns:
            for r,wr in p['race'].items():
                i,x=target(f'expression/units/{r}/{n}'); np.add.at(d,i,x*wr)
        out[k]=d
    return out
# 163 bones -> the ones we move
def bone(n):
    s=n[-1] if n[-2:] in('.L','.R') else ''; b=n[:-2] if s else n
    if b in('root','pelvis'): return 'hips'
    if b in('spine05','spine04'): return 'spine'
    if b in('spine03','spine02','spine01','breast'): return 'chest'
    if b in('clavicle','shoulder01'): return 'clav'+s
    if b.startswith('upperarm'): return 'arm'+s
    if b=='lowerarm01': return 'fore'+s
    if b=='lowerarm02': return 'twist'+s
    if b=='wrist' or b.startswith('metacarpal'): return 'hand'+s
    if b.startswith('finger'): return f'f{b[6]}{b[8]}'+s
    if b.startswith('upperleg'): return 'leg'+s
    if b.startswith('lowerleg'): return 'shin'+s
    if b=='foot' or b.startswith('toe'): return 'foot'+s
    if b=='neck01': return 'neckLow'
    if b in('neck02','neck03'): return 'neck'
    if b=='eye': return 'eye'+s
    return 'head'
FIRST={'hips':'root','spine':'spine05','chest':'spine03','neckLow':'neck01','neck':'neck02','head':'head'}
for s in 'LR': FIRST.update({'clav'+s:'clavicle.'+s,'arm'+s:'upperarm01.'+s,'fore'+s:'lowerarm01.'+s,'twist'+s:'lowerarm02.'+s,'hand'+s:'wrist.'+s,'leg'+s:'upperleg01.'+s,'shin'+s:'lowerleg01.'+s,'foot'+s:'foot.'+s,'eye'+s:'eye.'+s,**{f'f{i}{j}{s}':f'finger{i}-{j}.{s}' for i in range(1,6) for j in(1,2,3)}})
BONES=list(FIRST); BI=np.array([BONES.index(bone(b['name'])) for b in BM['bones']])
WM=np.zeros((NV,len(BONES)),np.float32); _r=np.repeat(np.arange(NV),np.diff(BA['wOff'])); np.add.at(WM,(_r,BI[BA['wBone']]),BA['wVal'])
def normals(v,F):
    n=np.zeros_like(v); a,b,c,d=(v[F[:,i]] for i in range(4)); q=np.cross(c-a,d-b)
    for i in range(4): np.add.at(n,F[:,i],q)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def quads(a):
    fv=a['faceVerts'].reshape(-1); fu=a['faceUVs'].reshape(-1); fs=a.get('faceSizes'); 
    if fs is None or (len(fs)*4==len(fv)): return fv.reshape(-1,4).astype(np.int64),fu.reshape(-1,4).astype(np.int64)
    F=[];G=[];o=0
    for n in map(int,fs):
        i=list(range(o,o+n)); i=i if n==4 else i[:3]+[i[2]]; F.append(fv[i]); G.append(fu[i]); o+=n
    return np.array(F,np.int64),np.array(G,np.int64)
def fit(meta,a,v):                    # hang a garment, eye or hairstyle on the shaped body
    r=a['refs'].reshape(-1,3); w=a['weights'].reshape(-1,3); s=[abs(v[i,k]-v[j,k])/d for k,(i,j,d) in enumerate(meta['scale'])]
    return (v[r]*w[...,None]).sum(1)+a['offsets'].reshape(-1,3)*np.array(s)
def follow(a,x): return (x[a['refs'].reshape(-1,3)]*a['weights'].reshape(-1,3)[...,None]).sum(1)
def emit(name,v,F,G,uv,W,mo,mat,sc,y0):
    n=normals(v,F); key=np.stack([F.reshape(-1),G.reshape(-1)],1); uq,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.reshape(F.shape); vi,ui=uq[:,0],uq[:,1]
    top=np.argsort(-W,1)[:,:4]; tw=np.take_along_axis(W,top,1); tw/=np.maximum(tw.sum(1,keepdims=True),1e-9); T=np.concatenate([inv[:,[0,1,2]],inv[:,[0,2,3]]]); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    r=dict(position=((v-[0,y0,0])*sc)[vi].astype('<f4'),normal=n[vi].astype('<f4'),uv=uv[ui].astype('<f4'),skinIndex=top[vi].astype('u1'),skinWeight=tw[vi].astype('<f4'),index=T.astype('<u4')); M=[]
    for k,d in mo.items():
        if np.abs(d).max()>1e-3: M.append(k); r['m_'+k]=(d*sc)[vi].astype('<f4'); r['n_'+k]=(normals(v+d,F)-n)[vi].astype('<f4')
    return dict(name=name,mat=mat,morphs=M),r
def usetex(f):
    if f and not os.path.exists(f'{OUT}/tex/{f}'): shutil.copy(TEX+f,f'{OUT}/tex/{f}')
    return f
def paint(name,mat,fn):                 # repaint a fabric: d = its picture, g = how light each thread is
    import cv2
    d=cv2.imread(TEX+mat['diffuse'],cv2.IMREAD_UNCHANGED); al=d[...,3:] if d.shape[2]==4 else None; g=cv2.imread(TEX+(mat.get('dye') or mat['diffuse']),0).astype(np.float32)/255; rgb=d[...,2::-1].astype(np.float32)/255
    if g.shape!=rgb.shape[:2]: g=cv2.resize(g,rgb.shape[1::-1])
    o=(np.clip(fn(rgb,g),0,1)*255).astype(np.uint8)[...,::-1]; f=f"{name}_{mat['diffuse']}"; cv2.imwrite(f'{OUT}/tex/{f}',o if al is None else np.concatenate([o,al],2),[1,92]); return f
def gloves(name,f,v,F,G,uv,col,sleeves=0):
    import cv2
    im=cv2.imread(TEX+f); h,w=im.shape[:2]; W=WM[:,[i for i,b in enumerate(BONES) if b[:4]=='hand' or b[0]=='f' and b[1].isdigit()]].sum(1)+WM[:,BONES.index('twistL')]+WM[:,BONES.index('twistR')]
    if sleeves: W=W+sum(WM[:,BONES.index(b+s)] for b in('arm','fore','clav') for s in'LR')
    c=[int(col[i:i+2],16) for i in(5,3,1)]
    for q,g in zip(F,G):
        if W[q].mean()>.5: cv2.fillPoly(im,[np.round(np.stack([uv[g,0]*w,(1-uv[g,1])*h],1)).astype(int)],c); cv2.polylines(im,[np.round(np.stack([uv[g,0]*w,(1-uv[g,1])*h],1)).astype(int)],True,c,2)
    f=f'{name}_{f}'; cv2.imwrite(f'{OUT}/tex/{f}',im,[1,92]); return f
def cat(k,i): return next(x for x in CAT[k] if x['id']==i)
def build(name,p):
    v=shape(p); mo=morphs(p); jt={k:v[ix].mean(0) for k,ix in BM['joints'].items()}; F,G=quads(BA); used=np.unique(F); y0=v[used,1].min(); sc=p.get('tall',5.6)/(v[used,1].max()-y0); parts=[]; dead=np.zeros(NV,bool); clothes=[]
    for kind,cid,col in [('outfits',c,k) for c,k in p.get('wear',[])]+[('shoes',c,None) for c in p.get('shoes',[])]:
        c=cat(kind,cid); m,a=load(c['file']); clothes.append((cid,c['material'],m,a,col)); 
        if len(a.get('deleteVerts',())): dead[a['deleteVerts']]=True
    keep=~dead[F].all(1); sk=cat('skins',p['skin'])['material']; hdr=[]; arr=[]
    def push(x): hdr.append(x[0]); arr.append(x[1])
    push(emit('skin',v,F[keep],G[keep],BA['uvs'].reshape(-1,2),WM,mo,dict(map=gloves(name,sk['diffuse'],v,F,G,BA['uvs'].reshape(-1,2),p['gloves'],p.get('sleeves',0)) if p.get('gloves') else usetex(sk['diffuse']),color=p.get('tone','#ffffff'),kind='skin'),sc,y0))
    def proxy(nm,m,a,mat,lift=0):
        w=fit(m,a,v); q,g=quads(a); 
        if nm=='teeth': c=w.mean(0); low=(np.abs(follow(a,mo['open'])[:,1])>.06)[:,None]; w=np.where(low,c-[0,0,.4],c+(w-c)*[.77,.96,.9]-[0,.06,.035])      # upper row shows in a smile, lower row is folded away inside
        if lift: w=w+normals(w,q)*lift
        W=np.clip((WM[a['refs'].reshape(-1,3)]*a['weights'].reshape(-1,3)[...,None]).sum(1),0,None); push(emit(nm,w,q,g,a['uvs'].reshape(-1,2),W,{k:follow(a,d) for k,d in mo.items()},mat,sc,y0))
    m,a=load(CAT['eyeMesh'] if isinstance(CAT['eyeMesh'],str) else CAT['eyeMesh']['file']); proxy('eyes',m,a,dict(map=usetex(cat('eyes',p.get('eyes','brown'))['material']['diffuse']),kind='eye'))
    for k,nm,d in(('eyebrows','brows','eyebrow001'),('eyelashes','lashes','eyelashes01'),('teeth','teeth','teeth_base')):
        c=cat(k,p.get(nm,d)); m,a=load(c['file']); f=c['material']['diffuse']
        if k=='eyebrows':
            import cv2
            q=cv2.imread(TEX+f,cv2.IMREAD_UNCHANGED); q[...,:3]=255; cv2.imwrite(f'{OUT}/tex/{f}',q)
        proxy(k,m,a,dict(map=usetex(f),color=p.get('browColor','#1c120d'),kind=k))
    if p.get('hair'): c=cat('hair',p['hair']); m,a=load(c['file']); t=c['material']; dye=t.get('dye') and p.get('hairColor'); proxy('hair',m,a,dict(map=usetex(t['dye'] if dye else t['diffuse']),normal=usetex(t.get('normal')),color=p['hairColor'] if dye else '#ffffff',kind='hair'))
    for cid,t,m,a,col in clothes: proxy(cid,m,a,dict(map=paint(name,t,col) if col else usetex(t['diffuse']),normal=usetex(t.get('normal')),color='#ffffff',alpha=t.get('alpha'),two=t.get('doubleSided'),kind='cloth'),p.get('lift',{}).get(cid,0))
    head=dict(tall=p.get('tall',5.6),bones=BONES,joints={b:((jt[FIRST[b]+'____head']-[0,y0,0])*sc).round(4).tolist() for b in BONES},tips={'handL':0,'handR':0},parts=[]); 
    for s in'LR': head['tips']['hand'+s]=((jt['finger3-1.'+s+'____head']-[0,y0,0])*sc).round(4).tolist(); head['tips']['toe'+s]=((jt['toe1-2.'+s+'____tail']-[0,y0,0])*sc).round(4).tolist()
    blob=b''
    for h,r in zip(hdr,arr):
        h['arrays']={}
        for k,x in r.items(): h['arrays'][k]=[x.dtype.str,len(blob),x.size]; blob+=x.tobytes(); blob+=b'\0'*(-len(blob)%4)
        h['n']=len(r['position']); head['parts'].append(h)
    j=json.dumps(head).encode(); j+=b' '*(-len(j)%4); open(f'{OUT}/{name}.bin','wb').write(struct.pack('<I',len(j))+j+blob); print(name,f'{len(blob)/1e6:.1f}MB',[(h['name'],h['n'],len(h['morphs'])) for h in hdr])
for n in sys.argv[3:] or people.PEOPLE: build(n,people.PEOPLE[n])
