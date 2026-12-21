# v3: một cú máy liền 0 → 158.26 s; giây = giây video. Cảnh Blender cũ dùng lại khi máy quay trùng khít.
import ve as O
from ve import *
T_=158.26; NF=int(round(T_*30)); CU=O.tau      # CU(t_v1) = giây phim cũ
K1,K2,K3=96,None,None
def moc(tv1,muon):      # mốc mới lệch số khung nguyên so với phim cũ, gần giây 'muon' nhất → khung Blender cũ khớp tuyệt đối
    a=CU(tv1); return a+round((muon-a)*30)/30
TP=(108.1385,12.6530)
kb=lambda t:moc(t,t+.47)      # đoạn sau 85.2 lệch +0.47
CH3=[((108.105,12.765),3.2,12.5,-10,38,{}),
 ((108.0755,12.6655),11.2,2.7,78,38,{}),
 (VN,15.3,.20,82,20,{'tr':26}),
 ((108.082,12.6650),19.4,2.9,74,42,{}),
 ((108.1378,12.6512),22.1,1.15,12,30,{'q':2.2}),
 ((108.085,12.735),27.6,11.5,22,56,{}),
 ((108.170,12.692),30.0,8.2,58,50,{}),
 ((108.135,12.625),32.4,8.2,88,54,{}),
 ((108.165,12.692),38.3,7.0,62,48,{}),
 ((108.130,12.632),41.9,6.6,76,50,{}),
 ((108.000,12.735),46.8,8.2,-22,52,{}),
 ((108.045,12.735),54.4,10.5,-6,58,{}),
 ((108.085,12.680),62.2,11,12,57,{}),
 ((108.1600,12.700),moc(66.4,66.4),3.2,-166+180,40,{}),
 (NG,moc(70.3,70.3),.46,66,33,{}),
 ((108.215,12.661),moc(75.2,75.2),5.2,84,40,{}),
 ((108.070,12.715),81.2,11,2,58,{}),
 ((108.105,12.650),91.4,11,10,57,{}),
 ((108.1180,12.6672),kb(98.6),.72,24,30,{}),
 ((108.1190,12.6657),kb(104.6),.27,-12,23,{}),
 ((108.1193,12.6682),kb(109.4),.55,-24,30,{}),
 ((108.148,12.656),kb(113.1),4.2,6,46,{}),
 (RC,kb(116.5),.015,RH-20,22,{'tr':3}),
 ((108.15490,12.66720),kb(119.6),.33,-16,25,{}),
 ((108.13340,12.63415),kb(123.2),.235,8,21,{'bay':2.5}),
 ((108.1362,12.6455),130.2,1.15,22,24,{'q':1.6,'bay':5.0}),
 ((108.1348,12.6555),138.6,1.75,33,34,{'q':1.6,'bay':5.4}),
 ((108.1425,12.6540),148.2,.62,62,17,{'q':1.9,'bay':6.0}),
 ((108.1400,12.6540),158.0,1.05,86,24,{'q':1.7,'bay':6.0})]
CONG_V=(20.9,21.9)      # đô thị hiện ra
B4={'dailo':'b4','nutgiao':'b4','duongsat':'b4','sanbay':'b5'}
B3D={'dailo':(12.6,18.3),'nutgiao':(68.0,73.4),'sanbay':(96.6,111.6),'duongsat':(114.6,126.4)}
def nhom(t):      # độ hiện đô thị + 8 nhóm nhà (7 = nhà ga: nhường cho Blender)
    f=float(SS((t-CONG_V[0])/1.0)); g=[max(0.,F.nay(t-21.25-.16*k,.95)) for k in range(6)]
    an=max([float(SS((t-a+.5)/.5)*SS((b-.45-t)/.35)) for a,b in(B3D['sanbay'],B3D['duongsat'])]+[0.]); return [f]+g+[f*(1-an),max(0.,F.nay(t-21.5,1.))]
