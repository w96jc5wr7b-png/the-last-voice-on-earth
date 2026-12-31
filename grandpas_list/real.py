"""Photo-scanned surfaces, props and skies from Poly Haven (all CC0).
fetch(kind,name) downloads once into PHDIR; pbr() builds a material, model() places a prop."""
import os,json,urllib.request,threading
PH=os.environ.get('PHDIR',os.path.expanduser('~/.cache/polyhaven')); UA={'User-Agent':'asset-fetch/1.0'}
def get(u,p):
    if os.path.exists(p) and os.path.getsize(p): return p
    os.makedirs(os.path.dirname(p),exist_ok=True); q=f'{p}.{os.getpid()}.{threading.get_ident()}'
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60) as r,open(q,'wb') as f:
                while (b:=r.read(1<<20)): f.write(b)
            os.replace(q,p); return p
        except Exception as e: err=e
    raise RuntimeError(f'{u}: {err}')
def files(n): p=f'{PH}/json/{n}.json'; get(f'https://api.polyhaven.com/files/{n}',p); return json.load(open(p))
def fetch(kind,n,res='1k'):
    if kind=='tex':
        d=f'{PH}/tex/{n}'; f=None; out={}
        for k,a in(('diff',('Diffuse','diffuse','Color','col1','col_1','coll1')),('rough',('Rough','rough','arm')),('nor',('nor_gl',)),('disp',('Displacement','disp'))):
            p=f'{d}/{k}_{res}.jpg'
            if not os.path.exists(p):
                f=f or files(n); b=next((f[x] for x in a if x in f),None)
                if not b: continue
                get(b[res]['jpg']['url'],p)
            out[k]=p
        return out
    if kind=='hdri': p=f'{PH}/hdri/{n}_{res}.hdr'; return p if os.path.exists(p) else get(files(n)['hdri'][res]['hdr']['url'],p)
    p=f'{PH}/model/{n}/{n}.blend'
    if not os.path.exists(f'{PH}/model/{n}/ok'):
        b=files(n)['blend'][res]['blend']
        for k,v in b.get('include',{}).items(): get(v['url'],f'{PH}/model/{n}/{k}')
        get(b['url'],p); open(f'{PH}/model/{n}/ok','w').write('1')
    return p
def fetch_all(L):
    from concurrent.futures import ThreadPoolExecutor as X
    def g(a):
        try: fetch(*a); return None
        except Exception as e: return f'{a}: {e}'
    with X(12) as x: bad=[r for r in x.map(g,L) if r]
    print(len(L)-len(bad),'ok',*bad,sep='\n'); return not bad
# ------------------------------------------------------------------ in Blender
_col={}; _tint={}
def recolor(n,c,lo=.30,sat=.35):
    """repaint the pale cloth or paint of a scan, leaving its dark wood alone"""
    import bpy,numpy as np
    col=np.array([int(c[i:i+2],16)/255 for i in(1,3,5)])**2.2
    def f(m):
        for t in m.node_tree.nodes:
            if t.type=='TEX_IMAGE' and t.image and 'diff' in t.image.name.lower():
                im=t.image.copy(); w,h=im.size; a=np.empty(w*h*4,np.float32); t.image.pixels.foreach_get(a); a=a.reshape(-1,4); L=a[:,:3].mean(1); mx=a[:,:3].max(1); st=(mx-a[:,:3].min(1))/(mx+1e-6)
                k=(np.clip((L-lo*.35)/(lo*.5),0,1)*np.clip((sat+.15-st)/.15,0,1))[:,None]; a[:,:3]=a[:,:3]*(1-k)+k*(col*(L/ (np.median(L[k[:,0]>.5]) if (k>.5).any() else 1))[:,None]); im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); t.image=im
    return f
def model(n,x=0,y=0,z=0,yaw=0,h=None,s=None,parent=None,rot=None,only='',paint=None):
    """place a prop with its base at z, centred on x,y; h scales it to that height; only picks parts by name; paint=(colour,) recolours cloth"""
    import bpy
    from mathutils import Vector as V,Matrix as M
    key=(n,only,paint)
    if key not in _col:
        with bpy.data.libraries.load(fetch('model',n),link=False) as (a,b): b.objects=list(a.objects)
        O=[o for o in b.objects if o and o.type=='MESH' and only in o.name]; T=[o for o in b.objects if o]; col=bpy.data.collections.new(n)
        for o in O:
            if any(m.type=='SUBSURF' for m in o.modifiers) and len(O)*len(o.data.polygons)>4000: [o.modifiers.remove(m) for m in list(o.modifiers) if m.type in('SUBSURF','DISPLACE')]   # shelves full of these would eat all the memory
        for o in T: col.objects.link(o)
        sc=bpy.context.scene; sc.collection.children.link(col); bpy.context.view_layer.update()
        P=[(o,o.matrix_world.copy()) for o in O]; lo=V((1e9,)*3); hi=-lo
        for o,m in P:
            for c in o.bound_box: q=m@V(c); lo=V(map(min,lo,q)); hi=V(map(max,hi,q))
        sc.collection.children.unlink(col)
        if paint:
            for m in {q.material for o,_ in P for q in o.material_slots if q.material}: recolor(n,*paint)(m)
        _col[key]=(P,lo,hi)
    P,lo,hi=_col[key]; k=s or (h/(hi.z-lo.z) if h else 1.); g=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(g); g.location=(x,y,z); g.rotation_euler=rot or (0,0,yaw); g.scale=(k,)*3
    if parent: g.parent=parent
    off=M.Translation((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z)); g['size']=[(hi-lo)[i]*k for i in range(3)]
    for o,m in P: c=o.copy(); c.parent=None; bpy.context.scene.collection.objects.link(c); c.parent=g; c.matrix_parent_inverse=M(); c.matrix_basis=off@m
    return g
