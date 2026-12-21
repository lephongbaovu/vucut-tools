# PHIM KHU ĐÔNG BMT — cảnh, máy quay, dữ liệu (dùng lớp Phim của flycam)
import sys,os,json,math,numpy as np,cv2
sys.path[:0]=['/root/.vucut/repo/flycam','/root/.vucut/tools']; import vc as P, flycam as F
M=json.load(open('/root/w3/mang.json')); DA='/root/vucut/khudong'; P.DA_=DA
FOC,SH=F.FOC,F.SH; SS=F.SS; E3=F.E3; cl=F.cl
DOAN=[(3.2,23.38),(25.3,32.73),(36.4,57.67),(59.72,77.47),(79.37,93.2),(96.05,110.5),(112.17,126.6),(132.7,149.93)]   # giây video có cú bay
A0,B0=DOAN[0][0],DOAN[-1][1]
def tau(t):
    s=0
    for a,b in DOAN:
        if t<=a: return s
        if t<=b: return s+t-a
        s+=b-a
    return s
def that(x):
    for a,b in DOAN:
        if x<=b-a+1e-9: return a+x
        x-=b-a
    return B0
DUR=tau(B0)
GH=(108.155604,12.669802); GHc=(108.15415,12.66345); GKc=(108.12530,12.62935); GK=(108.133526,12.633694); GK0=(108.1341,12.6341); NG=(108.1563,12.6625); VN=(108.0780,12.6653)
RC=(108.15328,12.6585); RH=10.4
# chặng: (tâm, giây tới, nửa bề ngang km, hướng, nghiêng, {trượt m/s dọc hướng, ex})
CH=[((108.105,12.690),3.2,11,-8,58,{}),
 ((108.0755,12.6655),11.2,2.7,78,38,{}),
 (VN,15.3,.20,82,20,{'tr':26}),
 ((108.082,12.6650),19.4,2.9,74,42,{}),
 ((108.1366,12.6508),22.6,1.06,24,31,{}),
 ((108.085,12.735),26.9,11.5,22,56,{}),
 ((108.170,12.692),29.5,8.2,58,50,{}),
 ((108.135,12.625),32.0,8.2,88,54,{}),
 ((108.165,12.692),38.3,7.0,62,48,{}),
 ((108.130,12.632),41.7,6.6,76,50,{}),
 ((108.000,12.735),46.6,8.2,-22,52,{'bay':3.5}),
 ((108.045,12.735),54.4,10.5,-6,58,{}),
 ((108.085,12.680),62.2,11,12,57,{}),
 ((108.1600,12.700),66.4,3.2,-166+180,40,{}),
 (NG,70.3,.46,66,33,{}),
 ((108.215,12.661),75.2,5.2,84,40,{}),
 ((108.070,12.715),81.2,11,2,58,{}),
 ((108.105,12.650),91.0,11,10,57,{}),
 ((108.1185,12.6675),98.6,1.0,24,32,{}),
 ((108.1190,12.6657),104.6,.27,-12,23,{}),
 ((108.1195,12.6695),109.4,.80,-30,33,{}),
 ((108.148,12.660),113.1,4.2,6,46,{}),
 (RC,116.5,.015,RH-20,22,{'tr':3}),
 (GHc,119.6,.17,-30,27,{}),
 (GKc,123.2,.165,20,24,{}),
 ((108.125,12.650),133.6,9.8,-12,54,{}),
 ((108.120,12.658),140.0,7.4,4,48,{}),
 ((108.1345,12.6545),146.9,1.36,-44,31,{'bay':4.2})]
ll=lambda c,k:[(c[0]-k/111.2/math.cos(math.radians(c[1])),c[1]-k/111.2*.6),(c[0]+k/111.2/math.cos(math.radians(c[1])),c[1]+k/111.2*.6),(c[0]-k/111.2/math.cos(math.radians(c[1])),c[1]+k/111.2*.6),(c[0]+k/111.2/math.cos(math.radians(c[1])),c[1]-k/111.2*.6)]
LOP=[((108.11,12.68),60000,4096,900),((108.10,12.685),21000,8192,1800),((108.128,12.658),8000,8192,2048),((108.073,12.6655),3600,6144,1600),
 ((108.0835,12.6650),900,5120,1024),(NG,1250,5120,1400),((108.1185,12.6665),2300,8192,2048),((108.1553,12.6660),1300,6144,1400),(GK0,1150,5120,1200)]
