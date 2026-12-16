import sys,os,time
from docu import *
from docu import _t
from scipy.interpolate import PchipInterpolator
from shapely import contains_xy
SHOT={'A':(0,5.45,15),'B':(10.5,20.4,10),'D':(21.8,36.65,10),'G':(36.65,44.3,10),'H':(46.3,50.91,12),'I':(53.85,66.65,10),'C':(69.15,74.12,6)}
TEN=sys.argv[1]; T0,T1,K=SHOT[TEN]; K=float(os.environ.get('K',K))
F=lambda t:(t-T0)*K+10      # giây → số khung Blender
N0,N1=10,int(math.ceil(F(T1)))
def sm(t,a,b): x=min(1,max(0,(t-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
def bat(t,a,d=.5): x=(t-a)/d; return 0 if x<=0 else 1-math.exp(-5.5*x)*math.cos(7*x)      # nảy
TS_=[(n-10)/K+T0 for n in range(N0-1,N1+2)]
def key(o,path,fn,idx=-1):
    for n,t in zip(range(N0-1,N1+2),TS_):
        v=fn(t)
        if idx>=0: getattr(o,path)[idx]=v
        else: setattr(o,path,v)
        o.keyframe_insert(path,index=idx,frame=n)
def z_(p): return float(h_(np.array([p[0]]),np.array([p[1]]))[0])
if TEN not in 'D': [n for n in M['cua'].node_tree.nodes if n.type=='EMISSION'][0].inputs[1].default_value=2
# ---- ống phát sáng có vệt chạy
def ong(n,P3,r,kieu,mau_,nen_=(.16,.08,.02),manh=14,duoi=.8,parent=None,cs=8):
    P3=np.asarray(P3,float); T=np.gradient(P3,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.cross(T,[0,0,1.]); U/=np.linalg.norm(U,axis=1)[:,None]+1e-9; W=np.cross(U,T); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P3,axis=0),axis=1))]; L_=d[-1]
    q=np.arange(cs)*2*math.pi/cs; V=(P3[:,None]+r*(np.cos(q)[None,:,None]*U[:,None]+np.sin(q)[None,:,None]*W[:,None])).reshape(-1,3); k=len(P3); F_=[(a*cs+j,(a+1)*cs+j,(a+1)*cs+(j+1)%cs,a*cs+(j+1)%cs) for a in range(k-1) for j in range(cs)]; uv=np.c_[np.repeat(d/L_,cs),np.zeros(k*cs)]
    m,nt,b=mat(n); N=nt.nodes; LL=nt.links; b.inputs['Base Color'].default_value=(*nen_,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.35; b.inputs['Emission Color'].default_value=(*mau_,1)
    u=N.new('ShaderNodeSeparateXYZ'); tc=N.new('ShaderNodeTexCoord'); LL.new(tc.outputs['UV'],u.inputs[0]); ph=N.new('ShaderNodeValue'); ph.outputs[0].default_value=-1
    def ma(op,a,b_=None):
        x=N.new('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: LL.new(v,x.inputs[i])
        return x.outputs[0]
    dd=ma('SUBTRACT',ph.outputs[0],u.outputs[0])
    if kieu=='vong': dd=ma('FRACT',dd); s=ma('ADD',ma('MULTIPLY',ma('EXPONENT',ma('MULTIPLY',dd,-L_/(duoi*3))),manh*.55),ma('MULTIPLY',ma('EXPONENT',ma('MULTIPLY',dd,-L_/(duoi*.5))),manh*2.2))
    else: s=ma('MULTIPLY',ma('GREATER_THAN',dd,0),ma('ADD',ma('MULTIPLY',ma('EXPONENT',ma('MULTIPLY',dd,-L_/duoi)),manh*2.2),manh*.42))
    LL.new(s,b.inputs['Emission Strength']); o=obj(n,V,F_,m,True,uv,parent); o['L']=L_; return o,ph.outputs[0]
def kp(sk,fn):
    nt=sk.id_data
    for n,t in zip(range(N0-1,N1+2),TS_): sk.default_value=fn(t); sk.keyframe_insert('default_value',frame=n)
def len_(P,dz,muot_=15):
    z=h_(P[:,0],P[:,1]); z=cv2.GaussianBlur(z.astype(np.float32).reshape(-1,1),(1,muot_),0).ravel() if len(z)>muot_ else z; return np.c_[P,np.maximum(z,h_(P[:,0],P[:,1])-.02)+dz]
RC=np.vstack([RR,RR[:1]]); VB_,VP=ong('vechay',len_(RC,.028,5),.024,'vong',(1,.56,.13),(.83,.52,.17),4.5,1.7); VB_.parent=None
kp(VP,lambda t:(t-T0)/4.6+{'A':.47}.get(TEN,.1)+1)
# ---- máy quay: (t, tâm xyz, xa, az, el, ống kính, khẩu độ, dời khung)
def quay(ks):
    t=[k[0] for k in ks]; A=np.array([[*k[1],math.log(k[2]),*k[3:]] for k in ks],float); f=PchipInterpolator(t,A) if len(ks)>2 else None
    def g(x): v=f(min(max(x,t[0]),t[-1])); return v
    return g
def cam_(v):
    tx,ty,tz,ld,az,el,ln,fs,sh=v; d=math.exp(ld); a,e=math.radians(az),math.radians(el); T=Vector((tx,ty,tz)); E=T+Vector((d*math.sin(a)*math.cos(e),-d*math.cos(a)*math.cos(e),d*math.sin(e))); return E,T,d
def mat_cam(v): E,T,d=cam_(v); return Matrix.Translation(E)@(T-E).to_track_quat('-Z','Y').to_matrix().to_4x4(),d
def tia(v,u,w,zp):      # điểm trên mặt z=zp ứng với (u,w) trên khung (0..1, gốc trên trái)
    M_,d=mat_cam(v); h=36/v[6]; x=(u-.5)*h*9/16; y=(.5-w)*h+v[8]*h; D=(M_.to_3x3()@Vector((x,y,-1))); E=M_.translation; return E+D*((zp-E.z)/D.z),-((zp-E.z)/D.z)
def chieu(v,p):
    M_,d=mat_cam(v); q=M_.inverted()@Vector(p); h=36/v[6]; return (.5+q.x/-q.z/(h*9/16), .5-(q.y/-q.z-v[8]*h)/h, -q.z)
def dung_chu(n,t,v,u,w,rong,zp,m='dong',f=None,day=.22,nghieng=0):   # chữ đúc đứng trên nền, vừa khung máy quay v
    P,_=tia(v,u,w,zp); o=chu(n,t,1,M[m],day,.022,f); bpy.context.view_layer.update(); dep=chieu(v,P)[2]; W=rong*dep*36/v[6]*9/16; k=W/o.dimensions.x; o.scale=(k,k,k); o.location=P; o.rotation_euler=(math.pi/2-math.radians(nghieng),0,math.radians(v[4])); return o,k,P
def moc(o,ta,tb=None,kieu='moc'):     # chữ trồi lên khỏi nền / lặn xuống
    P=o.location.copy(); H=o.dimensions.y*1.06 if o.dimensions.y>.01 else 1
    key(o,'location',lambda t:P.z-H*1.4*(1-min(1.04,bat(t,ta,.75)))-(H*1.6*sm(t,tb,tb+.45) if tb else 0),2); key(o,'hide_render',lambda t:t<ta-.02 or (tb is not None and t>tb+.5))
def vung_cua(p): return next((i for i,P in enumerate(MANH) if P.contains(Point(p[0],p[1]))),0)
def gan(o,p): o.parent=VUNG[vung_cua(p)]
for o in CITY: gan(o,TT)
gan(FARM,NONG); [gan(o,LANG) for o in VILL+HERD+[LUA]]
def anh(ks):           # ánh sáng theo giờ: t:(key, màu key, rim, fill, trời)
    t=[k[0] for k in ks]; A=np.array([[k[1],*k[2],k[3],k[4],k[5]] for k in ks]); f=lambda x:[np.interp(x,t,A[:,i]) for i in range(A.shape[1])]
    key(KEY.data,'energy',lambda x:9500*f(x)[0]); [key(KEY.data,'color',lambda x,i=i:f(x)[1+i],i) for i in range(3)]; key(RIM.data,'energy',lambda x:2600*f(x)[4]); key(FILL.data,'energy',lambda x:1700*f(x)[5])
    for n,x in zip(range(N0-1,N1+2),TS_): bg.inputs[1].default_value=f(x)[6]; bg.inputs[1].keyframe_insert('default_value',frame=n)
VG,TR,HH=(1,.70,.40),(1,.90,.76),(1,.52,.22)
M['cua'].node_tree.nodes[0]  # cửa sổ sáng
def cua_(fn): s=[n for n in M['cua'].node_tree.nodes if n.type=='EMISSION'][0].inputs[1]; kp(s,fn)
if TEN in 'AI': DLANG.data.energy=55
LAB=[]                 # nhãn 2D bám điểm 3D: (chữ, kiểu, điểm, t vào, t ra, cao)
# =================== CÁC CÚ MÁY ===================
TB=TT+np.array([.1,0]); zT=z_(TT)
def xechay(tf):        # xe qua cửa khẩu
    for k,x in enumerate(XE):
        d=1 if k%2 else -1; y=-.16*d
        key(x,'location',lambda t:ttn(0,0)[0]+(((k*.41+d*(t-T0)*.17+5)%3.3)-1.65)*math.cos(GOC)-y*math.sin(GOC),0)
        key(x,'location',lambda t:ttn(0,0)[1]+(((k*.41+d*(t-T0)*.17+5)%3.3)-1.65)*math.sin(GOC)+y*math.cos(GOC),1)
        x.location.z=CKZ+.031; x.rotation_euler=(0,0,GOC+(0 if d>0 else math.pi))
        key(x,'location',lambda t:CKZ+.031,2)
gA=math.degrees(GOC); gS=math.degrees(GS); H0=HERD[0].location.copy(); H1=HERD[1].location.copy()
if TEN in 'AB' or TEN=='D':
    [setattr(x,'hide_render',True) for x in XE]
TRT=(-.55,-.2,0)
if TEN=='A':
    hero=(1.95,TRT,36,66,33,50,9,-.02); vh=np.array([*hero[1],math.log(36),*hero[3:]],float)
    ch,k,P=dung_chu('BD','BUÔN ĐÔN',vh,.5,.735,.80,-NANG+.0,nghieng=20)
    P.z=z_(P)-.02; ch.location=P; az=66; Hc=k*.75
    S1=LANG-TS*2.2; H_=H0.lerp(H1,.5)
    C=quay([(0,(P.x,P.y,P.z+Hc*.52),24,60,11,50,1.6,.0),(.5,(P.x,P.y,P.z+Hc*.6),25,62,13,50,1.8,0),(1.75,(TRT[0],TRT[1],0),35,66,32,50,9,-.02),(2.15,(TRT[0],TRT[1],0),35.5,67,33,50,9,-.02),(2.95,(H_.x,H_.y,H_.z+.10),1.30,gS+20,24,50,1.6,-.10),(3.75,(H_.x+TS[0]*.06,H_.y+TS[1]*.06,H_.z+.07),1.02,gS+42,19,50,1.5,-.10),(4.45,(*(LANG-TS*.1),fz+.05),2.3,gS+62,20,50,1.6,-.10),(5.5,(*(LANG-TS*1.0),fz),3.1,gS+80,26,45,2,-.10)])
    key(TRUOC.data,'energy',lambda t:900+1500*sm(t,.9,1.9))
    anh([(0,.55,VG,1.6,.35,.6),(1.6,1.05,VG,1,.9,1),(2.3,1.05,VG,1,1,1),(3,1.0,(1,.78,.5),1.2,1.1,1),(5.5,1.0,(1,.78,.5),1.2,1.1,1)])
if TEN=='B':
    w=np.array([*TRT,math.log(36),66,38,50,9,-.07],float); p14=np.array([-2.6,-.9])
    v1=np.array([*p14,z_(p14)+.35,math.log(6.2),58,12,50,2,-.10],float)
    ng,k1,P1=dung_chu('n14','14.12',v1,.5,.52,.66,z_(p14)+.02); moc(ng,10.85,12.62)
    v2=np.array([*p14,z_(p14)+.5,math.log(8.6),66,17,50,2,-.10],float)
    n5,k2,P2=dung_chu('n50','2050',v2,.5,.435,.80,z_(p14)+.05); moc(n5,12.95,15.0)
    ha,k3,P3=dung_chu('ha','111.733',w,.43,.215,.60,-NANG,nghieng=14); P3.z=-NANG-.1; ha.location=P3; hu,k4,P4=dung_chu('hau','ha',w,.835,.215,.14,-NANG,f=FB,nghieng=14); hu.location.z=P3.z; hu.scale=(k3*.62,)*3
    km,k5,P5=dung_chu('km','1.117',w,.375,.215,.44,-NANG,nghieng=14); km.location.z=P3.z; ku,k6,P6=dung_chu('kmu','km²',w,.755,.215,.17,-NANG,f=FB,nghieng=14); ku.location.z=P3.z; ku.scale=(k5*.62,)*3
    moc(ha,15.55,18.15); moc(hu,15.75,18.15); moc(km,18.4); moc(ku,18.5)
    for v in VUNG: key(v,'location',lambda t:1.0*sm(t,14.9,16.2)+.04*math.sin(t*1.2)*sm(t,16,17),2)
    for o in (VB_,): key(o,'location',lambda t:1.0*sm(t,14.9,16.2)+.04*math.sin(t*1.2)*sm(t,16,17),2)
    C=quay([(10.4,(*p14,z_(p14)+.35),5.4,44,9,50,1.6,-.10),(12.4,(*p14,z_(p14)+.35),6.4,57,12,50,2,-.10),(13.0,(*p14,z_(p14)+.42),7.2,61,14,50,2.2,-.10),(14.2,(*p14,z_(p14)+.5),8.8,66,17,50,2.6,-.10),(15.6,TRT,34,66,36,50,9,-.07),(18.2,TRT,36,70,38,50,9,-.07),(20.5,TRT,36.5,74,39,50,9,-.07)])
    for o in (ha,hu,km,ku): pass
    anh([(10.4,.9,VG,1.3,.8,1),(12.9,.9,VG,1.3,.8,1),(13.2,1.4,TR,1.5,1.1,1),(14.5,1.1,TR,1,1.1,1),(20.5,1.05,TR,1.1,1.1,1)])
if TEN=='D':
    w=np.array([*TRT,math.log(37),66,42,50,9,-.07],float)
    a3=np.array([.3,-1.2]); a5=np.array([-4.3,.3]); v3=np.array([*a3,z_(a3)+.4,math.log(6),70,13,50,2,-.10],float); v5=np.array([*a5,z_(a5)+.5,math.log(7),62,15,50,2,-.10],float)
    o3,_,_=dung_chu('n30','2030',v3,.47,.50,.74,z_(a3)+.02); moc(o3,22.05,24.6); o5,_,_=dung_chu('n50','2050',v5,.5,.47,.84,z_(a5)+.02); moc(o5,23.55,25.2)
    LIFT=[.15,1.7,.75,1.2]
    for i,v in enumerate(VUNG): key(v,'location',lambda t,i=i:LIFT[i]*min(1.05,bat(t,28.0+i*.14,.7))*(1-sm(t,29.75,30.5)),2)
    key(VB_,'hide_render',lambda t:27.9<t<30.6)
    MV=[(1,.62,.18),(.25,1,.55),(.25,.62,1),(1,.36,.16)]
    for i,P in enumerate(MANH):
        c=muot(deu(P.exterior.coords,.04,True),2,True); c=np.vstack([c,c[:1]]); o,ph=ong(f'vien{i}',len_(c,.03,5),.034,'tuyen',MV[i],(.5,.3,.1),1.2,2.,VUNG[i]); kp(ph,lambda t,i=i:1.05*sm(t,27.95+i*.14,28.7+i*.14) if t<30 else 1.05); key(o,'hide_render',lambda t:not 27.95<t<30.35)
    for k,(e,hh) in enumerate((((-6.4,3.0),2.2),((.6,4.2),1.9),((-5.6,-2.4),1.7))):     # 3 trục
        q=np.linspace(0,1,70)[:,None]; A=np.array(TT); B_=np.array(e); n_=np.array([-(B_-A)[1],(B_-A)[0]]); P=A+(B_-A)*q+n_*.10*np.sin(q*math.pi)*(1 if k else -1); zz=zT+.1+(z_(B_)-zT)*q[:,0]+hh*np.sin(q[:,0]*math.pi)**.9; o,ph=ong(f'truc{k}',np.c_[P,zz],.060,'tuyen',(1,.46,.08),(.83,.52,.17),2.0,2.2); kp(ph,lambda t,k=k:1.05*sm(t,27.12+k*.16,27.85+k*.16)); key(o,'hide_render',lambda t:not 27.1<t<30.1); key(o,'scale',lambda t:max(.001,1-sm(t,29.7,30.05)),2)
    bm=obj('cot',*(lambda q:(np.vstack([np.c_[.07*np.cos(q),.07*np.sin(q),0*q],np.c_[.02*np.cos(q),.02*np.sin(q),0*q+7]]),[(j,(j+1)%16,16+(j+1)%16,16+j) for j in range(16)]))(np.arange(16)*math.pi/8),emi('cotsang',(1,.50,.12),3)); bm.location=(*TT,zT); key(bm,'scale',lambda t:max(.001,sm(t,26.5,26.9)*(1-sm(t,29.6,30.1))),2); key(bm,'hide_render',lambda t:not 26.5<t<30.1)
    n=0; M['ghim_s']=emi('ghim_s',(1,.42,.05),1.5)
    while n<15:           # điểm động lực
        p=np.array([RNG.uniform(x0,x1),RNG.uniform(y0,y1)])
        if not PG.buffer(-.5).contains(Point(*p)) or any(math.dist(p,q)<1.5 for q in [l['p'] for l in LAB if isinstance(l,dict)]): continue
        LAB.append({'p':p}); g=Gop(); g.tru(0,0,0,.02,.95,'dong',8); g.tru(0,0,.70,.02,.16,'ghim_s',18,.17); g.tru(0,0,.86,.17,.16,'ghim_s',18,.02); g.tru(0,0,.0,.26,.02,'ghim_s',24); o=g.xong(f'ghim{n}',(*p,z_(p)+.08)); o.parent=VUNG[vung_cua(p)]; z0=z_(p)+.08; key(o,'location',lambda t,n=n,z0=z0:z0+5*(1-sm(t,28.72+n*.018,29.02+n*.018)),2); key(o,'hide_render',lambda t,n=n:not 28.7+n*.018<t<30.3); n+=1
    LAB=[]
    for o,t in zip(CITY[:3],(34.80,35.36,35.90)): key(o,'scale',lambda t_,t=t:.22+.78*min(1.06,bat(t_,t-.1,.6)) ,2)
    RV=SG[int(len(SG)*.22)]
    C=quay([(21.7,(*a3,z_(a3)+.4),5.6,78,11,50,1.8,-.10),(22.7,(*a3,z_(a3)+.42),6.4,71,13,50,2,-.10),(23.6,(*((a3+a5)/2),z_(a3)+.9),8.6,66,20,50,3,-.10),(24.15,(*a5,z_(a5)+.5),7.2,62,15,50,2.2,-.10),(24.6,(*a5,z_(a5)+.5),7.4,61,16,50,2.4,-.10),(26.2,TRT,31,62,39,50,9,-.07),(28.0,TRT,31.5,68,37,50,9,-.07),(29.6,TRT,32,76,31,50,9,-.07),(31.0,(*RV,z_(RV)),5.0,68,27,50,2.4,-.10),(31.9,(*(RV*.7+TT*.3),z_(RV)),4.4,66,26,50,2.2,-.10),(33.3,(*TB,zT+.12),3.4,52,24,50,1.8,-.11),(36.7,(*TB,zT+.12),2.75,22,19,50,1.6,-.11)])
    anh([(21.7,.9,TR,1.2,1,1),(24.8,.9,TR,1.2,1,1),(26.2,.50,VG,1.3,.7,.9),(29.8,.50,VG,1.3,.7,.9),(31,1.0,(1,.78,.5),1.2,1.1,1),(33,.85,(1,.76,.48),1.2,.8,1),(36.7,.62,HH,1.4,.55,.9)]); cua_(lambda t:1.2+1.9*sm(t,34,36.5))
    LAB=[('HÀNH CHÍNH','the',(*CITY[0].location.xy,zT+.17),35.0,36.65),('KINH TẾ','the',(*CITY[1].location.xy,zT+.60),35.5,36.65),('DỊCH VỤ','the',(*CITY[2].location.xy,zT+.14),36.02,36.65)]
DR={}
def tuyen(ten,ta,tb,r=.036,mau_=(1,.22,.03),manh=3.6,dao=False,cat_=None):
    P=DUONG[ten]; P=P[::-1] if dao else P
    if cat_ is not None: P=P[np.hypot(P[:,0]-cat_[0],P[:,1]-cat_[1])<cat_[2]]
    if TEN=='H': P=P[np.hypot(P[:,0]-CK[0],P[:,1]-CK[1])>1.72]; i_=np.flatnonzero(np.hypot(*np.diff(P,axis=0).T)>.4); P=P[:i_[0]+1] if len(i_) and i_[0]>len(P)//2 else (P[i_[0]+1:] if len(i_) else P)
    o,ph=ong('t_'+ten,len_(P,'.06' and .06,9),r,'tuyen',mau_,(.35,.2,.07),manh,2.4); kp(ph,lambda t:-.01+1.03*sm(t,ta,tb)); return P
def diem(P,fr): p=P[int(fr*(len(P)-1))]; return (float(p[0]),float(p[1]),z_(p)+.06)
def bien_(n=.012):
    P=DUONG['bien']; k=(np.abs(P[:,0])<20)&(np.abs(P[:,1])<16); P=P[k]; g=Gop()
    for a in range(0,len(P)-6,9):
        p=len_(P[a:a+6],.05,3); c=p.mean(0); d=p[-1]-p[0]; g.hop(0,0,0,.22,.05,.03,'trang',Matrix.Translation(c)@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z'))
    g.xong('biengioi')
gan_=lambda P,x,y:int(np.argmin(np.hypot(P[:,0]-x,P[:,1]-y)))/(len(P)-1)
if TEN=='G':
    bien_(); xechay(None); Q={}
    for n,a,b,d in (('q14',38.95,40.0,0),('q29',40.05,40.95,0),('d7',40.8,41.75,1),('d6b',41.65,42.6,0),('d6c',42.55,43.6,0),('ct',43.65,44.2,0)): Q[n]=tuyen(n,a,b,.036 if n!='ct' else .065,(1,.22,.03) if n!='ct' else (1,.50,.12),3.6 if n!='ct' else 4.5,bool(d),(0,0,15) )
    C=quay([(36.5,(-.8,-.2,0),33,78,44,50,9,0),(38.6,(-1.4,.1,0),27,88,36,50,8,0),(40.0,(-3.4,.8,0),22,94,31,50,7,0),(41.0,(-1.2,3.4,0),23,80,33,50,7,0),(42.2,(-.6,1.6,0),19,66,33,50,6,0),(43.3,(-.1,-.4,0),20,56,36,50,6,0),(44.3,(-.2,1.2,0),36,50,40,50,9,0)])
    anh([(36.5,.9,VG,1.1,.8,1),(38.8,.58,(1,.78,.55),1.6,.65,.9),(44.3,.55,(1,.78,.55),1.6,.65,.9)]); cua_(lambda t:4)
    LAB=[('QL.14C','xanhd',diem(Q['q14'],gan_(Q['q14'],-6.3,-.5)),39.35,44.3),('QL.29','xanhd',diem(Q['q29'],gan_(Q['q29'],-.6,4.6)),40.35,44.3),('ĐT.697','xanhl',diem(Q['d7'],gan_(Q['d7'],2.6,2.2)),41.15,44.3),('ĐT.696B','xanhl',diem(Q['d6b'],.55),42.0,44.3),('ĐT.696C','xanhl',diem(Q['d6c'],.55),42.95,44.3),('CT.23','do',diem(Q['ct'],gan_(Q['ct'],5.5,3.2)),43.85,44.3)]
if TEN=='H':
    bien_(); xechay(None)
    P=tuyen('q14',45.5,47.9,.030,manh=3); P2=tuyen('q29',47.8,48.9,.030,manh=3,dao=True,cat_=(0,0,12)); P3=tuyen('ct',48.5,49.7,.032,(1,.50,.12),2.6,cat_=(-2,4,10))
    a=P[int(gan_(P,-6.5,-2)*(len(P)-1))]; b=P[int(gan_(P,-5.6,2.6)*(len(P)-1))]; c=(P[-1]+CK)/2
    C=quay([(46.2,(*a,z_(a)),6.0,34,24,50,3,0),(47.3,(b[0]-.3,b[1],z_(b)),6.2,24,24,50,3,0),(48.5,(c[0]+.3,c[1]-1.6,0),8.6,14,27,50,4,0),(49.4,(*CK,CKZ+.2),4.6,gA+90-8,22,50,2,-.03),(50.2,(*CK,CKZ+.24),2.9,gA+90+12,15,50,1.5,-.03),(50.95,(*CK,CKZ+.26),2.45,gA+90+20,12,50,1.4,-.03)])
    anh([(46.2,.42,(1,.74,.5),1.5,.6,1),(49,.42,(1,.74,.5),1.5,.6,1),(50.95,.5,VG,1.5,.6,1)]); cua_(lambda t:4)
    dau_=lambda P:(lambda q:(*map(float,q),z_(q)+.08))(min((q for q in P if 1.72<math.dist(q,CK)),key=lambda q:math.dist(q,CK)))
    LAB=[('QL.14C','xanhd',(*b,z_(b)+.08),46.8,48.5),('QL.29','xanhd',dau_(P2),48.0,49.5),('CAO TỐC ĐÔNG TÂY','do',dau_(P3),48.72,49.75)]
if TEN=='I':
    xechay(None); bien_(); w=np.array([*TRT,math.log(36),66,34,50,9,-.07],float)
    g1,kq,Pq=dung_chu('gt','DÀI HẠN',w,.5,.235,.78,-NANG,nghieng=18); g1.location.z=-NANG+kq*.235; moc(g1,64.55)
    H_=(LANG+TS*.12+NS*.22); hz=fz
    C=quay([(53.7,(*CK,CKZ+.2),2.9,gA+90+52,17,50,1.5,-.08),(55.3,(*CK,CKZ+.2),3.3,gA+90+26,21,50,1.7,-.08),(56.1,(-2.6,3.2,.6),12,58,34,50,5,-.08),(56.75,(*NONG,z_(NONG)+.05),2.9,58,30,50,1.7,-.10),(58.7,(*NONG,z_(NONG)+.05),2.3,24,23,50,1.5,-.10),(59.45,(*H_,hz+.08),2.5,gS+6,24,50,1.5,-.10),(60.5,(*H_,hz+.08),1.75,gS+14,23,50,1.6,-.10),(62.1,(*(LANG+TS*.54+NS*.18),hz+.08),1.30,gS+36,20,50,1.5,-.10),(62.8,(*(LANG+TS*.3),hz+.1),2.6,gS+42,22,50,1.8,-.10),(64.6,TRT,35,62,32,50,9,-.07),(66.8,TRT,37,70,34,50,9,-.07)])
    anh([(53.7,.6,VG,1.5,.6,1),(55.6,.8,TR,1.2,1,1),(58.8,.9,TR,1.2,1,1),(59.6,.55,HH,1.5,.5,.9),(62.4,.5,HH,1.5,.45,.9),(64.6,1.2,VG,1.3,.9,1.2),(66.7,1.45,(1,.74,.42),1.3,1.0,1.3)]); cua_(lambda t:3.5)
    LAB=[('KINH TẾ BIÊN GIỚI','the',(*CK,CKZ+.62),54.3,55.5),('NÔNG NGHIỆP CÔNG NGHỆ CAO','the',(*NONG,z_(NONG)+.22),56.75,58.75),('DU LỊCH SINH THÁI','the',(*(LANG+NS*.36),hz+.26),59.6,62.4)]
if TEN=='C':
    xechay(None); C=quay([(69,TRT,33,64,30,50,6,.16),(71.5,TRT,32,70,29,50,6,.16),(74.3,TRT,31,76,28,50,6,.16)]); anh([(69,.5,VG,1.4,.5,.8),(74.3,.5,VG,1.4,.5,.8)]); cua_(lambda t:3)
# =================== XUẤT ===================
for n,t in zip(range(N0-1,N1+2),TS_):
    v=C(t); m4,d=mat_cam(v); CAM.matrix_world=m4; CAM.rotation_mode='QUATERNION'; CAM.location=m4.translation; CAM.rotation_quaternion=m4.to_quaternion(); D=CAM.data; D.lens=v[6]; D.shift_y=v[8]; D.dof.focus_distance=d; D.dof.aperture_fstop=v[7]
    for p in ('location','rotation_quaternion'): CAM.keyframe_insert(p,frame=n)
    D.keyframe_insert('lens',frame=n); D.keyframe_insert('shift_y',frame=n); D.dof.keyframe_insert('focus_distance',frame=n); D.dof.keyframe_insert('aperture_fstop',frame=n)
try:
    for a in bpy.data.actions:
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kf in fc.keyframe_points: kf.interpolation='LINEAR'
except Exception as e: print('fc',e)
OUT=f'/root/phim/ra/{TEN}'; os.makedirs(OUT,exist_ok=True)
fr=[]
for i in range(int(round((T1-T0)*30))+1):
    t=T0+i/30; v=C(t); fr.append([[*chieu(v,l[2])] for l in LAB])
json.dump({'t0':T0,'t1':T1,'K':K,'lab':[[l[0],l[1],l[3],l[4]] for l in LAB],'fr':fr,'sh':[float(C(t)[8]) for t in TS_]},open(OUT+'/nhan.json','w'))
if __name__=='__main__':
    c=S.cycles
    if sys.argv[2]=='thu':
        thiet(int(os.environ.get('W',216)),int(os.environ.get('W',216))*16//9,int(os.environ.get('SP',5))); c.max_bounces=3; c.diffuse_bounces=1; ts=[float(x) for x in sys.argv[3:]] or list(np.linspace(T0+.02,T1-.05,12))
        for j,t in enumerate(ts):
            S.frame_set(int(round(F(t)))); S.render.filepath=f'/tmp/tst/p_{TEN}_{j:02d}.png'; bpy.ops.render.render(write_still=True)
        import subprocess; subprocess.run(f'ffmpeg -v error -y -i /tmp/tst/p_{TEN}_%02d.png -vf tile={len(ts) if len(ts)<9 else (len(ts)+1)//2}x{1 if len(ts)<9 else 2} -frames:v 1 /tmp/tst/P_{TEN}.png',shell=True)

    if sys.argv[2]=='that':
        W=int(sys.argv[3]); thiet(W,W*16//9,int(sys.argv[4])); c.max_bounces=3; c.diffuse_bounces=1; c.adaptive_threshold=.1; vl=S.view_layers[0]; vl.use_pass_vector=True; vl.use_pass_z=True
        im=S.render.image_settings
        try: im.media_type='MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'
        lo=range(N0,N1+1)
        if len(sys.argv)>5: lo=[int(round(F(float(x)))) for x in sys.argv[5].split(',')]
        for n in lo:
            f=f'{OUT}/{n:04d}.exr'
            if os.path.exists(f): continue
            q=time.time(); S.frame_set(n); S.render.filepath=f'{OUT}/_tam.exr'; bpy.ops.render.render(write_still=True); os.rename(f'{OUT}/_tam.exr',f); print('KH',TEN,n,N1,round(time.time()-q,1),flush=True)
