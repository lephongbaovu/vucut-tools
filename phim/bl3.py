# Blender Cycles: công trình 3D minh hoạ, máy quay khớp từng khung với phim vệ tinh, nền chỉ bắt bóng
import bpy,json,math,sys,os,time,numpy as np,cv2,random
from mathutils import Vector,Matrix
J=json.load(open('/root/w3/bl3.json')); TEN=sys.argv[1]; KS=sys.argv[2]; RW=int(sys.argv[3]); SPP=int(sys.argv[4]); RA=sys.argv[5]; os.makedirs(RA,exist_ok=True)
CN=J['canh'][TEN]; G0=np.array(CN['goc']); FR=CN['f']; T0F=CN.get('t0',FR[0][1]); D={k:np.array(v) for k,v in J['diem'].items()}; rnd=random.Random(5); RN=np.random.default_rng(5)
z=np.load('/root/w3/d/nen.npz'); HH=[z[k] for k in z.files]; LP=J['lop']
def cao(x,y):      # x,y tuyệt đối
    x,y=np.asarray(x,float),np.asarray(y,float); w=np.ones_like(x); h=np.zeros_like(x)
    for n in range(len(LP)-1,-1,-1):
        R,a,b=LP[n]; A=HH[n]; k=A.shape[0]; u=np.clip(((x-a)/R+1)*.5*k-.5,0,k-1.01); t=np.clip((1-(y-b)/R)*.5*k-.5,0,k-1.01); i,j=u.astype(int),t.astype(int); p,q=u-i,t-j; g=(A[j,i]*(1-p)+A[j,i+1]*p)*(1-q)+(A[j+1,i]*(1-p)+A[j+1,i+1]*p)*q; f=np.ones_like(x)
        if n: e=np.clip((np.maximum(abs(x-a),abs(y-b))/R-.86)/.135,0,1); f=1-e*e*(3-2*e)
        h+=w*f*g; w=w*(1-f)
    return h
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; COL=S.collection; MT={}
EX={f[0]:f[8] for f in FR}; EXL=sorted({round(f[8],4) for f in FR})
def lm(c): return tuple((v/255)**2.2 for v in c)
def vl(n,c,r=.8,kim=0.,phat=0.,hoa=None):
    if n in MT: return MT[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lm(c),1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=kim; b.inputs['Specular IOR Level'].default_value=.3
    if phat: b.inputs['Emission Color'].default_value=(*lm(c),1); b.inputs['Emission Strength'].default_value=phat
    if hoa:      # vân nhiễu
        tc=nt.nodes.new('ShaderNodeNewGeometry'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=hoa[0]; nz.inputs['Detail'].default_value=4; mp=nt.nodes.new('ShaderNodeValToRGB'); mp.color_ramp.elements[0].position=.35; mp.color_ramp.elements[1].position=.68; mp.color_ramp.elements[0].color=(*lm(c),1); mp.color_ramp.elements[1].color=(*lm(hoa[1]),1); nt.links.new(tc.outputs['Position'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],b.inputs['Base Color'])
    MT[n]=m; return m
def kinhtang(n,tuong,kinh,hf=4.2,wf=3.0,ti=.66):      # mặt kính chia ô theo toạ độ vật
    m=vl(n,tuong,.5); nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=lambda t,**k:(lambda q:[setattr(q,a,v) for a,v in k.items()] and q or q)(nt.nodes.new(t)); tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sp.inputs[0]); nn=N('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'],nn.inputs[0])
    def T(op,a,c=None,d=None):
        q=nt.nodes.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,c,d)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: nt.links.new(v,q.inputs[i])
        return q.outputs[0]
    nx=T('GREATER_THAN',T('ABSOLUTE',nn.outputs[0]),.7); u=T('ADD',T('MULTIPLY',nx,sp.outputs[1]),T('MULTIPLY',T('SUBTRACT',1,nx),sp.outputs[0])); fz=T('FRACT',T('DIVIDE',sp.outputs[2],hf)); fu=T('FRACT',T('DIVIDE',T('ADD',u,900.),wf)); w=T('MULTIPLY',T('MULTIPLY',T('GREATER_THAN',fz,.5-ti/2),T('LESS_THAN',fz,.5+ti/2)),T('GREATER_THAN',fu,.09)); w=T('MULTIPLY',w,T('LESS_THAN',T('ABSOLUTE',nn.outputs[2]),.5))
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(w,mx.inputs[0]); mx.inputs[6].default_value=(*lm(tuong),1); mx.inputs[7].default_value=(*lm(kinh),1); nt.links.new(mx.outputs[2],b.inputs['Base Color']); nt.links.new(T('SUBTRACT',.6,T('MULTIPLY',w,.52)),b.inputs['Roughness']); nt.links.new(T('MULTIPLY',w,.35),b.inputs['Metallic']); return m
class Gop:      # gộp khối thành 1 lưới
    def __init__(s): s.v=[];s.f=[];s.m=[];s.ten=[]
    def them(s,v,f,m,T=None):
        k=len(s.v); v=[tuple(T@Vector(p)) for p in v] if T is not None else [tuple(p) for p in v]; s.v+=v; s.f+=[tuple(i+k for i in q) for q in f]; m in s.ten or s.ten.append(m); s.m+=[s.ten.index(m)]*len(f)
    def hop(s,x,y,z,w,d,h,m,T=None,kx=1.,ky=1.):
        a,b=w/2,d/2; s.them([(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z),(x-a*kx,y-b*ky,z+h),(x+a*kx,y-b*ky,z+h),(x+a*kx,y+b*ky,z+h),(x-a*kx,y+b*ky,z+h)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,T)
    def tru(s,x,y,z,r,h,m,n=12,r2=None,T=None,truc='z'):
        r2=r if r2 is None else r2; c=[(math.cos(i*math.tau/n),math.sin(i*math.tau/n)) for i in range(n)]; o={'z':lambda a,b,q:(x+a,y+b,z+q),'x':lambda a,b,q:(x+q,y+a,z+b),'y':lambda a,b,q:(x+a,y+q,z+b)}[truc]; v=[o(a*r,b*r,0) for a,b in c]+[o(a*r2,b*r2,h) for a,b in c]; s.them(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],m,T)
    def xong(s,n,muot=False):
        me=bpy.data.meshes.new(n); me.from_pydata(s.v,[],s.f); [me.materials.append(MT[t]) for t in s.ten]; me.polygons.foreach_set('material_index',s.m); muot and me.polygons.foreach_set('use_smooth',[True]*len(s.f)); me.update(); o=bpy.data.objects.new(n,me); COL.objects.link(o); return o