# painted-texture name in the sets -> (scan, metres per tile, turned 90 degrees, how much of the set's own colour to keep)
TEX=dict(wall=('wood_cabinet_worn_long',1.5,0,.0),floor=('wood_floor',2.0,0,0),dark=('dark_wood',.8,0,0),blue=('blue_painted_planks',1.2,0,0),door=('blue_painted_planks',1.5,0,1),porch=('weathered_planks',1.8,0,0),stool=('oak_veneer_01',.8,0,0),tab=('wood_table_worn',1.3,0,0),cab=('dark_wood',.9,0,0),
 ext=('weathered_brown_planks',2.2,0,0),roof=('roof_slates_02',2.,0,0),nt=('dark_wooden_planks',1.4,0,0),bw=('blue_painted_planks',1.6,0,0),road=('cobblestone_floor_08',2.6,0,0),roadday=('concrete_pavement',2.4,0,0),shoptile=('floor_tiles_06',1.6,0,0),wtile=('long_white_tiles',1.6,0,0),plank=('wood_floor',2.,0,0),walk=('concrete_pavement',2.4,0,0),stone=('castle_brick_07',2.4,0,0),sw=('white_planks_clean',1.6,0,1),ctr=('wood_planks',1.4,0,0),lb=('dark_wood',1.2,0,0),bn=('weathered_planks',1.2,0,0),dk=('oak_veneer_01',.9,0,0),
 r=('painted_plaster_wall',2.4,0,1),f=('herringbone_parquet',1.8,0,0),soil=('brown_mud_leaves_01',3.,0,0),track=('dirt_floor',2.5,0,0),brick=('brick_wall_006',2.6,0,0),brick2=('red_brick_03',2.2,0,0),brick3=('white_bricks',2.4,0,0),rug=('quatrefoil_jacquard_fabric',.55,0,1),fabric=('terry_cloth',.5,0,1),sand=('aerial_beach_01',5.,0,0),wood2=('wood_table_worn',1.,0,0))
def texof(name):
    if name[:2] in('r#','f#'): return TEX[name[0]]
    for k in(name,name.replace('True','').replace('False','')):
        if k in TEX: return TEX[k]
# sky name -> (panorama, brightness, tint, turn in degrees from having its sun straight out of the front door)
SKYHDR=dict(sunset=('the_sky_is_on_fire',.50,(1.15,.72,.92),0),gold=('grasslands_sunset',.85,(1.12,.88,.80),-12),dusk=('kiara_1_dawn',.34,(1.15,.74,1.05),6),noon=('dry_hay_field',.95,(1,1,1),40),fog=('snow_field',.42,(1.36,.80,1.02),0),snow=('the_sky_is_on_fire',.62,(1.12,.82,1.06),38),pinksnow=('the_sky_is_on_fire',.50,(1.15,.72,.92),0),
 night=('rogland_clear_night',.15,(.50,.52,1.30),-20),snownight=('rogland_clear_night',.15,(.50,.52,1.30),-20),town=('vignaioli_night',.8,(1,.95,.95),0),quay=('venice_dawn_1',.13,(.50,.70,1.5),0),noonsq=('quattro_canti',1.0,(1,.98,.93),0),park=('piazza_martin_lutero',1.1,(1,1,.95),40),beach=('spiaggia_di_mondello',1.0,(1,.99,.95),0),street=('cobblestone_street_night',.8,(1,1,1),0))
NEED_TEX=sorted({'snow_02','cotton_jersey','denim_fabric','wool_boucle','knitted_fleece','poly_wool_herringbone','concrete_floor_worn_001'}|{v[0] for v in TEX.values()}); NEED_HDR=sorted({'rogland_clear_night'}|{v[0] for v in SKYHDR.values()})
_sky={}
def hdri(n,res='4k'):
    """panorama as a Blender image, its brightness level and the direction of its sun"""
    import bpy,numpy as np
    p=fetch('hdri',n,res); im=bpy.data.images.load(p,check_existing=True)
    if n not in _sky:
        w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); L=a.reshape(h,w,4)[::4,::4,:3].mean(2); band=L[int(len(L)*.5):int(len(L)*.8)]; _sky[n]=(float(np.percentile(band,70)),float(np.unravel_index(np.argmax(np.minimum(band,np.percentile(band,99.9)).sum(0)),(band.shape[1],))[0]/band.shape[1]))
    return im,*_sky[n]
