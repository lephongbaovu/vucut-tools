# đạo cụ đúng tỉ lệ thật (mét × MT)
import base64
from nen import *
_d=open('/root/phim/docu.py').read(); FB=bpy.data.fonts.load('/root/.vucut/repo/engine/assets/fonts/BeVietnamPro-ExtraBold.ttf')
exec(_s[_s.index("def emi(n,c,s):"):_s.index("COL=bpy")]) if 'emi' not in globals() else None
def chu(n,t,c_,m,day=.1,f=None):
    c=bpy.data.curves.new(n,'FONT'); c.body=t; c.font=f or FB; c.size=c_; c.extrude=day/2; c.align_x='CENTER'; o=bpy.data.objects.new(n,c); COL.objects.link(o); c.materials.append(m); return o
for n,c,r in (('trang',(.70,.69,.66),.55),('bt',(.16,.16,.165),.75),('go',(.17,.08,.035),.6),('dovn',(.55,.02,.015),.4),('thep',(.45,.47,.50),.4),('kinh',(.04,.08,.11),.1),('xanhla',(.10,.34,.03),.7),('datdo',(.30,.15,.07),.95)): M[n]=pm(n,c,r)
M['cua']=M['kinh']; M['chutrang']=emi('chutrang',(1,.95,.85),1.4); M['den']=emi('den',(1,.8,.5),8); M['denhau']=emi('denhau',(1,.05,.02),5); M['dong']=M['thep']; M['nhakinh']=pm('nhakinh',(.78,.90,.88),.10,0,Alpha=.35); M['tranh']=None
MAUC=[pm(f'cont{i}',c,.5) for i,c in enumerate([(.50,.07,.03),(.03,.16,.40),(.70,.40,.04),(.05,.30,.15),(.6,.6,.58)])]
_t=_d[_d.index("def tranh_():"):_d.index("M['tranh']=tranh_()")].replace('(150,9,9)','(9000,500,500)').replace('default_value=.012','default_value=.00006'); exec(_t+"\nM['tranh']=tranh_()")
hz=lambda p:float(hm(np.array([p[0]]),np.array([p[1]]))[0])
# ---- cửa khẩu
CKZ=float(np.max(cao2(CK[0]+.05*np.cos(np.arange(0,6.3,.4)),CK[1]+.05*np.sin(np.arange(0,6.3,.4)))))+.0014
def ckp(u,v): return np.array([CK[0]+u*math.cos(GOC)-v*math.sin(GOC),CK[1]+u*math.sin(GOC)+v*math.cos(GOC)])
def cuakhau():
    g=Gop(); m=MT; g.hop(0,0,-.012,470*m,230*m,.012,'bt'); g.hop(0,0,-.012,500*m,256*m,.0118,'co')
    for s_ in (-1,1): g.hop(0,s_*86*m,0,420*m,30*m,.15*m,'co')
    t=np.linspace(-1,1,33); v=[]
    for dx in (-22,22):
        for dz in (0,2.2): v+=[(dx*m,62*q*m,(17+9*(1-q*q)+dz)*m) for q in t]
    f=[]; 
    for a,b_ in ((0,2),(1,3),(0,1),(2,3)): f+=[(a*33+j,a*33+j+1,b_*33+j+1,b_*33+j) for j in range(32)]
    g.them(v,f,'trang')
    for y in (-56,-34,-12,12,34,56):
        for x in (-15,15): g.tru(x*m,y*m,0,1.1*m,(17+8*(1-(y/62)**2))*m,'trang',12)
    for y in (-45,-23,0,23,45):
        g.hop(0,y*m,0,20*m,4.5*m,4*m,'kinh'); g.hop(0,y*m,4*m,21*m,5.5*m,.5*m,'trang')
    g.hop(22.5*m,0,16*m,1.2*m,84*m,9.5*m,'dovn'); g.hop(-22.5*m,0,16*m,1.2*m,84*m,9.5*m,'dovn')
    for s_,w in ((1,70),(-1,70)):      # nhà liên ngành hai bên
        for x in (-70,0,70): 
            g.hop(x*m,s_*86*m,0,52*m,20*m,12*m,'w1' if x else 'w3'); g.hop(x*m,s_*86*m,12*m,54*m,22*m,.9*m,'mai')
    for x in range(-215,216,11):
        for y in (-34,-12,12,34):
            if abs(x)>30: g.hop(x*m,y*m,.02*m,4.5*m,.35*m,.05*m,'vach_')
    for s_ in (-1,1):           # bãi xe, container, kho ngoại quan
        for k in range(9): g.hop((s_*(120)+(k-4)*7)*m,s_*56*m,.02*m,.3*m,17*m,.05*m,'vach_')
    o=g.xong('cuakhau',(*CK,CKZ),GOC)
    k=Gop()
    for s_ in (-1,1):
        for x in (150,196): k.hop(s_*x*m,-s_*62*m,0,38*m,50*m,11*m,'trang'); k.hop(s_*x*m,-s_*62*m,11*m,39*m,51*m,.8*m,'ton'); [k.hop((s_*x-14+q*9.3)*m,-s_*(62-25.3)*m,0,6*m,.4*m,5*m,'thep') for q in range(4)]
        for a in range(10):
            for l in range(1+(a*7+(s_>0)*3)%3): k.hop(s_*(98+a*4)*m*1.0,s_*76*m+0,l*2.6*m,2.45*m,12.2*m,2.6*m,MAUC[(a+l*2)%5])
    o2=k.xong('kho',(*CK,CKZ),GOC)
    for s_ in (1,-1): c=chu('ck','CỬA KHẨU ĐẮK RUÊ',7.6*m,M['chutrang'],.3*m); c.parent=o; c.location=(s_*23.4*m,0,17.8*m); c.rotation_euler=(math.pi/2,0,s_*math.pi/2)
    return o