# vật bám nền: z = nền*ex + cao → khoá dáng
BAM=[]; DAT_=[]
def bam(o,g,dz=0.):
    me=o.data; n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); h=c[:,2].copy(); a=c.copy(); a[:,2]=g+h; b=c.copy(); b[:,2]=2*g+h; me.vertices.foreach_set('co',a.ravel()); o.shape_key_add(name='B'); k=o.shape_key_add(name='ex'); k.data.foreach_set('co',b.ravel()); k.slider_min=0; k.slider_max=3; BAM.append(k); return o
def dat(o,x,y,goc=0.,z=0.,par=None):      # x,y tương đối G0; nền tại điểm đặt
    o.location=(x,y,0); o.rotation_euler=(0,0,goc); DAT_.append((o,float(cao(x+G0[0],y+G0[1])),z)); return o
def dai(P,tat,m,n,dz):      # dải mặt đường theo tim P (tương đối), tat=(trái, phải)
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]; a,b=P+N*tat[0],P+N*tat[1]; k=len(P); g=Gop(); g.them([(*p,dz) for p in a]+[(*p,dz) for p in b],[(i,k+i,k+i+1,i+1) for i in range(k-1)],m); o=g.xong(n); gr=cao(P[:,0]+G0[0],P[:,1]+G0[1]); return bam(o,np.r_[gr,gr])
def deu(P,b): P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(2,int(d[-1]/b)+1); u=np.linspace(0,d[-1],n); return np.c_[np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1])]
class Tuyen:
    def __init__(s,P): s.P=deu(np.asarray(P,float)-G0,4.); s.d=np.r_[0,np.cumsum(np.hypot(*np.diff(s.P,axis=0).T))]; s.L=s.d[-1]; e=np.pad(cao(s.P[:,0]+G0[0],s.P[:,1]+G0[1]),12,mode='edge'); s.g=np.convolve(e,np.ones(25)/25,'valid')
    def tai(s,q,lech=0.): q=min(max(q,0),s.L); x=np.interp(q,s.d,s.P[:,0]); y=np.interp(q,s.d,s.P[:,1]); a,b=max(0,q-5),min(s.L,q+5); dx=np.interp(b,s.d,s.P[:,0])-np.interp(a,s.d,s.P[:,0]); dy=np.interp(b,s.d,s.P[:,1])-np.interp(a,s.d,s.P[:,1]); r=math.hypot(dx,dy)+1e-9; return x-dy/r*lech,y+dx/r*lech,float(np.interp(q,s.d,s.g)),math.atan2(dy,dx),math.hypot(dx,dy)
    def gan(s,p): return float(s.d[int(np.argmin(np.hypot(*(s.P-(np.asarray(p)-G0)).T)))])
NAY=lambda u,d=.8: 0. if u<=0 else 1-math.exp(-5.5*u/d)*math.cos(6*u/d)
SM=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
ANIM=[]      # hàm(t, ex) gọi trước mỗi khung
CHAY=[]
vl('lop',(22,22,24),.9); vl('kinhxe',(18,28,38),.12,.3); vl('den',(255,240,200),.4,0,1.5); vl('denđ',(220,20,16),.4,0,1.2)
def xe(k,mau):
    n=f'xe{k}{mau}'; 
    if n in bpy.data.objects: return bpy.data.objects[n]
    vl(f's{mau}',[(236,236,236),(40,44,52),(176,24,28),(28,74,150),(206,208,212),(240,180,30)][mau],.25,.2); g=Gop(); s=f's{mau}'
    if k=='con': g.hop(0,0,.32,4.6,1.85,.62,s,None,.97,.95); g.hop(-.25,0,.94,2.6,1.66,.62,'kinhxe',None,.68,.82); g.hop(-.25,0,1.54,1.75,1.36,.05,s); ax,r,hw=(1.42,-1.42),.36,.80
    elif k=='buyt': g.hop(0,0,.45,11.8,2.55,.95,s); g.hop(0,0,1.40,11.8,2.5,1.15,'kinhxe'); g.hop(0,0,2.55,11.8,2.55,.5,s,None,.99,.94); ax,r,hw=(3.6,-3.2),.5,1.1
    else:
        g.hop(5.6,0,.7,2.3,2.45,2.3,s,None,.92,.95); g.hop(6.55,0,1.9,.5,2.2,.95,'kinhxe'); g.hop(-.9,0,.95,12.2,2.2,.25,'lop'); vl(f'th{mau}',[(190,60,30),(30,100,170),(220,170,40),(40,130,90),(170,40,50),(120,124,130)][mau],.6); g.hop(-1.0,0,1.2,12.0,2.44,2.6,f'th{mau}')
        for q in np.arange(-6.7,4.9,.6): g.hop(q,1.24,1.25,.12,.06,2.5,f'th{mau}'); g.hop(q,-1.24,1.25,.12,.06,2.5,f'th{mau}')
        ax,r,hw=(5.6,2.6,-4.2,-5.6),.5,1.05
    for a in ax:
        for q in (-1,1): g.tru(a,q*hw-.14,r,r,.28,'lop',12,truc='y')
    L={'con':2.3,'buyt':5.9,'tai':6.8}[k]
    for q in(-.6,.6): g.hop(L,q,.62,.06,.34,.16,'den'); g.hop(-L if k!='tai' else -7.0,q,.7,.06,.3,.14,'denđ')
    o=g.xong(n); o.hide_render=True; return o
def giaothong(P,lan,v,cach,ty=(.72,.1,.18),kh=1.,d0=0,pham=None):
    T=Tuyen(P); q=0.
    for l in lan:
        s0=rnd.uniform(0,cach)
        while s0<T.L+v*9:
            k=rnd.choices(('con','buyt','tai'),ty)[0]; o=bpy.data.objects.new('x',xe(k,rnd.randrange(6)).data); COL.objects.link(o); o.scale=(kh,)*3; vv=v*rnd.uniform(.94,1.06); CHAY.append((o,T,s0-v*4.5,vv,l,pham)); s0+=cach*rnd.uniform(.55,1.6)+(8 if k!='con' else 0)
def cay(k):
    n=f'cay{k}'; 
    if n in bpy.data.objects: return bpy.data.objects[n]
    vl('than',(86,62,42),.9); vl('la0',(52,86,36),.85,hoa=(.9,(74,112,46))); vl('la1',(44,74,34),.85,hoa=(.8,(62,98,42))); g=Gop(); r=random.Random(k); g.tru(0,0,-1.5,.16,4.2,'than',6,.1)
    for _ in range(9):
        a=r.uniform(0,6.28); d=r.uniform(.2,1.25); x,y,zz,R=d*math.cos(a),d*math.sin(a),r.uniform(2.7,5.0),r.uniform(.95,1.5); V=[];Fa=[]; nn,mm=7,5
        for i in range(mm+1):
            for j in range(nn): th=math.pi*i/mm; ph=math.tau*j/nn; q=R*r.uniform(.86,1.1); V.append((x+q*math.sin(th)*math.cos(ph),y+q*math.sin(th)*math.sin(ph),zz+q*.82*math.cos(th)))
        for i in range(mm):
            for j in range(nn): Fa.append((i*nn+j,(i+1)*nn+j,(i+1)*nn+(j+1)%nn,i*nn+(j+1)%nn))
        g.them(V,Fa,f'la{k%2}')
    o=g.xong(n,True); o.hide_render=True; return o
