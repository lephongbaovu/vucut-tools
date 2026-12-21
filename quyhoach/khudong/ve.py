# lớp nét vẽ 2D bám địa hình: 7 lớp hạ tầng, biển số, nút giao, nhãn
from canh import *
import shapely.geometry as sg
sm=lambda x:float(SS(x))
def lech(L,m):      # dời tuyến sang trái m mét
    q=np.array(L,float); kx=111320*math.cos(math.radians(12.67)); p=q*[kx,110600]; T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; return ((p+np.c_[-T[:,1],T[:,0]]*m)/[kx,110600]).tolist()
def cat(L,a,b): d=lambda p:int(np.argmin([math.dist(x,p) for x in L])); i,j=d(a),d(b); return L[i:j+1] if i<=j else L[j:i+1][::-1]
E_=[e for e in json.load(open('/root/w3/osm.json'))['elements']]
def ct02():      # tim cao tốc CT.02 (dự kiến) từ OSM → trục đường sắt đi song song
    A=[]; B=[]
    for e in E_:
        n=e['tags'].get('name','')
        if 'Pleiku - Buôn' in n: A.append([(g['lon'],g['lat']) for g in e['geometry']])
        if 'Gia Nghĩa' in n: B.append([(g['lon'],g['lat']) for g in e['geometry']])
    a=next(x for x in A if len(x)==45)[::-1]; b=next(x for x in B if len(x)==59); return a+b
def muot(L,n=900,k=41):
    q=np.array(L,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.linspace(0,d[-1],n); q=np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]; e=np.pad(q,((k,k),(0,0)),mode='reflect',reflect_type='odd'); w=np.hanning(k); w/=w.sum(); return np.c_[np.convolve(e[:,0],w,'same'),np.convolve(e[:,1],w,'same')][k:-k].tolist()
CT2=ct02(); SAT=muot(lech(muot(CT2),-75))
HO=json.load(open('/root/w3/ho.json'))
KD=cat(M['TRANH'],(108.098,12.6135),(108.1715,12.7105))+cat(M['QL26'],(108.1715,12.7105),(108.088,12.6905))+cat(M['VD1'],(108.0985,12.690),(108.070,12.628))
def giao(a,b,ho=None):
    g=sg.LineString(a).intersection(sg.LineString(b)); g=list(g.geoms) if hasattr(g,'geoms') else [g]; g=[(p.x,p.y) for p in g if p.geom_type=='Point']; return min(g,key=lambda p:math.dist(p,ho)) if ho and g else g[0] if g else None
