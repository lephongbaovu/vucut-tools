# thế giới QUY HOẠCH: địa hình + vệ tinh thật nhiều lớp, phủ màu phân vùng, tuyến, khu trung tâm quy hoạch
import re
_s=open('/root/phim/the.py').read()
exec(_s[:_s.index("# ---------- vật liệu")])
exec("M={}\n"+_s[_s.index("def la(n,c):"):_s.index("M['la']=")])
_c=_s[_s.index("def cay(n,kieu,m):"):_s.index("CAY=[")]; M['than']=pm('than',(.10,.06,.035),.8); exec(_c)
exec(_s[_s.index("def rai(n,pts"):_s.index("sat=cv2")])
_d=open('/root/phim/docu.py').read(); exec(_d[_d.index("class Gop:"):_d.index("# ---- voi")])
from shapely import points,distance
from shapely.geometry import box
ZF=float(__import__('os').environ.get('ZF','.8')); QH='/root/qh2/'; KM=3.4454; MT=1/3445.4          # 1 đơn vị = 3,4454 km
JT=json.load(open('/root/vucut/buondon/s3d/t3d_mot_358f8706/data.json'))['sb']['tam']; TT=np.array([JT[0],-JT[1]])
CK=np.array([J['ck'][0],-J['ck'][1]])
DUONG={k:muot(deu([(x,-z) for x,z in J[k]],.03),3) for k in ('q14','q29','d7','d6b','d6c','ct','bien')}
def cao2(x,y):
    x,y=np.asarray(x,np.float32),np.asarray(y,np.float32); q=(x>B0[0]+.02)&(x<B0[2]-.02)&(-y>B0[1]+.02)&(-y<B0[3]-.02); return np.where(q,cao(x,y),np.where((x>B1[0])&(x<B1[2])&(-y>B1[1])&(-y<B1[3]),smp(B1,E1,x,-y),smp(B2,E2,x,-y)))*ZF
P3=lambda p:float(cao2(np.array([p[0]]),np.array([p[1]]))[0])
# ---- ảnh phủ: trong/ngoài ranh, 4 vùng, viền vùng
nU=4096; nV=int(nU*(B0[3]-B0[1])/(B0[2]-B0[0])); uu=lambda x:(x-B0[0])/(B0[2]-B0[0])*nU; vv=lambda y:(-y-B0[1])/(B0[3]-B0[1])*nV
def vung_():
    q14=LineString(DUONG['q14']); q29=LineString(DUONG['q29']); R=PG
    v1=R.intersection(Point(TT[0]+.35,TT[1]-.2).buffer(2.0))                                   # trung tâm
    v2=R.intersection(q14.buffer(1.75).union(Point(*CK).buffer(4.3))).difference(v1)           # biên giới - cửa khẩu
    sg=LineString(SG); con=R.difference(v1).difference(v2)
    d7=LineString(DUONG['d7']); v4=con.intersection(sg.buffer(1.1).union(d7.buffer(1.5))); v3=con.difference(v4)
    lon=lambda g:max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g
    v=[lon(g.buffer(-.12).buffer(.24).buffer(-.12)) for g in (v1,v2,v3,v4)]; return v
VUNG=vung_(); print('vung',[round(v.area*KM**2) for v in VUNG])
def ve():
    ss=2; I=np.zeros((nV,nU),np.uint8); g=lambda P:np.c_[uu(P[:,0]),vv(P[:,1])]
    rg=np.zeros((nV,nU,3),np.float32); al=np.zeros((nV,nU),np.float32); C=[(.95,.23,.10),(.96,.62,.08),(.08,.55,.20),(.10,.45,.78)]
    ids=np.full((nV,nU),-1,np.int8)
    cv2.fillPoly(I,[g(np.array(PG.exterior.coords)).round().astype(np.int32)],255)
    for i in (2,3,1,0): cv2.fillPoly(ids,[g(np.array(VUNG[i].exterior.coords)).round().astype(np.int32)],i)
    from scipy import ndimage
    hole=(ids<0)&(I>0); idx=ndimage.distance_transform_edt(ids<0,return_distances=False,return_indices=True); ids=ids[idx[0],idx[1]]
    for i in range(4): rg[ids==i]=C[i]
    rg=cv2.GaussianBlur(rg,(0,0),1.2); e=np.zeros((nV,nU),np.uint8); e[:,1:]|=(ids[:,1:]!=ids[:,:-1]); e[1:]|=(ids[1:]!=ids[:-1]); e=cv2.dilate(e,np.ones((7,7),np.uint8)); ed=cv2.GaussianBlur((e&(I>0)).astype(np.float32),(0,0),1)
    cv2.imwrite(QH+'vung.png',(rg[...,::-1]*255).clip(0,255).astype(np.uint8)); m=cv2.GaussianBlur(I,(0,0),2); cv2.imwrite(QH+'mat.png',np.dstack([(ed*255).clip(0,255).astype(np.uint8),np.zeros_like(m),m])); np.save(QH+'ids.npy',ids)