def trong(x,y,c=1.,hien=None):
    o=bpy.data.objects.new('c',cay(rnd.randrange(4)).data); COL.objects.link(o); s=c*rnd.uniform(.8,1.25); o.scale=(s,s,s*rnd.uniform(.9,1.2)); dat(o,x,y,rnd.uniform(0,6.28)); o['s']=s; return o
def moc(o,t0,d=.8,truc=2):      # mọc lên theo lời
    ANIM.append(lambda t,ex,o=o: (setattr(o,'hide_render',bool(t<t0)),o.scale.__setitem__(truc,max(.001,NAY(t-t0,d)))))
def maybay():
    if 'mb' in bpy.data.objects: return bpy.data.objects['mb']
    vl('mbt',(242,244,247),.25,.1); vl('mbd',(0,78,130),.3,.1); vl('mbc',(172,178,186),.35,.4); g=Gop(); n=18; P=[(-18.5,.15,1.35),(-16,.75,1.0),(-12,1.55,.35),(-7,1.95,0),(9,1.95,0),(13,1.75,-.1),(15.6,1.2,-.25),(17.2,.6,-.4),(18,.08,-.5)]; V=[(x,r*math.cos(a),3.4+dz+r*math.sin(a)) for x,r,dz in P for a in [i*math.tau/n for i in range(n)]]; Fa=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]; g.them(V,Fa,'mbt')
    for q in(-1,1):
        w=[(3.6,1.6*q,2.5),(-3.2,1.6*q,2.5),(-5.4,17*q,4.0),(-3.7,17*q,4.0)]; g.them(w+[(x,y,zz+.45) for x,y,zz in w],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'mbc'); g.tru(1.0,5.6*q,1.75,.95,3.6,'mbd',14,.8,truc='x'); w=[(-13.6,.4*q,4.4),(-16.8,.4*q,4.4),(-18.3,6.2*q,4.8),(-17.0,6.2*q,4.8)]; g.them(w+[(x,y,zz+.25) for x,y,zz in w],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'mbc')
        for a in np.arange(-11,12.5,1.05): g.hop(a,1.93*q,3.75,.42,.06,.5,'kinhxe')
        g.hop(-1.5,2.6*q,0,1.3,.5,1.2,'lop')
    g.them([(-12.6,.18,5.2),(-17.2,.18,5.0),(-19.4,.18,11.2),(-17.0,.18,11.2),(-12.6,-.18,5.2),(-17.2,-.18,5.0),(-19.4,-.18,11.2),(-17.0,-.18,11.2)],[(0,1,2,3),(7,6,5,4),(0,3,7,4),(1,5,6,2),(3,2,6,7)],'mbd'); g.hop(16.3,0,3.5,.9,1.5,.5,'kinhxe'); g.hop(12.5,0,0,.8,.4,1.7,'lop'); o=g.xong('mb',True); o.data.polygons.foreach_set('use_smooth',[len(p.vertices)==4 and p.material_index==0 for p in o.data.polygons]); o.hide_render=True; return o
def xs(o): q=bpy.data.objects.new('b',o.data); COL.objects.link(q); return q
def maivom(g,w,d,h,vom,m,T=None,n=14,nhip=1):      # mái vòm lượn sóng theo x
    V=[];k=n*nhip
    for i in range(k+1):
        x=-w/2+w*i/k; zz=h+vom*abs(math.sin(math.pi*i/n))
        for y in(-d/2,d/2): V+=[(x,y,zz),(x,y,zz+.7)]
    Fa=[]
    for i in range(k): a=i*4; b=a+4; Fa+=[(a+1,b+1,b+3,a+3),(a,a+2,b+2,b),(a,b,b+1,a+1),(a+2,a+3,b+3,b+2)]
    g.them(V,Fa,m,T); g.them([],[],m)
# ================= CẢNH =================
L=J['lan']; vl('nhua',(70,74,80),.85,hoa=(.25,(82,86,92))); vl('nhua2',(112,118,128),.8); vl('vach2',(255,255,250),.5,0,.5); vl('co2',(150,176,96),.95); vl('vach',(238,238,230),.6); vl('vachv',(250,196,50),.6); vl('be',(176,174,168),.85,hoa=(.08,(160,158,152))); vl('co',(86,112,54),.95,hoa=(.12,(104,122,62))); vl('trang',(238,238,234),.45); vl('xam',(150,154,160),.5,.3); vl('thepd',(206,120,20),.5,.2); vl('do',(178,44,34),.6); vl('bang',(30,140,210),.4,0,.3)
if TEN in('dailo','nutgiao'):
    if TEN=='dailo':
        for k,l in(('vng_t',(2.,5.4)),('vng_d',(2.,5.4))): giaothong(L[k],[-l[0]+0.2,l[0]-.2],15,46,(.8,.08,.12),1.25)
        for k,sg in(('vng_t',1),('vng_d',-1)):      # cây, cột đèn ven đại lộ
            T=Tuyen(L[k]); q0=T.gan(D['VN']); g=Gop(); vl('cot',(190,194,200),.4,.5)
            for q in np.arange(max(0,q0-900),min(T.L,q0+1100),13):
                x,y,_,a,_=T.tai(q,-9.5); trong(x,y,.85)
            for q in np.arange(max(0,q0-900),min(T.L,q0+1100),34):
                x,y,_,a,_=T.tai(q,7.6); h=Gop(); 
                if 'den_' not in bpy.data.objects: h.tru(0,0,0,.12,10,'cot',8,.07); h.hop(0,-1.2,9.9,.14,2.6,.12,'cot'); h.hop(0,-2.4,9.8,.5,.9,.12,'den'); h.xong('den_').hide_render=True
                o=xs(bpy.data.objects['den_']); dat(o,x,y,a)
    else:
        for k in('ct_t','ct_d'): giaothong(L[k],[-1.9,1.9],25,58,(.55,.12,.33),1.35)
        giaothong(L['tranh'],[-2.2],19,62,(.5,.12,.38),1.35); giaothong(L['tranh'][::-1],[-2.2],19,62,(.5,.12,.38),1.35)
        for k in('r_bac','r_vong','r_nam','r_vong2'): giaothong(L[k],[0],13,80,(.6,.1,.3),1.35)
        vl('cot',(190,194,200),.4,.5)
        for k in('ct_t','ct_d'):      # lan can + cột đèn + vạch mới trên cao tốc
            T=Tuyen(L[k]); 
            for q in np.arange(0,T.L,30):
                if 'den_' not in bpy.data.objects: h=Gop(); h.tru(0,0,0,.14,11,'cot',8,.08); h.hop(0,-1.3,10.9,.16,2.8,.14,'cot'); h.hop(0,-2.6,10.8,.6,1.,.14,'den'); h.xong('den_').hide_render=True
                x,y,_,a,_=T.tai(q,-6.4); o=xs(bpy.data.objects['den_']); dat(o,x,y,a+math.pi)
