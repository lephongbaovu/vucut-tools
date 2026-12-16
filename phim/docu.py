from the import *
from the import _sg
import base64
from fontTools.ttLib import TTFont
FB=fnt('/root/.vucut/repo/engine/assets/fonts/BeVietnamPro-ExtraBold.ttf')
M['cua']=emi('cua',(1,.58,.24),5); M['bt']=pm('bt',(.07,.07,.075),.5); M['go']=pm('go',(.16,.075,.03),.55); M['tranh']=pm('tranh',(.30,.19,.08),.9); M['dovn']=pm('dovn',(.55,.02,.015),.35,0,Coat_Weight=.6)
M['nhakinh']=pm('nhakinh',(.75,.9,.85),.12,0,Alpha=.22); M['tim']=emi('tim',(.85,.40,.9),1.1); M['raul']=pm('raul',(.10,.34,.03),.6); M['chusang']=emi('chusang',(1,.86,.55),1.6); M['den']=emi('den',(1,.8,.5),30); M['denhau']=emi('denhau',(1,.05,.02),18)
MAUC=[pm(f'cont{i}',c,.4,0,Coat_Weight=.3) for i,c in enumerate([(.55,.07,.03),(.03,.16,.42),(.75,.42,.04),(.05,.32,.16),(.6,.6,.58)])]
def tranh_():
    m,nt,b=mat('tranh2'); N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(150,9,9); L.new(tc.outputs['Object'],mp.inputs[0]); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1; ns.inputs['Detail'].default_value=5; L.new(mp.outputs[0],ns.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.34; e[0].color=(.07,.038,.014,1); e[1].position=.70; e[1].color=(.46,.30,.12,1); L.new(ns.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.012; L.new(ns.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
M['tranh']=tranh_()
class Gop:            # gộp nhiều khối vào 1 lưới
    def __init__(s): s.v=[];s.f=[];s.m=[];s.ms=[]
    def mi(s,m):
        if m not in s.ms: s.ms.append(m)
        return s.ms.index(m)
    def them(s,v,f,m,T=None):
        v=np.asarray(v,float); v=v if T is None else (np.c_[v,np.ones(len(v))]@np.array(T).T)[:,:3]; n=sum(len(q) for q in s.v); s.v.append(v); s.f+=[tuple(j+n for j in q) for q in f]; s.m+=[s.mi(m)]*len(f)
    def hop(s,x,y,z,a,b,c,m,T=None):   # đáy tại z
        s.them([(x+i*a/2,y+j*b/2,z+k*c) for k in (0,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,T)
    def tru(s,x,y,z,r,h,m,n=10,r2=None,T=None):
        r2=r if r2 is None else r2; t=np.arange(n)*2*math.pi/n; s.them([(x+r*math.cos(q),y+r*math.sin(q),z) for q in t]+[(x+r2*math.cos(q),y+r2*math.sin(q),z+h) for q in t],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n,2*n))],m,T)
    def xong(s,n,p=(0,0,0),rz=0,k=1,bo=0):
        o=obj(n,np.vstack(s.v),s.f,None); [o.data.materials.append(M[m] if isinstance(m,str) else m) for m in s.ms]; o.data.polygons.foreach_set('material_index',s.m); o.location=p; o.rotation_euler=(0,0,rz); o.scale=(k,)*3
        if bo: b=o.modifiers.new('b','BEVEL'); b.width=bo; b.segments=1; b.limit_method='ANGLE'
        return o
# ---- voi
def voi_():
    j=json.load(open('/root/.vucut/repo/engine/assets/t3d/voi.json')); B=lambda s,t:np.frombuffer(base64.b64decode(s),t); p=B(j['p'],np.int16).reshape(-1,3)/8000.; i=B(j['i'],np.uint32).reshape(-1,3); p=np.c_[p[:,0],-p[:,2],p[:,1]]; p[:,2]-=p[:,2].min()
    m,nt,b=mat('voi'); N=nt.nodes; L=nt.links; w2=N.new('ShaderNodeTexNoise'); w2.inputs['Scale'].default_value=2.6; w2.inputs['Detail'].default_value=5; rr=N.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=.35; rr.color_ramp.elements[0].color=(.10,.080,.070,1); rr.color_ramp.elements[1].position=.72; rr.color_ramp.elements[1].color=(.30,.215,.16,1); L.new(w2.outputs[0],rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=15; ns.inputs['Detail'].default_value=8; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.0; bp.inputs['Distance'].default_value=.04; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],ns.inputs['Vector']); L.new(ns.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); M['voi']=m
    o=obj('voi',p,i,m,True); print('voi',p.min(0),p.max(0)); o.hide_render=True; return o,p.max(0)-p.min(0)
VOI,VK=voi_()
def trangsuc():     # ngà, mắt, thảm thổ cẩm, bành voi → gộp vào mô hình voi
    me=VOI.data; n=len(me.vertices); V=np.empty(n*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); NM=np.empty(n*3,np.float32); me.vertex_normals.foreach_get('vector',NM); NM=NM.reshape(-1,3); fs=np.array([list(p.vertices) for p in me.polygons]); c=V[fs].mean(1); nz=NM[fs].mean(1)
    M['nga']=pm('nga',(.80,.70,.50),.28,0,Coat_Weight=.4); M['mat_']=pm('mat_',(.008,.006,.005),.06)
    m,nt,b=mat('thocam'); N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0])
    def ma(op,a,b_): x=N.new('ShaderNodeMath'); x.operation=op; [L.new(v,x.inputs[i]) if not isinstance(v,(int,float)) else setattr(x.inputs[i],'default_value',v) for i,v in enumerate((a,b_))]; return x.outputs[0]
    z=ma('ADD',ma('MULTIPLY',sp.outputs[0],1.7),0); zg=ma('PINGPONG',ma('MULTIPLY',sp.outputs[2],7),.5); u=ma('FRACT',ma('ADD',ma('MULTIPLY',sp.outputs[0],5.2),ma('MULTIPLY',zg,.35)),0)
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements; e[0].color=(.34,.012,.012,1); e[1].position=.42; e[1].color=(.90,.50,.06,1)
    for p,q in ((.52,(.015,.012,.018,1)),(.66,(.85,.80,.68,1)),(.72,(.34,.012,.012,1)),(.9,(.02,.12,.16,1))): k=e.new(p); k.color=q
    L.new(u,r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8; M['thocam']=m
    g=Gop(); g.them(V,fs,'voi')
    def mieng(k,off,mt):
        f=fs[k]; ids,inv=np.unique(f,return_inverse=True); g.them(V[ids]+NM[ids]*off,inv.reshape(-1,3),mt)
    mieng((c[:,0]>-.80)&(c[:,0]<.34)&(c[:,2]>1.22)&(nz[:,2]>-.35),.030,'thocam'); mieng((c[:,0]>-.84)&(c[:,0]<.38)&(c[:,2]>1.19)&(c[:,2]<1.28)&(nz[:,2]>-.5),.036,'dong')
    mieng((c[:,0]>1.28)&(c[:,2]>1.62)&(np.abs(c[:,1])<.17)&(nz[:,0]>.25),.018,'thocam')
    from mathutils.bvhtree import BVHTree; T=BVHTree.FromPolygons(V.tolist(),fs.tolist())
    for s in (-1,1):
        q=np.linspace(0,1,14); P=np.c_[1.42+.62*q,s*(.20+.10*np.sin(q*2.6)),1.42-.46*np.sin(q*2.1)+.10*q*q]; cs=10; v=[]
        for i,p in enumerate(P):
            t=P[min(i+1,13)]-P[max(i-1,0)]; t/=np.linalg.norm(t); a_=np.cross(t,[0,s,0.]); a_/=np.linalg.norm(a_); b_=np.cross(t,a_); r_=.052*(1-q[i])**.6+.006; v+=[p+r_*(math.cos(w)*a_+math.sin(w)*b_) for w in np.arange(cs)*2*math.pi/cs]
        g.them(v,[(i*cs+j,i*cs+(j+1)%cs,(i+1)*cs+(j+1)%cs,(i+1)*cs+j) for i in range(13) for j in range(cs)],'nga')
        h=T.ray_cast(Vector((1.50,s*2,1.72)),Vector((0,-s,0)))[0]
        if h:
            t=np.arange(10)*2*math.pi/10; v=[(h.x+.034*math.cos(w)*math.cos(k),h.y+s*.018*math.sin(k)+s*.002,h.z+.034*math.sin(w)*math.cos(k)) for k in (0,.8,1.5) for w in t]; g.them(v,[(i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j) for i in range(2) for j in range(10)],'mat_')
    zt=V[(np.abs(V[:,0]+.2)<.3)&(np.abs(V[:,1])<.1)][:,2].max()      # bành gỗ
    g.hop(-.22,0,zt+.02,.80,.62,.07,'go')
    for x in (-.58,.14):
        for y in (-.27,.27): g.hop(x,y,zt+.05,.05,.05,.30,'go')
    for y in (-.27,.27): g.hop(-.22,y,zt+.30,.80,.04,.05,'go'); g.hop(-.22,y,zt+.18,.76,.03,.03,'go')
    g.hop(-.58,0,zt+.30,.04,.58,.05,'go')
    o=g.xong('voi2'); o.data.polygons.foreach_set('use_smooth',[i<len(fs) or False for i in range(len(o.data.polygons))]); o.hide_render=True; VOI.hide_render=True; return o

VOI=trangsuc()
def dat_voi(x,y,rz,h,nm='v'):
    o=bpy.data.objects.new(nm,VOI.data); COL.objects.link(o); k=h/VK[2]; o.scale=(k,k,k); o.location=(x,y,float(mat_dat(np.array([x]),np.array([y]))[0])-.003); o.rotation_euler=(0,0,rz); return o
# ---- toà nhà kiểu mô hình kiến trúc: sàn trắng + lõi kính sáng
def toa(g,x,y,a,b,n,T=None,h=.026):
    g.hop(x,y,0,a+.02,b+.02,.010,'trang',T)
    for k in range(n): z=.010+k*h; g.hop(x,y,z,a*.9,b*.9,h-.006,'cua' if (k*7+int(x*90))%3 else 'kinh',T); g.hop(x,y,z+h-.006,a,b,.006,'trang',T)
def trungtam():
    R=[]
    g=Gop(); toa(g,0,0,.34,.13,5); toa(g,-.24,.0,.13,.16,4); toa(g,.24,.0,.13,.16,4)
    for k in range(7): g.tru(-.15+k*.05,-.085,0,.007,.12,'trang')
    g.hop(0,-.085,.12,.36,.05,.014,'trang'); g.tru(0,-.24,0,.004,.24,'dong'); g.hop(.037,-.24,.195,.07,.004,.045,'dovn'); g.hop(0,-.24,0,.62,.2,.005,'trang'); R.append(g)
    g=Gop()
    for x,y,a,n in ((0,0,.12,20),(.17,.06,.10,15),(-.15,.07,.11,12),(.05,-.17,.13,8),(-.16,-.13,.10,6),(.21,-.13,.09,9)): toa(g,x,y,a,a,n)
    R.append(g); g=Gop()
    for k in range(5):
        t=np.linspace(0,math.pi,11); X=-.2+k*.1; v=[(X+d,.17*math.cos(q),.012+.11*math.sin(q)) for d in (0,.085) for q in t]; g.them(v,[(j,j+1,12+j,11+j) for j in range(10)],'trang'); g.hop(X+.042,0,0,.075,.30,.045,'cua')
    for k in range(6): toa(g,-.25+k*.1,.27,.07,.07,2+k%3)
    R.append(g); ps=[(TT[0]-.22,TT[1]+.02),(TT[0]+.18,TT[1]+.42),(TT[0]+.30,TT[1]-.32)]; out=[]
    for k,(g,(x,y)) in enumerate(zip(R,ps)): out.append(g.xong(f'tt{k}',(x,y,float(h_(np.array([x]),np.array([y]))[0])+.004),.95+[0,.15,-.2][k],1.0))
    g=Gop()          # nhà thấp xung quanh
    for _ in range(170):
        a,r=RNG.uniform(0,6.28),RNG.uniform(.42,.82); x,y=TT[0]+r*math.cos(a),TT[1]+r*math.sin(a)
        if not PG.buffer(-.06).contains(Point(x,y)) or _sg.distance(Point(x,y))<.11 or min(math.dist((x,y),p) for p in ps)<.30: continue
        z=float(mat_dat(np.array([x]),np.array([y]))[0]); w=RNG.uniform(.03,.055); hh=RNG.uniform(.018,.05); T=Matrix.Translation((x,y,z))@Matrix.Rotation(.95,4,'Z'); g.hop(0,0,0,w,w*1.3,hh,'trang',T); g.hop(0,0,hh*.35,w*1.03,w*1.0,hh*.3,'cua',T)
    out.append(g.xong('nhathap')); return out
CITY=trungtam()
# ---- cửa khẩu
CK=np.array([J['ck'][0],-J['ck'][1]]); q=DUONG['q29']; dv=q[14]-CK; GOC=math.atan2(dv[1],dv[0])     # hướng đường vào
CKZ=float(nen(*(np.array([v]) for v in CK))[0])
def ttn(a,b): return (CK[0]+a*math.cos(GOC)-b*math.sin(GOC),CK[1]+a*math.sin(GOC)+b*math.cos(GOC))
def cuakhau():
    g=Gop(); g.hop(0,0,-.5,3.4,1.5,.53,'bt')
    for y in (-.48,-.16,.16,.48):
        for x in (-.16,.16): g.tru(x,y,.03,.022,.36,'trang',14)
    t=np.linspace(-1,1,25); v=[]
    for dx in (-.27,.27):
        for dz in (0,.03): v+=[(dx,.68*q,.39+.12*(1-q*q)+dz) for q in t]
    f=[]
    for a,b in ((0,2),(1,3),(0,1),(2,3)): f+=[(a*25+j,a*25+j+1,b*25+j+1,b*25+j) for j in range(24)]
    g.them(v,f,'trang')
    for y in (-.32,0,.32): g.hop(.30,y,.03,.10,.05,.10,'kinh'); g.hop(.30,y,.06,.102,.04,.03,'cua'); g.hop(0,y,.385,.3,.02,.008,'den')
    g.hop(.285,0,.375,.02,1.06,.135,'dovn')
    for k in range(-5,6):
        for y in (-.16,.16): g.hop(k*.3,y,.0305,.14,.010,.002,'trang')
    for s_ in (-1,1):
        for k in range(6):
            for l in range(1+(k*3+(s_>0))%3): g.hop(s_*(.62+k*.21)*1.0,s_*.63*(1 if k%2 else 1),.03+l*.077,.20,.075,.075,MAUC[(k+l*2)%5])
            if k%2: g.hop(s_*(.62+k*.21),s_*.53,.03,.20,.075,.075,MAUC[(k+3)%5])
    o=g.xong('cuakhau',(*CK,CKZ),GOC,1.0,.0)
    c=chu('ck','CỬA KHẨU ĐẮK RUÊ',.094,M['chusang'],.006,.0,FB); c.parent=o; c.location=(.301,0,.405); c.rotation_euler=(math.pi/2,0,math.pi/2); return o
GATE=cuakhau()
def xe(n,i):
    g=Gop(); g.hop(0,0,.018,.20,.068,.078,MAUC[i%5]); g.hop(.135,0,.014,.05,.064,.066,'trang'); g.hop(.161,0,.045,.004,.056,.028,'kinh'); g.hop(0,0,.010,.30,.05,.010,'kinh')
    for y in (-.022,.022): g.hop(.162,y,.022,.004,.012,.010,'den'); g.hop(-.101,y,.022,.003,.012,.008,'denhau')
    for x in (-.07,-.03,.12):
        for y in (-.03,.03): g.hop(x,y,0,.022,.010,.022,'kinh')
    return g.xong(n)
XE=[xe(f'xe{i}',i) for i in range(9)]
# ---- nhà kính
def nongtrai():
    g=Gop(); t=np.linspace(0,math.pi,13); zs=float(cao(*(np.array([v]) for v in NONG))[0])
    for k in range(6):
        X=-.46+k*.185; L=.42 if k%2 else .5; v=[(X+.08*math.cos(q),s*L,.028+.07*math.sin(q)) for s in (-1,1) for q in t]; g.them(v,[(j,j+1,14+j,13+j) for j in range(12)]+[tuple(range(13)),tuple(range(13,26))],'nhakinh')
        for m in range(9):
            y=-L+m*L/4; v=[(X+r*math.cos(q),y+d,.028+(r-.01)*math.sin(q)) for r in (.083,) for d in (-.003,.003) for q in t]; g.them(v,[(j,j+1,14+j,13+j) for j in range(12)],'trang')
        g.hop(X,0,0,.17,2*L+.02,.028,'trang'); g.hop(X,0,.074,.012,2*L*.95,.004,'tim')
        for r in (-.045,0,.045):
            for m in range(int(2*L/.035)): g.tru(X+r,-L+.03+m*.035,.028,.012,.018,'raul',5,.004)
    g.hop(.0,.62,0,.62,.16,.10,'trang'); g.hop(.0,.538,.03,.58,.006,.045,'cua')
    for k in range(8): g.hop(-.27+k*.077,.62,.104,.066,.14,.004,'kinh')
    return g.xong('nongtrai',(*NONG,zs+.005),.35)
FARM=nongtrai()
# ---- nhà dài + cầu treo
_t=SG[iv+3]-SG[iv-3]; GS=math.atan2(_t[1],_t[0]); NS=np.array([-math.sin(GS),math.cos(GS)]); TS=np.array([math.cos(GS),math.sin(GS)])
def lang():
    r=[]
    for k,(a,b,l,rz) in enumerate(((.0,.34,.36,.10),(-.40,.36,.32,-.15),(.38,.46,.30,.30),(-.74,.24,.28,.12))):
        g=Gop()
        for i in range(int(l/.06)+1):
            for s in (-1,1): g.tru(-l/2+i*.06,s*.045,0,.005,.05,'go',6)
        g.hop(0,0,.05,l+.03,.12,.007,'go'); g.hop(0,0,.057,l,.10,.045,'go')
        for i in range(int(l/.05)): g.hop(-l/2+.025+i*.05,0,.070,.016,.104,.018,'cua')
        w=.085; v=[(s*(l/2+.04+.03*(z>.12)),y,z) for s in (-1,1) for y,z in ((-w,.092),(0,.185),(w,.092),(w*.9,.088),(0,.172),(-w*.9,.088))]; g.them(v,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(0,1,4,5),(1,2,3,4),(6,7,10,11),(7,8,9,10)],'tranh')
        p=LANG+TS*a+NS*b; r.append(g.xong(f'nha{k}',(*p,float(mat_dat(np.array([p[0]]),np.array([p[1]]))[0])),GS+rz))
    g=Gop(); w=.20; z0=.06       # cầu treo bắc ngang sông
    for s in (-1,1):
        for y in (-.028,.028): g.hop(s*w,y,-.05,.014,.014,.26,'go')
        g.hop(s*w,0,.19,.012,.075,.012,'go')
    for i in range(40): x=-w-.06+i*(2*w+.12)/39; g.hop(x,0,z0+.012*(x/w)**2,.009,.05,.004,'go')
    for y in (-.028,.028):
        for i in range(24):
            f=lambda x:z0+.03+.115*(x/w)**2; x=-w+i*2*w/24; x2=x+2*w/24; g.them([(x,y-.0015,f(x)),(x2,y-.0015,f(x2)),(x2,y+.0015,f(x2)+.003),(x,y+.0015,f(x)+.003)],[(0,1,2,3)],'dong'); g.hop(x,y,z0,.0018,.0018,f(x)-z0,'dong')
    r.append(g.xong('cau',(*LANG,float(mat_dat(*(np.array([v]) for v in LANG+NS*.2))[0])),GS+math.pi/2)); return r
VILL=lang(); fz=float(mat_dat(*(np.array([v]) for v in LANG+NS*.24-TS*.18))[0])
LUA=obj('lua',*(lambda t:([(.016*math.cos(q),.016*math.sin(q),0) for q in t]+[(0,0,.05)],[(j,(j+1)%8,8) for j in range(8)]))(np.arange(8)*.785),emi('lua',(1,.32,.05),60)); LUA.location=(*(LANG+NS*.24-TS*.18),fz)
HERD=[dat_voi(*(LANG+TS*a+NS*b),GS+r,h,f'voi{k}') for k,(a,b,r,h) in enumerate(((.46,.17,.1,.15),(.68,.20,-.05,.13),(.86,.16,.05,.085)))]

_p=LANG-NS*2.2+TS*1.6; DLANG=den('dlang',(*_p,fz+2.3),(*(LANG+TS*.5+NS*.2),fz),1.3,0,(1,.80,.56))
