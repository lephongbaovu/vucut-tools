# v3: nét vẽ 2D bám địa hình — 7 tấm hạ tầng xếp tầng, tuyến sáng thả xuống bản đồ, nhãn thoáng, anh Vũ nổi trên bản đồ
from may3 import *
sh_=lambda t:t+.47 if 85.3<t<1e6 else t
TAT=146.9; LS=(143.9,146.6); INF=1e9
HUD_Y=560
def TYn():
    o=[]
    dk={ # khoá: (vẽ, lâu, tắt), cửa sổ sáng, cửa sổ nhãn (giây v3)
     'VNG':([(9.3,2.0,INF)],[(9.2,25.0),(120.4,122.2),(134.2,136.0),LS],[(10.9,13.3),(19.2,21.0),(120.7,122.2),(134.6,136.0)]),
     'NOI':([(21.0,1.3,INF)],[(20.9,25.6),(73.2,77.5),(118.5,122.5),(134.2,136.0),LS],[(21.6,25.2),(74.2,77.2),(119.2,121.7)]),
     'QL14':([(25.4,1.5,INF)],[(25.3,27.4),(86.4,87.2),(135.9,137.9),LS],[(25.9,26.9),(136.0,137.9)]),
     'QL26':([(26.95,1.6,INF)],[(26.9,30.3),(37.2,40.5),(88.4,89.2),(135.9,137.9),LS],[(27.5,30.6),(37.4,40.4),(136.0,137.9)]),
     'QL27':([(30.3,1.5,INF)],[(30.3,32.8),(40.5,44.0),(123.4,125.0),(135.9,137.9),LS],[(30.9,32.3),(40.6,43.8),(126.2,129.0)]),
     'TL1':([(46.1,1.3,INF)],[(46,57.6),(87.2,88.0),LS],[(46.5,57.3)]),
     'TL5':([(46.85,1.2,INF)],[(46.8,57.6),(87.8,88.3),LS],[(47.2,57.3)]),
     'TL8':([(47.1,1.3,INF)],[(47.1,57.6),(88.1,88.6),LS],[(47.5,57.3)]),
     'VD2':([(53.3,1.5,57.6),(79.4,2.4,INF)],[(53,57.6),(79.2,90.3),(138.0,140.2),LS],[(54.4,57.3),(80.2,86.2)]),
     'TRANH':([(60.3,2.2,INF)],[(59.7,67.7),(137.9,140.2),LS],[(61,67.4),(138.1,140.2)]),
     'CT24':([(68.2,1.6,INF)],[(67.9,77.4),(89.1,89.8),(135.9,137.9),LS],[(68.7,70.0),(73.6,77.2),(136.2,137.9)]),
     'VD25':([(90.3,2.4,96.4)],[(89.9,96)],[(91.0,93.6)]),
     'SAT':([(112.3,1.7,INF)],[(112.2,130.2),(141.4,144.0),LS],[(113.2,114.8),(127.0,129.9),(141.6,143.9)])}
    tt=['VD25','VD2','TL1','TL5','TL8','QL14','QL26','QL27','CT24','TRANH','SAT','NOI','VNG']; T0={r[0]:r for r in O.TY}
    for k in tt: r=T0[k]; o.append((k,r[1],r[2],*dk[k][:2],r[5],r[6],dk[k][2],r[8]))
    return o