class P3(O.Net):
    def __init__(s):
        s.c0=TAM0; s.w0=P._wm(*s.c0,14); s.mpp=156543.03392*math.cos(math.radians(s.c0[1]))/2**14; s.dur=T_; s.C=[]
        for (c,t,km,h,n,kw) in CH3:
            q=np.array([s.xy(p) for p in ll(c,km)]); s.C.append(dict(ll=ll(c,km),t=t,huong=h,nghieng=n,loai='xa' if km>6 else 'diem',rong=2*km*1000,**({'bay':kw['bay']} if 'bay' in kw else {}),tam=(q.min(0)+q.max(0))/2,q=q,ten0='',kw=kw))
        s.L=[(R,tuple(s.xy(c))) for c,R,_,_ in LOP]; s.V=[]
    def _troi(s,n,t):
        c=s.C[n]; v=c['v'].copy(); u=t-c['t']; gan=c['rong']<4000; v[3]+=c['kw'].get('q',1.7 if gan else 1.5)*u; v[2]-=(.016 if gan else .015)*u*(0 if 'q' in c['kw'] else 1); tr=c['kw'].get('tr',0)
        if tr: a=math.radians(v[3]); v[0]+=tr*u*math.sin(a); v[1]+=tr*u*math.cos(a)
        if not n: v[2]+=.5*(1-SS(.5+min(u,4.)/8))
        return v
    def ghi3(s,jd):
        zd=[]
        for n,q in enumerate(s.vung):
            p=np.array(q['p']); x0,y0=p.min(0); x1,y1=p.max(0); d=max(x1-x0,y1-y0)*.05; b=[x0-d,y0-d,x1+d,y1+d]; k=1500/max(b[2]-b[0],b[3]-b[1]); w,h=int((b[2]-b[0])*k),int((b[3]-b[1])*k); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.round((p-[b[0],b[3]])/[(b[2]-b[0])/w,-(b[3]-b[1])/h]*16).astype(np.int32)],1,8,4)
            D=cv2.distanceTransform(m,cv2.DIST_L2,5); iy,ix=np.unravel_index(int(D.argmax()),D.shape); c=(b[0]+(ix+.5)*(b[2]-b[0])/w,b[3]-(iy+.5)*(b[3]-b[1])/h); sd=np.clip(127.5+(D-cv2.distanceTransform(1-m,cv2.DIST_L2,5))*127.5/26,0,255).astype(np.uint8); sd.tofile(f'{jd}/v{n}.bin'); zd.append(' '.join(f'{x:.5g}' for x in (*b,w,h,0,*[(x/255)**2.2 for x in q['mau']],*c,max(math.dist(c,z) for z in q['p']))))
        tp=json.load(open('/root/w3/tp.json')); kd=[f"{tp['c'][0]:.2f} {tp['c'][1]:.2f} {tp['R']:.2f} {tp['N']} {tp['Z']}"]
        s.NF=NF; s.FS=9+2*len(s.vung)+9+1; open(f'{jd}/canh.txt','w').write(f'{FOC} {len(s.L)} {len(s.vung)} 1 {NF} {s.FS}\n'+'\n'.join(s.dong+zd+kd)+'\n'); o=np.zeros((NF,s.FS),np.float32)
        for i in range(NF):
            t=i/30; c,ex,d=s.cam(t); r=[*c[0],*c[1],SH,ex,t*.012]
            for q in s.vung:
                a=[(x,y) for x,y in q['w'] if x-.01<=t<=y+.6]
                if a: x,y=a[0]; gan=sm((d-600)/900) if not q.get('gan') else 1.; r+=[float(E3((t-x)/1.5))*1.08,q['manh']*float(cl((t-x)/.5)*cl((y+.6-t)/.6))*gan]
                else: r+=[0,0]
            r+=nhom(t)+[.8*sm((d-2500)/9000)]; o[i]=r
        o.tofile(f'{jd}/cam.bin')
def may3(jd,W,mau,ks):
    import subprocess,threading
    e=subprocess.Popen(['/root/w3/fly3',jd,str(W),str(mau)],stdin=subprocess.PIPE,stdout=subprocess.PIPE); threading.Thread(target=lambda:(e.stdin.write('\n'.join(map(str,ks)).encode()),e.stdin.close()),daemon=True).start(); H=W*16//9
    for i in ks:
        r=e.stdout.read(W*H*3); d=e.stdout.read(W*H*4)
        if len(d)<W*H*4: raise SystemExit('may dung dung')
        yield i,np.frombuffer(r,np.uint8).reshape(H,W,3),np.frombuffer(d,np.float32).reshape(H,W)
def bang(A,f,n=6):
    A=A+[np.zeros_like(A[0])]*(-len(A)%n); cv2.imwrite(f,np.vstack([np.hstack(A[k:k+n]) for k in range(0,len(A),n)]),[1,88])
if __name__=='__main__':
    import time
    jd='/root/w3/d'; s=P3(); s.nap(jd); s.vung=[]; s.may_quay(); s.ghi3(jd); W,mau=int(sys.argv[2]),int(sys.argv[3]); ts=[float(x) for x in sys.argv[1].split(',')]; A=[]; t0=time.time()
    for i,r,d in may3(jd,W,mau,[int(round(t*30)) for t in ts]): q=cv2.resize(r[...,::-1],(360,640),interpolation=cv2.INTER_AREA).copy() if len(ts)>4 else r[...,::-1]; cv2.putText(q,f'{i/30:.1f}',(6,30),0,.8,(0,255,255),2) if len(ts)>4 else 0; A.append(q); print(i/30,round(time.time()-t0,1),flush=True)
    bang(A,'/tmp/x.jpg',6 if len(ts)>4 else len(ts))