import scipy
ve()
def node(nt,t,**k):
    n=nt.nodes.new(t)
    for a,v in k.items(): setattr(n,a,v)
    return n
def toan(nt,op,a,b=None,c=None):
    x=node(nt,'ShaderNodeMath',operation=op)
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): x.inputs[i].default_value=v
        else: nt.links.new(v,x.inputs[i])
    return x.outputs[0]
def tron(nt,f,a,b,kieu='MIX'):
    x=node(nt,'ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=kieu
    for i,v in ((0,f),(6,a),(7,b)):
        if isinstance(v,(int,float)): x.inputs[i].default_value=v
        elif isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
        else: nt.links.new(v,x.inputs[i])
    return x.outputs[2]
SANGCK=[]; PHU=[]     # (nút độ phủ, nút bán kính lan) của mọi vật liệu nền
def dat(n,img,trong):      # vật liệu mặt đất
    m,nt,b=mat(n); L=nt.links; t=node(nt,'ShaderNodeTexImage',image=bpy.data.images.load(img,check_existing=True),extension='EXTEND'); c=t.outputs[0]
    g=node(nt,'ShaderNodeNewGeometry'); sp=node(nt,'ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sp.inputs[0]); cb=node(nt,'ShaderNodeCombineXYZ')
    L.new(toan(nt,'DIVIDE',toan(nt,'SUBTRACT',sp.outputs[0],B0[0]),B0[2]-B0[0]),cb.inputs[0]); L.new(toan(nt,'SUBTRACT',1,toan(nt,'DIVIDE',toan(nt,'SUBTRACT',toan(nt,'MULTIPLY',sp.outputs[1],-1),B0[1]),B0[3]-B0[1])),cb.inputs[1])
    im=node(nt,'ShaderNodeTexImage',image=bpy.data.images.load(QH+'mat.png',check_existing=True),extension='CLIP'); im.image.colorspace_settings.name='Non-Color'; iv=node(nt,'ShaderNodeTexImage',image=bpy.data.images.load(QH+'vung.png',check_existing=True),extension='EXTEND')
    for q in (im,iv): L.new(cb.outputs[0],q.inputs[0])
    s=node(nt,'ShaderNodeSeparateColor'); L.new(im.outputs[0],s.inputs[0]); trg,vien=s.outputs[0],s.outputs[2]; gk=None
    ex=toan(nt,'SUBTRACT',sp.outputs[0],float(CK[0])); ey=toan(nt,'SUBTRACT',sp.outputs[1],float(CK[1])); gk=toan(nt,'MINIMUM',toan(nt,'MAXIMUM',toan(nt,'SUBTRACT',1.35,toan(nt,'SQRT',toan(nt,'ADD',toan(nt,'MULTIPLY',ex,ex),toan(nt,'MULTIPLY',ey,ey)))),0),1)
    sc=node(nt,'ShaderNodeSeparateColor'); L.new(c,sc.inputs[0]); nu=toan(nt,'MULTIPLY',toan(nt,'SUBTRACT',sc.outputs[1],toan(nt,'MULTIPLY',sc.outputs[0],1.06)),12.); nu=toan(nt,'MULTIPLY',toan(nt,'MINIMUM',toan(nt,'MAXIMUM',nu,0),1),toan(nt,'MULTIPLY',toan(nt,'GREATER_THAN',sc.outputs[2],.14),toan(nt,'MINIMUM',1,toan(nt,'MAXIMUM',0,toan(nt,'MULTIPLY',toan(nt,'SUBTRACT',sc.outputs[2],toan(nt,'MULTIPLY',sc.outputs[0],.74)),9.))))); cn=tron(nt,toan(nt,'MULTIPLY',nu,.62),c,(.05,.21,.22)) if trong==2 else c
    hs=node(nt,'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.95; hs.inputs['Value'].default_value=.80; L.new(cn,hs.inputs['Color']); xanh=tron(nt,1.0,hs.outputs[0],(.78,1.0,.66),'MULTIPLY')
    hn=node(nt,'ShaderNodeHueSaturation'); hn.inputs['Saturation'].default_value=.45; hn.inputs['Value'].default_value=.34; L.new(c,hn.inputs['Color']); ngoai=tron(nt,1.0,hn.outputs[0],(.80,.95,1.0),'MULTIPLY')
    op=node(nt,'ShaderNodeValue'); op.outputs[0].default_value=0; rd=node(nt,'ShaderNodeValue'); rd.outputs[0].default_value=99; PHU.append((op.outputs[0],rd.outputs[0]))
    dx=toan(nt,'SUBTRACT',sp.outputs[0],float(TT[0])); dy=toan(nt,'SUBTRACT',sp.outputs[1],float(TT[1])); r=toan(nt,'SQRT',toan(nt,'ADD',toan(nt,'MULTIPLY',dx,dx),toan(nt,'MULTIPLY',dy,dy))); lan=toan(nt,'MULTIPLY',toan(nt,'LESS_THAN',r,rd.outputs[0]),trg)
    bw=node(nt,'ShaderNodeRGBToBW'); L.new(xanh,bw.inputs[0]); lum=toan(nt,'ADD',toan(nt,'MULTIPLY',bw.outputs[0],2.6),.22); vc=node(nt,'ShaderNodeVectorMath',operation='SCALE'); L.new(iv.outputs[0],vc.inputs[0]); L.new(lum,vc.inputs['Scale'])
    tr=tron(nt,toan(nt,'MULTIPLY',lan,op.outputs[0]),xanh,vc.outputs[0]); tr=tron(nt,toan(nt,'MULTIPLY',toan(nt,'MULTIPLY',lan,vien),toan(nt,'MINIMUM',toan(nt,'MULTIPLY',op.outputs[0],1.6),1)),tr,(.95,.95,.92)); SK=node(nt,'ShaderNodeValue'); SK.outputs[0].default_value=0; SANGCK.append(SK.outputs[0]); sang=tron(nt,1.0,xanh,(1.25,1.2,1.1),'MULTIPLY'); L.new(tron(nt,trg,tron(nt,toan(nt,'MULTIPLY',gk,SK.outputs[0]),ngoai,sang),tr),b.inputs['Base Color']); L.new(toan(nt,'SUBTRACT',.9,toan(nt,'MULTIPLY',nu,.72)),b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.3; return m
Tn=(TT[0]+.14,TT[1]+.02)
px=lambda a,b_:np.array([Tn[0]-.46+a*.92/1400,Tn[1]+.46-b_*.92/1400])
NT=px(1195,905); GN=math.radians(14); NTP=Polygon([NT+np.array([math.cos(GN)*a-math.sin(GN)*b_,math.sin(GN)*a+math.cos(GN)*b_]) for a,b_ in ((-.068,-.042),(.068,-.042),(.068,.046),(-.068,.046))])
LG=px(92,560); CAM_=None
KHU=Polygon([px(*p) for p in ((668,402),(905,398),(1050,470),(1190,448),(1385,470),(1385,650),(1098,662),(890,690),(700,742),(612,612))])
def luoi(n,x0_,y0_,x1_,y1_,k,m,dz=0,uvb=None,bo=None):
    X,Y=np.meshgrid(np.linspace(x0_,x1_,k),np.linspace(y0_,y1_,k)); z=cao2(X,Y)+dz
    if bo is not None: z=np.where((X>bo[0])&(X<bo[2])&(Y>bo[1])&(Y<bo[3]),z-.02,z)
    if n=='g0': z=np.where((np.abs(X-Tn[0])<.36)&(np.abs(Y-Tn[1])<.36),z-.012,z)
    if n in('gt','gn'): z=np.where(contains_xy(KHU.buffer(-.012),X.ravel(),Y.ravel()).reshape(X.shape),z-.004,z)
    I=np.arange(k*k).reshape(k,k); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); u=uvb or (x0_,y0_,x1_,y1_); uv=np.c_[(X.ravel()-u[0])/(u[2]-u[0]),(Y.ravel()-u[1])/(u[3]-u[1])]; return obj(n,np.c_[X.ravel(),Y.ravel(),z.ravel()],F,m,True,uv)
D0_=D0; Tc=(TT[0]+.12,TT[1]+.05); Tn=(TT[0]+.14,TT[1]+.02)
b=B0; luoi('g0',b[0],-b[3],b[2],-b[1],700,dat('m0',QH+'bd0c.jpg',1))
def nen1():
    b=B1; k=500; X,Y=np.meshgrid(np.linspace(b[0],b[2],k),np.linspace(-b[3],-b[1],k)); z=cao2(X,Y); ins=(X>B0[0]+.15)&(X<B0[2]-.15)&(-Y>B0[1]+.15)&(-Y<B0[3]-.15); z=np.where(ins,z-.5,z-.004); I=np.arange(k*k).reshape(k,k); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); obj('g1',np.c_[X.ravel(),Y.ravel(),z.ravel()],F,dat('m1',D0_+'bd1.jpg',1),True,np.c_[np.tile(np.linspace(0,1,k),k),np.repeat(np.linspace(0,1,k),k)])
nen1()
b=B2; luoi('g2',b[0],-b[3],b[2],-b[1],160,dat('m2',D0_+'bd2.jpg',1),-.12,None,(B1[0]+.6,-B1[3]+.6,B1[2]-.6,-B1[1]-.6))
luoi('gt',Tc[0]-1.5,Tc[1]-1.5,Tc[0]+1.5,Tc[1]+1.5,260,dat('mt',QH+'tt17.jpg',2),.0012); luoi('gn',Tn[0]-.46,Tn[1]-.46,Tn[0]+.46,Tn[1]+.46,200,dat('mn',QH+'tt18.jpg',2),.0020); luoi('gc',CK[0]-1.2,CK[1]-1.2,CK[0]+1.2,CK[1]+1.2,220,dat('mc',QH+'ck16.jpg',1),.0012)
def hm(x,y): return cao2(x,y)+.0022
# ---- tuyến: dải phẳng nhiều làn, có vệt chạy
def day(n,P,w,mau_,vien_=(.95,.95,.92),dz=.012,manh=.75,muot_=21,nhay=1.1):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N_=np.c_[-T[:,1],T[:,0]]; z=cao2(P[:,0],P[:,1]); z2=cv2.GaussianBlur(z.astype(np.float32).reshape(-1,1),(1,muot_),0).ravel() if len(z)>muot_ else z; z=np.maximum(z,z2)+dz; k=len(P); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    V=np.vstack([np.c_[P+N_*w/2,z],np.c_[P-N_*w/2,z]]); uv=np.vstack([np.c_[d,np.zeros(k)],np.c_[d,np.ones(k)]]); m,nt,b=mat(n); L=nt.links; tc=node(nt,'ShaderNodeTexCoord'); s=node(nt,'ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'],s.inputs[0]); ph=node(nt,'ShaderNodeValue'); ph.outputs[0].default_value=1e3; tg=node(nt,'ShaderNodeValue'); tg.outputs[0].default_value=0; mo=node(nt,'ShaderNodeValue'); mo.outputs[0].default_value=1
    v=toan(nt,'ABSOLUTE',toan(nt,'SUBTRACT',s.outputs[1],.5)); loi=toan(nt,'LESS_THAN',v,.37); dd=toan(nt,'SUBTRACT',ph.outputs[0],s.outputs[0]); hien=toan(nt,'GREATER_THAN',dd,0); dau=toan(nt,'EXPONENT',toan(nt,'MULTIPLY',dd,-3.2)); chay=toan(nt,'POWER',toan(nt,'FRACT',toan(nt,'SUBTRACT',toan(nt,'MULTIPLY',s.outputs[0],.55),tg.outputs[0])),9.)
    c=tron(nt,loi,vien_,mau_); ems=node(nt,'ShaderNodeEmission'); L.new(c,ems.inputs[0]); L.new(toan(nt,'ADD',toan(nt,'ADD',manh,toan(nt,'MULTIPLY',dau,2.0)),toan(nt,'MULTIPLY',chay,nhay)),ems.inputs[1]); tp=node(nt,'ShaderNodeBsdfTransparent'); mx=node(nt,'ShaderNodeMixShader'); L.new(toan(nt,'MULTIPLY',hien,mo.outputs[0]),mx.inputs[0]); L.new(tp.outputs[0],mx.inputs[1]); L.new(ems.outputs[0],mx.inputs[2]); o_=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0]; L.new(mx.outputs[0],o_.inputs[0])
    o=obj(n,V,[(j,k+j,k+j+1,j+1) for j in range(k-1)],m,True,uv); o['L']=float(d[-1]); return o,ph.outputs[0],tg.outputs[0],mo.outputs[0]
