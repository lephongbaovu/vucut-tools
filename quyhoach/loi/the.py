import bpy, json, math, random, numpy as np, cv2, sys
from mathutils import Vector, Matrix, geometry
D0='/root/vucut/buondon/s3d/t3d_bd_45eff60d/'
J=json.load(open(D0+'data.json'))['bd']
SONG=json.load(open('/root/vucut/buondon/s3d/t3d_mot_358f8706/data.json'))['song']
RNG=np.random.default_rng(7); random.seed(7)
NANG=.34            # khối xã cao hơn nền xung quanh
for o_ in list(bpy.data.objects): bpy.data.objects.remove(o_)
# ---------- cao độ ----------
def lop(i):
    L=J['lop'][i]; e=np.array(L['e'],np.float32).reshape(L['ny'],L['nx']); return L['b'],e
(B0,E0),(B1,E1),(B2,E2)=[lop(i) for i in range(3)]
def smp(b,e,x,z):
    u=(np.asarray(x,np.float32)-b[0])/(b[2]-b[0])*(e.shape[1]-1); v=(np.asarray(z,np.float32)-b[1])/(b[3]-b[1])*(e.shape[0]-1)
    u=np.clip(u,0,e.shape[1]-1.001); v=np.clip(v,0,e.shape[0]-1.001); i=u.astype(int); j=v.astype(int); p=u-i; q=v-j
    return (e[j,i]*(1-p)+e[j,i+1]*p)*(1-q)+(e[j+1,i]*(1-p)+e[j+1,i+1]*p)*q
def cao(x,y):      # cao độ xã tại toạ độ Blender (y = -z)
    return smp(B0,E0,x,-np.asarray(y))
def nen(x,y):
    return smp(B1,E1,x,-np.asarray(y))*.8-NANG
RING=np.array([(x,-z) for x,z in J['ring']],np.float64)
if np.allclose(RING[0],RING[-1]): RING=RING[:-1]
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import split
from shapely import contains_xy
PG=Polygon(RING).buffer(0)
if isinstance(PG,MultiPolygon): PG=max(PG.geoms,key=lambda g:g.area)
PG=PG.buffer(.07).buffer(-.14).buffer(.07); PG=max(PG.geoms,key=lambda g:g.area) if isinstance(PG,MultiPolygon) else PG; RING=np.array(PG.exterior.coords)[:-1]
def mat(n): m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; return m,nt,nt.nodes['Principled BSDF'] if 'Principled BSDF' in nt.nodes else nt.nodes.new('ShaderNodeBsdfPrincipled')
def pm(n,c,ro=.5,me=0,**k):
    m,nt,b=mat(n); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def emi(n,c,s):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; nt.links.new(e.outputs[0],o.inputs[0]); m['s']=s; return m
COL=bpy.context.scene.collection
def obj(n,v,f,m=None,smooth=False,uv=None,parent=None):
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]); me.update()
    if uv is not None:
        l=me.uv_layers.new(); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uv,np.float32)[vi].ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(n,me); COL.objects.link(o)
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def empty(n,p=(0,0,0)):
    o=bpy.data.objects.new(n,None); o.location=p; COL.objects.link(o); return o
def curve(n,pts,r,m,cyc=False,res=3,parent=None):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    s.points.foreach_set('co',np.c_[np.asarray(pts),np.ones(len(pts))].ravel()); s.use_cyclic_u=cyc; c.use_fill_caps=True; o=bpy.data.objects.new(n,c); COL.objects.link(o); c.materials.append(m)
    if parent: o.parent=parent
    return o
def deu(P,st,kin=False):      # chia đều đường gấp khúc + làm mượt
    P=np.asarray(P,float); P=np.vstack([P,P[:1]]) if kin else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(d[-1]/st)); t=np.linspace(0,d[-1],n+1); Q=np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])]
    return Q[:-1] if kin else Q