V2=M['VD2']
NUT=[('QL.14',(V2[0][0],V2[0][1]),86.05),('TL.1',giao(M['TL1'],V2+M['VD2c'],(107.965,12.70)) or (107.9653,12.70),86.9),('TL.5',giao(M['TL5'],V2),87.45),('TL.8',giao(M['TL8'],V2),87.8),('QL.26',giao(M['QL26'],M['TRANH']),88.3),('CAO TỐC',NG,88.85)]
print('nut',[(a,b and [round(x,4) for x in b]) for a,b,_ in NUT])
VANG,DO,XL,CAM,TIM,LAM,TR=(255,196,40),(240,52,34),(38,190,96),(255,138,20),(186,78,255),(30,196,240),(245,245,245)
INF=1e9; IN=9.5
# khoá: điểm, màu, [(giây vẽ, lâu, giây tắt)], [cửa sổ sáng], nét đứt, nhãn biển, [(cửa sổ nhãn)], kiểu
LAMTAT=(146.1,160)
TY=[('TL1',M['TL1'],XL,[(5.66,.8,IN),(45.9,1.3,INF)],[(5.6,9.4),(45,57.7),LAMTAT],0,'TỈNH LỘ 1',[(46.3,57.5)],''),
 ('TL5',M['TL5'],XL,[(5.72,.8,IN),(46.85,1.2,INF)],[(5.6,9.4),(45,57.7),LAMTAT],0,'TỈNH LỘ 5',[(47.2,57.5)],''),
 ('TL8',M['TL8'],XL,[(5.78,.8,IN),(47.15,1.3,INF)],[(5.6,9.4),(45,57.7),LAMTAT],0,'TỈNH LỘ 8',[(47.5,57.5)],''),
 ('VD25',M['VD25'],(170,236,255),[(89.9,2.4,97)],[(89,95)],1,'VÀNH ĐAI 2.5',[(90.6,93.4)],''),
 ('VD2',V2,LAM,[(6.74,.8,IN),(53.3,1.5,57.8),(79.5,2.2,INF)],[(6.7,9.4),(53,57.7),(79.3,89.4),(137.5,140.2),LAMTAT],1,'VÀNH ĐAI 2',[(54.4,57.6),(80.2,89.3),(138.2,140.6)],''),
 ('QL14',M['QL14'],DO,[(5.1,.8,IN),(25.4,1.5,INF)],[(5,9.4),(25,27.6),(85.5,89.3),(135.4,137.6),LAMTAT],0,'QL.14',[(26,32.7),(45,57.6),(80,89.3),(135.6,137.8)],''),
 ('QL26',M['QL26'],DO,[(5.16,.8,IN),(26.95,1.6,INF)],[(5,9.4),(26.9,30.3),(36,40.2),(88,89.3),(135.4,137.6),LAMTAT],0,'QL.26',[(27.4,32.7),(36.4,44.2),(88,89.3),(135.6,137.8)],''),
 ('QL27',M['QL27'],DO,[(5.22,.8,IN),(30.1,1.5,INF)],[(5,9.4),(30,32.8),(40.2,44.2),(122.3,124.6),(135.4,137.6),LAMTAT],0,'QL.27',[(19.9,20),(30.7,32.7),(36.4,44.2),(122.4,125),(135.6,137.8)],''),
 ('CT24',M['CT24'],TIM,[(68.2,1.6,INF)],[(67.6,77.5),(88.6,89.4),(135.4,137.6),LAMTAT],0,'CT.24',[(68.6,77.4),(135.9,137.8)],''),
 ('TRANH',M['TRANH'],CAM,[(6.16,.8,IN),(60.3,2.2,INF)],[(6.1,9.4),(59.7,67.9),(88,89.3),(137.4,140.2),LAMTAT],0,'ĐƯỜNG TRÁNH ĐÔNG',[(61,67.6),(137.6,140.6)],''),
 ('SAT',SAT,TR,[(7.9,.8,IN),(112.3,1.5,INF)],[(7.8,9.4),(112,126.7),(140.9,143.9),LAMTAT],0,'ĐƯỜNG SẮT TÂY NGUYÊN',[(112.9,114.5),(124.8,126.6),(141.2,144.2)],'sat'),
 ('NOI',[M['VNG'][-1]]+HO['b'][:-1]+[(108.1553,12.6619)],VANG,[(20.75,1.1,INF)],[(20.6,25.5),(73.2,77.5),(118,122),LAMTAT],1,'TUYẾN NỐI 5 KM',[(20.9,21.9),(74.2,77.4),(146.4,150)],''),
 ('VNG',M['VNG'],VANG,[(4.5,.8,IN),(10.3,1.8,INF)],[(4.4,9.4),(10,24.9),(133.5,135.6),LAMTAT],0,'VÕ NGUYÊN GIÁP',[(10.9,13.4),(19,22.2),(120.2,121.8),(133.9,135.8)],'')]