# ---- khu trung tâm quy hoạch (đặt trên quỹ đất trống thật, phía đông khu dân cư)
px=lambda a,b_:np.array([Tn[0]-.46+a*.92/1400,Tn[1]+.46-b_*.92/1400])
KHU=Polygon([px(*p) for p in ((668,402),(905,398),(1050,470),(1190,448),(1385,470),(1385,650),(1098,662),(890,690),(700,742),(612,612))])
O=px(640,575); AX=(px(1380,560)-O); AX/=np.hypot(*AX); AY=np.array([-AX[1],AX[0]]); GX=math.atan2(AX[1],AX[0]); w_=lambda s,t:O+AX*s+AY*t
_A=[_s[_s.index("M['la']="):].split('\n')[0],_s[_s.index("M['la2']="):].split('\n')[0]]; [exec(q) for q in _A]
CAY=[cay('cay0',0,M['la2']),cay('cay1',0,M['la']),cay('cay2',0,M['la2']),cay('cay3',0,M['la'])]
def tuong(n,c,kinh=(.05,.09,.13),ti=.62,hf=3.6,wf=3.4):      # mặt đứng có cửa sổ theo tầng
    m,nt,b=mat(n); L=nt.links; tc=node(nt,'ShaderNodeTexCoord'); s=node(nt,'ShaderNodeSeparateXYZ'); r1=node(nt,'ShaderNodeVectorRotate',rotation_type='Z_AXIS'); r1.inputs['Angle'].default_value=-GX; L.new(tc.outputs['Object'],r1.inputs[0]); L.new(r1.outputs[0],s.inputs[0]); nn=node(nt,'ShaderNodeSeparateXYZ'); r2=node(nt,'ShaderNodeVectorRotate',rotation_type='Z_AXIS'); r2.inputs['Angle'].default_value=-GX; L.new(tc.outputs['Normal'],r2.inputs[0]); L.new(r2.outputs[0],nn.inputs[0]); nx=toan(nt,'GREATER_THAN',toan(nt,'ABSOLUTE',nn.outputs[0]),.5); u=toan(nt,'ADD',toan(nt,'MULTIPLY',nx,s.outputs[1]),toan(nt,'MULTIPLY',toan(nt,'SUBTRACT',1,nx),s.outputs[0]))
    fz=toan(nt,'FRACT',toan(nt,'DIVIDE',s.outputs[2],hf*MT)); fu=toan(nt,'FRACT',toan(nt,'DIVIDE',u,wf*MT)); w=toan(nt,'MULTIPLY',toan(nt,'MULTIPLY',toan(nt,'GREATER_THAN',fz,.28),toan(nt,'LESS_THAN',fz,.28+ti)),toan(nt,'GREATER_THAN',fu,.22)); w=toan(nt,'MULTIPLY',w,toan(nt,'LESS_THAN',toan(nt,'ABSOLUTE',nn.outputs[2]),.5))
    L.new(tron(nt,w,c,kinh),b.inputs['Base Color']); L.new(toan(nt,'SUBTRACT',.75,toan(nt,'MULTIPLY',w,.63)),b.inputs['Roughness']); return m