TAM0=(108.11,12.67)
class Canh(F.Phim):
    def __init__(s):
        s.c0=TAM0; s.w0=P._wm(*s.c0,14); s.mpp=156543.03392*math.cos(math.radians(s.c0[1]))/2**14; s.dur=DUR; s.C=[]
        for (c,t,km,h,n,kw) in CH:
            q=np.array([s.xy(p) for p in ll(c,km)]); s.C.append(dict(ll=ll(c,km),t=tau(t),huong=h,nghieng=n,loai='xa' if km>6 else 'diem',rong=2*km*1000,**({'bay':kw['bay']} if 'bay' in kw else {}),tam=(q.min(0)+q.max(0))/2,q=q,ten0='',kw=kw))
        s.L=[(R,tuple(s.xy(c))) for c,R,_,_ in LOP]; s.V=[]
    def du_lieu(s,jd):      # ảnh vệ tinh + cao độ từng lớp, cân màu; làm phẳng nền ở chỗ đặt công trình
        os.makedirs(jd,exist_ok=True); s.Hh=[]; truoc=[]; dong=[]
        def o(z,R,m): k=2**(14-z); x,y=(m[0]/s.mpp+s.w0[0])/k,(-m[1]/s.mpp+s.w0[1])/k; h=R/s.mpp/k; return x-h,y-h,x+h,y+h
        for n,(R,m) in enumerate(s.L):
            TN,HN=LOP[n][2:]; z=min(19,int(math.ceil(14+math.log2(TN/(2*R/s.mpp))-.35))); a=cv2.resize(np.asarray(P._tiles(z,*o(z,R,m)).convert('RGB')),(TN,TN),interpolation=cv2.INTER_AREA); print('lop',n,'z',z,a.mean(),flush=True)
            for R_,m_,A in reversed(truoc):
                if max(abs(m[0]-m_[0]),abs(m[1]-m_[1]))+R<=R_:
                    f=A.shape[0]/(2*R_); w=2*R*f; nh=cv2.getRectSubPix(A,(max(8,int(w)),)*2,((m[0]-m_[0]+R_)*f,(m_[1]-m[1]+R_)*f)); mo=lambda q:cv2.GaussianBlur(cv2.resize(q,(256,256),interpolation=cv2.INTER_AREA),(0,0),10).astype(np.float32)
                    g=np.clip((mo(nh)+8)/(mo(a)+8),.5,2.)
                    for y in range(0,TN,512): gg=cv2.warpAffine(g,np.float32([[TN/256,0,0],[0,TN/256,-y]]),(TN,512),borderMode=cv2.BORDER_REPLICATE); a[y:y+512]=np.clip(a[y:y+512]*gg,0,255).astype(np.uint8)
                    break
            truoc.append((R,m,a)); ze=min(14,max(6,int(round(14+math.log2(900/(2*R/s.mpp)))))); e=np.clip(P._elev(ze,*o(ze,R,m)),0,None).astype(np.float32)
            e=cv2.resize(cv2.GaussianBlur(e,(0,0),2.0),(HN,HN),interpolation=cv2.INTER_CUBIC if e.shape[0]<HN else cv2.INTER_AREA); e=cv2.GaussianBlur(e,(0,0),max(1.,HN/e.shape[0])); e=s.san(e,R,m); s.Hh.append(e); a.tofile(f'{jd}/t{n}.bin'); dong.append(f'{m[0]:.2f} {m[1]:.2f} {R:.2f} {TN} {HN}')
        s.day=float(np.percentile(s.Hh[2],5)); s.Hh=[h-s.day for h in s.Hh]; np.savez(f'{jd}/nen.npz',*s.Hh)      # nền trơn (Blender dùng)
        mat=[s.xy_([p for p in M[k]]) for k in('VNG','TRANH','CT24','NOI')]
        for n,(R,m) in enumerate(s.L):
            h=s.Hh[n]
            if R<4500:
                g=cv2.resize(truoc[n][2],h.shape,interpolation=cv2.INTER_AREA).astype(np.float32); l=g.mean(2); ex=g[...,1]-g[...,0]; px=h.shape[0]/(2*R)
                d=cv2.GaussianBlur(np.clip((ex+2)/14,0,1)*np.clip((105-l)/40,0,1),(0,0),max(1.,1.8*px)); w=np.ones_like(h); q=lambda L:(np.array([[((x-m[0])/R+1)*.5*h.shape[0],(1-(y-m[1])/R)*.5*h.shape[0]] for x,y in L])*16).astype(np.int32)
                for L in mat: cv2.polylines(w,[q(L)],False,0.,max(1,int(70*px)),8,4)
                for pg in s.phang(): cv2.fillPoly(w,[q(pg)],0.,8,4)
                w=cv2.GaussianBlur(w,(0,0),max(1.,8*px)); h=h+d*w*(4+np.clip((l-cv2.GaussianBlur(l,(0,0),9))*.12,-3,4))
            h.astype(np.float32).tofile(f'{jd}/h{n}.bin'); s.Hh[n]=h.astype(np.float32)
        s.dong=dong; json.dump([dong,s.day],open(f'{jd}/lop.json','w'))
    def san(s,e,R,m):      # san phẳng dốc lớn vùng sân bay cho đường băng thẳng
        k=e.shape[0]; px=k/(2*R)
        if R>9000: return e
        g=np.linspace(-1800,1800,64); c=s.xy((108.1195,12.6683)); X,Y=np.meshgrid(c[0]+g,c[1]+g); z=s.tho(X,Y); A=np.c_[X.ravel()-c[0],Y.ravel()-c[1],np.ones(4096)]; 
        if not hasattr(s,'mp'): s.mp=np.linalg.lstsq(A[(abs(A[:,1])<700)],z.ravel()[abs(A[:,1])<700],rcond=None)[0]; print('mat san',s.mp)
        x=(np.arange(k)+.5)/k*2*R-R+m[0]-c[0]; y=R-(np.arange(k)+.5)/k*2*R+m[1]-c[1]; X,Y=np.meshgrid(x,y); P_=s.mp[0]*X+s.mp[1]*Y+s.mp[2]; w=(1-SS((np.abs(X)-1650)/500))*(1-SS((np.abs(Y-60)-720)/380)); return (e*(1-w)+P_*w).astype(np.float32)
    def tho(s,X,Y):
        z=12; q=[P._wm(*P_,z) for P_ in [(108.06,12.73),(108.18,12.60)]]
        e=P._elev(z,*q[0],*q[1]); e=cv2.GaussianBlur(e.astype(np.float32),(0,0),3); k=2**(14-z); u=(X/s.mpp+s.w0[0])/k-q[0][0]; v=(-Y/s.mpp+s.w0[1])/k-q[0][1]; return e[np.clip(v,0,e.shape[0]-1).astype(int),np.clip(u,0,e.shape[1]-1).astype(int)]
    def nap(s,jd,tron=False):
        s.dong,s.day=json.load(open(f'{jd}/lop.json'))
        if tron: z=np.load(f'{jd}/nen.npz'); s.Hh=[z[k] for k in z.files]
        else: s.Hh=[np.fromfile(f'{jd}/h{n}.bin',np.float32).reshape(LOP[n][3],-1) for n in range(len(s.L))]
    xy_=lambda s,L:[s.xy(p) for p in L]
    def phang(s):      # vùng nền phẳng, không tán cây: sân bay, 2 ga, nút giao
        o=lambda c,w,h,a=0:[(s.xy(c)[0]+x*math.cos(a)-y*math.sin(a),s.xy(c)[1]+x*math.sin(a)+y*math.cos(a)) for x,y in((-w,-h),(w,-h),(w,h),(-w,h))]
        return [s.xy_(M['SB_mr']),o(GH,260,420),o(GK,330,330),o(RC,60,60),o(NG,420,380)]
    def trang_thai(s, t):
        v = s._troi(0, t)
        for n in range(1, len(s.C)):
            c = s.C[n]
            if t <= c['di']: break
            k = float(SS((t - c['di']) / (c['t'] - c['di']))); b = s._troi(n, t); da, db = math.exp(v[2]), math.exp(b[2]); tl = max(da / db, db / da); e = v + (b - v) * k; d = math.exp(e[2]); f = (d - da) / (db - da) if tl > 1.6 else k
            w = float(np.clip((math.log(tl) - math.log(1.3)) / .4, 0, 1)) if tl > 1.3 else 0.; f = k * (1 - w) + (f if tl > 1.6 else k) * w; e[:2] = v[:2] + (b[:2] - v[:2]) * f
            xa = np.hypot(*(v[:2] - b[:2])) / max(da, db); e[2] += math.log(1 + .95 * xa * math.sin(math.pi * k) ** 2) * max(.0, 1.); v = e   # hai nơi ngang tầm: nhấc cao qua rồi hạ xuống
        return v
    def cam(s,t):
        v=s.trang_thai(t); T=np.array([v[0],v[1],float(s.cao(v[0],v[1]))*v[5]]); d=math.exp(v[2]); c=s._dat(T,d,v[3],v[4]); san=float(s.cao(c[0][0],c[0][1]))*v[5]+max(9.,d*.12); c[0][2]=max(c[0][2],san); return c,v[5],d
    def _troi(s,n,t):
        c=s.C[n]; v=c['v'].copy(); u=t-(c['t'] if n else 0); gan=c['rong']<4000; v[3]+=(1.7 if gan else 1.5)*u; v[2]-=(.016 if gan else .015)*u; tr=c['kw'].get('tr',0)
        if tr: a=math.radians(v[3]); v[0]+=tr*u*math.sin(a); v[1]+=tr*u*math.cos(a)
        if not n: v[2]+=.5*(1-SS(.5+min(t,4.)/8))
        return v
def dung_cam(s):
    s.may_quay(); return s
if __name__=='__main__':
    s=Canh(); s.du_lieu('/root/w3/d')
    s.may_quay(); print(DUR,[round(that(c['di']),1) for c in s.C])