# nhãn: chữ, điểm, (a, b), màu viền, cao cột (điểm ảnh), cao vật (m), ghim
NH=[('KHU ĐÔNG',(108.125,12.655),(3.4,4.9),VANG,40,0,0),('ĐẠI LỘ',(108.072,12.6657),(4.6,8.6),VANG,40,0,0),('QUỐC LỘ',(108.215,12.695),(5.15,8.6),DO,40,0,0),('TỈNH LỘ',(107.995,12.742),(5.7,8.6),XL,40,0,0),('ĐƯỜNG TRÁNH',(108.085,12.608),(6.2,8.6),CAM,40,0,0),('VÀNH ĐAI',(108.06,12.757),(6.8,8.6),LAM,40,0,0),('SÂN BAY',(108.119,12.668),(7.3,8.6),(90,160,255),40,0,1),('ĐƯỜNG SẮT',(108.181,12.742),(7.95,8.6),TR,40,0,0),
 ('TRUNG TÂM BUÔN MA THUỘT',(108.0409,12.6687),(18.4,22.4),VANG,56,0,1),('QUỐC LỘ 27',(108.1042,12.6626),(19.8,21.6),VANG,56,0,1),('SÂN BAY',(108.119,12.6652),(20.45,21.6),VANG,56,0,1),
 ('DUYÊN HẢI  ›',M['QL26'][-12],(29.4,32.7),DO,50,0,0),('SÂN BAY',(108.119,12.6665),(31.9,32.7),DO,50,0,1),
 *[(n,p,(t,89.5),LAM,44,0,1) for n,p,t in NUT],
 ('NÚT GIAO CAO TỐC',NG,(74.6,77.4),TIM,60,0,1),
 ('ĐƯỜNG CẤT HẠ CÁNH 2',(108.1185,12.6728),(109.0,110.6),LAM,80,0,1),
 ('SÂN BAY',(108.119,12.6665),(138.9,142),(90,160,255),56,0,1),('GA HÀNG HÓA',GH,(141.2,144.5),TR,56,0,1),('GA HÀNH KHÁCH',GK,(141.5,144.5),TR,56,0,1)]