def xe(n,i):
    g=Gop(); m=MT*1.15; g.hop(-1*m,0,1.1*m,12.2*m,2.5*m,2.7*m,MAUC[i%5]); g.hop(7*m,0,.6*m,2.4*m,2.5*m,3.0*m,'trang'); g.hop(8.25*m,0,1.9*m,.1*m,2.3*m,1.2*m,'kinh'); g.hop(0,0,.5*m,15*m,2*m,.6*m,'kinh')
    for y in (-.9,.9): g.hop(8.3*m,y*m,.9*m,.1*m,.4*m,.3*m,'den'); g.hop(-7.2*m,y*m,.9*m,.1*m,.4*m,.3*m,'denhau')
    for x in (-5.5,-4,4,6.8):
        for y in (-1.1,1.1): g.hop(x*m,y*m,0,1*m,.4*m,1*m,'kinh')
    return g.xong(n)
def oto(n,i):
    g=Gop(); m=MT*1.2; c=[MAUC[0],M['trang'],M['thep'],MAUC[1],M['kinh']][i%5]; g.hop(0,0,.35*m,4.4*m,1.8*m,.75*m,c); g.hop(-.2*m,0,1.1*m,2.4*m,1.6*m,.6*m,'kinh'); g.hop(-.2*m,0,1.7*m,2.2*m,1.5*m,.06*m,c)
    for x in (-1.4,1.4):
        for y in (-.8,.8): g.hop(x*m,y*m,0,.65*m,.25*m,.65*m,'kinh')
    return g.xong(n)