NH3=[('TRUNG TÂM BUÔN MA THUỘT',(108.0409,12.6687),(18.5,21.0),VANG,56,0,1),('SÂN BAY',(108.119,12.6668),(20.35,21.2),VANG,56,0,1),
 ('ĐÔ THỊ CỬA NGÕ PHÍA ĐÔNG',(108.1378,12.6535),(22.3,25.2),VANG,210,0,0),
 ('DUYÊN HẢI  ›',M['QL26'][-12],(29.6,32.2),DO,50,0,0),('SÂN BAY',(108.119,12.6665),(32.0,32.6),DO,50,0,1),
 *[(n,p,(t+.47,90.0),LAM,44,0,1) for n,p,t in NUT],
 ('NÚT GIAO CAO TỐC',NG,(74.6,77.2),TIM,60,0,1),
 ('MỞ RỘNG NHÀ GA T1',(108.1171,12.6649),(104.9,107.5),LAM,120,14,0),('NHÀ GA T2',(108.1207,12.6655),(108.4,111.0),VANG,96,20,0),('ĐƯỜNG CẤT HẠ CÁNH 2',(108.1185,12.6728),(109.5,111.0),LAM,80,0,1),
 ('GA HÀNG HÓA',(108.1545,12.6672),(119.1,121.9),VANG,120,20,0),('GA HÀNH KHÁCH',(108.13315,12.63405),(122.9,125.8),VANG,130,50,0),
 ('SÂN BAY',(108.119,12.6680),(139.8,141.5),(90,160,255),70,0,1),('GA HÀNG HÓA',GH,(142.0,143.9),TR,70,0,1),('GA HÀNH KHÁCH',GK,(142.3,143.9),TR,70,0,1),
 ('HỒ EA CUÔR KĂP',(108.1395,12.6545),(147.6,150.2),(120,210,235),90,0,0)]