M['w1']=tuong('w1',(.80,.79,.75)); M['w2']=tuong('w2',(.74,.66,.54)); M['w3']=tuong('w3',(.62,.66,.70),(.06,.14,.20),.70,3.8,2.2); M['w4']=tuong('w4',(.80,.74,.60),ti=.5)
M['ngoi']=pm('ngoi',(.42,.10,.05),.7); M['ton']=pm('ton',(.20,.27,.34),.5); M['mai']=pm('mai',(.55,.55,.53),.8); M['nhua']=pm('nhua',(.055,.058,.062),.8); M['he']=pm('he',(.46,.44,.40),.85); M['co']=pm('co',(.085,.17,.035),.95); M['vach_']=pm('vach_',(.85,.85,.82),.7); M['nuoc']=pm('nuoc',(.015,.10,.13),.06); M['co_do']=pm('co_do',(.7,.02,.02),.5)
_p=lambda c:tuple(.5*a+.5*b for a,b in zip(c,(.50,.48,.44)))
SD={'dc':pm('sd_dc',_p((.80,.60,.12)),.9),'tm':pm('sd_tm',_p((.78,.13,.10)),.9),'hc':pm('sd_hc',_p((.18,.24,.68)),.9),'hh':pm('sd_hh',_p((.88,.33,.06)),.9),'cx':M['co'],'gd':pm('sd_gd',_p((.50,.20,.60)),.9)}      # màu sử dụng đất kiểu bản đồ quy hoạch
SANG={}
for k_,m_ in SD.items():
    if k_=='cx': continue
    b_=m_.node_tree.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value={'dc':(1,.70,.10,1),'tm':(1,.10,.06,1),'hc':(.10,.22,1,1),'hh':(1,.36,.04,1),'gd':(.6,.2,.9,1)}[k_]; b_.inputs['Emission Strength'].default_value=0; SANG[k_]=b_.inputs['Emission Strength']