if TEN=='sanbay':
    R1,R2=D['RW1']-G0,D['RW2']-G0; u=(R2-R1)/np.linalg.norm(R2-R1); nb=np.array([-u[1],u[0]]); GO=math.atan2(u[1],u[0]); T1=D['T1']-G0; LB=430.
    W=lambda s,t:T1+u*s+nb*t      # s dọc đường băng, t lên bắc; gốc = nhà ga T1
    def o_nha(g,n,p,t0,d=.9,goc=GO): o=g.xong(n); dat(o,*p,goc); moc(o,t0,d); return o
    def nhaga(w,d,h,nhip,kinh,n):
        g=Gop(); kinhtang(f'kt{n}',(222,226,230),kinh,4.4,3.2,.74); g.hop(0,0,-3,w,d,h+3,f'kt{n}'); maivom(g,w+14,d+20,h,6.5,'trang',None,12,nhip)
        for q in np.linspace(-w/2,w/2,nhip*2+1): g.tru(q,-d/2-8,-2,.45,h+2.4,'trang',8)
        g.hop(0,-d/2-13,5.2,w*.8,13,.6,'xam'); g.hop(0,-d/2-13,-1,w*.8,1,1.2,'be')
        for q in np.linspace(-w*.36,w*.36,9): g.tru(q,-d/2-18,-2,.3,7.2,'trang',8)
        return g
    # T1: phần hiện có mở rộng
    o_nha(nhaga(118,46,13,4,(40,92,124),1),'T1a',W(0,2),97.9); o_nha(nhaga(96,46,13,3,(30,120,150),2),'T1b',W(-112,2),104.1,1.1); o_nha(nhaga(50,46,13,2,(30,120,150),2),'T1c',W(88,2),104.5,1.1)
    # T2 + sân đỗ mới
    p2=W(330,42); o_nha(nhaga(250,62,19,7,(24,110,160),3),'T2',p2,107.7,1.2)
    g=Gop(); g.hop(0,0,0,130,14,9,'kt3'); g.hop(0,0,9,134,18,1,'trang'); o_nha(g,'T2n',W(330,112),108.0,1.,GO+math.pi/2)
    def pad(s0,s1,t0,t1,n,m,ve,dz=.25,lop=12):
        a=np.array([W(s,t) for t in np.linspace(t0,t1,lop) for s in np.linspace(s0,s1,lop)]); g=Gop(); g.them([(*p,dz) for p in a],[(j*lop+i,j*lop+i+1,(j+1)*lop+i+1,(j+1)*lop+i) for j in range(lop-1) for i in range(lop-1)],m); o=g.xong(n); bam(o,cao(a[:,0]+G0[0],a[:,1]+G0[1])); ANIM.append(lambda t,ex,o=o:setattr(o,'hide_render',bool(t<ve))); return o
    pad(180,480,75,235,'sando2','be',107.5); pad(-190,-70,42,150,'sando1','be',103.9)
    for s in np.linspace(205,455,7): pad(s-.35,s+.35,150,215,'v','vachv',107.6,.4,5)
    pad(318,342,232,405,'lan2','nhua',107.9,.3); pad(140,205,-95,-20,'bai2','nhua',107.8,.3)
    # đường cất hạ cánh 2: chạy dần theo lời
    P=deu([R1+nb*LB+u*60,R2+nb*LB-u*60],20.); n=len(P)
    def day(tat,m,nm,dz): return dai(P,tat,m,nm,dz)
    R_=[]
    for b in range(0,n-1,4):
        q=P[b:min(n,b+5)]; tt=108.75+1.15*b/n; a=dai(q,(70,-70),'co2','dc',.5); c=dai(q,(30,-30),'nhua2','dn',1.1); v=[dai(q[:3],(1.5,-1.5),'vach2','dv',1.3),dai(q,(29.5,26.5),'vach2','dv',1.3),dai(q,(-26.5,-29.5),'vach2','dv',1.3)]
        for o in(a,c,*v): ANIM.append(lambda t,ex,o=o,tt=tt:setattr(o,'hide_render',bool(t<tt)))
    for e,sg in((0,1),(1,-1)):
        for q in np.linspace(-17,17,8):
            c=(R1+u*90 if e==0 else R2-u*90)+nb*(LB+q); o=dai(deu([c,c+u*sg*36],18.),(1.4,-1.4),'vach2','ng',1.5); ANIM.append(lambda t,ex,o=o,tt=108.8+1.15*e:setattr(o,'hide_render',bool(t<tt)))
    pad(310,350,405,int(LB+70),'noi2','nhua',109.2,.3)
    MB=maybay()
    for s,t,g_,t0 in((-30,62,-math.pi/2,0),(8,62,-math.pi/2,0),(46,62,-math.pi/2,0),(-95,66,-math.pi/2,104.3),(-135,66,-math.pi/2,104.5),(295,95,0,108.0),(295,140,0,108.1),(367,95,math.pi,108.2),(367,140,math.pi,108.3),(220,120,-math.pi/2,108.2),(440,120,-math.pi/2,108.3)):
        o=xs(MB); dat(o,*W(s,t),GO+g_); t0 and ANIM.append(lambda t,ex,o=o,t0=t0:setattr(o,'hide_render',bool(t<t0)))
    def bay(o,t,ta,g0,gc,nb_,vao):      # cất cánh (vao=0) / hạ cánh (vao=1) trên đường băng lệch nb_
        x=t-ta; o.hide_render=bool(not(-1<x<9))
        if vao: s=2450-230*x+9*x*x if x<9 else 0; h=max(0,(2.6-x))*17; pit=-math.radians(0 if x>2.8 else 4); goc=GO+math.pi; p=R1+u*s+nb*nb_; hd=-1
        else: s=250+95*x+17*x*x; h=max(0,x-3.6)**2*8.5; pit=-math.radians(min(13,max(0,(x-3.3)*14))); goc=GO; p=R1+u*s+nb*nb_
        g=float(cao(np.clip(p[0]+G0[0],-9e3,9e3),p[1]+G0[1])); return p,h,g,goc,pit
    A1,A2=xs(MB),xs(MB); A1.scale=A2.scale=(1.35,)*3
    def mbay(t,ex):
        for o,ta,nb_,vao in((A1,97.6 if t<106 else 106.2,0,0),(A2,101.2 if t<107 else 108.2,0 if t<107 else LB,1)):
            p,h,g,goc,pit=bay(o,t,ta,0,0,nb_,vao); o.location=(p[0],p[1],g*ex+h+.5); o.rotation_euler=(0,-abs(pit) if not vao else -abs(pit),goc)
    ANIM.append(mbay)
    for _ in range(170):
        s,t=rnd.uniform(-190,470),rnd.uniform(-120,-48)
        if abs((s+190)%60-30)<9: continue
        o=trong(*W(s,t),1.1); ANIM.append(lambda t_,ex,o=o,t0=104.2 if s<150 else 107.8:setattr(o,'hide_render',bool(t_<t0)))
    for _ in range(60): s,t=rnd.uniform(-150,130),rnd.choice((-58,-66,-84,-92)); o=xs(xe('con',rnd.randrange(6))); dat(o,*W(s,t),GO+math.pi/2)
