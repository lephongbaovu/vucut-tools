import sys,os,json,math,glob,time,numpy as np,cv2,OpenEXR
from numba import njit
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1); LUT=np.load('/root/phim/lut.npy').astype(np.float32)
@njit(fastmath=True,cache=True)
def sam(I,x,y,o):
    H,W=I.shape[0],I.shape[1]
    if x<0:x=0.
    if y<0:y=0.
    if x>W-1.001:x=W-1.001
    if y>H-1.001:y=H-1.001
    i=int(x);j=int(y);u=x-i;v=y-j
    for c in range(o.shape[0]): o[c]=(I[j,i,c]*(1-u)+I[j,i+1,c]*u)*(1-v)+(I[j+1,i,c]*(1-u)+I[j+1,i+1,c]*u)*v
@njit(fastmath=True,cache=True)
def tim(F,x,y,s,f):      # giải p + s·F(p) = x (Newton, đạo hàm chéo bằng sai phân rộng)
    px=x;py=y;g=np.zeros(2,np.float32);W=F.shape[1];H=F.shape[0]
    for k in range(6):
        sam(F,px,py,f); rx=px+s*f[0]-x; ry=py+s*f[1]-y
        if abs(rx)+abs(ry)<.15: break
        d=24. if px<W/2 else -24.; sam(F,px+d,py,g); jx=1+s*(g[0]-f[0])/d
        d=24. if py<H/2 else -24.; sam(F,px,py+d,g); jy=1+s*(g[1]-f[1])/d
        jx=min(max(jx,.35),3.5); jy=min(max(jy,.35),3.5); px-=rx/jx; py-=ry/jy
    sam(F,px,py,f); return px,py
@njit(fastmath=True,cache=True)
def noi(A,FA,ZA,B,FB,ZB,s,out):     # FA: chuyển động A→B (điểm ảnh), FB: B→A
    H,W=A.shape[0],A.shape[1]; f=np.zeros(2,np.float32); a=np.zeros(3,np.float32); b=np.zeros(3,np.float32); z=np.zeros(1,np.float32)
    for y in range(H):
        for x in range(W):
            px=x*1.;py=y*1.
            px,py=tim(FA,x*1.,y*1.,s,f)
            sam(A,px,py,a); sam(ZA,px,py,z); za=z[0]; ea=abs(px+s*f[0]-x)+abs(py+s*f[1]-y); oa=px<0 or py<0 or px>W-1 or py>H-1
            qx=x*1.;qy=y*1.
            qx,qy=tim(FB,x*1.,y*1.,1-s,f)
            sam(B,qx,qy,b); sam(ZB,qx,qy,z); zb=z[0]; eb=abs(qx+(1-s)*f[0]-x)+abs(qy+(1-s)*f[1]-y); ob=qx<0 or qy<0 or qx>W-1 or qy>H-1
            wa=(1-s)*(1./(1+ea*ea*.5))*(.0003 if oa else 1.)+1e-7; wb=s*(1./(1+eb*eb*.5))*(.0003 if ob else 1.)+1e-7
            if za>zb*1.06: wa*=.12
            elif zb>za*1.06: wb*=.12
            t=wa+wb
            for c in range(3): out[y,x,c]+=(a[c]*wa+b[c]*wb)/t
@njit(fastmath=True,cache=True)
def mau(I,L,o):
    n=L.shape[0]; H,W=I.shape[0],I.shape[1]; k=np.zeros(3); g=np.zeros(3,np.int64)
    for y in range(H):
        for x in range(W):
            for c in range(3):
                v=I[y,x,c]; v=(math.log2(max(v,1e-6)/.18)+10)/16.5*(n-1); v=min(max(v,0.),n-1.001); g[c]=int(v); k[c]=v-g[c]
            for c in range(3):
                s=0.
                for a in range(2):
                    for b in range(2):
                        for d in range(2): s+=L[g[2]+a,g[1]+b,g[0]+d,c]*(k[2] if a else 1-k[2])*(k[1] if b else 1-k[1])*(k[0] if d else 1-k[0])
                o[y,x,c]=s
def doc(f):
    F_=OpenEXR.File(f,separate_channels=True); c={k:v for p in F_.parts for k,v in p.channels.items()}; g=lambda n:c['ViewLayer.'+n].pixels.astype(np.float32); I=np.stack([g('Combined.'+q) for q in 'RGB'],-1); V=np.stack([g('Vector.'+q) for q in 'XYZW'],-1); V=np.where(np.isfinite(V),V,0).clip(-900,900); z=g('Depth.Z').clip(0,500)[...,None]
    I=np.minimum(np.where(np.isfinite(I),I,0),60); return I,V,z