HERO_NH=[('ĐÔ THỊ CỬA NGÕ PHÍA ĐÔNG',(108.1335,12.6545),(22.05,23.4),VANG,150,0,0),('ĐÔ THỊ CỬA NGÕ PHÍA ĐÔNG',(108.1395,12.6468),(146.4,150),VANG,62,0,0),('MỞ RỘNG NHÀ GA T1',(108.1171,12.6649),(104.3,107.3),LAM,120,14,0),('NHÀ GA T2',(108.1207,12.6655),(108.0,110.6),VANG,96,20,0),('GA HÀNG HÓA',(108.1552,12.6724),(118.6,121.7),VANG,110,12,0),('GA HÀNH KHÁCH',(108.1337,12.6345),(122.0,124.9),VANG,130,24,0)]
KHU_=[]
class Net(Canh):
    lop3d=['/root/w3/b/'+k for k in('dailo','nutgiao','sanbay','duongsat','cuango','cuoi')]
    def chuan(s):
        s.may_quay()
        def deu(p,n): p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,d[-1],n); x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); w=max(3,int(60/(d[-1]/n))|1); z=cv2.blur(np.pad(s.cao(x,y),w,mode='edge').reshape(-1,1),(1,w)).ravel()[w:-w]; return np.c_[x,y,z],d[-1]
        s.kd_sp=F._the('1.435 mm',(10,13,18,232),VANG,44); s.T=[]
        for k,L,mau,ve,hi,du,nh,wn,kieu in TY: p,dm=deu([s.xy(q) for q in L],3000); s.T.append(dict(k=k,p=p,L=dm,mau=mau,ve=ve,hi=hi,du=du,wn=wn,kieu=kieu,sp=s.bien(nh,mau,k) if nh else None))
        s.N=[dict(at=(*s.xy(p),float(s.cao(*s.xy(p)))+h),w=w,sp=F._the(c,(10,13,18,226),m,30),cot=cot,ghim=g,mau=m) for c,p,w,m,cot,h,g in NH+HERO_NH]
        s.vung=[dict(p=[s.xy(q) for q in KD],mau=(255,190,50),w=[(3.5,8.6)],manh=.52),dict(p=[s.xy(q) for q in M['SB_mr']],mau=(70,150,255),w=[(7.3,8.6),(96.4,103.8),(106.3,111),(138.8,142),(146.4,170)],manh=.26)]
    def bien(s,nh,mau,k):
        g={'NO':(150,104,0),'QL':(16,74,168),'CT':(106,44,145),'TL':(8,112,62),'VD':(0,104,140),'TR':(176,84,4),'SA':(60,62,68),'VN':(150,104,0)}[k[:2]]; return F._the(nh,g+(255,),(250,250,248),34 if len(nh)<7 else 29)
    def khu(s,jd):
        s.kd=[]
        for n,(c,R,goc,w,hat) in enumerate(KHU_):
            g=np.random.default_rng(hat); pg=[(R*r*math.cos(a),R*r*math.sin(a)) for a,r in((math.tau*k/11,g.uniform(.78,1.)) for k in range(11))]; RR=R*1.06; t=s.xy(c)
            if not os.path.exists(f'{jd}/k{n}a.bin'): [x.tofile(f'{jd}/k{n}{q}.bin') for x,q in zip(F._khu(pg,RR,goc,hat),'crha')]
            q=np.linspace(-1,1,256); X,Y=np.meshgrid(t[0]+q*RR,t[1]-q*RR); cv2.GaussianBlur(s.cao(X,Y).astype(np.float32),(0,0),26).tofile(f'{jd}/k{n}z.bin'); s.kd.append(f'{t[0]:.2f} {t[1]:.2f} {RR:.2f} 3072 256')
    def ghi(s,jd):      # vùng → ảnh khoảng cách; máy quay → cam.bin
        zd=[]; s.khu(jd)
        for n,q in enumerate(s.vung):
            p=np.array(q['p']); x0,y0=p.min(0); x1,y1=p.max(0); d=max(x1-x0,y1-y0)*.05; b=[x0-d,y0-d,x1+d,y1+d]; k=1500/max(b[2]-b[0],b[3]-b[1]); w,h=int((b[2]-b[0])*k),int((b[3]-b[1])*k); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.round((p-[b[0],b[3]])/[(b[2]-b[0])/w,-(b[3]-b[1])/h]*16).astype(np.int32)],1,8,4)
            D=cv2.distanceTransform(m,cv2.DIST_L2,5); iy,ix=np.unravel_index(int(D.argmax()),D.shape); c=(b[0]+(ix+.5)*(b[2]-b[0])/w,b[3]-(iy+.5)*(b[3]-b[1])/h); sd=np.clip(127.5+(D-cv2.distanceTransform(1-m,cv2.DIST_L2,5))*127.5/26,0,255).astype(np.uint8); sd.tofile(f'{jd}/v{n}.bin'); zd.append(' '.join(f'{x:.5g}' for x in (*b,w,h,0,*[(x/255)**2.2 for x in q['mau']],*c,max(math.dist(c,z) for z in q['p']))))
        s.NF=int(math.ceil(DUR*30))+1; s.FS=9+2*len(s.vung)+9*len(s.kd); open(f'{jd}/canh.txt','w').write(f'{FOC} {len(s.L)} {len(s.vung)} {len(s.kd)} {s.NF} {s.FS}\n'+'\n'.join(s.dong+zd+s.kd)+'\n'); o=np.zeros((s.NF,s.FS),np.float32); s.cams=[]
        for i in range(s.NF):
            c,ex,d=s.cam(i/30); t=that(i/30); r=[*c[0],*c[1],SH,ex,0.]
            for q in s.vung:
                a=[(x,y) for x,y in q['w'] if x-.01<=t<=y+.4]
                if a: x,y=a[0]; gan=sm((d-600)/900); r+=[float(E3((t-x)/1.5))*1.08,q['manh']*float(cl((t-x)/.3)*cl((y+.4-t)/.4))*gan]
                else: r+=[0,0]
            for _,_,_,w,_ in KHU_:
                a=[(x,y) for x,y in w if x<=t<=y+.4]
                if a: u=t-a[0][0]; h=float(SS((a[0][1]+.4-t)/.4)); r+=[float(SS((u+.1)/.6))*h]+[max(0.,F.nay(u-.14*g,.8))*h for g in range(7)]+[max(0.,F.nay(u-.25,.9))*h]
                else: r+=[0.]*9
            o[i]=r
        o.tofile(f'{jd}/cam.bin')
    def ve(s,rgb,dep,i):
        t=that(i/30); WW,HH=1080,1920; w0=rgb.shape[1]; g=rgb[...,::-1].copy(); B=None; dep0=dep
        for k in s.lop3d:
            f=f'{k}/{i:05d}.png'
            if os.path.exists(f): B=cv2.imread(f,-1); break
        if w0!=WW: g=cv2.resize(g,(WW,HH),interpolation=cv2.INTER_LANCZOS4)
        g=cv2.addWeighted(g,1.35,cv2.GaussianBlur(g,(0,0),1.4),-.35,0)
        if B is not None:
            if B.shape[1]!=WW: B=cv2.resize(B,(WW,HH),interpolation=cv2.INTER_CUBIC)
            GH_={'dailo':1300,'nutgiao':2600,'sanbay':9000,'duongsat':4200,'cuango':12000}.get(os.path.basename(k),1e9); d_=s.cam(i/30)[2]; f_=1-sm((d_/GH_-.72)/.26); B[...,3]=cv2.convertScaleAbs(B[...,3],alpha=f_) if f_<.999 else B[...,3]
            a=B[...,3]; al=cv2.merge([a,a,a]); g=cv2.add(cv2.multiply(g,255-al,scale=1/255),cv2.multiply(B[...,:3],al,scale=1/255)); q=((a>150)&(B[...,:3].max(2)>26)).astype(np.uint8); q=cv2.resize(q,(dep.shape[1],dep.shape[0]),interpolation=cv2.INTER_NEAREST); dep0=dep; dep=np.where(q>0,0.,dep)
        c,ex,d=s.cam(i/30); sang=np.zeros((HH//4,WW//4,3),np.uint8); H0=dep.shape[0]
        chieu=lambda p:s._chieu(c,np.asarray(p)*[1,1,ex],WW)
        thay=lambda x,y,z,D=None:z<(dep if D is None else D)[np.clip(y*w0/WW,0,H0-1).astype(int),np.clip(x*w0/WW,0,w0-1).astype(int)]*1.035+14
        def doan(x,y,ok):
            ok=ok&(abs(x-540)<4000)&(abs(y-960)<4000); o=[]; e=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0]))
            for a,b in zip(e[::2],e[1::2]):
                if b-a>1: o.append(np.round(np.c_[x[a:b],y[a:b]]*16).astype(np.int32))
            return o
        def net(im,ds,mau,w,f=1): ds and cv2.polylines(im,[q//f for q in ds],False,tuple(float(v) for v in mau[::-1]),max(1,int(round(w))),cv2.LINE_AA,4)
        gan=sm((d-450)/1400); dan=[]
        for r in s.T:
            a=[v for v in r['ve'] if v[0]<=t<v[2]+.5]
            if not a: continue
            t0,lau,t1=a[-1]; h=max([float(cl((t-x)/.35+.0)*cl((y-t)/.5)) if x-.0<t<y else 0. for x,y in r['hi']]+[0]); op=float(cl((t1+.5-t)/.5))*(.42+.58*h)*(.0+1.*gan if d<1900 else 1.); w=1-.45*(1-h)
            p=r['p']; n=len(p); x,y,z=chieu(p); u=(t-t0)/lau; dr=float(SS(.12+.88*cl(u))) if u<1 else 1.; ii=np.arange(n); ok=(z>d*.02)&thay(x,y,z,dep0 if r['k'] in('NOI','VNG','SAT') else None)&(ii<=dr*n); w*=float(np.clip(1.7*d/np.median(z[ok]),.35,1)) if ok.any() else 1.
            if op>.02:
                L=g.copy() if op<.99 else g; du=ok&((ii//max(4,n//110))%2==0) if r['du'] else ok
                if r['kieu']=='sat': net(L,doan(x,y,ok),(26,28,32),13*w); net(L,doan(x,y,ok),(250,250,250),9*w); net(L,doan(x,y,ok&((ii//max(4,n//130))%2==0)),(40,42,48),6*w)
                else: net(L,doan(x,y,ok),(250,246,236) if not r['du'] else (22,26,34),13*w); net(L,doan(x,y,du),r['mau'],8.4*w)
                if L is not g: g=cv2.addWeighted(L,op,g,1-op,0)
                if u<1: net(sang,doan(x,y,ok&(ii>dr*n-n*.06)),(255,230,170),6,4)
                if h>.05:      # vệt sáng chạy dọc tuyến
                    net(sang,doan(x,y,ok),tuple(v*.30*h*op for v in r['mau']),3,4); ph=(t*1500*max(1.,d/9000))%(r['L']/3); s_=ii/n*r['L']; q=(s_-ph)%(r['L']/3); e=r['L']*.022
                    ds=doan(x,y,ok&(q<e)); net(sang,ds,tuple(220*h*op for _ in '123'),3,4); net(g,ds,(255,252,238),5*w) if h>.6 and op>.6 else 0
            if r['sp'] is not None:
                b=[(x_,y_) for x_,y_ in r['wn'] if x_<t<y_+.25]
                if b:
                    tr=np.flatnonzero(ok&(x>170)&(x<910)&(y>(500 if t>145.3 else 620))&(y<1080)); o=r.get('o')
                    if len(tr): m=tr[len(tr)//2]; o=m if o is None or abs(o-m)>n*.5 else o+(m-o)*.06; r['o']=o
                    if o is not None: o=int(o); dan.append((float(x[o]),float(y[o])-48,r['sp'],float(cl((t-b[0][0])/.25)*cl((b[0][1]+.25-t)/.25)),F.nay(t-b[0][0],.5),None))
                else: r['o']=None
        g=cv2.add(g,cv2.resize(cv2.GaussianBlur(sang,(0,0),3.2),(WW,HH),interpolation=cv2.INTER_LINEAR))
        for q in s.N:
            a,b=q['w']
            if not a<t<b+.25: continue
            u=t-a; x,y,z=(float(v[0]) for v in chieu(np.array([q['at']])))
            if z<d*.02: continue
            op=float(cl(u/.25)*cl((b+.25-t)/.25))
            if q['ghim'] and op>.3 and 0<x<WW and 480<y<HH:
                K=lambda r_,cc,w_: cv2.circle(g,(int(x*16),int(y*16)),int(r_*16),cc,w_,cv2.LINE_AA,4); K(13,(255,255,255),-1); K(9,q['mau'][::-1],-1); K(13+28*((u/1.6)%1),(255,240,220),2)
            dan.append((x,y-q['cot'],q['sp'],op,F.nay(u,.55),(x,y) if q['cot']>60 else None))
        if 115.9<t<118.1:      # kích thước khổ đường ngay trên 2 thanh ray
            x0,y0=s.xy(RC); a=math.radians(RH); op=float(cl((t-116.15)/.35)*cl((118.0-t)/.3)); Q=[]
            for e in(-.7175,.7175): q=np.array([[x0+e*math.cos(a)+math.sin(a)*5,y0-e*math.sin(a)+math.cos(a)*5,0.]]); q[0,2]=float(s.cao(q[0,0],q[0,1]))+1.0; x,y,z=chieu(q); Q.append((float(x[0]),float(y[0])))
            if op>.01 and min(q[1] for q in Q)>300:
                K=g.copy(); (x1,y1),(x2,y2)=Q; I=lambda x,y:(int(x*16),int(y*16)); ln=lambda a_,b_,c_,w_:cv2.line(K,I(*a_),I(*b_),c_,w_,cv2.LINE_AA,4); H_=74
                for cc,w_ in(((20,22,26),9),((64,206,255),4)):
                    ln((x1,y1+6),(x1,y1-H_),cc,w_); ln((x2,y2+6),(x2,y2-H_),cc,w_); ln((x1-46,y1-H_+14),(x2+46,y2-H_+14),cc,w_)
                    for X,Y,sg in((x1,y1-H_+14,-1),(x2,y2-H_+14,1)): ln((X,Y),(X+sg*15,Y-9),cc,w_); ln((X,Y),(X+sg*15,Y+9),cc,w_)
                g=cv2.addWeighted(K,op,g,1-op,0); dan.insert(0,((x1+x2)/2,(y1+y2)/2-H_-44,s.kd_sp,op,F.nay(t-116.15,.5),None))
        o=[]; tren=440 if t>145.3 else 560 if t>8.4 else 500
        for x,y,sp,op,k,goc in dan:
            h,w=sp.shape[0]-32,sp.shape[1]-32; op*=float(cl((x+40)/60)*cl((WW+40-x)/60)*cl((y-tren+60)/60)*cl((1230-y)/60)); x=min(max(x,72+w/2),1004-w/2); y=min(max(y,tren+h/2),1148-h/2)
            if op<=.01: continue
            for X,Y,w_,h_,p_ in o:
                if abs(x-X)<(w+w_)/2+8 and abs(y-Y)<(h+h_)/2+8: q_=(h+h_)/2+8; y+=(q_-abs(y-Y))*(1 if y>=Y else -1)*p_
            o.append((x,y,w,h,op)); goc and cv2.line(g,(int(goc[0]),int(goc[1])),(int(x),int(y)),(235,240,245),3,cv2.LINE_AA); F._dan(g,sp,x,y,op,min(1.12,k))
        return g
def may(jd,W,mau,ks):
    import subprocess,threading
    e=subprocess.Popen([F._may(),jd,str(W),str(mau)],stdin=subprocess.PIPE,stdout=subprocess.PIPE); threading.Thread(target=lambda:(e.stdin.write('\n'.join(map(str,ks)).encode()),e.stdin.close()),daemon=True).start(); H=W*16//9
    for i in ks:
        r=e.stdout.read(W*H*3); d=e.stdout.read(W*H*4)
        if len(d)<W*H*4: raise SystemExit('may dung dung')
        yield i,np.frombuffer(r,np.uint8).reshape(H,W,3),np.frombuffer(d,np.float32).reshape(H,W)
if __name__=='__main__':
    jd='/root/w3/d'; s=Net(); s.lop3d=['/root/w3/b_thu'] if len(sys.argv)<5 else s.lop3d; s.nap(jd); s.chuan(); s.ghi(jd); W,mau=int(sys.argv[2]),int(sys.argv[3]); ts=[float(x) for x in sys.argv[1].split(',')]; import time; t0=time.time(); A=[]
    for (i,r,d) in may(jd,W,mau,[int(round(tau(t)*30)) for t in ts]): A.append(cv2.resize(s.ve(r,d,i),(540,960),interpolation=cv2.INTER_AREA)); cv2.putText(A[-1],f'{that(i/30):.1f}',(6,950),0,.7,(0,255,255),2)
    print('s/khung',(time.time()-t0)/len(ts)); n=5; A+=[np.zeros_like(A[0])]*(-len(A)%n); cv2.imwrite('/root/w3/xem.jpg',np.vstack([np.hstack(A[k:k+n]) for k in range(0,len(A),n)]),[1,88])