if TEN=='duongsat':
    T=Tuyen(L['sat'][::-1]); qc=T.gan(D['RC']); qh=T.gan(D['GH']); qk=T.gan(D['GK']); vl('da',(128,122,114),.95,hoa=(3.,(92,88,84))); vl('ray',(150,140,132),.22,.85); vl('ta',(168,164,156),.9); vl('dat_',(104,92,64),.95,hoa=(.5,(74,92,48))); vl('cot',(176,180,186),.4,.5)
    def track(q0,q1,lech,ta=True):
        P=np.array([T.tai(q,lech)[:2] for q in np.arange(q0,q1,6.)]); g=np.array([T.tai(q,lech)[2] for q in np.arange(q0,q1,6.)]); Td=np.gradient(P,axis=0); Td/=np.linalg.norm(Td,axis=1)[:,None]; N=np.c_[-Td[:,1],Td[:,0]]; k=len(P)
        def tiet(pr,m,n):      # quét tiết diện [(lệch, cao)]
            G=Gop(); e=len(pr); G.them([(*(P[i]+N[i]*a),h) for i in range(k) for a,h in pr],[(i*e+j,i*e+j+1,(i+1)*e+j+1,(i+1)*e+j) for i in range(k-1) for j in range(e-1)],m); bam(G.xong(n),np.repeat(g,e))
        tiet([(3.3,-1.2),(1.9,.62),(-1.9,.62),(-3.3,-1.2)],'da','da')
        for a in(-.7525,.7525): tiet([(a-.075,.70),(a-.075,.72),(a-.036,.74),(a-.036,.90),(a+.036,.90),(a+.036,.74),(a+.075,.72),(a+.075,.70)],'ray','ray')
        if ta:
            G=Gop(); gz=[]
            for q in np.arange(q0,q1,.65): x,y,gg,a,_=T.tai(q,lech); G.hop(0,0,.60,.26,2.6,.12,'ta',Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')); gz+=[gg]*8
            bam(G.xong('ta'),np.array(gz))
    QA,QB=qc-900,qh+1500; track(QA,QB,0); track(qk-1300,qk+1000,0)
    P=np.array([T.tai(q)[:2] for q in np.arange(QA,QB,8.)]); dai(P[::1],(13,-13),'dat_','nen1',.18); P=np.array([T.tai(q)[:2] for q in np.arange(qc-90,qc+345,8.)]); dai(P,(52,-52),'dat_','nen3',.10); P=np.array([T.tai(q)[:2] for q in np.arange(qk-1300,qk+1000,8.)]); dai(P,(13,-13),'dat_','nen2',.18)
    for q in np.arange(qc-70,qc+330,3.6):      # vườn cây hai bên đoạn cận cảnh
        for l in (9.5,13.5,17.5,21.5,25.5,29.5,34,39,45):
            for sg in(-1,1):
                if (l<40 or q>qc+20) and rnd.random()<.86: x,y,_,a,_=T.tai(q+rnd.uniform(-.8,.8),sg*(l+rnd.uniform(-.7,.7))); trong(x,y,rnd.uniform(.42,.6) if l<24 else rnd.uniform(.55,.95))
    def toa(k,mau):
        n=f'toa{k}{mau}'
        if n in bpy.data.objects: return bpy.data.objects[n]
        g=Gop()
        if k=='dau':
            vl('dm',(206,32,36),.3,.2); vl('dv',(250,196,40),.35); g.hop(0,0,1.0,18.5,2.9,.5,'xam'); g.hop(-1,0,1.5,15.5,2.85,2.6,'dm'); g.hop(7.6,0,1.5,2.4,2.85,2.5,'dm',None,.55,.92); g.hop(7.9,0,2.75,1.7,2.5,.95,'kinhxe',None,.7,.92); g.hop(-1,0,4.1,12,1.9,.4,'xam'); g.hop(0,0,1.75,18.3,2.92,.3,'dv'); g.hop(9.25,-.8,1.9,.1,.35,.3,'den'); g.hop(9.25,.8,1.9,.1,.35,.3,'den')
        elif k=='hang':
            vl(f'ct{mau}',[(186,58,34),(26,96,166),(222,168,40),(38,126,88),(168,40,52),(206,208,206)][mau],.55); g.hop(0,0,1.05,14.2,2.6,.3,'xam'); g.hop(0,0,1.35,12.2,2.44,2.6,f'ct{mau}')
            for q in np.arange(-5.9,6,.45): g.hop(q,1.24,1.4,.14,.07,2.5,f'ct{mau}'); g.hop(q,-1.24,1.4,.14,.07,2.5,f'ct{mau}'); g.hop(q,0,3.95,.14,2.4,.05,f'ct{mau}')
        else:
            vl('tk',(236,239,242),.25,.15); vl('tx',(14,92,168),.3,.2); g.hop(0,0,1.0,23.4,2.95,.75,'tx'); g.hop(0,0,1.75,23.4,2.9,.55,'tk'); g.hop(0,0,2.3,23.2,2.86,.85,'kinhxe'); g.hop(0,0,3.15,23.4,2.9,.75,'tk',None,.995,.72); g.hop(0,0,3.9,15,1.4,.22,'xam')
        l=8.2 if k!='khach' else 9.2; l=6 if k=='dau' else l if k=='khach' else 5.2
        for a in(l,l-2.2,-l,-l+2.2):
            for q in(-.82,.74): g.tru(a,q,.46+.88-.42+.02,.44,.1,'xam',12,truc='y')
        o=g.xong(n); o.hide_render=True; return o
    TAU=[]
    def tau_(q0,ta,v,ds,lech=0,dung=None):
        a=0
        for k,m in ds: ln={'dau':19.6,'hang':15.0,'khach':24.6}[k]; a+=ln/2; o=xs(toa(k,m)); TAU.append((o,q0,ta,v,a,lech,dung)); a+=ln/2
    hang=[('dau',0),('dau',0)]+[('hang',rnd.randrange(6)) for _ in range(26)]; khach=[('dau',0)]+[('khach',0)]*9
    tau_(qc+470,116.5,24,hang); [tau_(qh+q_,119.5,0,[('dau',0)]+[('hang',rnd.randrange(6)) for _ in range(n_)],l_) for q_,n_,l_ in((320,26,10.4),(500,30,21.6),(100,20,16.),(420,18,-5.2))]; tau_(qk+130,122.8,0,khach,0,(122.9,30)); tau_(qk+60,122.8,0,khach,24.); tau_(qk+190,122.8,0,khach,36.)
    def chayt(t,ex):
        for o,q0,ta,v,a,l,dg in TAU:
            s=q0+v*(t-ta)
            if dg: x=dg[0]-t; s=q0-dg[1]*max(0,x)**1.35*.62 if x>0 else q0
            x,y,g,a_,_=T.tai(s-a,l); o.location=(x,y,g*ex+.0); o.rotation_euler=(0,0,a_)
    ANIM.append(chayt)
    W=lambda q,l:T.tai(q,l)
    def o_(g,n,q,l,t0,d=.9): o=g.xong(n); x,y,_,a,_=T.tai(q,l); dat(o,x,y,a); t0 and moc(o,t0,d); return o
    KG=lambda q:T.tai(q,0)[2]
    def san(q0,q1,l0,l1,m,ve,dz=.3):
        n=18; a=[T.tai(q,l)[:2] for l in np.linspace(l0,l1,n) for q in np.linspace(q0,q1,n)]; gr=[T.tai(q,0)[2] for l in range(n) for q in np.linspace(q0,q1,n)]; g=Gop(); g.them([(*p,dz) for p in a],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],m); o=g.xong('san'); bam(o,np.array(gr)); ANIM.append(lambda t,ex:setattr(o,'hide_render',bool(t<ve))); return o
    def dat2(o,q,l,t0,d=.8,xoay=0):
        x,y,_,a,_=T.tai(q,l); o.location=(x,y,0); o.rotation_euler=(0,0,a+xoay); DAT_.append((o,KG(q),.3)); moc(o,t0,d)
    vl('co',(86,124,58),.95); vl('nuocx',(40,120,140),.08,.1); vl('vangd',(236,178,52),.4); vl('kinhtr',(150,190,206),.12,.25); vl('gach',(206,196,178),.85); vl('tangd',(150,40,34),.5)
    # GA HÀNG HOÁ — dọc đường sắt, đầu nam chạm nút giao cao tốc / cuối tuyến nối đại lộ Đông Tây
    for l in (-5.2,10.4,16.,21.6,27.2): track(qh-560,qh+560,l,False)
    san(qh-570,qh+570,6.5,214,'be',117.4); san(qh-570,qh+570,112,124,'nhua',117.4,.36); san(qh-570,qh+570,184,206,'nhua',117.4,.36); san(qh-570,qh-558,30,200,'nhua',117.4,.36); san(qh+558,qh+570,30,200,'nhua',117.4,.36)
    for q in np.arange(-540,541,13.6):
        if abs((q+540)%180-90)<9: continue
        for j in range(5):
            if rnd.random()<.08: continue
            g=Gop(); tg=rnd.choice((2,3,3,4,5))
            for b in range(tg):
                for c in range(3): k=rnd.randrange(6); toa('hang',k); g.hop(0,-2.6+c*2.6,b*2.62,12.2,2.44,2.6,f'ct{k}',Matrix.Identity(4))
            dat2(g.xong('cont'),qh+q,42+j*14,118.1+.0009*abs(q+560)+.06*j,.6)
    for n_,q in enumerate((-430,-210,20,250,460)):      # cẩu trục khung lớn vắt qua 4 đường xếp dỡ
        g=Gop(); vl('cau',((206,60,40),(236,178,52))[n_%2],.45)
        for x in(-9,9):
            for y in(-16,28): g.hop(x,y,0,1.5,1.5,25,'cau'); g.hop(x,y,0,3.6,1.8,1.5,'lop')
            g.hop(x*.5,6,25,1.7,66,2.6,'cau')
        for y in(-16,28): g.hop(0,y,23.2,19.5,1.5,1.9,'cau'); g.hop(0,y,8,18,.9,.9,'cau')
        g.hop(0,0,22.4,5.4,5.6,3,'xam'); [g.tru(a,b,10,.07,13,'lop',5) for a in(-1.8,1.8) for b in(-1,1)]; g.hop(0,0,7.4,12.2,2.44,2.6,'ct1'); dat2(g.xong('cau'),qh+q,22,117.9+.12*n_,1.)
    for i in range(8):      # kho ngoại quan mái dốc, dải cửa sổ mái
        g=Gop(); kinhtang('kkho',(206,210,212),(120,130,140),7,5,.3); g.hop(0,0,0,118,52,11,'kkho'); m_=('tangd','bang','xam','bang')[i%4]; g.them([(-60,-27,11),(60,-27,11),(60,0,16.5),(-60,0,16.5),(60,27,11),(-60,27,11)],[(0,1,2,3),(3,2,4,5),(0,3,5),(1,4,2)],m_)
        for x in np.arange(-50,51,12.5): g.them([(x-1.2,-25,11.65),(x+1.2,-25,11.65),(x+1.2,-2,16.35),(x-1.2,-2,16.35)],[(0,1,2,3)],'trang'); g.them([(x-1.2,2,16.35),(x+1.2,2,16.35),(x+1.2,25,11.65),(x-1.2,25,11.65)],[(0,1,2,3)],'trang')
        dat2(g.xong('kho'),qh-478+i*136,154,118.3+.1*i,1.)
    g=Gop(); kinhtang('kdh',(230,232,234),(24,92,140),4.,2.6,.82); g.hop(0,0,0,64,26,9,'kdh'); g.hop(-8,0,9,30,20,44,'kdh'); g.hop(-8,0,53,32,22,1.4,'trang'); g.hop(-8,0,54.4,12,10,4,'xam'); dat2(g.xong('dhanh'),qh-520,150,118.2,1.)      # nhà điều hành
    for i in range(70): o=xs(xe('tai',rnd.randrange(6))); dat2(o,qh+rnd.uniform(-545,545),rnd.choice((115,121,188,194,201)),118.5+.01*i)
    for i in range(150): x,y,_,a,_=T.tai(qh+rnd.uniform(-570,570),rnd.uniform(208,216)); o=trong(x,y,1.2); ANIM.append(lambda t,ex,o=o:setattr(o,'hide_render',bool(t<118.)))
    # GA HÀNH KHÁCH — đại sảnh mái vòm, nhà che ga kính, quảng trường trục về đô thị cửa ngõ
    for l in (12.,24.,36.): track(qk-420,qk+420,l,False)
    for l in (6.,18.,30.,42.): san(qk-230,qk+230,l-3.,l+3.,'gach',121.0,1.3)
    san(qk-300,qk+300,46,300,'gach',121.0)
    RV,LV,NV=31.,400.,50      # nhà che ga: vòm kính 62 m, dài 400 m
    for sg in range(2):
        g=Gop(); m=18; cv=lambda th,r:(-r*math.cos(th),7.+r*.74*math.sin(th))
        for b in range(NV):
            x0_=-LV/2+b*LV/NV; w_=LV/NV
            if sg==0:      # sườn trắng
                for e in range(m):
                    a0_,a1_=math.pi*e/m,math.pi*(e+1)/m; p=[cv(a0_,RV+.7),cv(a1_,RV+.7),cv(a1_,RV-.5),cv(a0_,RV-.5)]; g.them([(x0_-.55,*q) for q in p]+[(x0_+.55,*q) for q in p],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(2,6,7,3)],'trang')
                for y in(-RV,RV): g.tru(x0_,y,0,.5,7.4,'trang',8)
            else:
                for e in range(m):
                    a0_,a1_=math.pi*e/m,math.pi*(e+1)/m; p=[cv(a0_,RV),cv(a1_,RV)]; g.them([(x0_+.5,*p[0]),(x0_+w_-.5,*p[0]),(x0_+w_-.5,*p[1]),(x0_+.5,*p[1])],[(0,1,2,3)],'trang' if 7<=e<=10 and b%2 else 'kinhtr')
        dat2(g.xong('chega'),qk,21,121.2+.15*sg,1.1)
    g=Gop(); kinhtang('kg',(232,233,234),(22,98,142),5.2,3.4,.80); g.hop(0,0,0,300,46,20,'kg'); g.hop(0,0,0,308,54,4.2,'gach'); maivom(g,320,66,20.6,5.2,'trang',None,12,10); dat2(g.xong('nga'),qk,82,121.4,1.1)
    g2=Gop(); g2.hop(0,0,0,96,66,33,'kg'); maivom(g2,120,92,33.6,15,'trang',None,20,1); [g2.tru(x,42,0,.95,36,'trang',12) for x in np.linspace(-46,46,8)]; g2.hop(0,34.5,25,52,.8,4.6,'vangd'); g2.hop(0,46,5.6,104,22,.9,'trang'); dat2(g2.xong('ngb'),qk,84,121.6,1.2)
    for sg in(-1,1):      # hai tháp đồng hồ
        g=Gop(); g.hop(0,0,0,15,15,52,'kg'); g.hop(0,0,52,17,17,1.6,'trang'); g.hop(0,0,53.6,11,11,7,'kg'); g.hop(0,0,60.6,13,13,1.2,'trang'); g.tru(0,0,61.8,5.2,9,'vangd',4,.2); [g.tru(0,y_,45,4.3,.5,'trang',24,truc='y') for y_ in(-8.,7.6)]; dat2(g.xong('thap'),qk+sg*78,100,121.7,1.1)
    g=Gop(); g.tru(0,0,0,27,.9,'trang',48); g.tru(0,0,.95,25,.1,'nuocx',48); g.tru(0,0,0,9,2.2,'trang',32); g.tru(0,0,2.2,8,.1,'nuocx',32); [g.tru(16*math.cos(a),16*math.sin(a),.9,.35,7.5,'den',6,.05) for a in np.linspace(0,6.28,17)[:-1]]; g.tru(0,0,2.2,.9,15,'den',8,.1); dat2(g.xong('phun'),qk,190,121.9,.9)
    for q0,q1 in((-95,-34),(34,95)): san(qk+q0,qk+q1,134,168,'co',121.4,.5); san(qk+q0,qk+q1,212,282,'co',121.4,.5)
    for q0,q1 in((-285,-120),(120,285)): san(qk+q0,qk+q1,140,284,'nhua',121.4,.42)
    san(qk-300,qk+300,118,130,'nhua',121.4,.42); san(qk-12,qk+12,222,300,'nhua',121.4,.44)
    for sg in(-1,1):
        for r_ in range(7):
            for x in np.arange(124,283,2.9):
                if rnd.random()<.74: dat2(xs(xe('con',rnd.randrange(6))),qk+sg*x,148+r_*20+rnd.choice((0,6)),121.7,.4,math.pi/2)
    for i in range(10): dat2(xs(xe('buyt',rnd.randrange(6))),qk-130+i*29,124,121.8,.4)
    for q in (-20,-12,12,20):
        g=Gop(); g.tru(0,0,0,.14,15,'trang',6); g.hop(1.5,0,12.6,3,.06,2,'tangd'); dat2(g.xong('co_'),qk+q,150,121.9,.6)
    for q,l in [(sg*x,y) for sg in(-1,1) for x in np.arange(26,104,9.5) for y in(138,164,216,232,248,264,279)]+[(sg*x,y) for sg in(-1,1) for x in(104,112,290) for y in np.arange(136,296,10)]+[(x,292) for x in np.arange(-290,291,10) if abs(x)>20]: x,y,_,a,_=T.tai(qk+q,l); o=trong(x,y,1.35); ANIM.append(lambda t,ex,o=o:setattr(o,'hide_render',bool(t<121.7)))
    for i in range(14): o=xs(xe('buyt' if i%3==0 else 'con',rnd.randrange(6))); dat2(o,qk-110+i*16,100+(2 if i%2 else -2),122.)