TANG=[('ĐẠI LỘ',VANG,['VNG'],4.5),('QUỐC LỘ',DO,['QL14','QL26','QL27'],5.1),('TỈNH LỘ',XL,['TL1','TL5','TL8'],5.66),('ĐƯỜNG TRÁNH · CAO TỐC',CAM,['TRANH','CT24'],6.2),('VÀNH ĐAI',LAM,['VD2'],6.74),('SÂN BAY',(90,160,255),['SB'],7.35),('ĐƯỜNG SẮT',TR,['SAT'],7.9)]
TAM_T=(108.102,12.690)
NGUOI=[('B',32.4,(32.75,36.35)),('C',93.3,(93.75,96.45)),('D',130.0,(130.35,133.05)),('E',150.1,(150.4,154.45))]
XUONG=30
def rong_(u): return float(SS(u))
class V3(P3):
    def chuan(s):
        s.may_quay()
        def deu(p,n): p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,d[-1],n); x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); w=max(3,int(60/(d[-1]/n))|1); z=cv2.blur(np.pad(s.cao(x,y),w,mode='edge').reshape(-1,1),(1,w)).ravel()[w:-w]; return np.c_[x,y,z],d[-1]
        s.kd_sp=F._the('1.435 mm',(10,13,18,232),VANG,44); s.T=[]
        for k,L,mau,ve,hi,du,nh,wn,kieu in TYn(): p,dm=deu([s.xy(q) for q in L],3000); s.T.append(dict(k=k,p=p,L=dm,mau=mau,ve=ve,hi=hi,du=du,wn=wn,kieu=kieu,sp=s.bien(nh,mau,k) if nh else None))
        s.tk={r['k']:r for r in s.T}; s.tk['SB']=dict(p=np.array([(*s.xy(p),0.) for p in M['SB_mr']+M['SB_mr'][:1]]))
        s.N=[dict(at=(*s.xy(p),float(s.cao(*s.xy(p)))+h),w=w,sp=F._the(c,(10,13,18,226),m,30),cot=cot,ghim=g,mau=m) for c,p,w,m,cot,h,g in NH3]
        s.vung=[dict(p=[s.xy(q) for q in M['SB_mr']],mau=(70,150,255),w=[(96.9,104.3),(106.8,111.4),(139.6,142.2)],manh=.26)]
        s.chip=[F._the(f'{n+1}   {a}',(10,14,20,235),m,27) for n,(a,m,_,_) in enumerate(TANG)]; s.chip0=[F._the(f'{n+1}   {a}',(10,14,20,170),(110,118,128),27) for n,(a,m,_,_) in enumerate(TANG)]
        s.cache={}
    def nguoi_(s,g,t):
        for k,a0,(a,b) in NGUOI:
            if not a-.05<t<b+.6: continue
            f=f'/root/v3/nguoi/{k}/{int(round((t-a0)*30)):04d}.png'
            if not os.path.exists(f): return g
            v=rong_((t-a)/.75); r=rong_((t-b)/.55); e=v*(1-r); dy=XUONG+int(1500*((1-v)**1.0+r)); q=cv2.imread(f,-1)
            g=s.lui(g,e); return s.dan_(g,q,dy)
        return g
    def lui(s,g,e):      # lấy nét sang người: bản đồ mờ + dịu nhẹ
        if e<=.02: return g
        b=cv2.resize(g,(270,480),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(b,(0,0),2.2),(1080,1920),interpolation=cv2.INTER_CUBIC); return cv2.addWeighted(b,.80*e*.95+0*e,g,1-e*.92,0)
    def dan_(s,g,q,dy):
        if dy>=1900: return g
        n=1920-dy; a=q[:n,:,3]; s.vl(q,a,n); al=cv2.merge([a]*3); bo=cv2.GaussianBlur(cv2.resize(a,(270,max(1,n//4))),(0,0),9); bo=cv2.resize(bo,(1080,n)); bo=255-cv2.convertScaleAbs(bo,alpha=.38); r=cv2.multiply(g[dy:],cv2.merge([bo]*3),scale=1/255); g=g.copy(); g[dy:]=cv2.add(cv2.multiply(r,255-al,scale=1/255),cv2.multiply(q[:n,:,:3],al,scale=1/255)); return g
    def vl(s,q,a,n): cv2.fillPoly(a,[VOLANG],255,cv2.LINE_AA) if VOLANG is not None else None
    def mo(s,g,t):      # mở đầu: nền xe tan ra thành bản đồ đang bay, anh Vũ ở lại rồi trượt xuống
        if t>4.05: return g
        i=int(round(t*30)); q=cv2.imread(f'/root/v3/nguoi/A/{i:04d}.png',-1); goc=s.xe[i] if i<len(s.xe) else None
        u=rong_((t-1.55)/1.15); r=rong_((t-3.0)/.85); g=s.lui(g,1-r)
        if goc is not None and u<1:      # vòng mở mềm từ sau vai
            Y,X=s.luoi; R=np.hypot(X-540,(Y-620)*.8)/1500; m=np.clip((u*1.25-R)/.22,0,1); m=(m*m*(3-2*m)*255).astype(np.uint8); m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_LINEAR); m3=cv2.merge([m]*3); vien=cv2.resize((np.exp(-((u*1.25-.11-R)/.05)**2)*90*(1-u)).astype(np.uint8),(1080,1920)); g=cv2.add(cv2.multiply(goc,255-m3,scale=1/255),cv2.multiply(g,m3,scale=1/255)); g=cv2.add(g,cv2.merge([cv2.convertScaleAbs(vien,alpha=.55),cv2.convertScaleAbs(vien,alpha=.8),vien]))
        if u<=0: return goc
        return s.dan_(g,q,int(1700*r))
    def nap_xe(s):
        import subprocess
        b=subprocess.run(['ffmpeg','-v','error','-i','/root/vucut/khudong/cut/cut.mp4','-frames:v','90','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; s.xe=np.frombuffer(b,np.uint8).reshape(-1,1920,1080,3); s.luoi=np.mgrid[0:480,0:270]*4.+2
    def tang(s,g,sang,t,c,ex,d,pitch,dan):
        if not 3.3<t<9.6: return g
        f=FOC*1080; nang=rong_((t-3.35)/1.35)*(1-rong_((t-8.5)/.95)); D=58*d/(f*math.cos(math.radians(pitch)))*nang; hien=float(cl((t-3.35)/.5)*cl((9.45-t)/.45))
        x0,y0=s.xy(TAM_T); z0=float(s.cao(x0,y0))*ex; R=335*d/f; yaw=math.radians(s.trang_thai(t)[3]); ux=np.array([math.cos(yaw),-math.sin(yaw)]); uy=np.array([math.sin(yaw),math.cos(yaw)])
        pr=lambda P:s._chieu(c,np.asarray(P,float),1080); I=lambda x,y:np.round(np.c_[x,y]*16).astype(np.int32)
        G4=[(x0,y0)+ux*a*R+uy*b*R*.98 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for n,(ten,mau,ks,t0) in enumerate(TANG):
            z=z0+D*(n+.75); hoat=float(cl((t-t0)/.22)); moi=hoat*math.exp(-max(0,t-t0-.55)*2.2); x,y,_=pr([(*p,z) for p in G4]); q=I(x,y); op=hien*(1-.0*n)
            if n==0:
                xg,yg,_=pr([(*p,z0) for p in G4]); xt,yt,_=pr([(*p,z0+D*6.75) for p in G4]); L=g.copy(); [cv2.line(L,(int(xg[k]),int(yg[k])),(int(xt[k]),int(yt[k])),(225,232,240),2,cv2.LINE_AA) for k in range(4)]; g=cv2.addWeighted(L,.5*op,g,1-.5*op,0)
            L=g.copy(); cv2.fillPoly(L,[q],(34,26,18) if hoat<.5 else tuple(int(v*.30+12) for v in mau[::-1]),cv2.LINE_AA,4); g=cv2.addWeighted(L,((.05+.15*nang)+.34*moi)*op,g,1-((.05+.15*nang)+.34*moi)*op,0)
            L=g.copy(); vi=tuple(int(120+(v-120)*hoat) for v in mau[::-1]); cv2.polylines(L,[q],True,vi,2+int(round(2*moi)),cv2.LINE_AA,4)
            for k in ks:
                p=s.tk[k]['p']; e=(p[:,:2]-[x0,y0]); tr=(abs(e@ux)<R)&(abs(e@uy)<R*.98); x,y,_=pr(np.c_[p[:,:2],np.full(len(p),z)]); dr=float(E3((t-t0+.1)/.6)); tr&=np.arange(len(p))<dr*len(p)
                a=np.flatnonzero(np.diff(np.r_[0,tr.astype(int),0])); ds=[I(x[i:j],y[i:j]) for i,j in zip(a[::2],a[1::2]) if j-i>1]
                if k=='SB' and ds: cv2.fillPoly(L,[ds[0]],vi,cv2.LINE_AA,4)
                ds and cv2.polylines(L,ds,False,vi,3+int(round(3*moi)),cv2.LINE_AA,4); ds and cv2.polylines(sang,[w//4 for w in ds],False,tuple(v*(.25+.9*moi)*op*(.45 if n==6 else 1) for v in mau[::-1]),2,cv2.LINE_AA,4)
            g=cv2.addWeighted(L,op,g,1-op,0); x,y,_=pr([(*G4[0],z)]); sp=s.chip[n] if hoat>.5 else s.chip0[n]; o2=op*float(cl((nang-.80)/.15)*cl((8.75-t)/.25)); w=sp.shape[1]-32; dan.append((max(72,float(x[0])-26)+w/2,float(y[0])-2,sp,o2,1+.14*moi,None,1))
        return g
    def ve(s,rgb,dep,i):
        t=i/30; WW,HH=1080,1920; w0=rgb.shape[1]; g=rgb[...,::-1].copy(); B=None
        for k in B3D:
            f=f'/root/w3/{B4[k]}/{k}/{i:05d}.png'
            if os.path.exists(f): B=cv2.imread(f,-1); break
        if w0!=WW: g=cv2.resize(g,(WW,HH),interpolation=cv2.INTER_LANCZOS4)
        g=cv2.addWeighted(g,1.35,cv2.GaussianBlur(g,(0,0),1.4),-.35,0)
        (c,ex,d)=s.cam(t); pitch=s.trang_thai(t)[4]; dep0=dep
        if B is not None and B.shape[0]>8:
            if B.shape[1]!=WW: B=cv2.resize(B,(WW,HH),interpolation=cv2.INTER_CUBIC)
            GH_={'dailo':1300,'nutgiao':2600,'sanbay':9000,'duongsat':4200}[k]; f_=(1-sm((d/GH_-.72)/.26))*float(cl((B3D[k][1]-t)/.45)*cl((t-B3D[k][0]+.02)/.3)); B[...,3]=cv2.convertScaleAbs(B[...,3],alpha=f_) if f_<.999 else B[...,3]
            a=B[...,3]; al=cv2.merge([a,a,a]); g=cv2.add(cv2.multiply(g,255-al,scale=1/255),cv2.multiply(B[...,:3],al,scale=1/255)); q=((a>150)&(B[...,:3].max(2)>26)).astype(np.uint8); q=cv2.resize(q,(dep.shape[1],dep.shape[0]),interpolation=cv2.INTER_NEAREST); dep=np.where(q>0,0.,dep)
        g=cv2.LUT(g,LUTM)
        sang=np.zeros((HH//4,WW//4,3),np.uint8); bong=np.zeros((HH//4,WW//4),np.uint8); H0=dep.shape[0]
        chieu=lambda p:s._chieu(c,np.asarray(p)*[1,1,ex],WW)
        thay=lambda x,y,z,D=None:z<(dep if D is None else D)[np.clip(y*w0/WW,0,H0-1).astype(int),np.clip(x*w0/WW,0,w0-1).astype(int)]*1.035+14
        def doan(x,y,ok):
            ok=ok&(abs(x-540)<4000)&(abs(y-960)<4000); o=[]; e=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0]))
            for a,b in zip(e[::2],e[1::2]):
                if b-a>1: o.append(np.round(np.c_[x[a:b],y[a:b]]*16).astype(np.int32))
            return o
        def net(im,ds,mau,w,f=1): ds and cv2.polylines(im,[q//f for q in ds],False,tuple(float(v) for v in mau[::-1]) if im.ndim==3 else float(mau),max(1,int(round(w))),cv2.LINE_AA,4)
        gan=sm((d-450)/1400); dan=[]; tatca=float(cl((TAT+1.-t)/1.)); VE=[]
        for r in s.T:
            a=[v for v in r['ve'] if v[0]<=t<v[2]+.5]
            if not a or tatca<=0: continue
            t0,lau,t1=a[-1]; h=max([float(cl((t-x)/.35)*cl((y-t)/.5)) if x<t<y else 0. for x,y in r['hi']]+[0]); op=tatca*float(cl((t1+.5-t)/.5))*(.30+.70*h)*(gan if d<1900 else 1.)*(sm((d-1300)/1500) if r['k']=='SAT' and d<2800 else 1.); w=1-.5*(1-h)
            p=r['p']; n=len(p); u=(t-t0)/lau; dr=float(SS(.12+.88*cl(u))) if u<1 else 1.; ii=np.arange(n); roi=1-float(SS(cl((t-t0)/1.25))); nang=d*(.0035*h+.075*roi)/ex
            x,y,z=chieu(p); ok=(z>d*.02)&thay(x,y,z,dep0 if r['k'] in('NOI','VNG','SAT') else None)&(ii<=dr*n); w*=float(np.clip(1.7*d/np.median(z[ok]),.35,1)) if ok.any() else 1.
            if op>.02:
                X,Y,_=chieu(p+[0,0,nang]); tr=doan(X,Y,ok); m=r['mau']; sg=tuple(min(255,int(v*.45+255*.55)) for v in m); net(bong,doan(x+3,y+5,ok),150*op,max(1,3*w),4)
                if roi>.02:      # màn sáng buông từ tuyến xuống mặt đất
                    e=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0]))
                    for a_,b_ in zip(e[::2],e[1::2]):
                        if b_-a_>3 and abs(X[a_:b_]-540).max()<9000: cv2.fillPoly(sang,[np.round(np.r_[np.c_[x[a_:b_],y[a_:b_]],np.c_[X[a_:b_],Y[a_:b_]][::-1]]*4).astype(np.int32)],tuple(v*.34*op*min(1,roi*3) for v in m[::-1]),cv2.LINE_AA,4)
                VE.append((op,tr,doan(X,Y,ok&((ii//max(4,n//110))%2==0)) if r['du'] else tr,doan(X,Y,ok&((ii//max(4,n//130))%2==0)),m,sg,w,r))
                if u<1: net(sang,doan(X,Y,ok&(ii>dr*n-n*.05)),(255,235,185),6,4)
                if h>.05:
                    net(sang,tr,tuple(v*.42*h*op for v in m),4,4); s_=ii/n*r['L']; b_=max(2600.,d*.42); q=(s_-t*max(260.,d*.115))%b_; ds=doan(X,Y,ok&(q<b_*.045)); r['hat']=(ds,h*op); net(sang,ds,tuple(235*h*op for _ in '123'),3,4)
                else: r['hat']=None
            if r['sp'] is not None:
                b=[(x_,y_) for x_,y_ in r['wn'] if x_<t<y_+.25]
                if b:
                    tr=np.flatnonzero(ok&(x>190)&(x<890)&(y>640)&(y<1060)); o=r.get('o')
                    if len(tr): m=tr[len(tr)//2]; o=m if o is None or abs(o-m)>n*.5 else o+(m-o)*.06; r['o']=o
                    if o is not None: o=int(o); dan.append((float(x[o]),float(y[o])-52,r['sp'],float(cl((t-b[0][0])/.25)*cl((b[0][1]+.25-t)/.25)),F.nay(t-b[0][0],.5),None,0))
                else: r['o']=None
        if bong.any(): k_=cv2.resize(255-cv2.GaussianBlur(bong,(0,0),1.5),(WW,HH),interpolation=cv2.INTER_LINEAR); g=cv2.multiply(g,cv2.merge([k_]*3),scale=1/255)
        for op,tr,du,ray,m,sg,w,r in sorted(VE,key=lambda q:q[0]):
            L=g.copy() if op<.99 else g
            if r['kieu']=='sat': net(L,tr,(24,28,34),13*w); net(L,tr,(250,250,250),9*w); net(L,ray,(34,40,50),5.5*w)
            elif r['du']: net(L,tr,tuple(int(v*.28) for v in m),11*w); net(L,du,m,9*w); net(L,du,sg,3*w)
            else: net(L,tr,tuple(int(v*.42) for v in m),13*w); net(L,tr,m,9.6*w); net(L,tr,sg,3.4*w)
            if r.get('hat'): net(L,r['hat'][0],(255,255,250),5*w)
            if L is not g: g=cv2.addWeighted(L,op,g,1-op,0)
        g=s.tang(g,sang,t,c,ex,d,pitch,dan)
        if sang.any(): g=cv2.add(g,cv2.resize(cv2.add(cv2.GaussianBlur(sang,(0,0),2.2),cv2.convertScaleAbs(cv2.GaussianBlur(sang,(0,0),7),alpha=.55)),(WW,HH),interpolation=cv2.INTER_LINEAR))
        for q in s.N:
            a,b=q['w']
            if not a<t<b+.25: continue
            u=t-a; x,y,z=(float(v[0]) for v in chieu(np.array([q['at']])))
            if z<d*.02: continue
            op=float(cl(u/.25)*cl((b+.25-t)/.25))
            if q['ghim'] and op>.3 and 0<x<WW and 480<y<HH:
                K=lambda r_,cc,w_: cv2.circle(g,(int(x*16),int(y*16)),int(r_*16),cc,w_,cv2.LINE_AA,4); K(13,(255,255,255),-1); K(9,q['mau'][::-1],-1); K(13+28*((u/1.6)%1),(255,240,220),2)
            dan.append((x,y-q['cot'],q['sp'],op,F.nay(u,.55),(x,y) if q['cot']>60 else None,0))
        t_=t-.47
        if 115.9<t_<118.1:
            x0,y0=s.xy(RC); a=math.radians(RH); op=float(cl((t_-116.15)/.35)*cl((118.0-t_)/.3)); Q=[]
            for e in(-.7175,.7175): q=np.array([[x0+e*math.cos(a)+math.sin(a)*5,y0-e*math.sin(a)+math.cos(a)*5,0.]]); q[0,2]=float(s.cao(q[0,0],q[0,1]))+1.0; x,y,z=chieu(q); Q.append((float(x[0]),float(y[0])))
            if op>.01 and min(q[1] for q in Q)>300:
                K=g.copy(); (x1,y1),(x2,y2)=Q; I=lambda x,y:(int(x*16),int(y*16)); ln=lambda a_,b_,c_,w_:cv2.line(K,I(*a_),I(*b_),c_,w_,cv2.LINE_AA,4); H_=74
                for cc,w_ in(((20,22,26),9),((64,206,255),4)):
                    ln((x1,y1+6),(x1,y1-H_),cc,w_); ln((x2,y2+6),(x2,y2-H_),cc,w_); ln((x1-46,y1-H_+14),(x2+46,y2-H_+14),cc,w_)
                    for X,Y,sg in((x1,y1-H_+14,-1),(x2,y2-H_+14,1)): ln((X,Y),(X+sg*15,Y-9),cc,w_); ln((X,Y),(X+sg*15,Y+9),cc,w_)
                g=cv2.addWeighted(K,op,g,1-op,0); dan.insert(0,((x1+x2)/2,(y1+y2)/2-H_-44,s.kd_sp,op,F.nay(t_-116.15,.5),None,0))
        o=[]
        for x,y,sp,op,k,goc,cd in dan:
            h,w=sp.shape[0]-32,sp.shape[1]-32
            if cd: F._dan(g,sp,x,y,op,k); continue
            op*=float(cl((x+40)/60)*cl((WW+40-x)/60)*cl((y-HUD_Y+180)/60)*cl((1230-y)/60)); x=min(max(x,72+w/2),1004-w/2); y=min(max(y,HUD_Y+h/2),1130-h/2)
            if op<=.01: continue
            for _ in range(3):      # tách hẳn nhau: luôn cách ≥ 14 điểm
                for X,Y,w_,h_,p_ in o:
                    if abs(x-X)<(w+w_)/2+14 and abs(y-Y)<(h+h_)/2+14: q_=(h+h_)/2+14; y+=(q_-abs(y-Y))*(1 if y>=Y else -1)*p_
            o.append((x,y,w,h,op)); goc and cv2.line(g,(int(goc[0]),int(goc[1])),(int(x),int(y)),(235,240,245),3,cv2.LINE_AA); goc and cv2.circle(g,(int(goc[0]),int(goc[1])),7,(255,255,255),-1,cv2.LINE_AA); F._dan(g,sp,x,y,op,min(1.10,k))
        return s.mo(s.nguoi_(g,t),t) if t<=4.05 else s.nguoi_(g,t)
_x=np.arange(256)/255.; _s=lambda g_,k:np.clip((_x**g_)+k*np.sin((_x-.5)*2*math.pi)*.5*-1*0+k*( _x*_x*(3-2*_x)-_x),0,1)*255
LUTM=np.dstack([_s(1.06,.45)*.965,_s(1.0,.45),np.minimum(255,_s(.965,.45)*1.015)]).astype(np.uint8)      # ấm nhẹ, tương phản
VOLANG=None
if __name__=='__main__':
    import time
    jd='/root/w3/d'; s=V3(); s.nap(jd); s.chuan(); s.ghi3(jd); s.nap_xe(); W,mau=int(sys.argv[2]),int(sys.argv[3]); ts=[float(x) for x in sys.argv[1].split(',')]; A=[]; t0=time.time(); tv=0
    for i,r,d in may3(jd,W,mau,[int(round(t*30)) for t in ts]): q_=time.time(); g=s.ve(r,d,i); tv+=time.time()-q_; g=cv2.resize(g,(450,800),interpolation=cv2.INTER_AREA) if len(ts)>2 else g; cv2.putText(g,f'{i/30:.1f}',(6,30),0,.8,(0,255,255),2); A.append(g)
    print('ve',tv/len(ts)); bang(A,'/tmp/x.jpg',5 if len(ts)>4 else len(ts))