# ---- khu nông nghiệp công nghệ cao: 2×4 cụm nhà kính + nhà máy chế biến + bồn
def nongnghiep():
    g=Gop(); m=MT; z0=0; t=np.linspace(0,math.pi,9); NZ=float(np.max(hm(*np.array([list(p) for p in NTP.exterior.coords]).T)))+.0003
    g.hop(0,.002,-.010,.132,.084,.0101,'co'); 
    for a in (-.034,0,.034): g.hop(a,.002,0,.0024,.080,.00012,'nhua')
    g.hop(0,-.0005,0,.130,.0030,.00013,'nhua')
    for a in range(4):
        for b_ in range(2):
            if (a,b_)==(0,1): continue
            X0=-.0510+a*.034; Y0=-.0205+b_*.0420-.0005
            g.hop(X0,Y0,.00005,.0285,.0345,.0001,'trang')
            for k in range(9):
                X=X0-.0124+k*.0031; LL=.0165; v=[(X+.00148*math.cos(q),Y0+s*LL,.0009+.0011*math.sin(q)) for s in (-1,1) for q in t]+[(X+s1*.00148,Y0+s*LL,0.0001) for s in (-1,1) for s1 in (1,-1)]
                g.them(v,[(j,j+1,10+j,9+j) for j in range(8)]+[(18,0,9,20),(8,19,21,10+7)],'nhakinh'); g.hop(X,Y0,.00015,.0022,LL*1.96,.00035,'xanhla')
                for q in range(8): y=Y0-LL+q*2*LL/7; w=[(X+r*math.cos(p),y+d,.0009+(r-.0004)*math.sin(p)) for r in (.00152,) for d in (-.00006,.00006) for p in t]; g.them(w,[(j,j+1,10+j,9+j) for j in range(8)],'trang')
    X0,Y0=-.0510,.0210      # chế biến sâu
    g.hop(X0,Y0,.00005,.0285,.0345,.0001,'he'); g.hop(X0+.003,Y0-.005,0,.019,.015,12*m,'trang'); g.hop(X0+.003,Y0-.005,12*m,.0195,.0155,.8*m,'ton'); g.hop(X0+.003,Y0+.0085,0,.019,.0062,16*m,'w3'); g.hop(X0+.003,Y0+.0085,16*m,.0195,.0066,.7*m,'mai')
    for k in range(4): g.tru(X0-.0105,Y0-.011+k*.0046,0,5.5*m,17*m,'thep',20); g.tru(X0-.0105,Y0-.011+k*.0046,17*m,5.5*m,3*m,'thep',20,.6*m)
    for k in range(10): g.hop(X0-.004+k*.0016,Y0-.005,12.9*m,.0012,.0135,.4*m,'kinh')
    return g.xong('nong',(*NT,NZ),GN),NZ
# ---- buôn du lịch ven sông
def buon():
    R_=[]; m=MT; k_=.0
    def nha(n,p,l,rz):
        g=Gop(); w=6.2*m; l=l*m
        for i in range(int(l/(3*m))+1):
            for s in (-1,1): g.tru(-l/2+i*3*m,s*2.6*m,-1*m,.22*m,3.2*m,'go',6)
        g.hop(0,0,2.1*m,l+2*m,7*m,.35*m,'go'); g.hop(0,0,2.45*m,l,5.6*m,2.5*m,'go')
        for i in range(int(l/(3.2*m))): g.hop(-l/2+(1.9+i*3.2)*m,0,3.2*m,1.1*m,5.75*m,1.1*m,'kinh')
        e=[(-5,4.7),(0,10.2),(5,4.7),(4.5,4.4),(0,9.5),(-4.5,4.4)]; v=[(s*(l/2+(2+1.8*(z>7))*m),y*m,z*m) for s in (-1,1) for y,z in e]; g.them(v,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(0,1,4,5),(1,2,3,4),(6,7,10,11),(7,8,9,10)],'tranh')
        for q in range(5): g.hop(l/2+(1.2+q*.5)*m,0,(1.9-q*.4)*m,.5*m,2.2*m,.12*m,'go')
        o=g.xong(n,(*p,hz(p)),rz); return o
    for n,(a,b_,l,rz) in enumerate(((-.0085,.010,30,.15),(.002,.0135,26,-.1),(-.012,-.002,34,1.45),(-.0075,-.0135,28,-.2),(.004,-.0150,24,.1),(.0115,.0125,22,.2))): R_.append(nha(f'nha{n}',LG+np.array([a,b_]),l,rz))
    g=Gop(); g.tru(0,0,0,.35*m,13*m,'go',8); g.hop(0,0,11*m,.2*m,5*m,.2*m,'go'); [g.tru(0,0,q*1.6*m,.42*m,.5*m,MAUC[(q*2)%3],8) for q in range(1,7)]; o=g.xong('caynieu',(*LG,hz(LG))); R_.append(o)
    return R_
