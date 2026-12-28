import cv2,numpy as np,json,math
from toado import a,b,c,d
im=cv2.imread('/mnt/user-data/uploads/gửi thông tin Eracity/TMB HOA GIÓ.jpg'); Z=5  # 5 px ảnh / px1500
x0,y0,x1,y1=470,140,1330,830; k=im.shape[1]/1500; t=cv2.resize(im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)],((x1-x0)*Z,(y1-y0)*Z),interpolation=cv2.INTER_AREA)
P=lambda x,y:(int((x-x0)*Z),int((y-y0)*Z)); C=lambda x,y:P(770+x/3.1915,190+y/3.1915)
H=cv2.cvtColor(t,cv2.COLOR_BGR2HSV)
# --- xoá huy hiệu số và chữ in trên mặt bằng
m=np.zeros(t.shape[:2],np.uint8)
for q,r in((C(434,702),18.5),(C(196,877),18.5),(C(283,1136),18.5),(C(1218,937),18.5),(C(104,1633),18.5)): cv2.circle(m,q,int(r*Z),255,-1)
S=np.zeros_like(m)
for bb in((720,184,928,211),(612,319,694,340),(612,435,690,456),(612,552,690,570),(612,665,690,684)): S[P(*bb[:2])[1]:P(*bb[2:])[1],P(*bb[:2])[0]:P(*bb[2:])[0]]=1
pg=np.array([P(1088,300),P(1108,288),P(1190,440),P(1172,455)],np.int32); q=np.zeros_like(m); cv2.fillPoly(q,[pg],1); S|=q
chu=((H[...,2]>205)&(H[...,1]<40)&(S>0)).astype(np.uint8)*255; m|=cv2.dilate(chu,np.ones((39,39),np.uint8))
s=cv2.resize(t,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); ms=cv2.resize(m,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_NEAREST); f=cv2.resize(cv2.inpaint(s,ms,5,cv2.INPAINT_TELEA),(t.shape[1],t.shape[0]),interpolation=cv2.INTER_CUBIC); w=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),2)[...,None]/255.
g=(t*(1-w)+f*w).astype(np.uint8); co=((H[...,0]>25)&(H[...,0]<60)&(H[...,1]>60)).astype(np.float32); vung=np.ones(t.shape[:2],np.float32); tr=np.array([P(*q) for q in((500,205),(1000,205),(1120,420),(1185,540),(1160,560),(850,740),(500,740))],np.int32); cv2.fillPoly(vung,[tr],0); hs=cv2.GaussianBlur(co*vung,(0,0),6)[...,None]*.18+1; g=np.clip(g*hs,0,255).astype(np.uint8)
np.save('co.npy',(cv2.resize(co*vung,(860,690),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)); np.save('cotrong.npy',(cv2.resize(co*(1-vung),(860,690),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
dg=np.zeros(t.shape[:2],np.uint8); n_=int(16*Z); dg[n_:-n_,n_:-n_]=255; al=cv2.GaussianBlur(dg,(0,0),5*Z); g=np.dstack([g,al]); cv2.imwrite('nen.png',g[...,:4],[cv2.IMWRITE_PNG_COMPRESSION,6]); g=g[...,:3].copy(); # --- dò cây: tán xanh sẫm có vân
gr=(((H[...,0]>28)&(H[...,0]<62)&(H[...,1]>70)&(H[...,2]<175))|((H[...,0]>8)&(H[...,0]<26)&(H[...,1]>130)&(H[...,2]>110))|((H[...,0]>150)&(H[...,0]<172)&(H[...,1]>50))).astype(np.uint8)
G=cv2.cvtColor(t,cv2.COLOR_BGR2GRAY).astype(np.float32); sd=np.sqrt(np.maximum(cv2.blur(G*G,(15,15))-cv2.blur(G,(15,15))**2,0)); van=((sd>13)&(gr>0)).astype(np.uint8); van=cv2.morphologyEx(cv2.morphologyEx(van,cv2.MORPH_CLOSE,np.ones((17,17),np.uint8)),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(25,25)))
dt=cv2.distanceTransform(van,2,5); ds=cv2.GaussianBlur(dt,(0,0),6); pk=(ds==cv2.dilate(ds,cv2.getStructuringElement(2,(61,61))))&(dt>17); ys,xs=np.nonzero(pk); cay=[]
for x,y in zip(xs,ys):
    r=dt[y,x]/Z; hh=H[max(0,y-20):y+20,max(0,x-20):x+20].reshape(-1,3); hm=np.median(hh[:,0]); cay.append((round(x/Z+x0,1),round(y/Z+y0,1),round(float(r),2),'hong' if hm>140 else 'vang' if hm<27 else 'xanh'))
json.dump(cay,open('cay.json','w'))
mc=np.zeros(t.shape[:2],np.uint8)
for x,y,r,l in cay:
    if 495<x<1290 and 150<y<720 and r<14: cv2.circle(mc,P(x+1.0,y+1.0),int((r*1.32+1.2)*Z),255,-1)
G0=cv2.imread('nen.png',-1); B=G0[...,:3]; s_=cv2.resize(B,None,fx=.2,fy=.2,interpolation=cv2.INTER_AREA); ms=cv2.resize(mc,(s_.shape[1],s_.shape[0]),interpolation=cv2.INTER_NEAREST); f=cv2.resize(cv2.inpaint(s_,ms,4,cv2.INPAINT_TELEA),(B.shape[1],B.shape[0]),interpolation=cv2.INTER_CUBIC); nh=cv2.GaussianBlur(np.random.default_rng(1).normal(0,16,B.shape[:2]).astype(np.float32),(0,0),1.2)[...,None]; w=cv2.GaussianBlur(mc,(0,0),4)[...,None]/255.
B=np.clip(B*(1-w)+(f+nh)*w,0,255).astype(np.uint8); hs=cv2.cvtColor(B,cv2.COLOR_BGR2HSV).astype(np.float32); la=((hs[...,0]>25)&(hs[...,0]<60)); hs[...,1]=np.where(la,hs[...,1]*.78,hs[...,1]); B=cv2.cvtColor(hs.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR); dg=np.zeros(t.shape[:2],np.uint8); cv2.fillPoly(dg,[np.array([P(*q) for q in((488,158),(1010,156),(1098,158),(1300,540),(1300,690),(1190,705),(1010,735),(488,735))],np.int32)],255); al=cv2.GaussianBlur(cv2.erode(dg,np.ones((31,31),np.uint8)),(0,0),2.2*Z)
cv2.imwrite('nen.png',np.dstack([B,al]),[cv2.IMWRITE_PNG_COMPRESSION,6]); o=g.copy()
for x,y,r,l in cay: cv2.circle(o,P(x,y),int(r*Z),{'hong':(255,0,255),'vang':(0,200,255),'xanh':(0,0,255)}[l],4)
import sys; print(len(cay)); cv2.imwrite('/tmp/e/nen.jpg',cv2.resize(o,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA))
