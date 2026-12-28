# Bỏ ghế xe còn dính sau vai: lan từ nền vào qua các điểm KHÔNG phải da/áo (dưới tai, trên vai); lấp vô lăng bị thủng
import cv2,numpy as np,glob,os,sys
S=2; k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def lam(i,W0=None):
    a=i[...,3]; Hh,Ww=a.shape; b=cv2.GaussianBlur(i[...,:3],(0,0),1.5); H=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(int); h,s,v=H[...,0],H[...,1],H[...,2]
    da=((h>=4)&(h<24)&(v>104)&(s>45)).astype(np.uint8); da=cv2.morphologyEx(da,cv2.MORPH_OPEN,k(11)); n,lb,st,_=cv2.connectedComponentsWithStats(da); 
    if n>1: da=(lb==1+st[1:,4].argmax()).astype(np.uint8)
    ao=((v>112)&(s<80)).astype(np.uint8); ao=cv2.morphologyEx(cv2.morphologyEx(ao,cv2.MORPH_CLOSE,k(7)),cv2.MORPH_OPEN,k(9))
    gh=((da|ao)==0)&(a>0); z=np.zeros_like(gh); 
    ys,xs=[],[]
    for y in range(800,905,3):
        r=np.flatnonzero(da[y,300:560]); 
        if len(r): ys.append(y); xs.append(300+r[0])
    ys,xs=np.array(ys),np.array(xs)
    if len(ys)>8:
        for _ in range(3): p=np.polyfit(ys,xs,1); e=abs(np.polyval(p,ys)-xs); q=e<=max(6,np.percentile(e,75)); ys,xs=ys[q],xs[q]
    else: p=[.45,-10]
    for y in range(770,1090): z[y,100:max(101,min(470,int(np.polyval(p,min(y,915)))+3))]=1
    gh&=z
    z2=np.zeros_like(gh); z2[1500:,:330]=1; toi=cv2.GaussianBlur(cv2.morphologyEx(((v<62)&(da==0)).astype(np.uint8)*255,cv2.MORPH_OPEN,k(21)),(0,0),9)>120; toi&=z2
    free=((a<90)&(np.arange(Hh)[:,None]<1100)&(np.arange(Ww)[None]<600))|gh|toi
    n,lb,st,_=cv2.connectedComponentsWithStats(free.astype(np.uint8),connectivity=4); g=np.zeros_like(a); ng=lb[300,40]
    g[(lb==ng)&gh]=255
    for l in np.unique(lb[1500:,0]):
        if l: g[(lb==l)&toi]=255
    g=cv2.morphologyEx(g,cv2.MORPH_OPEN,k(5)); g=cv2.dilate(g,k(7)); return g
def vo(a):   # vô lăng đặc
    q=a.copy(); r=q[860:,560:]; m=cv2.morphologyEx((r>40).astype(np.uint8)*255,cv2.MORPH_CLOSE,k(61)); m=cv2.GaussianBlur(cv2.erode(m,k(13)),(0,0),5); q[860:,560:]=np.maximum(r,m); return q
for d in sys.argv[2:]:
    fs=sorted(glob.glob(f'{d}/*.png')); G=[]
    ra=d.replace(sys.argv[1],'/root/vucut/5duan/noi')
    im=[cv2.imread(f,-1) for f in fs[:0]]
    for f in fs: G.append(lam(cv2.imread(f,-1)))
    for n,f in enumerate(fs):
        i=cv2.imread(f,-1); g=np.median(np.stack(G[max(0,n-1):n+2]),0).astype(np.uint8) if 0<n<len(fs)-1 else G[n]
        a=vo(i[...,3]).astype(np.float32)*(1-cv2.GaussianBlur(g,(0,0),1.6).astype(np.float32)/255); a=a.clip(0,255).astype(np.uint8)
        nn,lb,st,_=cv2.connectedComponentsWithStats((a>24).astype(np.uint8)); dao=np.isin(lb,[q for q in range(1,nn) if st[q,4]<6000 and st[q,0]<520]); a[cv2.dilate(dao.astype(np.uint8),k(7))>0]=0; i[...,3]=a; cv2.imwrite(os.path.join(ra,os.path.basename(f)),i,[cv2.IMWRITE_PNG_COMPRESSION,1])
    print(d,len(fs),flush=True)
