import sys; sys.path.insert(0,'/root/phim'); import hau; from hau import *
FD='/root/.vucut/repo/engine/assets/fonts/BeVietnamPro-ExtraBold.ttf'; fo=lambda s:ImageFont.truetype(FD,s)
MAU={'dam':(196,24,24),'tims':(132,20,118),'lam':(38,62,176),'cams':(214,104,24)}; VC=[(226,74,38),(236,158,26),(32,150,62),(34,120,206)]
def nhan(t,k):
    s=3
    if k in MAU:
        f=fo(31*s); w=int(f.getlength(t))+48*s; h=62*s; im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),13*s,(255,255,255,255)); d.rounded_rectangle((3.5*s,3.5*s,w-1-3.5*s,h-1-3.5*s),10*s,MAU[k]+(255,)); d.text((w/2,h/2),t,(255,255,255,255),f,'mm')
    elif k.startswith('so'):
        h=w=84*s; im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); c=VC[int(k[2])-1]; d.ellipse((0,0,w-1,h-1),c+(255,)); d.ellipse((8*s,8*s,w-1-8*s,h-1-8*s),(255,255,255,255)); d.text((w/2,h/2),t,c+(255,),fo(46*s),'mm')
    elif k=='cham':
        h=w=40*s; im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); d.ellipse((0,0,w-1,h-1),(255,255,255,255)); d.ellipse((6*s,6*s,w-1-6*s,h-1-6*s),(255,150,20,255))
    else: return bien(t,k)
    im=im.resize((w//s,h//s),Image.LANCZOS); P=26; b=Image.new('RGBA',(im.width+2*P,im.height+2*P)); sh=Image.new('L',b.size,0); sh.paste(im.getchannel('A').point(lambda v:int(v*.55)),(P,P+6)); b.putalpha(sh.filter(ImageFilter.GaussianBlur(9))); b.alpha_composite(im,(P,P)); return np.asarray(b).astype(np.float32),im.width,im.height
def xep(J):
    L=J['lab']; n=len(J['fr']); m=len(L)
    if not m: return [],None
    S=[nhan(l[0],l[1]) for l in L]; A=np.array([[[min(max(p[0],-3),4),min(max(p[1],-3),4)] for p in q] for q in J['fr']])*[1080,1920]; P=A.copy(); pin=[l[1]=='cham' or l[1].startswith('so') for l in L]
    for j in range(m):
        if not pin[j]: P[:,j,1]-=112
    for i in range(n):
        t=J['t0']+i/30; on=[j for j in range(m) if L[j][2]-.4<t<L[j][3]+.2 and L[j][1]!='cham']
        for _ in range(70):
            for a in on:
                for b in on:
                    if a>=b or (pin[a] and pin[b]): continue
                    d=P[i,a]-P[i,b]; ox=(S[a][1]+S[b][1])/2+18-abs(d[0]); oy=(S[a][2]+S[b][2])/2+16-abs(d[1])
                    if ox>0 and oy>0:
                        s=1 if A[i,a,1]>=A[i,b,1] else -1
                        if pin[a]: P[i,b,1]-=s*oy*.5
                        elif pin[b]: P[i,a,1]+=s*oy*.5
                        else: P[i,a,1]+=s*oy*.28; P[i,b,1]-=s*oy*.28
            for a in on:
                if not pin[a]: w=S[a][1]/2; P[i,a,0]=min(max(P[i,a,0],58+w),1022-w); P[i,a,1]=min(max(P[i,a,1],410),1080)
    for j in range(m):
        if pin[j]: continue
        a,b=max(0,int((L[j][2]-J['t0'])*30)),min(n,int((L[j][3]-J['t0'])*30)+6); P[:a,j]=P[min(a,n-1),j]; P[b:,j]=P[max(b-1,0),j]
        for c in range(2): P[:,j,c]=cv2.GaussianBlur(np.pad(P[:,j,c],20,mode='edge').astype(np.float32).reshape(-1,1),(1,31),5).ravel()[20:-20]
    return S,(A,P)
def eo(x): x=min(1,max(0,x)); return 1-(1-x)**4
def tieude(R,t,H):       # khối tiêu đề kiểu bản vẽ quy hoạch
    for (a,b,nho,to,kieu) in H:
        if not a-.02<t<b: continue
        p=eo((t-a)/.5); q=1-eo((t-(b-.22))/.22) if b<HETCANH-.02 else 1; al=min(1,(t-a)/.18+.0)*q; big=kieu=='to'
        txt=to
        if to.startswith('#'): v,dv=to[1:].split(' '); k=eo((t-a-.15)/1.5)**.6; n=int(round(int(v)*min(1,k))); txt=f'{n:,}'.replace(',','.')+' '+dv
        s=118 if big else (96 if to.startswith('#') or 'km²' in to else 60); f=fo(s)
        while f.getlength(txt)>(800 if big else 780): s-=2; f=fo(s)
        W,H_=1080,460; im=Image.new('RGBA',(W,H_)); d=ImageDraw.Draw(im); x=92-int(46*(1-p)); y=226; d.rectangle((62,y+6,70,y+6+int((46+s*1.12+(14 if big else 0))*p)),fill=(255,190,70,255)); sh=Image.new('RGBA',(W,H_)); ds=ImageDraw.Draw(sh)
        for dr,c in ((ds,(0,0,0,235)),(d,None)): dr.text((x,y),nho,c or (255,206,112,255),fo(30)); dr.text((x-2,y+38+(14 if big else 0)),txt,c or (255,255,255,255),f)
        sh=sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(sh); sh.alpha_composite(im); A=np.asarray(sh).astype(np.float32); m=A[...,3:]/255*al; R[:H_]=R[:H_]*(1-m)+A[...,:3]*m
SUONG=np.float32([.10,.13,.26] if os.environ.get('MOOD')=='toi' else [.60,.60,.66])
GRAD=(np.clip(1-np.arange(470)/470,0,1)**1.25*.60)[:,None,None].astype(np.float32)
def kim(R,al=.9):       # kim chỉ Bắc
    return
def chay(T,ra,chon=None,buoc=1,du=0):
    global HETCANH
    D=f'/root/qh2/ra/{T}/'; J=json.load(open(D+'nhan.json')); K=J['K']; N=len(J['fr']); HETCANH=J['t1']; os.makedirs(ra,exist_ok=True); SP,AP=xep(J); cache={}; G=np.random.default_rng(1).normal(0,1.2,(1984,1144,1)).astype(np.float32); co=[]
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
        t=J['t0']+i/30; n0=min(int((t-J['t0'])*K+10+1e-6),10+len(J['sh'])-4); V=ld(n0)[1]; mv=float(np.percentile(np.hypot(V[::16,::16,2],V[::16,::16,3]),92))*K/30*.5; ss=np.linspace(-.12,.12,int(min(17,max(3,mv/2.2)))|1); ss=np.zeros(1) if os.environ.get('TINH') else ss; acc=np.zeros((1280,720,3),np.float32)
        for e in ss:
            x=max(10.,(t+e/30*1.5-J['t0'])*K+10); n=int(x+1e-6); s=x-n; s=0 if s<1e-3 else s; A,VA,ZA=ld(n)
            if s==0: acc+=A; continue
            B,VB,ZB=ld(n+1); ds=(J['sh'][n+1-9]-J['sh'][n-9])*1280; FA=VA[...,2:4]*np.float32([-1,1])+np.float32([0,ds]); FB=VB[...,0:2]*np.float32([1,-1])-np.float32([0,ds]); noi(A,np.ascontiguousarray(FA),ZA,B,np.ascontiguousarray(FB),ZB,s,acc)
        I=acc/len(ss)*1.38; d=J['d'][i]; Z=cv2.GaussianBlur(ld(n0)[2].reshape(1280,720),(0,0),.8)[...,None]; H=max(3.2*min(1,d/.06)**.3,3.6*d); f=1-np.exp(-np.maximum(Z-d*1.15,0)/H); I=I*(1-f)+SUONG*f*.82
        b=cv2.resize(np.minimum(I,8),(360,640),interpolation=cv2.INTER_AREA); hi=np.maximum(b-.95,0); gl=sum(cv2.GaussianBlur(hi,(0,0),r)*w for r,w in ((3,.12),(10,.10))); I=np.ascontiguousarray((I+cv2.resize(gl,(720,1280))).astype(np.float32)); R=np.empty_like(I); mau(I,LUT,R); R=cv2.resize(R*255,(1080,1920),interpolation=cv2.INTER_LANCZOS4); R+=(R-cv2.GaussianBlur(R,(0,0),1.3))*.6; g=R.mean(2,keepdims=True); R=g+(R-g)*1.08
        gx,gy=(i*37)%64,(i*53)%64; R+=G[gy:gy+1920,gx:gx+1080]
        if J['hud']: R[:470]=R[:470]*(1-GRAD)+np.float32([6,16,28])*GRAD
        for pas in (0,1):
            for j,l in enumerate(J['lab']):
                if (l[1]=='cham')!=(pas==0): continue
                a=(t-l[2])/.38; r=1 if l[3]>=J['t1']-.02 else min(1,max(0,(l[3]-t)/.18)); p,q=AP[1][i,j],AP[0][i,j]
                if a<=0 or r<=0 or not(-30<q[0]<1110 and 60<q[1]<1900) or J['fr'][i][j][2]<0: continue
                al=min(1,a*2.2)*r; k=1+(.20*math.exp(-5*a)*math.cos(8*a) if a<2 else 0)-.35*math.exp(-9*a)
                if l[1]=='cham' or l[1].startswith('so'):
                    e=((t-l[2])*.9)%1; ov=R.copy(); cv2.circle(ov,(int(q[0]*16),int(q[1]*16)),int((20+(52 if l[1]=='cham' else 70)*e)*16),(255,196,90) if l[1]=='cham' else (255,255,255),4,cv2.LINE_AA,4); R=R*(1-al*(1-e)*.8)+ov*(al*(1-e)*.8); dan(R,SP[j][0],q[0],q[1],al,k); continue
                y0=p[1]+(SP[j][2]/2 if q[1]>p[1] else -SP[j][2]/2)
                if math.hypot(q[0]-p[0],q[1]-y0)>24: ov=R.copy(); z=min(1,a*1.6); e=(q[0]+(p[0]-q[0])*z,q[1]+(y0-q[1])*z); cv2.line(ov,(int(q[0]*16),int(q[1]*16)),(int(e[0]*16),int(e[1]*16)),(255,255,255),3,cv2.LINE_AA,4); cv2.circle(ov,(int(q[0]*16),int(q[1]*16)),8*16,(255,255,255),-1,cv2.LINE_AA,4); cv2.circle(ov,(int(q[0]*16),int(q[1]*16)),5*16,(200,30,30),-1,cv2.LINE_AA,4); R=R*(1-.95*al)+ov*.95*al
                dan(R,SP[j][0],p[0],p[1],al,k)
        tieude(R,t,J['hud']); cv2.imwrite(o,np.clip(R,0,255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,93])
if __name__=='__main__':
    if sys.argv[1]=='xem': chay(sys.argv[2],'/tmp/tst/h',[int(x) for x in sys.argv[3].split(',')])
    else: chay(sys.argv[1],sys.argv[2],None,int(sys.argv[3]),int(sys.argv[4]))