FT='/root/.vucut/repo/engine/assets/fonts/BeVietnamPro-ExtraBold.ttf'
def bien(t,k,s=3):       # biển số / thẻ, vẽ ở 3x
    if k=='the':
        f=ImageFont.truetype(FT,36*s); w=int(f.getlength(t))+74*s; h=66*s; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),10*s,(12,11,10,225),(214,164,84,255),int(1.6*s)); d.rounded_rectangle((18*s,17*s,23*s,h-17*s),2*s,(255,196,92,255)); d.text((40*s,h/2),t,(255,246,228,255),f,'lm')
    else:
        C={'xanhd':(16,74,168),'xanhl':(8,112,62),'do':(186,20,24)}[k]; f=ImageFont.truetype(FT,42*s); w=int(f.getlength(t))+48*s; h=70*s; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),13*s,(250,250,248,255)); d.rounded_rectangle((4*s,4*s,w-1-4*s,h-1-4*s),10*s,C); g=Image.new('L',(w,h),0); ImageDraw.Draw(g).rectangle((0,0,w,h//2),fill=26); im2=im.copy(); im2.paste((255,255,255,255),(0,0),g); im2.putalpha(im.getchannel('A')); im=im2; ImageDraw.Draw(im).text((w/2,h/2),t,(255,255,255,255),f,'mm')
    im=im.resize((w//s,h//s),Image.LANCZOS); P=26; b=Image.new('RGBA',(im.width+2*P,im.height+2*P),(0,0,0,0)); sh=Image.new('L',b.size,0); sh.paste(im.getchannel('A').point(lambda v:int(v*.62)),(P,P+7)); sh=sh.filter(ImageFilter.GaussianBlur(9)); b.putalpha(sh); b.alpha_composite(im,(P,P)); return np.asarray(b).astype(np.float32),im.width,im.height
def dan(I,S,cx,cy,al,k):
    if al<=.01: return
    h,w=S.shape[:2]; M=np.float32([[k,0,cx-k*w/2],[0,k,cy-k*h/2]]); x0,y0=int(max(0,cx-k*w/2-2)),int(max(0,cy-k*h/2-2)); x1,y1=int(min(1080,cx+k*w/2+3)),int(min(1920,cy+k*h/2+3))
    if x1<=x0 or y1<=y0: return
    M[0,2]-=x0; M[1,2]-=y0; q=S.copy(); q[...,:3]*=q[...,3:]/255; R=cv2.warpAffine(q,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); a=R[...,3:]/255*al; I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-a)+R[...,:3]*al
def xep(J,T=""):          # vị trí nhãn từng khung, tự né nhau rồi làm mượt theo thời gian
    L=J['lab']; n=len(J['fr']); m=len(L); 
    if m==0: return [],None
    S=[bien(l[0],l[1]) for l in L]; A=np.array(J['fr'])[:,:,:2]*[1080,1920]; P=A.copy(); P[:,:,1]-=118
    for i in range(n):
        t=J['t0']+i/30; on=[j for j in range(m) if L[j][2]-.5<t<L[j][3]+.2]; on=on or list(range(m))
        for _ in range(60):
            for a in on:
                for b in on:
                    if a>=b: continue
                    d=P[i,a]-P[i,b]; ox=(S[a][1]+S[b][1])/2+22-abs(d[0]); oy=(S[a][2]+S[b][2])/2+20-abs(d[1])
                    if ox>0 and oy>0:
                        s=1 if (A[i,a,1]>A[i,b,1]) else -1; P[i,a,1]+=s*oy*.28; P[i,b,1]-=s*oy*.28
            for a in on: w=S[a][1]/2; P[i,a,0]=min(max(P[i,a,0],58+w),1020-w); P[i,a,1]=min(max(P[i,a,1],270),1000 if T=='H' else 1090)
    for j in range(m):
        for c in range(2): P[:,j,c]=cv2.GaussianBlur(np.pad(P[:,j,c],20,mode='edge').astype(np.float32).reshape(-1,1),(1,31),6).ravel()[20:-20]
    return S,(A,P)
def chay(T,ra,chon=None,buoc=1,du=0):
    D=f'/root/phim/ra/{T}/'; J=json.load(open(D+'nhan.json')); K=J['K']; N=len(J['fr']); os.makedirs(ra,exist_ok=True); 
    if T=='I':        # điểm neo ra khỏi khung → nhãn mờ đi ngay lúc đó
        for j,l in enumerate(J['lab']):
            for q in range(N):
                t=J['t0']+q/30; x,y,z=J['fr'][q][j]
                if t>l[2]+.3 and t<l[3] and (x<-.01 or x>1.01 or y<.02 or y>.97 or z<0): print(l[0],'tắt sớm',round(t,2),'vào',l[2]); l[3]=t; break
    SP,AP=xep(J,T); cache={}; G=np.random.default_rng(1).normal(0,1.5,(1920+64,1080+64,1)).astype(np.float32); yy,xx=np.mgrid[0:1280,0:720]; vg=(1-.30*np.clip((((xx-360)/520)**2+((yy-560)/900)**2),0,1.4))[...,None].astype(np.float32)
    def ld(n):
        if n not in cache:
            while len(cache)>2: cache.pop(min(cache))
            f=f'{D}{n:04d}.exr'
            if not os.path.exists(f): f=sorted(glob.glob(D+'0*.exr'))[-1]
            cache[n]=doc(f)
        return cache[n]
    for i in (chon if chon is not None else range(du,N,buoc)):
        o=f'{ra}/{i:04d}.webp'
        if os.path.exists(o) and chon is None: continue
        t=J['t0']+i/30; acc=np.zeros((1280,720,3),np.float32); n0=min(int((t-J['t0'])*K+10+1e-6),10+len(J['sh'])-4); mv=float(np.percentile(np.hypot(ld(n0)[1][::16,::16,2],ld(n0)[1][::16,::16,3]),92))*K/30*.5; q=int(min(15,max(3,mv/2.2)))|1; ss=np.linspace(-.17,.17,q)
        for e in ss:
            x=max(10.,(t+e/30*1.5-J['t0'])*K+10); n=int(x+1e-6); s=x-n; s=0 if s<1e-3 else s; A,VA,ZA=ld(n)
            if s==0: acc+=A; continue
            B,VB,ZB=ld(n+1); ds=(J['sh'][n+1-9]-J['sh'][n-9])*1280; FA=VA[...,2:4]*np.float32([-1,1])+np.float32([0,ds]); FB=VB[...,0:2]*np.float32([1,-1])-np.float32([0,ds]); noi(A,np.ascontiguousarray(FA),ZA,B,np.ascontiguousarray(FB),ZB,s,acc)
        I=acc/len(ss)*1.28
        b=cv2.resize(np.minimum(I,8),(360,640),interpolation=cv2.INTER_AREA); hi=np.maximum(b-.9,0); gl=sum(cv2.GaussianBlur(hi,(0,0),r)*w for r,w in ((3,.16),(9,.13),(26,.12)))+cv2.GaussianBlur(b,(0,0),40)*.05
        I=(I+cv2.resize(gl,(720,1280),interpolation=cv2.INTER_LINEAR))*vg; R=np.empty_like(I); mau(I,LUT,R); R=cv2.resize(R*255,(1080,1920),interpolation=cv2.INTER_LANCZOS4); R+=(R-cv2.GaussianBlur(R,(0,0),1.3))*.55
        gx,gy=(i*37)%64,(i*53)%64; R+=G[gy:gy+1920,gx:gx+1080]
        for j,l in enumerate(J['lab']):
            a=(t-l[2])/.38; r=1 if l[3]>=J['t1']-.02 else min(1,max(0,(l[3]-t)/.18)); 
            if a<=0 or r<=0: continue
            al=min(1,a*2.2)*r; k=1+(.22*math.exp(-5*a)*math.cos(8*a) if a<2 else 0)-(.35*math.exp(-9*a)); p,q=AP[1][i,j],AP[0][i,j]; y0=p[1]+(SP[j][2]/2 if q[1]>p[1] else -SP[j][2]/2)
            if math.hypot(q[0]-p[0],q[1]-y0)>26:
                ov=R.copy(); z=min(1,a*1.6); e=(q[0]+(p[0]-q[0])*z,q[1]+(y0-q[1])*z); cv2.line(ov,(int(q[0]*16),int(q[1]*16)),(int(e[0]*16),int(e[1]*16)),(255,214,130),3,cv2.LINE_AA,4); cv2.circle(ov,(int(q[0]*16),int(q[1]*16)),7*16,(255,232,180),-1,cv2.LINE_AA,4); R=R*(1-.9*al)+ov*.9*al
            dan(R,SP[j][0],p[0],p[1],al,k)
        cv2.imwrite(o,np.clip(R,0,255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,93])
if __name__=='__main__': chay(sys.argv[1],sys.argv[2],None,int(sys.argv[3]) if len(sys.argv)>3 else 1,int(sys.argv[4]) if len(sys.argv)>4 else 0)
