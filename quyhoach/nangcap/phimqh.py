import sys,os,time
SHOT={'A':(0,5.45,20,'tt'),'B':(10.5,20.4,10,''),'D':(21.8,36.65,10,'tt'),'G':(36.65,44.3,10,''),'G2':(44.3,46.3,10,''),'H':(46.3,50.91,12,'ck'),'I1':(53.85,56.3,10,'ck'),'I2':(56.3,59.1,10,'tt'),'I3':(59.1,62.7,10,'tt'),'I4':(62.7,66.65,10,''),'C':(69.15,76.0,6,'')}
TEN=sys.argv[1]; T0,T1,K,CN=SHOT[TEN]; os.environ['CANH']=CN; sys.path.insert(0,'/root/qh2')
from do import *
from scipy.interpolate import PchipInterpolator
from mathutils import Quaternion
F=lambda t:(t-T0)*K+10
N0,N1=10,int(math.ceil(F(T1))); TS_=[(n-10)/K+T0 for n in range(N0-1,N1+2)]; NS_=list(range(N0-1,N1+2))
def sm(t,a,b): x=min(1,max(0,(t-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
def nay(t,a,d=.6): x=(t-a)/d; return 0 if x<=0 else 1-math.exp(-5.5*x)*math.cos(6*x)
def kp(sk,fn):
    for n,t in zip(NS_,TS_): sk.default_value=fn(t); sk.keyframe_insert('default_value',frame=n)
def key(o,path,fn,idx=-1):
    for n,t in zip(NS_,TS_):
        v=fn(t)
        if idx>=0: getattr(o,path)[idx]=v
        else: setattr(o,path,v)
        o.keyframe_insert(path,index=idx,frame=n)
# ---- máy quay: zoom xa↔gần thì điểm nhìn bám theo cự ly, không trượt
def quay(ks):
    t=[k[0] for k in ks]; A=np.array([[*k[1],math.log(k[2]),k[3],k[4],k[5]] for k in ks],float); f=PchipInterpolator(t,A)
    def g(x):
        x=min(max(x,t[0]),t[-1]); v=f(x).copy(); i=min(max(int(np.searchsorted(t,x,side='right'))-1,0),len(t)-2); da,db=math.exp(A[i,3]),math.exp(A[i+1,3])
        if max(da/db,db/da)>2.2: d=math.exp(v[3]); s=(d-da)/(db-da); v[:3]=A[i,:3]*(1-s)+A[i+1,:3]*s
        return v
    return g
LENS=40
def mat_cam(v): d=math.exp(v[3]); a,e=math.radians(v[4]),math.radians(v[5]); T=Vector(v[:3]); E=T+Vector((d*math.sin(a)*math.cos(e),-d*math.cos(a)*math.cos(e),d*math.sin(e))); return Matrix.Translation(E)@(T-E).to_track_quat('-Z','Y').to_matrix().to_4x4(),d
def chieu(v,p): M_,d=mat_cam(v); q=M_.inverted()@Vector(p); h=36/LENS; z=-q.z; return (.5+q.x/z/(h*9/16), .5-(q.y/z-v[6]*h)/h, z) if z>1e-6 else (9,9,-1)
TR=(.2,-.2,0); c=w_(.16,0); zc=hz(c); hc=w_(3*.034,.0065+.0235*.62); V0=VOIS[0].location if VOIS else None; gA=math.degrees(GOC)
tim=lambda P,x,y:P[int(np.argmin(np.hypot(P[:,0]-x,P[:,1]-y)))]; d3=lambda p,h=.05:(float(p[0]),float(p[1]),P3(p)+h); g3=lambda p,h=0:(float(p[0]),float(p[1]),hz(p)+h)
DO_,CAM_,TIM_=(.80,.02,.02),(.95,.30,.01),(.50,.01,.42); W_={'q14':(.15,DO_),'q29':(.15,DO_),'d7':(.15,DO_),'d6b':(.12,CAM_),'d6c':(.12,CAM_),'ct':(.21,TIM_)}
def tuyen(n,ta,tb,mo=None,rong=1,dao=False,loc=None):
    P=DUONG[n]; P=P[np.hypot(P[:,0],P[:,1])<19]; P=P[::-1] if dao else P
    if loc is not None: P=P[loc(P)]
    o,ph,tg,m=day('t_'+n,P,W_[n][0]*rong,W_[n][1],dz={'ct':.020,'d7':.017}.get(n,.014)); L_=o['L']; kp(ph,lambda t:-.01+(L_+.5)*sm(t,ta,tb) if t<tb+.6 else L_+6); kp(tg,lambda t:t*.55)
    if mo: kp(m,mo)
    return P
RA=day('ranh',RC,.055,(1,.55,.05),(1,.62,.10),.02,.95,nhay=7)
def ranh(mo=lambda t:1,ta=None,tb=None):
    kp(RA[2],lambda t:t*.62); kp(RA[3],mo)
    if ta is not None: kp(RA[1],lambda t:-.01+(RA[0]['L']+1)*sm(t,ta,tb) if t<tb else 99)
def phu(op,rd):
    for o,r in PHU: kp(o,op); kp(r,rd)
def moc_nha(fn):      # các dãy nhà mọc lên
    for k in range(7):
        o=bpy.data.objects.get(f'khu_nha{k}')
        if not o: continue
        o.shape_key_add(name='Basis'); kb=o.shape_key_add(name='thap'); n=len(o.data.vertices); V=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); V[:,2]=np.minimum(V[:,2],hm(V[:,0],V[:,1])+.0011+(V[:,2]-hm(V[:,0],V[:,1]))*.02); kb.data.foreach_set('co',V.ravel())
        for n_,t in zip(NS_,TS_): kb.value=1-min(1,fn(k,t)); kb.keyframe_insert('value',frame=n_)
def xechay():
    for i,x in enumerate(XE):
        d=1 if i%2 else -1; u=lambda t:((i*37.+d*(t-T0)*13+400)%400)-200; y=-d*(23 if i%4<2 else 45.)
        key(x,'location',lambda t:ckp(u(t)*MT,(y*(.5 if abs(y)>30 and False else 1))*MT)[0],0); key(x,'location',lambda t:ckp(u(t)*MT,y*MT)[1],1); key(x,'location',lambda t:CKZ+.00002,2); x.rotation_euler=(0,0,GOC+(0 if d>0 else math.pi))
def otochay():
    for i,x in enumerate(OTO):
        d=1 if i%2 else -1; y=-d*(.0019 if i%4<2 else .0037); u=lambda t:((i*.0137+d*(t-T0)*.0052+.9)%.42)+.005
        for k in range(3): key(x,'location',lambda t,k=k:(*w_(u(t),y),hz(w_(u(t),y))+.0008)[k],k)
        x.rotation_euler=(0,0,GX+(0 if d>0 else math.pi)); key(x,'hide_render',lambda t:not KHU2.contains(Point(*w_(u(t),y))))
def nang(ks):
    t=[k[0] for k in ks]; f=lambda i:(lambda x:float(np.interp(x,t,[k[i] for k in ks]))); key(sl,'energy',f(1)); key(sl,'color',f(2),1); key(sl,'color',f(3),2)
LAB=[]; HUD=[]; DIEM=[]
_r=np.random.default_rng(4)
def diem(ta,tb):
    P=[TT,CK+np.array([.6,-.8]),LG]; 
    while len(P)<14:
        p=np.array([_r.uniform(x0_,x1_) for x0_,x1_ in ((PG.bounds[0],PG.bounds[2]),(PG.bounds[1],PG.bounds[3]))])
        if PG.buffer(-.5).contains(Point(*p)) and min(math.dist(p,q) for q in P)>1.7: P.append(p)
    for i,p in enumerate(P[1:]): LAB.append(('','cham',d3(p,.02),ta+i*.05,tb))
NGANG=[]
if TEN=='A':
    ranh(lambda t:1-sm(t,2.35,2.6)); r1,r2=px(168,560),px(208,330)
    C=quay([(0,(.2,-.1,0),31,40,36,-.03),(1.95,(.2,-.1,0),26.5,60,43,-.03),(3.0,(V0.x,V0.y,V0.z+.0006),.0105,-66,17,-.09),(3.75,(V0.x,V0.y,V0.z+.0006),.0088,-48,14,-.09),(4.45,g3(r1),.095,8,27,-.06),(5.5,g3(r2),.150,16,29,-.06)])
    nang([(0,4.2,.90,.76),(3,4.0,.86,.68),(5.5,4.0,.86,.68)]); HUD=[(0,2.3,'QUY HOẠCH CHUNG ĐẾN NĂM 2050','XÃ BUÔN ĐÔN','to')]; LAB=[('SÔNG SÊRÊPỐK','the',g3(px(212,420)),4.35,5.45)]
if TEN=='B':
    ranh(ta=10.4,tb=10.5); phu(lambda t:.62*(1-sm(t,14.5,15.3)),lambda t:17*sm(t,12.85,14.2))
    C=quay([(10.4,TR,23,50,36,-.07),(12.7,TR,29,66,66,-.07),(14.2,TR,29.5,74,70,-.07),(15.6,TR,28,78,46,-.07),(20.5,TR,26.5,94,42,-.07)])
    HUD=[(10.8,14.35,'CÔNG BỐ NGÀY 14.12.2026','QUY HOẠCH CHUNG',''),(14.65,18.2,'QUY MÔ LẬP QUY HOẠCH','#111733 ha',''),(18.3,20.4,'TƯƠNG ĐƯƠNG','1.117 km²','')]
if TEN=='D':
    otochay(); moc_nha(lambda k,t:nay(t,22.0+k*.16,.7) if k<4 else nay(t,23.45+(k-4)*.2,.7)); ranh(lambda t:sm(t,25.2,25.8)*(1-sm(t,30.3,30.7))); phu(lambda t:.62*(1-sm(t,30.0,30.7)),lambda t:17*sm(t,27.95,29.0))
    mo=lambda t:sm(t,26.9,27.1)*(1-sm(t,30.1,30.6))
    tuyen('q29',27.2,27.95,mo); tuyen('ct',27.2,27.95,mo); tuyen('q14',27.2,27.95,mo); tuyen('d7',27.2,27.95,mo,dao=True)
    r1,r2=px(150,520),px(205,360); hA,hT,hD=hc,w_(2.55*.034,-.0417),w_(3.6*.034,-.0417)
    C=quay([(21.7,(*c,zc),.40,-46,27,-.08),(24.45,(*c,zc),.35,-30,25,-.08),(26.2,TR,28,56,43,-.07),(29.8,TR,28.5,74,46,-.07),(31.0,g3(r1),.085,28,27,-.07),(31.95,g3(r2),.075,16,23,-.07),(33.4,(*c,zc),.33,-28,25,-.08),(34.9,(*w_(.108,.010),zc),.135,-18,23,-.08),(36.75,(*w_(.146,.010),zc),.205,-2,29,-.08)])
    for k_,t_ in (('hc',35.0),('tm',35.55),('hh',36.05),('gd',36.05)): kp(SANG[k_],lambda t,t_=t_:.85*sm(t,t_,t_+.25))
    HUD=[(21.85,23.3,'GIAI ĐOẠN NGẮN HẠN','ĐẾN NĂM 2030',''),(23.4,25.0,'TẦM NHÌN DÀI HẠN','ĐẾN NĂM 2050',''),(26.45,27.12,'MÔ HÌNH PHÁT TRIỂN','1 TRUNG TÂM',''),(27.12,27.95,'MÔ HÌNH PHÁT TRIỂN','3 TRỤC PHÁT TRIỂN',''),(27.95,28.9,'MÔ HÌNH PHÁT TRIỂN','4 VÙNG CHỨC NĂNG',''),(28.9,30.15,'MÔ HÌNH PHÁT TRIỂN','ĐA ĐIỂM ĐỘNG LỰC',''),(30.4,32.0,'NỀN SINH THÁI','RỪNG · SÔNG SÊRÊPỐK',''),(32.7,36.65,'KHU TRUNG TÂM PHÍA ĐÔNG NAM','HẠT NHÂN PHÁT TRIỂN','')]
    LAB=[('TRUNG TÂM XÃ','dam',d3(TT),26.5,28.1),('TỈNH LỘ 1','dam',d3(tim(DUONG['d7'],3.3,-.4)),27.35,30.1),('QL.14C','dam',d3(tim(DUONG['q14'],-6.2,-.5)),27.5,30.1),('CAO TỐC ĐÔNG TÂY · QL.29','tims',d3(tim(DUONG['ct'],-1.5,6)),27.65,30.1)]+[(str(i+1),f'so{i+1}',d3((q.representative_point().x,q.representative_point().y),.02),28.1+i*.17,30.1) for i,q in enumerate(VUNG)]+[('HÀNH CHÍNH','lam',g3(hA,.011),35.0,36.65),('KINH TẾ','dam',g3(hT,.014),35.55,36.65),('DỊCH VỤ','cams',g3(hD,.010),36.05,36.65)]; diem(29.0,30.1)
if TEN=='G':
    ranh(); gan_=lambda n,x,y:d3(tim(DUONG[n],x,y))
    for n,a,b,dao in (('q14',38.85,39.9,0),('q29',39.95,40.75,0),('d7',40.75,41.65,1),('d6b',41.6,42.5,0),('d6c',42.5,43.5,0),('ct',43.6,44.2,1)): tuyen(n,a,b,dao=bool(dao))
    C=quay([(36.5,(.2,0,0),28,60,50,0),(38.6,(-1,.2,0),25,72,44,0),(40.0,(-1.6,1.2,0),22,82,42,0),(41.1,(-.4,1.8,0),21.5,78,44,0),(42.3,(-.4,.9,0),20.5,70,46,0),(43.3,(-.5,.2,0),21,64,47,0),(44.35,(.1,.2,0),27,60,50,0)])
    HUD=[(36.9,44.3,'HẠ TẦNG GIAO THÔNG','CÁC TUYẾN ĐỘNG LỰC','')]
    LAB=[('QL.14C','xanhd',gan_('q14',-6.3,-.5),39.25,44.3),('QL.29','xanhd',gan_('q29',-1,5),40.25,44.3),('ĐT.697','xanhl',gan_('d7',3,0),41.0,44.3),('ĐT.696B','xanhl',d3(DUONG['d6b'][int(len(DUONG['d6b'])*.55)]),41.95,44.3),('ĐT.696C','xanhl',d3(DUONG['d6c'][int(len(DUONG['d6c'])*.6)]),42.9,44.3),('CT.23','do',gan_('ct',4.6,2.6),43.75,44.3)]
if TEN=='G2':      # CT.23 chạy hết câu, rồi nhấn QL.14C và bay tới đúng góc mở của cảnh H
    ranh(); a=tim(DUONG['q14'],-6.5,-2); gan_=lambda n,x,y:d3(tim(DUONG[n],x,y))
    for n in ('q29','d7','d6b','d6c','ct'): tuyen(n,40,41,(lambda t:1-sm(t,44.95,45.4)) if n!='ct' else (lambda t:1-sm(t,45.1,45.6)))
    P14=DUONG['q14']; o0,p0,g0,m0=day('t_q14n',P14[np.hypot(P14[:,0],P14[:,1])<19],W_['q14'][0],W_['q14'][1],dz=.0135); kp(m0,lambda t:1-sm(t,45.98,46.27)); tuyen('q14',45.3,47.9,None,.5)      # nét mới trùng hệt cảnh H
    for s_ in SANGCK: kp(s_,lambda t:sm(t,45.2,46.2))
    C=quay([(44.25,(.1,.2,0),27,60,50,0),(44.95,(.5,.5,0),25.5,61,49,0),(46.35,d3(a,0),7.5,40,34,0)])
    HUD=[(40,44.98,'HẠ TẦNG GIAO THÔNG','CÁC TUYẾN ĐỘNG LỰC',''),(45.05,46.3,'TRỤC BIÊN GIỚI','QUỐC LỘ 14C','')]
    LAB=[('QL.14C','xanhd',gan_('q14',-6.3,-.5),39.25,46.12),('QL.29','xanhd',gan_('q29',-1,5),40.25,45.2),('ĐT.697','xanhl',gan_('d7',3,0),41.0,45.2),('ĐT.696B','xanhl',d3(DUONG['d6b'][int(len(DUONG['d6b'])*.55)]),41.95,45.2),('ĐT.696C','xanhl',d3(DUONG['d6c'][int(len(DUONG['d6c'])*.6)]),42.9,45.2),('CT.23','do',gan_('ct',4.6,2.6),43.75,45.3)]
if TEN in('H','I1'):
    xechay()
    for s_ in SANGCK: s_.default_value=1
if TEN=='H':
    mo=lambda t:1-sm(t,49.05,49.3); ranh(mo); tuyen('q14',45.3,47.9,mo,.5); P2=tuyen('q29',47.8,48.6,mo,.45,loc=lambda P:np.hypot(P[:,0]-CK[0],P[:,1]-CK[1])<7); P3_=tuyen('ct',48.5,48.95,mo,.45,loc=lambda P:np.hypot(P[:,0]-CK[0],P[:,1]-CK[1])<8)
    a,b=tim(DUONG['q14'],-6.5,-2),tim(DUONG['q14'],-5.6,2.6)
    C=quay([(46.2,d3(a,0),7.5,40,34,0),(47.4,d3(b,0),7.6,28,33,0),(48.5,(CK[0]+.3,CK[1]-.9,0),8.6,16,40,0),(49.0,(CK[0]+.3,CK[1]-.8,0),7.8,14,40,0),(49.85,(*CK,CKZ+.004),.36,gA+90-14,27,-.02),(50.4,(*CK,CKZ+.004),.155,gA+90+8,19,-.03),(50.95,(*CK,CKZ+.004),.125,gA+90+18,16,-.03)])
    HUD=[(45.05,48.0,'TRỤC BIÊN GIỚI','QUỐC LỘ 14C',''),(48.1,49.4,'KẾT NỐI LIÊN VÙNG','QL.29 · CAO TỐC ĐÔNG TÂY',''),(49.6,50.91,'CỬA NGÕ BIÊN GIỚI','CỬA KHẨU ĐẮK RUÊ','')]
    LAB=[('QL.14C','xanhd',d3(b),46.75,48.6),('QL.29','xanhd',d3(tim(DUONG['q29'],CK[0]+1.7,CK[1]-.4)),48.15,49.05),('CAO TỐC ĐÔNG TÂY','tims',d3(tim(DUONG['ct'],CK[0]+1.6,CK[1]-1.6)),48.5,49.1)]
if TEN=='I1':
    mo=lambda t:sm(t,55.8,56.05); ranh(mo); tuyen('q29',50,51,mo,.45); tuyen('ct',50,51,mo,.45); tuyen('q14',50,51,mo,.45)
    C=quay([(53.75,(*CK,CKZ+.003),.125,gA+90+48,17,-.08),(55.2,(*CK,CKZ+.003),.16,gA+90+26,21,-.08),(56.4,(CK[0]+.8,CK[1]-1.5,0),10,gA+90+2,40,-.07)]); HUD=[(54.0,56.3,'ĐỘNG LỰC 1','KINH TẾ BIÊN GIỚI','')]; LAB=[('CỬA KHẨU ĐẮK RUÊ','dam',d3(CK),55.95,56.3)]
if TEN=='I2':
    ranh(lambda t:0); C=quay([(56.2,(*NT,NZ),.30,52,32,-.08),(57.6,(*NT,NZ),.165,34,25,-.08),(59.2,(*(NT+np.array([-.012,.004])),NZ+.001),.105,10,21,-.08)]); HUD=[(56.45,59.1,'ĐỘNG LỰC 2','NÔNG NGHIỆP CÔNG NGHỆ CAO','')]
    n_=NT+np.array([math.cos(GN)*-.048-math.sin(GN)*.018,math.sin(GN)*-.048+math.cos(GN)*.018]); LAB=[('CHẾ BIẾN SÂU','cams',(*n_,NZ+.006),57.65,59.1)]; nang([(56,4.2,.90,.76),(59.2,4.2,.90,.76)])
if TEN=='I3':
    ranh(lambda t:0); m_=(CAUA+CAUB)/2; C=quay([(59.0,g3(LG,.002),.10,-74,27,-.08),(60.4,(V0.x-.002,V0.y+.001,V0.z+.001),.032,-62,20,-.09),(61.3,(V0.x,V0.y,V0.z+.0006),.0115,-50,16,-.09),(61.7,(V0.x,V0.y,V0.z+.0006),.0125,-40,18,-.09),(61.98,g3((V0.x*.5+m_[0]*.5,V0.y*.5+m_[1]*.5),.004),.055,-16,36,-.08),(62.3,g3(m_,.003),.115,4,30,-.08),(62.8,g3(m_,.003),.10,14,22,-.08)]); HUD=[(59.35,62.7,'ĐỘNG LỰC 3','DU LỊCH SINH THÁI','')]
    LAB=[('VĂN HÓA CỘNG ĐỒNG','xanhl',g3(LG+np.array([.002,.0135]),.0035),60.35,61.2)]; nang([(59,4.0,.84,.64),(62.8,4.0,.82,.60)])
if TEN=='I4':
    ranh(); phu(lambda t:.55*sm(t,63.0,64.2),lambda t:17*sm(t,62.9,64.4)); [tuyen(n,62.8,64.3) for n in ('q29','d6b','d6c','q14','ct','d7')]; C=quay([(62.6,d3(TT,0),9,40,40,-.07),(64.8,TR,27.5,62,44,-.07),(66.8,TR,28.5,72,42,-.07)]); HUD=[(64.0,66.65,'NỀN TẢNG TẠO RA','GIÁ TRỊ KINH TẾ DÀI HẠN','')]; diem(64.2,66.65); nang([(62.6,4.0,.82,.60),(66.8,4.6,.82,.56)])
if TEN=='C':
    ranh(); phu(lambda t:.45,lambda t:99); [tuyen(n,60,61) for n in ('q29','q14','ct','d7')]; C=quay([(69,TR,27,66,40,.15),(71.5,TR,26,72,40,.15),(74.3,TR,25,78,40,.15),(76.2,TR,24.4,81.5,40,.15)])
if TEN in ('A','B','D','G') or TEN in('I1','I2','I3','I4'):
    for s_ in SANGCK: s_.default_value=1 if TEN=='I1' else .0
for n,t in zip(NS_,TS_):
    v=C(t); m4,d=mat_cam(v); CAM.rotation_mode='QUATERNION'; CAM.location=m4.translation; CAM.rotation_quaternion=m4.to_quaternion(); CAM.keyframe_insert('location',frame=n); CAM.keyframe_insert('rotation_quaternion',frame=n); CAM.data.shift_y=v[6]; CAM.data.keyframe_insert('shift_y',frame=n)
if TEN in 'AD':      # từ trên cao: dùng ảnh vệ tinh, xuống thấp mới hiện cây 3D
    for j in range(4): key(bpy.data.objects[f'kc{j}'],'hide_render',lambda t:math.exp(C(t)[3])>3.0)
CAM.data.lens=LENS; CAM.data.dof.use_dof=False
for a in bpy.data.actions:
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kf in fc.keyframe_points: kf.interpolation='LINEAR'
OUT=f'/root/qh2/ra/{TEN}'; os.makedirs(OUT,exist_ok=True); fr=[]; dd=[]
for i in range(int(round((T1-T0)*30))+1): v=C(T0+i/30); fr.append([[*chieu(v,l[2])] for l in LAB]); dd.append(math.exp(v[3]))
json.dump({'t0':T0,'t1':T1,'K':K,'lab':[[l[0],l[1],l[3],l[4]] for l in LAB],'fr':fr,'sh':[float(C(t)[6]) for t in TS_],'d':dd,'hud':HUD},open(OUT+'/nhan.json','w'))
exec(open('/root/qh2/xin.py').read())
def cai(W,sp): thiet(W,W*16//9,sp); S.cycles.max_bounces=3; S.cycles.diffuse_bounces=1; S.cycles.transparent_max_bounces=28; S.cycles.adaptive_threshold=.1
if sys.argv[2]=='thu':
    cai(int(os.environ.get('W',216)),5); ts=[float(x) for x in sys.argv[3:]]
    for j,t in enumerate(ts): S.frame_set(int(round(F(t)))); S.render.filepath=f'/tmp/tst/p_{TEN}_{j:02d}.png'; bpy.ops.render.render(write_still=True)
    import subprocess; subprocess.run(f'ffmpeg -v error -y -i /tmp/tst/p_{TEN}_%02d.png -vf tile={len(ts)}x1 -frames:v 1 /tmp/tst/P_{TEN}.png',shell=True)
if sys.argv[2]=='that':
    cai(int(sys.argv[3]),int(sys.argv[4])); vl=S.view_layers[0]; vl.use_pass_vector=True; vl.use_pass_z=True; im=S.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'; lo=range(N0,N1+1)
    if len(sys.argv)>5: lo=[int(round(F(float(x)))) for x in sys.argv[5].split(',')]
    for n in lo:
        f=f'{OUT}/{n:04d}.exr'
        if os.path.exists(f): continue
        q=time.time(); S.frame_set(n); S.render.filepath=f'{OUT}/_tam.exr'; bpy.ops.render.render(write_still=True); os.rename(f'{OUT}/_tam.exr',f); print('KH',TEN,n,N1,round(time.time()-q,1),flush=True)