# nền chỉ bắt bóng
def nen():
    Q=np.array([f[2:5] for f in FR]); pts=np.array([f[5:7] for f in FR])-G0; C=[(0,0,1900,220)] if TEN!='duongsat' else [(*(D['GH']-G0),820,110),(*(D['GK']-G0),640,90),(*(D['RC']-G0),420,120)]
    if TEN=='dailo': C=[(0,0,1100,220)]
    if TEN=='nutgiao': C=[(0,0,900,200)]
    for x0,y0,R,n in C:
        a=np.linspace(-R,R,n); X,Y=np.meshgrid(x0+a,y0+a); g=Gop(); g.v=np.c_[X.ravel(),Y.ravel(),np.zeros(n*n)].tolist(); I=np.arange(n*n).reshape(n,n); g.f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4).tolist(); g.ten=['be']; g.m=[0]*len(g.f); o=g.xong('nen',True); bam(o,cao(X.ravel()+G0[0],Y.ravel()+G0[1])-.7); o.is_shadow_catcher=True; o.visible_glossy=False
nen()
# nắng, trời: đúng như phim vệ tinh
sl=bpy.data.lights.new('n','SUN'); sl.energy=math.pi*1.72; sl.color=(1,1.40/1.72,1/1.72); sl.angle=.01; so=bpy.data.objects.new('n',sl); COL.objects.link(so); so.rotation_euler=Vector((-.66,-.40,.60)).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background'] if 'Background' in nt.nodes else nt.nodes.new('ShaderNodeBackground'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.62,.70,.80,1); r.color_ramp.elements[1].color=(.20,.36,.62,1); r.color_ramp.elements[1].position=.45; nt.links.new(sp.outputs[2],r.inputs[0]); lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(lp.outputs['Is Glossy Ray'],mx.inputs[0]); mx.inputs[6].default_value=(.25,.32,.43,1); nt.links.new(r.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],bg.inputs[0]); ou=[q for q in nt.nodes if q.type=='OUTPUT_WORLD']; nt.links.new(bg.outputs[0],(ou[0] if ou else nt.nodes.new('ShaderNodeOutputWorld')).inputs[0])
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); COL.objects.link(cam); S.camera=cam; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; FOC,SH=1.11,-.15; cd.lens=FOC*9/16*36; cd.shift_y=SH*FOC*9/16; cd.clip_start=2; cd.clip_end=60000
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.06; cy.max_bounces=4; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transparent_max_bounces=4; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_quality='FAST'; cy.denoising_input_passes='RGB'
S.render.use_persistent_data=True; S.render.threads_mode='FIXED'; S.render.threads=2; S.render.film_transparent=True; S.render.resolution_x=RW; S.render.resolution_y=RW*16//9; S.render.resolution_percentage=100; S.render.use_compositing=False; S.render.use_sequencer=False
vl_=S.view_layers[0]; im=S.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIPS'
import OpenEXR
def tone(x): x=x*1.02; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)*255
BB={}
def hop8(me):
    n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); a,b=c.min(0),c.max(0); return np.array([[(a,b)[i][0],(a,b)[j][1],(a,b)[k][2]] for i in(0,1) for j in(0,1) for k in(0,1)])