def khu():
    bx,by=.034,.0235; rs=.0046; CAYP=[]; LO=[]; OPH=[]; g=Gop(); H0=float(hm(*[np.array([v]) for v in w_(.25,0)])[0]); hz=lambda p:float(hm(np.array([p[0]]),np.array([p[1]]))[0])
    R=Matrix.Rotation(GX,4,'Z'); tam_=lambda s,t:Matrix.Translation((*w_(s,t),hz(w_(s,t))))@R
    NN=[Gop() for _ in range(7)]
    for i in range(-1,14):
        N=NN[min(6,(i+1)//2)]
        for j in range(-6,6):
            s0,s1=i*bx+rs/2,(i+1)*bx-rs/2; off=.0065 if j>=0 else -.0065; t0,t1=j*by+rs/2+off,(j+1)*by-rs/2+off; c=w_((s0+s1)/2,(t0+t1)/2); cor=[w_(a,b_) for a,b_ in ((s0,t0),(s1,t0),(s1,t1),(s0,t1))]
            if not all(KHU.contains(Point(*q)) for q in cor): continue
            if j in(-1,0): k='hc' if i in(2,3) else ('cx' if i in (4,) else 'tm')
            elif j in (1,) and i in (2,3,4): k='cx'
            elif j in (-2,1): k='hh'
            elif (i,j) in ((6,2),(7,2),(8,-3)): k='gd'
            elif (i*7+j*3)%11==0: k='cx'
            else: k='dc'
            LO.append((k,i,j,c)); OPH.append([(s0,t0),(s1,t0),(s1,t1),(s0,t1)]); T=tam_((s0+s1)/2,(t0+t1)/2); W,D=s1-s0,t1-t0; z=.0008
            g.hop(0,0,z,W,D,.0003,'he',T); g.hop(0,0,z+.0003,W-.0016,D-.0016,.0001,SD[k],T); zt=z+.0004
            for q in np.arange(-W/2+.0015,W/2,.0036):
                for e in (-1,1): CAYP.append((*(T@Vector((q,e*(D/2-.0005),zt)))[:],RNG.uniform(6,9)))
            if k in('dc',):
                for e in (-1,1):
                    x=-W/2+.0016
                    while x<W/2-.0030:
                        w=RNG.uniform(5.5,9)*MT*1.15; d=RNG.uniform(13,17)*MT; h=RNG.integers(2,5)*3.6*MT; mt=RNG.choice(['w1','w2','w4']); yc=e*(D/2-.0012-d/2-.0008); N.hop(x+w/2,yc,zt,w*.97,d,h,mt,T)
                        if RNG.uniform()<.55: r=h+zt; N.them([(x,yc-d/2,r),(x+w*.97,yc-d/2,r),(x+w*.97,yc+d/2,r),(x,yc+d/2,r),(x,yc,r+.0009),(x+w*.97,yc,r+.0009)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],str(RNG.choice(['ngoi','ngoi','ton'])),T)
                        else: N.hop(x+w/2,yc,zt+h,w*.97,d,.0003,'mai',T); N.hop(x+w/2,yc+d*.2,zt+h,w*.5,d*.3,.0009,'w1',T)
                        x+=w
            if k in('tm','hh'):
                n=2 if k=='tm' else 3
                N.hop(0,0,zt,W*.80,D*.66,2*4.2*MT,'w3',T); 
                for q in range(n):
                    h=RNG.integers(*((6,12) if k=='tm' else (4,8)))*3.8*MT; xx=(q-(n-1)/2)*W*.80/n; a_=W*.80/n*.78; b1=D*.46; N.hop(xx,0,zt+8.4*MT,a_,b1,h,'w3' if k=='tm' else 'w1',T); N.hop(xx,0,zt+8.4*MT+h,a_*1.02,b1*1.02,.0004,'mai',T); N.hop(xx,0,zt+8.4*MT+h,a_*.4,b1*.4,.0011,'mai',T)
            if k=='gd':
                for a_,b1,x,y in ((W*.7,.0042,0,D*.26),(.0042,D*.5,-W*.33,0),(.0042,D*.5,W*.33,0)): N.hop(x,y,zt,a_,b1,4*3.6*MT,'w4',T); N.hop(x,y,zt+4*3.6*MT,a_,b1,.0004,'ngoi',T)
            if k=='cx':
                for _ in range(46): CAYP.append((*(T@Vector((RNG.uniform(-W*.46,W*.46),RNG.uniform(-D*.45,D*.45),zt)))[:],RNG.uniform(6,11)))
                if (i+j)%2==0: a_=np.arange(20)*2*math.pi/20; g.them([(W*.27*math.cos(q)*(1+.15*math.sin(3*q)),D*.27*math.sin(q),zt+.0003) for q in a_],[tuple(range(20))],'nuoc',T)
    from shapely.ops import unary_union
    U=unary_union([Polygon([w_(c_[0],c_[1]) for c_ in q]) for q in OPH]).buffer(.0105,join_style=2).buffer(-.0105+rs*.95,join_style=2); U=max(U.geoms,key=lambda q:q.area) if hasattr(U,'geoms') else U; globals()['KHU2']=U
    vien=U.buffer(.006)
    def phu(P,dz,mt,st=.008):
        R_=deu(np.array(P.exterior.coords)[:-1],st,True); X,Y=np.meshgrid(np.arange(P.bounds[0],P.bounds[2],st),np.arange(P.bounds[1],P.bounds[3],st)); k=contains_xy(P.buffer(-st*.4),X.ravel(),Y.ravel()); A=np.vstack([R_,np.c_[X.ravel()[k],Y.ravel()[k]]]); n=len(R_); v_,_,f_,*_=geometry.delaunay_2d_cdt([Vector(p) for p in A],[(j,(j+1)%n) for j in range(n)],[list(range(n))],1,1e-7); v_=np.array([tuple(p) for p in v_]); g.them(np.c_[v_,hm(v_[:,0],v_[:,1])+dz],[tuple(q) for q in f_],mt)
    phu(vien,.0003,'co'); phu(U,.0006,'nhua')
    for e in deu(np.array(vien.buffer(-.003).exterior.coords),.0032): CAYP.append((*e,hz(e)+.0004,RNG.uniform(7,11)))
    for P_,w in ((np.array([w_(.0,0),px(540,590),px(458,592)]),.0052),(np.array([w_(.43,0),px(1400,545)]),.0052)):
        P_=muot(deu(P_,.004),3); T_=np.gradient(P_,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]; N2=np.c_[-T_[:,1],T_[:,0]]; z2=hm(P_[:,0],P_[:,1])+.0005; k=len(P_); g.them(np.vstack([np.c_[P_+N2*w/2,z2],np.c_[P_-N2*w/2,z2]]),[(q,k+q,k+q+1,q+1) for q in range(k-1)],'nhua')
    # khu hành chính: trụ sở + quảng trường trước đại lộ
    N=NN[2]
    T=tam_(3.0*bx,0.0065+by*.62); z=.0013; F=3.9*MT
    for x,w,d,h in ((0,.0130,.0052,6),(-.0112,.0092,.0046,4),(.0112,.0092,.0046,4)): N.hop(x,0,z,w,d,h*F,'w1',T); N.hop(x,0,z+h*F,w*1.05,d*1.12,.0006,'mai',T)
    for q in range(9): N.tru(-.0052+q*.0013,-.0033,z,.00022,5*F,'mai',8,None,T)
    N.hop(0,-.0032,z+5*F,.0125,.0018,.0009,'mai',T); N.tru(0,-.0075,z,.00012,.0075,'mai',6,None,T); N.hop(.0011,-.0075,z+.0058,.0022,.00008,.0015,'co_do',T); g.hop(0,-.0070,.00125,.030,.0075,.0001,'he',T)
    # đại lộ: vạch, dải phân cách cây
    for q in np.arange(-.02,.46,.0042):
        if not KHU.contains(Point(*w_(q,0))): continue
        T=tam_(q,0)
        for y in (-.0048,-.0026,.0026,.0048): g.hop(0,y,.0007,.0018,.00016,.00005,'vach_',T)
        g.hop(0,0,.0007,.0042,.0016,.0002,M['co'],T); CAYP.append((*(T@Vector((0,0,.0009)))[:],RNG.uniform(6,8)))
    a=g.xong('khu_nen'); b1=[q.xong(f'khu_nha{k}') for k,q in enumerate(NN) if q.v]; return LO,CAYP,[a]+b1
LO,CAYP,KHO=khu()
def rungthat():      # cây rải theo màu xanh thật trên ảnh vệ tinh
    im=cv2.cvtColor(cv2.resize(cv2.imread(QH+'tt17.jpg'),(1500,1500),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).astype(np.float32); n=int(__import__('os').environ.get('NC2',420000)); r=.85*RNG.uniform(size=n)**.75; a=RNG.uniform(0,6.283,n); x=Tn[0]+.05+r*np.cos(a); y=Tn[1]+r*np.sin(a); u=((x-Tc[0]+1.5)/3*1499).astype(int); v=((Tc[1]+1.5-y)/3*1499).astype(int); k=(u>=0)&(u<1500)&(v>=0)&(v<1500); x,y,u,v=x[k],y[k],u[k],v[k]; c=im[v,u]; g=c[:,1]-(c[:,0]+c[:,2])/2; L_=c.mean(1)
    k=(L_<105)&(g>-2+RNG.normal(0,5,len(g)))&~contains_xy(KHU.buffer(.004),x,y)&~contains_xy(NTP,x,y)&(np.hypot(x-LG[0],y-LG[1])>.026)&(c[:,2]<c[:,1]*1.02); x,y=x[k],y[k]; print('cay that',len(x)); return np.c_[x,y,hm(x,y)-.0003,RNG.uniform(6,12,len(x))]
def rungck():
    im=cv2.cvtColor(cv2.resize(cv2.imread(QH+'ck16.jpg'),(1600,1600),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).astype(np.float32); n=260000; r=.75*RNG.uniform(size=n)**.7; a=RNG.uniform(0,6.283,n); x=CK[0]+r*np.cos(a); y=CK[1]+r*np.sin(a); c=im[((CK[1]+1.2-y)/2.4*1599).astype(int),((x-CK[0]+1.2)/2.4*1599).astype(int)]; L_=c.mean(1); nl=np.percentile(L_,42); k=(L_<nl+RNG.normal(0,10,n)); dx,dy=x-CK[0],y-CK[1]; u=dx*math.cos(GOC)+dy*math.sin(GOC); v=-dx*math.sin(GOC)+dy*math.cos(GOC); k&=~((np.abs(u)<.075)&(np.abs(v)<.040)); k&=distance(points(np.c_[x,y]),LineString(DUONG['q29']))>.006; x,y=x[k],y[k]; print('cay ck',len(x)); return np.c_[x,y,cao2(x,y)+.001,RNG.uniform(6,11,len(x))]
_q=DUONG['q29']; _j=int(np.argmin(np.hypot(_q[:,0]-CK[0],_q[:,1]-CK[1]))); _v=(_q[min(_j+6,len(_q)-1)]-_q[max(_j-1,0)]); _v=_v if math.dist(_q[min(_j+6,len(_q)-1)],CK)>math.dist(_q[max(_j-6,0)],CK) else -_v; GOC=math.atan2(_v[1],_v[0])
CANH=__import__('os').environ.get('CANH','tt,ck'); Q=np.vstack([np.array(CAYP)]+([rungthat()] if 'tt' in CANH else [])+([rungck()] if 'ck' in CANH else [])); lo=RNG.integers(0,4,len(Q))
for j,c in enumerate(CAY): con=bpy.data.objects.new(f'kc{j}',c.data); COL.objects.link(con); rai(f'kr{j}',Q[lo==j,:3],Q[lo==j,3]*MT*1.15,None or con,None); c.hide_render=True; c.location=(0,0,-60)
# ---- ranh vàng + trời + nắng + máy quay
RR=muot(deu(RING,.03,True),2,True); RC=np.vstack([RR,RR[:1]])
S=bpy.context.scene; sl=bpy.data.lights.new('nang','SUN'); sl.energy=4.2; sl.angle=.012; sl.color=(1,.90,.76); NANG_=bpy.data.objects.new('nang',sl); COL.objects.link(NANG_); NANG_.rotation_euler=(math.radians(52),0,math.radians(-38))
w=S.world or bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); tc=node(nt,'ShaderNodeTexCoord'); sp=node(nt,'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); r=node(nt,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.62,.70,.78,1); e[1].position=.45; e[1].color=(.10,.24,.52,1); nt.links.new(sp.outputs[2],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
exec(_s[_s.index("CAM=bpy.data"):]); CAM.data.clip_start=.0005; CAM.data.clip_end=400
def nhin(t,d,az,el,lens=40,f=99,sh=0):
    a,e=math.radians(az),math.radians(el); t=Vector(t); E=t+Vector((d*math.sin(a)*math.cos(e),-d*math.cos(a)*math.cos(e),d*math.sin(e))); may(E,t,lens,f); CAM.data.shift_y=sh; CAM.data.dof.use_dof=f<90; return E
