# Đô thị cửa ngõ phía Đông (minh hoạ theo phối cảnh enCity): mặt bằng 8192² + cao nhà + mái + vật liệu cho flycam3.c
from ve import *
import random
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely.prepared import prep
N=8192; RR=2600.; S_=N/(2*RR); rnd=random.Random(11); G_=np.random.default_rng(11)
s=Canh(); s.nap('/root/w3/d',True); C0=np.array([3095.,-2190.]); XY=lambda L:np.array([s.xy(p) for p in L])-C0
px=lambda P:np.c_[(np.asarray(P,float)[:,0]/RR+1)*N/2,(1-np.asarray(P,float)[:,1]/RR)*N/2]; K=lambda P:np.round(px(P)*16).astype(np.int32)
col=np.zeros((N,N,3),np.uint8); al=np.zeros((N,N),np.uint8); hb=np.zeros((N,N),np.float32); gid=np.zeros((N,N),np.uint8); mt=np.zeros((N,N),np.uint8); roof=np.zeros((N,N,3),np.uint8)
lon=lambda g:max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g
ng=lambda z:np.array(z.exterior.coords)
HO_=Polygon(XY(HO['ho'])).buffer(0); ho=prep(HO_); HT=HO_.centroid
def to(P,c): cv2.fillPoly(col,[K(P)],c,cv2.LINE_AA,4)
def phu(P,v=255): cv2.fillPoly(al,[K(P)],v,cv2.LINE_AA,4)
def ke(P,c,w,kin=False): cv2.polylines(col,[K(P)],kin,c,max(1,int(round(w*S_))),cv2.LINE_AA,4)
def phuke(P,w): cv2.polylines(al,[K(P)],False,255,max(1,int(round(w*S_))),cv2.LINE_AA,4)
NHOM=lambda x,y:1+min(5,int(math.hypot(x-HT.x,y-HT.y)/330))
def hcn(x,y,a,w,d): c,q=math.cos(a),math.sin(a); return [(x+u*c-v*q,y+u*q+v*c) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
def khoi(P,h,m,c,g):
    k=[K(P)]; cv2.fillPoly(hb,k,float(h),8,4); cv2.fillPoly(gid,k,int(g),8,4); cv2.fillPoly(mt,k,int(m),8,4); cv2.fillPoly(roof,k,tuple(int(v) for v in c),8,4)
NGOI=[(168,84,58),(182,98,66),(156,74,54),(176,112,82),(150,92,72),(190,120,86)]; BANG=[(188,184,176),(172,170,166),(200,194,182),(150,158,150)]
def mai(x,y,a,w,d,h,c,g,cao_=3.):      # nhà mái dốc 4 phía (2 lớp bậc + sống mái dốc theo bậc nhỏ)
    for t in(1.,.82,.62,.42,.22): khoi(hcn(x,y,a,w*(1-.55*(1-t)),d*t,),h+cao_*(1-t),1,[v*(.94+.10*(1-t)) for v in c],g)
CAYS=[]
def cay(x,y,r=3.): CAYS.append((x,y,r))
def hang(P,b,r,lech=0):
    L=LineString(P); L=L.parallel_offset(abs(lech),'left' if lech>0 else 'right') if lech else L
    if L.is_empty or hasattr(L,'geoms'): return
    for q in np.arange(b/2,L.length,b): p=L.interpolate(q); cay(p.x,p.y,r*rnd.uniform(.85,1.2))
def duong(P,w,dai=0,he=4,cay_=True,phu_=True):      # đường: vỉa hè, nhựa, vạch, dải phân cách
    if phu_: phuke(P,w+2*he+10); ke(P,(92,112,62),w+2*he+9)
    ke(P,(184,180,170),w+2*he); ke(P,(78,82,88),w)
    L=LineString(P)
    if dai: ke(P,(98,132,62),dai); hang(P,11,2.6)
    for l in ([dai/2+3.6,-(dai/2+3.6)] if dai else [0]):
        o=L.parallel_offset(abs(l),'left' if l>=0 else 'right') if l else L
        for g in (o.geoms if hasattr(o,'geoms') else [o]):
            for q in np.arange(0,g.length-5,12): a,b=g.interpolate(q),g.interpolate(q+5); cv2.line(col,tuple(map(int,K([(a.x,a.y)])[0])),tuple(map(int,K([(b.x,b.y)])[0])),(226,226,220),1,cv2.LINE_AA,4)
    if cay_: hang(P,10,2.9,w/2+he*.6); hang(P,10,2.9,-(w/2+he*.6))
# ---- trục chính
NO=XY([M['VNG'][-1]]+HO['b'][:-1]+[(108.1553,12.6619)]); TRU=XY([(108.1338,12.6364),(108.1280,12.6484),(108.1246,12.6520),(108.1240,12.6565),(108.1246,12.6617)])
def mem(P,n=120): P=np.asarray(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.linspace(0,d[-1],n); q=np.c_[np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1])]; k=max(3,n//10)|1; e=np.pad(q,((k,k),(0,0)),mode='reflect',reflect_type='odd'); w=np.hanning(k+2)[1:-1]; w/=w.sum(); return np.c_[np.convolve(e[:,0],w,'same'),np.convolve(e[:,1],w,'same')][k:-k]
TRU=mem(TRU); VB=mem(XY([(108.1262,12.6336),(108.1300,12.6346),(108.1345,12.6372),(108.1400,12.6402),(108.1450,12.6436),(108.1488,12.6478),(108.1508,12.6530),(108.1518,12.6580),(108.1526,12.6617)])); HB=mem(XY([(108.1281,12.6483),(108.1300,12.6497),(108.1330,12.6511),(108.1370,12.6508),(108.1400,12.6505),(108.1440,12.6506),(108.1457,12.6484),(108.1474,12.6484),(108.1490,12.6492)]))
ZO={'o':[(108.1252,12.6472),(108.1278,12.6490),(108.1310,12.6507),(108.1352,12.6507),(108.1380,12.6405),(108.1340,12.6370),(108.1295,12.6344),(108.1262,12.6336),(108.1240,12.6400)],'golf':[(108.1357,12.6505),(108.1400,12.6503),(108.1440,12.6504),(108.1458,12.6482),(108.1476,12.6482),(108.1486,12.6474),(108.1448,12.6434),(108.1385,12.6394),(108.1383,12.6408)],'cbd':[(108.1478,12.6612),(108.1524,12.6612),(108.1515,12.6560),(108.1503,12.6505),(108.1488,12.6482),(108.1476,12.6490),(108.1465,12.6520),(108.1455,12.6560),(108.1462,12.6612)],'bt1':[(108.1380,12.6545),(108.1412,12.6545),(108.1432,12.6598),(108.1452,12.6613),(108.1388,12.6613)],'bt2':[(108.1249,12.6535),(108.1290,12.6565),(108.1325,12.6575),(108.1366,12.6575),(108.1362,12.6612),(108.1246,12.6612)],'kho':[(108.1390,12.6630),(108.1514,12.6628),(108.1528,12.6690),(108.1378,12.6690)]}
ZO={k:lon(Polygon(XY(q)).buffer(0).difference(HO_.buffer(22))) for k,q in ZO.items()}
i0=int(np.argmin([math.dist(p,TRU[-1]) for p in NO])); j0=int(np.argmin([math.dist(p,TRU[6]) for p in VB]))
NEN=Polygon(np.vstack([TRU[6:],NO[i0:],VB[j0:][::-1]])).buffer(0).union(ZO['o'].buffer(6)).difference(HO_.buffer(-3)); NENS=[g for g in (NEN.geoms if hasattr(NEN,'geoms') else [NEN]) if g.area>900]
for g in NENS: to(ng(g),(90,118,56)); phu(ng(g))
for k,c in(('o',(104,122,74)),('golf',(74,104,46)),('cbd',(112,130,86)),('bt1',(84,114,56)),('bt2',(84,114,56)),('kho',(150,152,148))): to(ng(ZO[k].buffer(4)),c); phu(ng(ZO[k].buffer(4)))
VEN=unary_union([HO_.buffer(34).difference(HO_.buffer(-2))]).intersection(unary_union([z.buffer(70) for k,z in ZO.items() if k!='kho']))
for g in (VEN.geoms if hasattr(VEN,'geoms') else [VEN]):
    if g.area>400: to(ng(g),(86,118,54)); phu(ng(g))
# hồ
cv2.fillPoly(al,[K(ng(HO_))],255,cv2.LINE_AA,4); cv2.fillPoly(col,[K(ng(HO_))],(20,80,90),cv2.LINE_AA,4); cv2.fillPoly(mt,[K(ng(HO_))],6,8,4)
bo=HO_.buffer(13)
for g in (bo.exterior.intersection(unary_union([z.buffer(75) for k,z in ZO.items() if k!='kho'])),):
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.length>60: P=np.array(q.coords); ke(P,(204,192,164),7); hang(P,9,3.2,8)
x_=np.array(s.xy(GK))-C0; DUONG=[(NO,36,9,6),(TRU,40,12,7),(VB,22,4,4),(HB,15,0,4)]
DB=unary_union([LineString(p).buffer(w/2+h+5) for p,w,_,h in DUONG]+[HO_.buffer(20)]); db=prep(DB)
trong=lambda z,P:all(z.contains(Point(p)) for p in P) and not db.intersects(Polygon(P))
TRL=LineString(TRU[:78]); AT=math.atan2(TRU[60][1]-TRU[5][1],TRU[60][0]-TRU[5][0])
# ---- khu ở: ô phố 132×64, 2 dãy nhà quay lưng, sân vườn giữa; công viên, trường, cụm căn hộ
def luoi(z,a0,bw,bd,rd,fn,nhua=(86,90,96)):
    c,q=math.cos(a0),math.sin(a0); cx,cy=z.centroid.x,z.centroid.y; W=lambda u,v:(cx+u*c-v*q,cy+u*q+v*c); R=max(math.hypot(x-cx,y-cy) for x,y in z.exterior.coords); n,m=int(R/(bw+rd))+1,int(R/(bd+rd))+1; m_=np.zeros((N,N),np.uint8); cv2.fillPoly(m_,[K(ng(z))],255,8,4); L=col.copy()
    for w_,cc in((rd+5,(176,172,162)),(rd,nhua)):
        for i in range(-n,n+1): cv2.polylines(L,[K([W((i-.5)*(bw+rd),-R),W((i-.5)*(bw+rd),R)])],False,cc,int(w_*S_),cv2.LINE_AA,4)
        for j in range(-m,m+1): cv2.polylines(L,[K([W(-R,(j-.5)*(bd+rd)),W(R,(j-.5)*(bd+rd))])],False,cc,int(w_*S_),cv2.LINE_AA,4)
    col[m_>0]=L[m_>0]; zz=prep(z.buffer(-3))
    for i in range(-n,n+1):
        for j in range(-m,m+1): fn(i,j,lambda u,v,i=i,j=j:W(i*(bw+rd)+u,j*(bd+rd)+v),bw,bd,a0,zz)
def vuon(w,bw,bd,n,c=(98,128,60)): to([w(-bw/2+3,-bd/2+3),w(bw/2-3,-bd/2+3),w(bw/2-3,bd/2-3),w(-bw/2+3,bd/2-3)],c); [cay(*w(rnd.uniform(-bw*.45,bw*.45),rnd.uniform(-bd*.43,bd*.43)),rnd.uniform(2.6,4.6)) for _ in range(n)]
def o_pho(i,j,w,bw,bd,a,zz):
    tam=w(0,0)
    if not zz.intersects(Point(tam).buffer(bw*.6)): return
    if TRL.distance(Point(tam))<62: return
    r=rnd.random(); day=zz.contains(Polygon([w(-bw/2,-bd/2),w(bw/2,-bd/2),w(bw/2,bd/2),w(-bw/2,bd/2)]))
    g=NHOM(*tam)
    if day and (i*3+j*5)%11==0:      # công viên có hồ/sân chơi
        vuon(w,bw,bd,46,(92,130,56)); ke([w(-bw*.45,-bd*.3),w(0,bd*.1),w(bw*.45,-bd*.25)],(206,196,170),3); ke([w(-bw*.3,bd*.42),w(0,bd*.1),w(bw*.3,bd*.42)],(206,196,170),3); P=[w(18*math.cos(t)*(1+.2*math.sin(3*t)),bd*.05+10*math.sin(t)) for t in np.linspace(0,6.28,30)]; to(P,(40,96,104)); return
    if day and (i*5+j*2)%17==3:      # trường học
        vuon(w,bw,bd,20,(104,132,64)); to([w(-bw*.42,-bd*.38),w(-bw*.02,-bd*.38),w(-bw*.02,bd*.38),w(-bw*.42,bd*.38)],(176,92,70)); to([w(-bw*.38,-bd*.30),w(-bw*.06,-bd*.30),w(-bw*.06,bd*.30),w(-bw*.38,bd*.30)],(84,140,70))
        for x,y,ww,dd in((bw*.22,bd*.28,bw*.4,11),(bw*.05,0,11,bd*.6),(bw*.40,0,11,bd*.6)): khoi(hcn(*w(x,y),a,ww,dd),15,1,(196,96,66),g)
        return
    if day and (i+2*j)%9==4:      # chung cư vườn
        vuon(w,bw,bd,26)
        for x in(-bw*.32,0,bw*.32): khoi(hcn(*w(x,0),a,17,bd*.62),rnd.choice((24,27.5,31)),3,(206,202,194),g); khoi(hcn(*w(x,0),a,7,bd*.2),34,3,(170,172,174),g)
        return
    for sg in(-1,1):
        u=-bw/2+6; tone=rnd.choice(NGOI)
        while u<bw/2-9:
            wd=rnd.choice((6.5,7,8,9.5)); dd=rnd.uniform(14,18); v=sg*(bd/2-6-dd/2); P=hcn(*w(u+wd/2,v),a,wd-.35,dd)
            if trong(zz,P):
                h=rnd.choice((7.4,10.6,10.6,13.8)); x,y=w(u+wd/2,v)
                if rnd.random()<.66: mai(x,y,a,wd-.35,dd,h,[q*rnd.uniform(.92,1.08) for q in (tone if rnd.random()<.7 else rnd.choice(NGOI))],g)
                else: khoi(P,h,1,rnd.choice(BANG),g); khoi(hcn(*w(u+wd/2,v+rnd.uniform(-3,3)),a,wd*.5,4),h+2.6,1,(150,150,148),g); rnd.random()<.4 and khoi(hcn(*w(u+wd/2,v-sg*3),a,wd*.7,4.5),h+.4,1,(92,128,66),g)
                rnd.random()<.55 and cay(*w(u+wd/2,sg*(bd/2-6-dd-4)),rnd.uniform(1.8,2.8))
            u+=wd+(0 if rnd.random()<.9 else 7)
    for u in np.arange(-bw/2+4,bw/2,11.5):
        for sg in(-1,1): p=w(u,sg*(bd/2-1.2)); zz.contains(Point(p)) and cay(*p,rnd.uniform(2.0,2.9))
luoi(ZO['o'],AT,132,64,13,o_pho)
# trục trung tâm: phố thương mại + tháp đôi
def doc(L,q): p=L.interpolate(q); p2=L.interpolate(min(q+2,L.length)); a=math.atan2(p2.y-p.y,p2.x-p.x); return p.x,p.y,a
for q in np.arange(36,TRL.length-30,23):
    x,y,a=doc(TRL,q); n=np.array([-math.sin(a),math.cos(a)])
    for sg in(-1,1):
        c=np.array([x,y])+n*sg*46; k=int(q/23)
        if not ZO['o'].contains(Point(c).buffer(16)): continue
        if k%4 in(0,1):
            if k%4==0: cc=c+np.array([math.cos(a),math.sin(a)])*11.5+n*sg*6; khoi(hcn(*cc,a,42,30),13,3,(196,190,178),NHOM(*c)); khoi(hcn(*cc,a,38,10),13.4,3,(96,130,70),NHOM(*c)); h=rnd.choice((72,80,88,96)); khoi(hcn(*cc,a,21,23),h,3 if k%8 else 2,(204,202,196),NHOM(*c)); khoi(hcn(*cc,a,10,12),h+6,3,(160,164,168),NHOM(*c))
        else: khoi(hcn(*c,a,21.5,17),rnd.choice((14,17.5)),1,rnd.choice(NGOI),NHOM(*c)); to(hcn(*(c-n*sg*13),a,22,7),(198,178,146))
# ---- sân golf
zg=ZO['golf']; GF=prep(zg.buffer(-22)); dt0=cv2.GaussianBlur(G_.normal(0,1,(N//16,N//16)).astype(np.float32),(0,0),7); dt0=cv2.resize(dt0/dt0.std(),(N,N)); m_=np.zeros((N,N),np.uint8); cv2.fillPoly(m_,[K(ng(zg))],255,8,4); k=m_>0; col[k]=np.clip(col[k]+dt0[k][:,None]*np.array([7,8,4]),0,255).astype(np.uint8)
gx,gy=zg.centroid.x,zg.centroid.y; mn=zg.minimum_rotated_rectangle.exterior.coords; e0=max(((mn[i],mn[i+1]) for i in range(4)),key=lambda e:math.dist(*e)); ag=math.atan2(e0[1][1]-e0[0][1],e0[1][0]-e0[0][0]); GA=[math.cos(ag),math.sin(ag)]
FW=[]; thu=0
while len(FW)<13 and thu<4000:
    thu+=1; x,y=rnd.uniform(zg.bounds[0],zg.bounds[2]),rnd.uniform(zg.bounds[1],zg.bounds[3]); a=ag+rnd.choice((0,0,math.pi/2,.5,-.5))+rnd.uniform(-.3,.3); L=rnd.choice((150,230,300,340)); k=rnd.uniform(-1,1)*L*.22; P=[(x+(t-.5)*L*math.cos(a)-k*math.sin(math.pi*t)*math.sin(a),y+(t-.5)*L*math.sin(a)+k*math.sin(math.pi*t)*math.cos(a)) for t in np.linspace(0,1,22)]
    Q=LineString(P).buffer(27)
    if GF.contains(LineString(P)) and all(Q.distance(f)>9 for f,_ in FW): FW.append((Q,P))
for Q,P in FW:
    ke(P,(96,132,56),56); ke(P,(112,150,64),38)
    L=LineString(P)
    for q in np.arange(0,L.length,11):      # vệt cắt cỏ
        if int(q/11)%2: a=L.interpolate(q); b=L.interpolate(q+11); cv2.line(col,tuple(map(int,K([(a.x,a.y)])[0])),tuple(map(int,K([(b.x,b.y)])[0])),(122,160,72),int(34*S_),cv2.LINE_AA,4)
    e=P[-1]; cv2.circle(col,tuple(map(int,K([e])[0])),int(15*S_*16),(128,178,84),-1,cv2.LINE_AA,4); cv2.circle(col,tuple(map(int,K([P[0]])[0])),int(7*S_*16),(130,172,86),-1,cv2.LINE_AA,4)
    for _ in range(5): t=rnd.choice((-1,-2,-1,9,13)); c=np.array(P[t])+np.array([rnd.uniform(-1,1),rnd.uniform(-1,1)])*27; R=[(c[0]+(9+3*math.sin(3*u+1))*math.cos(u),c[1]+(6+2*math.cos(2*u))*math.sin(u)) for u in np.linspace(0,6.28,24)]; to(R,(228,214,176))
AO=[]
for _ in range(500):
    if len(AO)>=5: break
    x,y=rnd.uniform(zg.bounds[0],zg.bounds[2]),rnd.uniform(zg.bounds[1],zg.bounds[3]); a,b=rnd.uniform(45,85),rnd.uniform(20,34); f=rnd.uniform(0,6); P=Polygon([(x+a*math.cos(t)*(1+.25*math.sin(3*t+f)),y+b*math.sin(t)*(1+.2*math.cos(2*t+f))) for t in np.linspace(0,6.28,60)[:-1]]).buffer(0)
    if GF.contains(P) and all(P.distance(q)>1 for q,_ in FW) and all(P.distance(q)>60 for q in AO): AO.append(P)
for P in AO: ke(ng(P),(150,164,92),7,True); to(ng(P),(20,78,86)); cv2.fillPoly(mt,[K(ng(P))],6,8,4); hang(ng(P),13,2.8,9)
for _ in range(5200):
    x,y=rnd.uniform(zg.bounds[0],zg.bounds[2]),rnd.uniform(zg.bounds[1],zg.bounds[3]); p=Point(x,y)
    if zg.contains(p) and dt0[int((1-y/RR)*N/2),int((x/RR+1)*N/2)]>-.2 and all(q.distance(p)>2 for q,_ in FW) and all(q.distance(p)>6 for q in AO): cay(x,y,rnd.uniform(2.8,5.2))
CLB=XY([(108.1392,12.6493)])[0]; to([(CLB[0]+70*math.cos(t),CLB[1]+46*math.sin(t)) for t in np.linspace(0,6.28,40)],(190,180,158))
for dx,dy,w,d,a,h in((0,0,74,20,.1,11),(-30,-20,24,40,.1,9),(34,-16,22,34,.35,9),(0,16,40,12,.1,7)): khoi(hcn(CLB[0]+dx,CLB[1]+dy,a,w,d),h,7,(214,206,190),2); khoi(hcn(CLB[0]+dx,CLB[1]+dy,a,w*.6,d*.5),h+2.4,7,(232,228,218),2)
# ---- biệt thự ven hồ: dãy cong theo bờ nước
for zk in('bt1','bt2'):
    z=ZO[zk]; 
    for n_,off in enumerate((34,92,150,208,266,324,382,440)):
        vg=HO_.buffer(off+22,resolution=32).exterior.intersection(z.buffer(-10)); gs=vg.geoms if hasattr(vg,'geoms') else [vg]
        for g in gs:
            if g.length<50: continue
            P=np.array(g.coords); ke(P,(176,172,160),12); ke(P,(96,100,104),7.5); hang(P,9,2.5,5.5); hang(P,9,2.5,-5.5)
            for sg in(-1,1):
                for q in np.arange(11,g.length-9,19):
                    x,y,a=doc(g,q); c=(x-math.sin(a)*sg*18,y+math.cos(a)*sg*18); Q=hcn(*c,a,12,13)
                    if trong(z,Q) and all(not(hb[min(N-1,int((1-v/RR)*N/2)),min(N-1,int((u/RR+1)*N/2))]>0) for u,v in Q):
                        mai(*c,a+rnd.uniform(-.06,.06),rnd.uniform(10.5,13),rnd.uniform(10,13),rnd.choice((7,7.6,10.4)),rnd.choice(NGOI),NHOM(*c),3.4); rnd.random()<.45 and (to(hcn(c[0]-math.sin(a)*sg*10.5,c[1]+math.cos(a)*sg*10.5,a,8,3.6),(64,164,190))); cay(c[0]+8.5*math.cos(a),c[1]+8.5*math.sin(a),rnd.uniform(2,3.2))
    for _ in range(700):
        x,y=rnd.uniform(z.bounds[0],z.bounds[2]),rnd.uniform(z.bounds[1],z.bounds[3])
        if z.contains(Point(x,y)) and hb[int((1-y/RR)*N/2),int((x/RR+1)*N/2)]==0 and col[int((1-y/RR)*N/2),int((x/RR+1)*N/2),1]>col[int((1-y/RR)*N/2),int((x/RR+1)*N/2),2]+20: cay(x,y,rnd.uniform(2,3.8))
# ---- trung tâm thương mại – tài chính cạnh nút giao
def cbd(i,j,w,bw,bd,a,zz):
    P=[w(-bw/2,-bd/2),w(bw/2,-bd/2),w(bw/2,bd/2),w(-bw/2,bd/2)]; t=w(0,0)
    if not zz.contains(Polygon(P)) or db.intersects(Polygon(P).buffer(-8)): return zz.contains(Point(t)) and vuon(w,bw*.8,bd*.8,16,(96,132,60))
    g=NHOM(*t); to([w(-bw*.49,-bd*.49),w(bw*.49,-bd*.49),w(bw*.49,bd*.49),w(-bw*.49,bd*.49)],(190,182,166)); to([w(-bw*.26,-bd*.24),w(bw*.26,-bd*.24),w(bw*.26,bd*.24),w(-bw*.26,bd*.24)],(100,138,62)); [cay(*w(rnd.uniform(-bw*.24,bw*.24),rnd.uniform(-bd*.2,bd*.2)),rnd.uniform(2.4,3.6)) for _ in range(16)]
    h0=rnd.choice((17,21,25))
    for x,y,ww,dd in((0,-bd*.37,bw*.86,17),(0,bd*.37,bw*.86,17),(-bw*.37,0,16,bd*.6)): khoi(hcn(*w(x,y),a,ww,dd),h0,3,(206,204,198),g); khoi(hcn(*w(x,y),a,ww*.8,dd*.45),h0+.5,3,(104,138,76),g)
    d=math.dist(t,XY([(108.1512,12.6600)])[0]); H=max(62,176-d*.16)+rnd.uniform(-8,18); x,y=w(bw*.33,-bd*.10); m=2 if rnd.random()<.6 else 3
    khoi(hcn(x,y,a,34,36),20,2,(180,184,188),g); khoi(hcn(x,y,a,25,27),H,m,(196,200,204),g); khoi(hcn(x,y,a,19,20),H+7,m,(206,208,210),g); khoi(hcn(x,y,a,8,8),H+15,m,(150,154,160),g)
    if (i+j)%2==0: x,y=w(-bw*.08,bd*.30); khoi(hcn(x,y,a,23,20),H*.72,5-m,(200,200,196),g); khoi(hcn(x,y,a,12,10),H*.72+6,3,(160,164,168),g)
luoi(ZO['cbd'],.06,104,92,17,cbd)
CT=XY([(108.1470,12.6505)])[0]
# ---- trung tâm logistics – cảng cạn phía bắc đường nối
def kho(i,j,w,bw,bd,a,zz):
    P=[w(-bw/2,-bd/2),w(bw/2,-bd/2),w(bw/2,bd/2),w(-bw/2,bd/2)]; Q=Polygon(P)
    if not zz.contains(Q) or db.intersects(Q): return
    to(P,(164,166,162))
    if (i*2+j)%7==0:
        for u in np.arange(-bw*.44,bw*.44,13.2):
            for v in np.arange(-bd*.40,bd*.40,3.0): rnd.random()<.85 and khoi(hcn(*w(u+6,v),a,12.2,2.5),rnd.choice((2.6,5.2,7.8,10.4)),4,rnd.choice([(178,64,42),(34,92,150),(206,154,48),(44,120,88),(150,48,56),(196,198,196)]),NHOM(*w(0,0)))
    else: khoi([w(-bw*.45,-bd*.30),w(bw*.45,-bd*.30),w(bw*.45,bd*.36),w(-bw*.45,bd*.36)],12,4,rnd.choice([(206,210,212),(196,202,206),(172,186,196)]),NHOM(*w(0,0))); [khoi(hcn(*w(u,bd*.03),a,2.4,bd*.6),12.9,4,(226,228,228),NHOM(*w(0,0))) for u in np.arange(-bw*.40,bw*.42,16)]; [khoi(hcn(*w(u,-bd*.38),a+math.pi/2,11,2.5),3.8,4,rnd.choice([(230,230,228),(40,90,150),(180,50,44)]),NHOM(*w(0,0))) for u in np.arange(-bw*.4,bw*.4,9) if rnd.random()<.5]
luoi(ZO['kho'],-.02,168,104,22,kho,(96,100,104))
# ---- sân bay: T1 mở rộng + T2, sân đỗ, đường cất hạ cánh 2, máy bay
A1=np.array(s.xy((108.1065347,12.6685543)))-C0; A2=np.array(s.xy((108.1340332,12.6681052)))-C0; u_=(A2-A1)/np.linalg.norm(A2-A1); n_=np.array([-u_[1],u_[0]]); T1=np.array(s.xy((108.11763,12.66488)))-C0; GO=math.atan2(u_[1],u_[0]); WT=lambda a,b:tuple(T1+u_*a+n_*b)
def tam(a0,a1,b0,b1,c): P=[WT(a0,b0),WT(a1,b0),WT(a1,b1),WT(a0,b1)]; to(P,c); phu(P)
tam(-210,-70,30,150,(186,184,176)); tam(170,490,66,240,(188,186,178)); tam(316,344,236,400,(96,100,106)); tam(-260,520,-112,-34,(96,116,66)); tam(-230,500,-64,-44,(92,96,102)); tam(-200,470,-106,-72,(112,116,120))
for v in np.arange(-190,470,5.4):
    for b in(-100,-80): rnd.random()<.62 and khoi(hcn(*WT(v,b),GO+math.pi/2,4.5,1.9),1.5,4,rnd.choice([(230,230,230),(50,54,60),(170,40,40),(40,80,150),(190,192,196)]),7)
R1=A1+n_*430; R2=A2+n_*430
for w,c in((150,(120,146,78)),(60,(88,94,102))): P=[R1+n_*w/2,R2+n_*w/2,R2-n_*w/2,R1-n_*w/2]; to(P,c); phu(P)
for q in np.arange(120,np.linalg.norm(R2-R1)-120,60): ke([R1+u_*q,R1+u_*(q+32)],(236,236,230),1.6)
for sg in(-1,1): ke([R1+n_*27*sg,R2+n_*27*sg],(232,232,226),1.4)
def vom(a,b,w,d,h,vm,nh,g):
    khoi(hcn(*WT(a,b),GO,w,d),h,7,(226,228,230),g); k=nh*14
    for i in range(k): x=-w/2-6+(w+12)*(i+.5)/k; khoi(hcn(*WT(a+x,b),GO,(w+12)/k+.4,d+18),h+vm*abs(math.sin(math.pi*(i+.5)/14)),7,(238,238,236),g)
vom(330,42,250,62,19,9,7,7); khoi(hcn(*WT(330,112),GO,16,86),11,7,(230,232,234),7)
def mb(x,y,a):
    c,q=math.cos(a),math.sin(a); F=lambda P:[(x+u*c-v*q,y+u*q+v*c) for u,v in P]; w=(244,245,247)
    khoi(F([(4,1.6),(-3,1.6),(-6,17),(-4,17)]),4.2,4,(206,210,214),7); khoi(F([(4,-1.6),(-3,-1.6),(-6,-17),(-4,-17)]),4.2,4,(206,210,214),7); khoi(F([(18,0),(16,1.6),(12,1.95),(-9,1.95),(-17,.6),(-18,0),(-17,-.6),(-9,-1.95),(12,-1.95),(16,-1.6)]),5.3,4,w,7); khoi(F([(-14,1),(-17.5,6.4),(-18.8,6.4),(-17.4,0),(-18.8,-6.4),(-17.5,-6.4),(-14,-1)]),5.8,4,(206,210,214),7); khoi(F([(-13,.35),(-18.5,.35),(-18.5,-.35),(-13,-.35)]),11.2,4,(10,84,140),7)
for a,b,g in((300,95,0),(300,140,0),(360,95,math.pi),(360,140,math.pi),(225,100,-math.pi/2),(265,100,-math.pi/2),(405,100,-math.pi/2),(445,100,-math.pi/2)): mb(*WT(a,b),GO+g)
# ---- ga hành khách + đường sắt
SA=LineString(XY(cat(SAT,(108.1215,12.6275),(108.1570,12.6750)))); ke(np.array(SA.coords),(120,116,104),16); phuke(np.array(SA.coords),16); ke(np.array(SA.coords),(150,144,134),7)
for sg in(-.9,.9): ke(np.array(SA.parallel_offset(abs(sg),'left' if sg>0 else 'right').coords),(92,88,84),.8)
qk=SA.project(Point(*(np.array(s.xy(GK))-C0))); x,y,a=doc(SA,qk); sg=1 if HO_.distance(Point(x-math.sin(a)*60,y+math.cos(a)*60))<HO_.distance(Point(x+math.sin(a)*60,y-math.cos(a)*60)) else -1; OF=lambda u,v:(x+u*math.cos(a)-sg*v*math.sin(a),y+u*math.sin(a)+sg*v*math.cos(a))
P=[OF(-300,46),OF(300,46),OF(300,300),OF(-300,300)]; to(P,(200,190,172)); phu(P)
for a0,a1 in((-285,-120),(120,285)): to([OF(a0,140),OF(a1,140),OF(a1,284),OF(a0,284)],(92,96,102))
for a0,a1 in((-95,-34),(34,95)): to([OF(a0,134),OF(a1,134),OF(a1,168),OF(a0,168)],(92,128,60)); to([OF(a0,212),OF(a1,212),OF(a1,282),OF(a0,282)],(92,128,60))
cv2.circle(col,tuple(map(int,K([OF(0,190)])[0])),int(27*S_*16),(50,130,150),-1,cv2.LINE_AA,4)
for i in range(12): b_=-31+62*(i+.5)/12; khoi(hcn(*OF(0,21+b_),a,400,62/12+.3),7+22.9*math.sqrt(max(0,1-(b_/31)**2)),7,(206,222,230) if i%3 else (240,240,238),7)
khoi(hcn(*OF(0,82),a,308,54),21,7,(236,236,234),7); khoi(hcn(*OF(0,84),a,110,84),34,7,(240,240,238),7)
for i in range(14): khoi(hcn(*OF(-55+110*(i+.5)/14,84),a,8.4,88),34+15*math.sin(math.pi*(i+.5)/14),7,(242,242,240),7)
for q in(-78,78): khoi(hcn(*OF(q,100),a,15,15),54,7,(236,236,232),7); khoi(hcn(*OF(q,100),a,8,8),66,7,(226,178,70),7)
for q in np.arange(-282,283,3):
    if abs(q)>122:
        for r_ in range(7): rnd.random()<.7 and khoi(hcn(*OF(q,148+r_*20),a,1.9,4.5),1.5,4,rnd.choice([(230,230,230),(50,54,60),(170,40,40),(40,80,150)]),7)
for sg_ in(-1,1):
    for x_ in np.arange(26,104,9.5): [cay(*OF(sg_*x_,v),3.6) for v in(138,164,216,232,248,264,279)]
# ---- ga hàng hoá: ngay nút giao cao tốc, cuối tuyến nối đại lộ Đông Tây
qh=SA.project(Point(*(np.array(s.xy(GH))-C0))); xh,yh,ah=doc(SA,qh); sh=1 if -math.sin(ah)<0 else -1; OH=lambda u,v:(xh+u*math.cos(ah)-sh*v*math.sin(ah),yh+u*math.sin(ah)+sh*v*math.cos(ah))
P=[OH(-570,6.5),OH(570,6.5),OH(570,214),OH(-570,214)]; to(P,(182,176,164)); phu(P)
for b0,b1 in((112,124),(184,206)): to([OH(-570,b0),OH(570,b0),OH(570,b1),OH(-570,b1)],(92,96,102))
for q in np.arange(-540,541,13.6):
    if abs((q+540)%180-90)<9: continue
    for j_ in range(5):
        for c in range(3): khoi(hcn(*OH(q,42+j_*14-2.6+c*2.6),ah,12.2,2.44),2.6*rnd.choice((2,3,3,4,5)),4,rnd.choice([(178,64,42),(34,92,150),(206,154,48),(44,120,88),(150,48,56),(196,198,196)]),7)
for i in range(8): khoi(hcn(*OH(-478+i*136,154),ah,120,54),13,4,((160,58,48),(206,210,212),(170,176,182),(206,210,212))[i%4],7)
khoi(hcn(*OH(-528,150),ah,30,20),54,2,(220,224,228),7)
# ---- đường chính (vẽ sau cùng trên mặt đất)
nha0=hb>0
for P,w,dp,he in DUONG: duong(P,w,dp,he)
for c in(TRU[78],NO[np.argmin([math.dist(p,TRU[-1]) for p in NO])]):      # vòng xoay
    for r,cc in((40,(184,180,170)),(34,(80,84,90)),(17,(104,142,66))): cv2.circle(col,tuple(map(int,K([c])[0])),int(r*S_*16),cc,-1,cv2.LINE_AA,4)
    [cay(c[0]+11*math.cos(t),c[1]+11*math.sin(t),3) for t in np.arange(0,6.28,.7)]
# bến thuyền + thuyền
for k in range(46):
    for _ in range(60):
        x,y=rnd.uniform(HO_.bounds[0],HO_.bounds[2]),rnd.uniform(HO_.bounds[1],-400+1200)
        if HO_.buffer(-40).contains(Point(x,y)): break
    a=rnd.uniform(0,6.28); L=rnd.choice((9,12,18)); khoi([(x+L*math.cos(a),y+L*math.sin(a)),(x-L*.4*math.cos(a)-2*math.sin(a),y-L*.4*math.sin(a)+2*math.cos(a)),(x-L*.4*math.cos(a)+2*math.sin(a),y-L*.4*math.sin(a)-2*math.cos(a))],1.6,4,(246,246,242),1); khoi(hcn(x,y,a,L*.5,.7),L*.9,4,(250,250,248),1)
# ---- rừng cây công viên ở mọi chỗ còn trống
vb=[z.bounds for z in NENS]; dt1=cv2.resize(cv2.GaussianBlur(G_.normal(0,1,(512,512)).astype(np.float32),(0,0),9),(N,N)); dt1/=dt1.std(); pz=[prep(g.buffer(-5)) for g in NENS]; ZP=prep(unary_union([ZO[k] for k in('o','golf','cbd','bt1','bt2')]))
for _ in range(60000):
    x,y=rnd.uniform(-2200,2200),rnd.uniform(-2000,1600); X,Y=int((x/RR+1)*N/2),int((1-y/RR)*N/2)
    if al[Y,X]<200 or mt[Y,X]==6 or hb[Y,X]>0 or dt1[Y,X]<-.55: continue
    c=col[Y,X]
    if int(c[1])>int(c[2])+25 and int(c[1])>int(c[0])+10 and not ZP.contains(Point(x,y)): cay(x,y,rnd.uniform(2.6,4.8))
# ---- cây
h0=hb.copy(); dem=0
for x,y,r in CAYS:
    X,Y=(x/RR+1)*N/2,(1-y/RR)*N/2; q=int(r*S_)+1; X0,Y0=int(X),int(Y)
    if X0-q<0 or Y0-q<0 or X0+q>=N or Y0+q>=N or h0[Y0,X0]>0 or mt[Y0,X0]==6: continue
    yy,xx=np.mgrid[-q:q+1,-q:q+1]/S_; d=np.hypot(xx,yy)/r*(1+.16*np.sin(3*np.arctan2(yy,xx)+x)+.10*np.sin(5*np.arctan2(yy,xx)+y)); b=np.sqrt(np.clip(1-d*d,0,1)); Q=np.s_[Y0-q:Y0+q+1,X0-q:X0+q+1]; mm=(d<1)&(h0[Q]<.1)&(mt[Q]!=6); H=r*.8+b*r*1.35
    mm&=H>hb[Q]; hb[Q][mm]=H[mm]; gid[Q][mm]=8; mt[Q][mm]=5; roof[Q][mm]=(np.array([(58,84,40),(72,98,46),(50,78,42),(88,108,52)][int(abs(x*7+y*3))%4])*rnd.uniform(.85,1.15)+(b[...,None]-.6)*16).clip(0,255)[mm]; dem+=1
print('cay',dem,'nha',int((hb>0).sum()*(1/S_)**2))
n1=cv2.resize(G_.normal(0,9,(N//4,N//4)).astype(np.float32),(N,N))+G_.normal(0,5,(N,N)).astype(np.float32); g=(col[...,1].astype(np.int16)>col[...,2].astype(np.int16)+18)
for c in range(3): q=col[...,c].astype(np.float32); q+=n1*np.where(g,(.9,1.,.5)[c],.4); col[...,c]=np.clip(q,0,255).astype(np.uint8)
hb[al<20]=0; al=cv2.GaussianBlur(al,(0,0),3); al[mt==6]=255
ao=cv2.GaussianBlur(np.minimum(hb,16),(0,0),2.6*S_); ao=np.clip(ao/11*255,0,255).astype(np.uint8)
jd='/root/w3/d/'; np.dstack([col,al]).tofile(jd+'k0c.bin'); np.dstack([roof,gid]).tofile(jd+'k0r.bin'); hb.tofile(jd+'k0h.bin'); ao.tofile(jd+'k0a.bin'); mt.tofile(jd+'k0m.bin')
# nền: đất trơn + mặt hồ phẳng
Z=1200; g=np.linspace(-1,1,Z); X,Y=np.meshgrid(C0[0]+g*RR,C0[1]-g*RR); z=cv2.GaussianBlur(s.cao(X,Y).astype(np.float32),(0,0),9); mh=np.zeros((Z,Z),np.uint8); cv2.fillPoly(mh,[np.round(px(ng(HO_))*Z/N*16).astype(np.int32)],255,8,4); zh=float(np.percentile(z[mh>0],35)); d=cv2.distanceTransform((mh==0).astype(np.uint8),cv2.DIST_L2,5)*2*RR/Z; w=np.clip(d/120,0,1); w=w*w*(3-2*w); z=zh*(1-w)+z*w+.8*(w>0)*np.clip(d/10,0,1); z[mh>0]=zh; z.astype(np.float32).tofile(jd+'k0z.bin')
f=np.abs(np.fft.fftfreq(1024)*1024)[:,None]**2+np.abs(np.fft.fftfreq(1024)*1024)[None]**2; F0=np.fft.fft2(G_.normal(0,1,(1024,1024)))*np.where(f>0,1/np.maximum(f,1)**.85,0)*(f<4000); m=np.real(np.fft.ifft2(F0)); r=np.argsort(np.argsort(m.ravel())).reshape(m.shape)/m.size; (r*255).astype(np.uint8).tofile(jd+'may.bin')
json.dump(dict(c=[float(v) for v in C0],R=RR,N=N,Z=Z,zh=zh,duong=[[list(map(float,q)) for q in (np.asarray(P)+C0)] for P in(NO,TRU,VB,HB)]),open('/root/w3/tp.json','w'))
cv2.imwrite('/tmp/tp.jpg',cv2.resize(np.where(hb[...,None]>0,roof,col)[...,::-1],(2000,2000),interpolation=cv2.INTER_AREA))