def khung(f):
    i,t=f[0],f[1]; o,Tt,ex=np.array(f[2:5]),np.array(f[5:8]),f[8]; off=np.array([*G0,0]); o=o-off; Tt=Tt-off
    for k in BAM: k.value=ex-1
    for ob,g,zz in DAT_: ob.location.z=g*ex+zz
    for fn in ANIM: fn(t,ex)
    for ob,T,s0,v,l,ph in CHAY:
        s=s0+v*(t-T0F); ok=2<s<T.L-2; ob.hide_render=not bool(ok)
        if ok: x,y,g,a,_=T.tai(s,l); ob.location=(x,y,g*ex+.15); ob.rotation_euler=(0,0,a)
    f_=Vector(Tt-o).normalized(); cam.location=o; r=Vector((f_.y,-f_.x,0)).normalized(); u=r.cross(f_); cam.matrix_world=Matrix.Translation(o)@Matrix((r,u,-f_)).transposed().to_4x4(); d=(Vector(Tt)-Vector(o)).length; cd.clip_start=max(.5,d*.01)
    RH_=RW*16//9; F_=FOC*RW; M3=np.array([list(r),list(u),list(f_)]); lo=np.array([1e9,1e9]); hi=-lo; day=False
    S.view_layers[0].update()
    for ob in COL.objects:
        if ob.hide_render or ob.type!='MESH' or ob.name.startswith('nen.') or ob.name=='nen': continue
        bb=BB.get(ob.data.name)
        if bb is None: bb=BB[ob.data.name]=hop8(ob.data)
        mw=np.array(ob.matrix_world); q=bb@mw[:3,:3].T+mw[:3,3]
        if ob.data.shape_keys: q=np.vstack([q,q*[1,1,ex],q*[1,1,ex]+[0,0,6]])
        e_=(q-o)@M3.T; zc=e_[:,2]
        if (zc<=1).all(): continue
        if (zc<=1).any():
            day=True; continue
        x=RW/2+e_[:,0]/zc*F_; y=RW*8/9-(e_[:,1]/zc-SH)*F_
        if x.max()<0 or x.min()>RW or y.max()<0 or y.min()>RH_: continue
        lo=np.minimum(lo,[x.min(),y.min()]); hi=np.maximum(hi,[x.max(),y.max()])
    if day: lo,hi=np.array([0,min(lo[1],RH_*.3)]),np.array([RW,RH_])
    if hi[0]<lo[0]: cv2.imwrite(f'{RA}/{i:05d}.png',np.zeros((4,4,4),np.uint8)); return
    x0,y0=[int(max(0,v-40)) for v in lo]; x1,y1=int(min(RW,hi[0]+40)),int(min(RH_,hi[1]+60)); rd=S.render; rd.use_border=True; rd.use_crop_to_border=True; rd.border_min_x=x0/RW; rd.border_max_x=x1/RW; rd.border_min_y=1-y1/RH_; rd.border_max_y=1-y0/RH_
    e=f'{RA}/_{i}.exr'; S.render.filepath=e; bpy.ops.render.render(write_still=True)
    if not os.path.exists(e): e=[f'{RA}/{q}' for q in os.listdir(RA) if q.startswith(f'_{i}')][0]
    with OpenEXR.File(e,separate_channels=True) as F: ch=F.channels(); key=lambda s:next(ch[k].pixels for k in ch if k.endswith(s)); R,G,B,A=[np.asarray(key('Combined.'+c),np.float32) for c in 'RGBA']
    os.remove(e); A=np.clip(A,0,1); c=np.stack([tone(np.maximum(q,0)/np.maximum(A,1e-3)) for q in(B,G,R)],-1); full=np.zeros((RH_,RW,4),np.uint8); q=np.dstack([c,A*255]).clip(0,255).astype(np.uint8); h_,w_=min(q.shape[0],RH_-y0),min(q.shape[1],RW-x0); full[y0:y0+h_,x0:x0+w_]=q[:h_,:w_]; cv2.imwrite(f'{RA}/{i:05d}.png',full,[16,1])
GHAN={'dailo':1300,'nutgiao':2600,'sanbay':9000,'duongsat':4200}[TEN]; FR=[f for f in FR if f[9]<GHAN or ',' in KS] if KS[0] in '/h' else FR
if KS=='het': ks=[f for f in FR if not os.path.exists(f"{RA}/{f[0]:05d}.png")]
elif KS.startswith('/'): m,n=map(int,KS[1:].split(':')); ks=[f for f in FR[n::m] if not os.path.exists(f"{RA}/{f[0]:05d}.png")]
else: ks=[min(FR,key=lambda f:abs(f[1]-float(x))) for x in KS.split(',')]
print('vat',len(bpy.data.objects),'khung',len(ks),flush=True); t0=time.time()
for n,f in enumerate(ks):
    khung(f)
    if n%10==0 or len(ks)<9: print('KH',TEN,f[0],round(f[1],2),'tb %.1f s'%((time.time()-t0)/(n+1)),flush=True)
print('XONG',TEN,flush=True)
