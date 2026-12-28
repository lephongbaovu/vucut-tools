# Vùng quanh Era: ghép ảnh vệ tinh về hệ mặt bằng, tách nhà dân → khối nhà, tách cây → vị trí cây
import sys,cv2,numpy as np,json,math; sys.path[:0]=['/root/.vucut/tools','/root/era']
import vc as P; import xuat_era as X
B=430; Z=.30; N=int(2*B/Z)   # bán kính 430 m, 0.30 m/px
w0=P._wm(108.0600,12.7045,19); k=156543.03392*math.cos(math.radians(12.7045))/2**19; XY=lambda x,y:(X.O[0]+(x*math.cos(X.th)-y*math.sin(X.th))*X.n/X.S_, X.O[1]+(x*math.sin(X.th)+y*math.cos(X.th))*X.n/X.S_)
c=[XY(a,b) for a in(-B,B) for b in(-B,B)]; wx=[w0[0]+p[0]/k for p in c]; wy=[w0[1]-p[1]/k for p in c]; x0,y0,x1,y1=min(wx)-8,min(wy)-8,max(wx)+8,max(wy)+8
im=np.array(P._tiles(19,x0,y0,x1,y1).convert('RGB'))[...,::-1]; print(im.shape)
j,i=np.meshgrid(np.arange(N),np.arange(N)); x=-B+(j+.5)*Z; y=B-(i+.5)*Z; WX,WY=XY(x,y); mx=(w0[0]+WX/k-x0).astype(np.float32); my=(w0[1]-WY/k-y0).astype(np.float32); s=im.shape[1]/(x1-x0); T=cv2.remap(im,(mx*s).astype(np.float32),(my*s).astype(np.float32),cv2.INTER_CUBIC); cv2.imwrite('ve.jpg',T,[1,94])
# vùng dự án + Eco City
px=lambda q:((q[0]+B)/Z,(B-q[1])/Z); PX=lambda a,b:((a-900)*X.S_,-(b-470)*X.S_)
da=np.zeros((N,N),np.uint8); cv2.fillPoly(da,[np.int32([px(PX(*q)) for q in((478,152),(1010,150),(1100,150),(1322,560),(1322,700),(1190,700),(1010,745),(480,745))])],255)
K=json.load(open('/root/vucut/5duan/sodo/kh/kh.json')); ec=np.zeros((N,N),np.uint8); r=[]
for lo,la in K['eco']['ring']: w=P._wm(lo,la,19); r.append(px(X.ve_mb((w[0]-w0[0])*k,-(w[1]-w0[1])*k)))
cv2.fillPoly(ec,[np.int32(np.clip(r,-9e3,9e3))],255); print('eco phu %.2f'%(ec>0).mean())
H=cv2.cvtColor(T,cv2.COLOR_BGR2HSV); L=cv2.cvtColor(T,cv2.COLOR_BGR2LAB).astype(int); xanh=((L[...,1]<124)&(H[...,2]<150))|((H[...,2]<62)&(L[...,1]<128)); xanh=cv2.morphologyEx(xanh.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
# nhà: phân mảnh màu phẳng
from skimage.segmentation import felzenszwalb
lb=felzenszwalb(cv2.bilateralFilter(T,9,26,7)[...,::-1],scale=170,sigma=.7,min_size=230); n=lb.max()+1; A=np.bincount(lb.ravel(),minlength=n); La=np.bincount(lb.ravel(),L[...,0].ravel(),minlength=n)/A; Aa=np.bincount(lb.ravel(),L[...,1].ravel(),minlength=n)/A; Ab=np.bincount(lb.ravel(),L[...,2].ravel(),minlength=n)/A
from scipy.ndimage import find_objects
xau=np.zeros(n,bool)
for l,sl in enumerate(find_objects(lb+1)):
    a=A[l]*Z*Z; dai=max(sl[0].stop-sl[0].start,sl[1].stop-sl[1].start)*Z; tt=abs(Aa[l]-128)<5.5 and abs(Ab[l]-129)<8
    xau[l]=(tt and La[l]<172 and (a>900 or (dai>32 and a/(dai*dai)<.33))) or (Aa[l]>131 and Ab[l]>138 and La[l]<152 and a>330) or (Aa[l]<122 and a>120) or La[l]<70
duong=xau[lb]|(da>0)|(ec>0)|(xanh>0); nha=[]; ph=np.zeros((N,N),np.uint8); G0=np.random.default_rng(9); goc=math.radians(-61.)
def luoi_nha(goc,vung,wmin,wmax,sau):
    ca,sa=math.cos(goc),math.sin(goc); v=-620.
    while v<620:
        d=G0.uniform(*sau); u=-620.
        while u<620:
            w=G0.uniform(wmin,wmax); cx,cy=(u+w/2)*ca-(v+d/2)*sa,(u+w/2)*sa+(v+d/2)*ca; u+=w+.25
            if not vung(cx,cy) or max(abs(cx),abs(cy))>B-12: continue
            P=[(cx+a*ca-b*sa,cy+a*sa+b*ca) for a,b in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]; q=np.int32([((a+B)/Z,(B-b)/Z) for a,b in P]); x_,y_=np.maximum(q.min(0),0); X_,Y_=q.max(0)+1; m=np.zeros((Y_-y_,X_-x_),np.uint8); cv2.fillPoly(m,[q-[x_,y_]],1); xz=duong[y_:Y_,x_:X_][m>0]
            if len(xz)==0 or xz.mean()>.24 or ph[y_:Y_,x_:X_][m>0].mean()>.05: continue
            mau=np.median(T[y_:Y_,x_:X_][m>0],0)[::-1]; cv2.fillPoly(ph,[q],1); nha.append([cx,cy,w,d,goc,*mau])
        v+=d+G0.choice([.3,.3,2.2])
nct=lambda x,y: y>(-(x-20)*1.9-160) and not(x<95 and y<-120)
luoi_nha(goc,lambda x,y:nct(x,y) and y>-150,5,8.5,(9,15)); luoi_nha(0.,lambda x,y:y<-255,5.5,9,(9,14))
# cây
cay=[]; dt=cv2.distanceTransform(((xanh>0)&(da==0)&(ec==0)&(ph==0)).astype(np.uint8),2,5); R=np.random.default_rng(3); luoi={}
for _ in range(60000):
    a,b=R.integers(8,N-8,2)
    if dt[a,b]<3: continue
    r_=min(5.2,max(2.0,dt[a,b]*Z*R.uniform(.7,1.2)+1.4)); x_,y_=-B+b*Z,B-a*Z; g=(int(x_//5),int(y_//5)); ok=True
    for u in(-1,0,1):
        for v in(-1,0,1):
            for p in luoi.get((g[0]+u,g[1]+v),()): ok&=(p[0]-x_)**2+(p[1]-y_)**2>(.62*(p[2]+r_))**2
    if ok: cay.append((round(x_,1),round(y_,1),round(r_,1))); luoi.setdefault(g,[]).append(cay[-1])
    if len(cay)>5200: break
json.dump({'nha':nha,'cay':cay,'B':B},open('quanh.json','w'),default=float); print('nha',len(nha),'cay',len(cay))
rr=np.hypot(x,y); al=np.clip((B-6-rr)/70,0,1); al*=1-cv2.GaussianBlur(cv2.dilate(ec,np.ones((9,9),np.uint8)),(0,0),7)/255.; Tm=T.astype(np.float32); G=((xanh>0)*1.).astype(np.float32); G=cv2.GaussianBlur(G,(0,0),4)[...,None]; Tm=Tm*(1-G*.55)+np.float32([52,92,78])*G*.55; hs=np.clip(Tm*1.02,0,255).astype(np.uint8); cv2.imwrite('ve.png',np.dstack([hs,(al*255).astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,6])
o=T.copy(); o[ph>0]=o[ph>0]//2+np.uint8([0,0,110]); o[(duong&(da==0))]=o[(duong&(da==0))]//2+np.uint8([60,0,0]); cv2.polylines(o,[np.int32(np.clip(r,-9e3,9e3))],True,(255,0,255),4); o[da>0]=o[da>0]//2+60; cv2.imwrite('/tmp/e/ve.jpg',cv2.resize(o,(1400,1400),interpolation=cv2.INTER_AREA))