def muot(Q,k=2,kin=False):
    for _ in range(k):
        if kin: Q=(np.roll(Q,1,0)+2*Q+np.roll(Q,-1,0))/4
        else: R=Q.copy(); R[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4; Q=R
    return Q
SG=muot(deu([(x,-z) for x,z in SONG],.05),4)
_sg=LineString(SG)
# ---------- vật liệu ----------
M={}
M['dong']=pm('dong',(.83,.52,.17),.24,1)          # đồng vàng
M['dongsam']=pm('dongsam',(.42,.24,.08),.38,1)
M['song']=pm('song',(.010,.16,.19),.09,0,**{'Specular_IOR_Level':.45})
_nt=M['song'].node_tree; _a=_nt.nodes.new('ShaderNodeTexNoise'); _a.inputs['Scale'].default_value=26; _c=_nt.nodes.new('ShaderNodeTexCoord'); _nt.links.new(_c.outputs['Object'],_a.inputs['Vector']); _b=_nt.nodes.new('ShaderNodeBump'); _b.inputs['Strength'].default_value=.35; _b.inputs['Distance'].default_value=.02; _nt.links.new(_a.outputs[0],_b.inputs['Height']); _nt.links.new(_b.outputs[0],_nt.nodes['Principled BSDF'].inputs['Normal'])
M['trang']=pm('trang',(.56,.53,.47),.5)
M['kinh']=pm('kinh',(.05,.07,.09),.08,.4)
M['than']=pm('than',(.10,.06,.035),.8)
M['vang_s']=emi('vang_s',(1,.55,.14),26)
M['duong_s']=emi('duong_s',(1,.30,.07),16)
M['do_s']=emi('do_s',(1,.10,.04),20)
def la(n,c):
    m,nt,b=mat(n); b.inputs['Roughness'].default_value=.55; N=nt.nodes; L=nt.links
    oi=N.new('ShaderNodeObjectInfo'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(*c[0],1); e[1].color=(*c[2],1); k=e.new(.5); k.color=(*c[1],1); L.new(oi.outputs['Random'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    tr=N.new('ShaderNodeBsdfTranslucent'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; o=[q for q in N if q.type=='OUTPUT_MATERIAL'][0]; L.new(r.outputs[0],tr.inputs[0]); L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); return m
M['la']=la('la',[(.05,.15,.02),(.12,.24,.03),(.30,.30,.05)])
M['la2']=la('la2',[(.035,.12,.025),(.08,.19,.03),(.17,.27,.05)])
# đất: ảnh vệ tinh thật
def dat(n,img,sat,val,ro,tint=None,bump=.0):
    m,nt,b=mat(n); N=nt.nodes; L=nt.links; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; L.new(t.outputs[0],h.inputs['Color'])
    c=h.outputs[0]
    if tint:
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(c,x.inputs[6]); x.inputs[7].default_value=(*tint,1); c=x.outputs[2]
    L.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=ro
    if bump:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; L.new(t.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
M['dat']=dat('dat',D0+'bd0.jpg',1.25,1.0,.85,(.75,.95,.45),.5)
M['nen']=dat('nen',D0+'bd1.jpg',.0,.10,.62,(.62,.66,.78),.35)
M['nen'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.22
# vách đá xẻ: lớp địa tầng
m,nt,b=mat('vach'); N=nt.nodes; L=nt.links; g=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0]); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.4; mp=N.new('ShaderNodeMapping'); tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1,1,9); L.new(mp.outputs[0],ns.inputs['Vector']); ns.inputs['Detail'].default_value=6
r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.35; e[0].color=(.012,.010,.009,1); e[1].position=.68; e[1].color=(.10,.055,.03,1); L.new(ns.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.05; L.new(ns.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); M['vach']=m
# ---------- 4 mảnh xã ----------
cx,cy=PG.centroid.x,PG.centroid.y; x0,y0,x1,y1=PG.bounds
def song_(a,b,s,k=.35):
    a,b=np.array(a),np.array(b); d=b-a; n=np.array([-d[1],d[0]])/np.linalg.norm(d); t=np.linspace(0,1,90)[:,None]; w=np.sin(t*9+s)*.6+np.sin(t*21+s*2)*.25; return LineString(a+d*t+n*w*k*np.sin(t*math.pi))
cat=[song_((x0-1,cy+.2),(x1+1,cy+.9),1.),song_((cx-.6,y0-1),(cx+.5,y1+1),2.3)]
ms=[PG]
for c in cat: ms=[q for p in ms for q in split(p,c).geoms]
ms=sorted(ms,key=lambda p:-p.area); to=ms[:4]
for p in ms[4:]:
    i=max(range(4),key=lambda i:to[i].buffer(.01).intersection(p.buffer(.01)).area); to[i]=to[i].buffer(.002).union(p.buffer(.002)).buffer(-.002)
MANH=[max(p.geoms,key=lambda g:g.area) if isinstance(p,MultiPolygon) else p for p in to]
DAY=-1.15; VUNG=[empty(f'vung{i}') for i in range(4)]
def sau_song(x,y):     # lòng sông khoét nhẹ
    from shapely import points, distance
    d=distance(points(np.c_[np.ravel(x),np.ravel(y)]),_sg).reshape(np.shape(x)); return d
def mat_dat(x,y):
    h=cao(x,y); d=sau_song(x,y); return h-.05*np.exp(-(d/.10)**2)
def khoi(i,P,st=.075):
    R=deu(np.array(P.exterior.coords)[:-1],.05,True); gx,gy=np.meshgrid(np.arange(*np.array(P.bounds)[[0,2]],st),np.arange(*np.array(P.bounds)[[1,3]],st)); gx=gx.ravel()+RNG.uniform(-.2,.2,gx.size)*st; gy=gy.ravel()+RNG.uniform(-.2,.2,gy.size)*st
    k=contains_xy(P.buffer(-st*.5),gx,gy); G=np.c_[gx[k],gy[k]]; A=np.vstack([R,G]); n=len(R)
    v,_,f,*_=geometry.delaunay_2d_cdt([Vector(p) for p in A],[(j,(j+1)%n) for j in range(n)],[list(range(n))],1,1e-6); v=np.array([tuple(p) for p in v]); z=mat_dat(v[:,0],v[:,1])
    uv=np.c_[(v[:,0]-B0[0])/(B0[2]-B0[0]),1-(-v[:,1]-B0[1])/(B0[3]-B0[1])]; obj(f'mat{i}',np.c_[v,z],f,M['dat'],True,uv,VUNG[i])
    zt=mat_dat(R[:,0],R[:,1]); lv=np.linspace(0,1,7); W=np.vstack([np.c_[R,zt*(1-q)+DAY*q] for q in lv]); F=[(a*n+j,(a+1)*n+j,(a+1)*n+(j+1)%n,a*n+(j+1)%n) for a in range(6) for j in range(n)]; obj(f'vach{i}',W,F,M['vach'],False,None,VUNG[i])
for i,P in enumerate(MANH): khoi(i,P)
# nền đá xung quanh
def tam(b,e,n,ha,mt,nm,lo=None):
    X,Z=np.meshgrid(np.linspace(b[0],b[2],n),np.linspace(b[1],b[3],n)); z=smp(b,e,X,Z)*.8-ha
    q=contains_xy(PG.buffer(.15),X.ravel(),-Z.ravel()).reshape(X.shape); z=np.where(q,np.minimum(z,-.6),z)
    V=np.c_[X.ravel(),-Z.ravel(),z.ravel()]; I=np.arange(n*n).reshape(n,n); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); uv=np.c_[np.tile(np.linspace(0,1,n),n),1-np.repeat(np.linspace(0,1,n),n)]; return obj(nm,V,F,mt,True,uv)
tam(B1,E1,620,NANG,M['nen'],'nen'); _q=pm('day',(.006,.0065,.008),.62); obj('day',[(-400,-400,-.55),(400,-400,-.55),(400,400,-.55),(-400,400,-.55)],[(0,1,2,3)],_q)
def h_(x,y):  # mặt trên cùng tại (x,y)
    k=contains_xy(PG,np.ravel(x),np.ravel(y)).reshape(np.shape(x)); return np.where(k,mat_dat(x,y),nen(x,y))
# ranh khảm đồng
RR=muot(deu(RING,.035,True),2,True); RZ=mat_dat(RR[:,0],RR[:,1])

_bien=PG.exterior.buffer(.012)
for i,P in enumerate(MANH):
    g=LineString(P.exterior.coords).intersection(_bien); from shapely.ops import linemerge
    g=linemerge(g) if g.geom_type=='MultiLineString' else g
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type=='LineString' and q.length>.2: c=muot(deu(q.coords,.035),2); curve(f'ranh{i}',np.c_[c,mat_dat(c[:,0],c[:,1])+.012],.020,M['dong'],parent=VUNG[i])
# sông resin
def dai(P,w,dz,m,n):
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N_=np.c_[-T[:,1],T[:,0]]; z=mat_dat(P[:,0],P[:,1]) if n!='x' else h_(P[:,0],P[:,1]); z=cv2.GaussianBlur(z.astype(np.float32).reshape(-1,1),(1,31),8).ravel() if len(z)>40 else z
    V=np.vstack([np.c_[P+N_*w[:,None],z+dz],np.c_[P-N_*w[:,None],z+dz]]); k=len(P); return obj(n,V,[(j,j+1,k+j+1,k+j) for j in range(k-1)],m,True)
for i,P in enumerate(MANH):
    ins=contains_xy(P.buffer(.03),SG[:,0],SG[:,1]); idx=np.flatnonzero(ins)
    for g in np.split(idx,np.flatnonzero(np.diff(idx)>1)+1):
        if len(g)>3: dai(SG[g],.055+.02*np.sin(g*.11)+.012*np.sin(g*.37),.030,M['song'],f'song{i}').parent=VUNG[i]
# ---------- cây ----------
def cay(n,kieu,m):
    v=[];f=[]
    for k in range(4 if kieu==0 else 3):
        c=np.array([random.uniform(-.28,.28),random.uniform(-.28,.28),random.uniform(.62,.95)]) if kieu==0 else np.array([0,0,.45+.28*k]); r=random.uniform(.30,.42) if kieu==0 else .42-.11*k
        for _ in range(170):
            d=RNG.normal(size=3); d/=np.linalg.norm(d); d[2]=d[2]*.75+.12; p=c+d*r*RNG.uniform(.72,1.05); a=RNG.normal(size=3); a=np.cross(d,a); a/=np.linalg.norm(a); b_=np.cross(d,a)+d*RNG.uniform(-.5,.5); s=RNG.uniform(.05,.09); j=len(v); v+=[p-a*s,p-b_*s*.55,p+a*s,p+b_*s*.55]; f.append((j,j+1,j+2,j+3))
    nl=len(f)
    for j in range(5):
        a0,a1=j*2*math.pi/5,(j+1)*2*math.pi/5; q=len(v); v+=[(.045*math.cos(a0),.045*math.sin(a0),0),(.045*math.cos(a1),.045*math.sin(a1),0),(.02*math.cos(a1),.02*math.sin(a1),.7),(.02*math.cos(a0),.02*math.sin(a0),.7)]; f.append((q,q+1,q+2,q+3))
    o=obj(n,v,f,m); o.data.materials.append(M['than']); o.data.polygons.foreach_set('material_index',[0]*nl+[1]*(len(f)-nl)); return o
M['la3']=la('la3',[(.16,.22,.03),(.34,.32,.05),(.50,.36,.07)])
CAY=[cay('cay0',1,M['la2']),cay('cay1',0,M['la2']),cay('cay2',0,M['la2']),cay('cay3',0,M['la']),cay('cay4',0,M['la']),cay('cay5',0,M['la3']),cay('cay6',0,M['la3'])]
def rai(n,pts,s,con,parent):      # rải bản sao: mỗi ô vuông = 1 cây (hướng + cỡ)
    pts=np.asarray(pts); a=RNG.uniform(0,2*math.pi,len(pts)); V=np.empty((len(pts)*4,3)); tl=RNG.normal(0,.05,(len(pts),2))
    for k in range(4):
        t=a+k*math.pi/2; dx,dy=np.cos(t)*s*.7071,np.sin(t)*s*.7071; V[k::4]=pts+np.c_[dx,dy,dx*tl[:,0]+dy*tl[:,1]]
    o=obj(n,V,np.arange(len(pts)*4).reshape(-1,4),None,False,None,parent); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.instance_faces_scale=1; o.show_instancer_for_render=False; con.parent=o; return o
sat=cv2.cvtColor(cv2.resize(cv2.imread(D0+'bd0.jpg'),(1792,int(1792*(B0[3]-B0[1])/(B0[2]-B0[0]))),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).astype(np.float32)/255
def mau(x,y):
    u=((x-B0[0])/(B0[2]-B0[0])*(sat.shape[1]-1)).astype(int).clip(0,sat.shape[1]-1); v=((-y-B0[1])/(B0[3]-B0[1])*(sat.shape[0]-1)).astype(int).clip(0,sat.shape[0]-1); return sat[v,u]
TAM=np.array(J.get('tam',[0,0]))
TT=json.load(open('/root/vucut/buondon/s3d/t3d_mot_358f8706/data.json'))['sb']['tam']; TT=np.array([TT[0],-TT[1]])
DUONG={k:muot(deu([(x,-z) for x,z in J[k]],.05),3) for k in ('q14','q29','d7','d6b','d6c','ct','bien')}
def trong(x,y):           # chỗ chừa trống: đường, sông, trung tâm
    from shapely import points,distance; p=points(np.c_[x,y]); k=distance(p,_sg)>.10
    for n in ('q14','d7','d6b','d6c'): k&=distance(p,LineString(DUONG[n]))>.12
    for c,r in TRONG: k&=np.hypot(x-c[0],y-c[1])>r
    return k&(np.hypot(x-TT[0],y-TT[1])>.8)
def phang(cx,cy,R,r):       # tìm chỗ phẳng quanh (cx,cy)
    best=None
    for _ in range(400):
        a,q=RNG.uniform(0,6.28),R*RNG.uniform()**.5; p=np.array([cx+q*math.cos(a),cy+q*math.sin(a)]); t=np.linspace(0,6.28,24)
        X=np.r_[p[0]+r*np.cos(t),p[0]+r*.5*np.cos(t)]; Y=np.r_[p[1]+r*np.sin(t),p[1]+r*.5*np.sin(t)]
        if not contains_xy(PG.buffer(-.1),X,Y).all() or sau_song(p[0],p[1])<r+.05: continue
        e=cao(X,Y).std()
        if best is None or e<best[0]: best=(e,p)
    return best[1]
NONG=phang(.2,.2,1.6,.7); iv=int(len(SG)*.42); LANG=SG[iv]; _t=SG[iv+3]-SG[iv-3]; _t/=np.hypot(*_t); _n=np.array([-_t[1],_t[0]]); TRONG=[(NONG,.78),(LANG+_n*.12,.50),(LANG+_t*.55+_n*.16,.42),(LANG-_t*.5+_n*.25,.40)]
_gs=math.atan2(_t[1],_t[0])
for _b,_azs in ((LANG+_t*.57+_n*.19,(0,14,28,40)),(LANG-_t*.1+_n*.1,(6,30,58,72)),(LANG+_t*.3+_n*.1,(38,))):
    for _z in _azs:
        _d=np.array([math.sin(_gs+math.radians(_z)),-math.cos(_gs+math.radians(_z))]); TRONG+=[(_b+_d*q,.15+.10*q) for q in np.arange(.1,1.35,.12)]
NC=int(__import__('os').environ.get('NC',90000))
_N=RNG.normal(size=(260,340)).astype(np.float32)
def nhieu(x,y,k):      # nhiễu mượt ngẫu nhiên, k = cỡ mảng
    g=cv2.GaussianBlur(_N,(0,0),k); g=(g-g.mean())/g.std(); return g[((y+6.5)*20).astype(int).clip(0,259),((x+8.5)*20).astype(int).clip(0,339)]
def rung():
    x=RNG.uniform(x0,x1,NC*2); y=RNG.uniform(y0,y1,NC*2); k=contains_xy(PG.buffer(-.05),x,y); x,y=x[k],y[k]; c=mau(x,y); L_=c.mean(1); ng=nhieu(x,y,5)
    q_=np.argsort(np.argsort(L_))/len(L_); p=np.clip(1.25-np.maximum(0,q_-.42)*2.6+ng*.16,.05,1); k=(RNG.uniform(size=len(x))<p)&trong(x,y); x,y=x[k],y[k]; s=RNG.uniform(.075,.135,len(x)); z=mat_dat(x,y)-.004; vt=nhieu(x,y,9)*.75+nhieu(x,y,2.5)*.55+RNG.normal(0,.5,len(x)); loai=np.digitize(vt,[-1.0,-.45,-.05,.35,.75,1.15]); print('cay',len(x))
    for i,P in enumerate(MANH):
        q=contains_xy(P,x,y)
        for j,c in enumerate(CAY):
            w=q&(loai==j)
            if w.sum()==0: continue
            con=bpy.data.objects.new(f'c{i}_{j}',c.data); COL.objects.link(con); rai(f'r{i}_{j}',np.c_[x,y,z][w],s[w],con,VUNG[i])
    for c in CAY: c.hide_render=True; c.location=(0,0,-50)
rung()
def co():      # cỏ, bụi thấp quanh làng và nông trại
    c=cay('bui',0,M['la']); n=26000; a=RNG.uniform(0,6.28,n); r=1.75*RNG.uniform(size=n)**.5; k=RNG.uniform(size=n)<.72; x=np.where(k,LANG[0]+_t[0]*.2-_n[0]*.4,NONG[0])+r*np.cos(a); y=np.where(k,LANG[1]+_t[1]*.2-_n[1]*.4,NONG[1])+r*np.sin(a); d=sau_song(x,y); q=contains_xy(PG.buffer(-.05),x,y)&(d>.085)&(np.hypot(x-NONG[0],y-NONG[1])>.66); x,y=x[q],y[q]
    v=next(i for i,P in enumerate(MANH) if P.contains(Point(*LANG))); rai('co',np.c_[x,y,mat_dat(x,y)-.004],RNG.uniform(.010,.030,len(x)),c,VUNG[v])
co()
# ---------- chữ đúc ----------
def fnt(p):
    return bpy.data.fonts.load(p)
FD=fnt('/root/.vucut/tools/LPVDisplay-Black.ttf')
def chu(n,t,cao_,m,day=.12,vat=.018,f=None,can='CENTER',mb=None):
    c=bpy.data.curves.new(n,'FONT'); c.body=t; c.font=f or FD; c.size=cao_; c.extrude=day/2; c.bevel_depth=vat; c.bevel_resolution=2; c.align_x=can; c.align_y='BOTTOM_BASELINE' if 'BOTTOM_BASELINE' in c.bl_rna.properties['align_y'].enum_items else 'BOTTOM'; o=bpy.data.objects.new(n,c); COL.objects.link(o); c.materials.append(m); o.rotation_euler=(math.pi/2,0,0); return o
# ---------- ánh sáng + máy quay ----------
S=bpy.context.scene
def den(n,loc,huong,size,e,c,sy=None):
    l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.color=c; l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size; o=bpy.data.objects.new(n,l); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(huong)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
KEY=den('key',(-17,9,10),(0,0,0),5,9500,(1,.72,.43)); RIM=den('rim',(14,13,9),(0,0,0),9,2600,(.50,.68,1)); FILL=den('fill',(2,-16,17),(0,0,0),16,1700,(1,.90,.78))
TRUOC=den('truoc',(25,-13,8),(0,0,0),11,2600,(1,.80,.55)); w=S.world or bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.0045,.0045,.0055,1); bg.inputs[1].default_value=1
CAM=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); COL.objects.link(CAM); S.camera=CAM; CAM.data.sensor_fit='VERTICAL'; CAM.data.sensor_height=36; CAM.data.clip_start=.01; CAM.data.clip_end=200; CAM.data.dof.use_dof=True
def may(eye,tgt,lens=50,f=2.8,fd=None,lan=0):
    e,t=Vector(eye),Vector(tgt); CAM.location=e; q=(t-e).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(lan,3,'Z')).to_euler(); CAM.data.lens=lens; CAM.data.dof.focus_distance=fd or (t-e).length; CAM.data.dof.aperture_fstop=f
def thiet(w,h,sp):
    S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=sp; c.use_adaptive_sampling=True; c.adaptive_threshold=.08; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=2; c.transparent_max_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_light_tree=True
    for a,v in (('denoising_prefilter','FAST'),('denoising_quality','BALANCED')):
        try: setattr(c,a,v)
        except Exception as x: print(x)
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.resolution_percentage=100; S.render.use_persistent_data=True; S.render.threads_mode='AUTO'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=0