def cautreo(p,q):
    g=Gop(); m=MT; d=q-p; L_=np.hypot(*d); n=60; za,zb=hz(p)+5*m,hz(q)+5*m; rz=math.atan2(d[1],d[0]); zf=lambda u:za+(zb-za)*u-1.6*m*math.sin(u*math.pi)
    for u in (0,.5,1):
        for y in (-2,2): g.hop(u*L_,y*m,zf(u)-9*m,.9*m,.9*m,23*m,'go')
        g.hop(u*L_,0,zf(u)+12*m,.7*m,5*m,.7*m,'go')
    for i in range(n): g.hop((i+.5)/n*L_,0,zf((i+.5)/n),L_/n*.82,3.0*m,.2*m,'go')
    for y in (-1.6,1.6):
        c=lambda u:zf(u)+1.2*m+11*m*(abs((u*2)%1-.5)*2)**2
        for i in range(n*2):
            u0,u1=i/n/2,(i+1)/n/2; x0_,x1_=u0*L_,u1*L_; g.them([(x0_,y*m,c(u0)),(x1_,y*m,c(u1)),(x1_,y*m,c(u1)+.18*m),(x0_,y*m,c(u0)+.18*m)],[(0,1,2,3)],'go'); g.hop(x0_,y*m,zf(u0),.10*m,.10*m,c(u0)-zf(u0),'go')
    return g.xong('cautreo',(*p,0),rz)
exec(_d[_d.index("def voi_():"):_d.index("def dat_voi(")].replace("print('voi'","('voi'"))
def voi(p,rz,h=3.6):
    o=bpy.data.objects.new('v',VOI.data); COL.objects.link(o); k=h*MT/VK[2]; o.scale=(k,k,k); o.location=(*p,hz(p)+.00005); o.rotation_euler=(0,0,rz); return o
GATE=NONGN=BUON=None; VOIS=[]; XE=[]; OTO=[]
CAUA,CAUB=px(96,706),px(188,724)
if 'ck' in CANH: GATE=cuakhau(); XE=[xe(f'xe{i}',i) for i in range(12)]
if 'tt' in CANH:
    def co_():      # thảm cỏ quanh buôn
        m,nt,b=mat('thamco'); n1=node(nt,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=900; n1.inputs['Detail'].default_value=8; tc=node(nt,'ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n1.inputs['Vector']); n2=node(nt,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9000; nt.links.new(tc.outputs['Object'],n2.inputs['Vector']); c=tron(nt,toan(nt,'MULTIPLY',toan(nt,'SUBTRACT',n1.outputs[0],.38),3.),(.075,.15,.022),(.26,.24,.09)); c=tron(nt,toan(nt,'MULTIPLY',n2.outputs[0],.5),c,(.045,.10,.015)); nt.links.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95
        q=np.arange(60)*2*math.pi/60; V=[(*LG,hz(LG)+.00006)]; F_=[]; kk=9
        for i in range(1,kk+1):
            r=.0245*i/kk
            for a in q: rr=r*(1+.10*math.sin(3*a+1)+.06*math.sin(7*a)); p=LG+rr*np.array([math.cos(a),math.sin(a)]); V.append((*p,hz(p)+(.00006 if i<kk else -.0004)))
        for j in range(60): F_.append((0,1+j,1+(j+1)%60))
        for i in range(kk-1):
            for j in range(60): F_.append((1+i*60+j,1+(i+1)*60+j,1+(i+1)*60+(j+1)%60,1+i*60+(j+1)%60))
        obj('co__',V,F_,m,True)
    co_()
    NONGN,NZ=nongnghiep(); BUON=buon(); CAUT=cautreo(CAUA,CAUB); OTO=[oto(f'oto{i}',i) for i in range(34)]
    VP=LG+np.array([.0105,-.002]); VOIS=[voi(VP+np.array([a,b_]),r,h) for a,b_,r,h in ((-.0012,.0006,1.5,3.8),(-.0013,.0032,1.65,3.5),(-.0009,.0052,1.5,2.2),(.0002,-.0022,1.4,3.6))]
    _a=RNG.uniform(0,6.283,15000); _r=.026*RNG.uniform(size=15000)**.5; _x=LG[0]+_r*np.cos(_a); _y=LG[1]+_r*np.sin(_a); _c=cay('bui',0,M['la']); rai('co_',np.c_[_x,_y,hm(_x,_y)+.00002],RNG.uniform(.25,.75,15000)*MT,_c,None)
