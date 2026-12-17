import sys; sys.path.insert(0,'/root/qh')
from anh import *; import cv2,numpy as np
D0='/root/vucut/buondon/s3d/t3d_bd_45eff60d/'; b0=cv2.imread('/root/qh/bd0.jpg')
def can(b):      # cân sáng các đợt chụp khác nhau trên vùng rừng
    f=b.astype(np.float32); h,w=f.shape[:2]; q=cv2.resize(f,(w//8,h//8),interpolation=cv2.INTER_AREA); L=q.mean(2); ru=((q[...,1]>q[...,2]*1.02)&(L<125)).astype(np.float32); B=lambda a,s:cv2.GaussianBlur(a,(0,0),s); lo=B(q*ru[...,None],9)/(B(ru,9)[...,None]+.02); tb=B(q*ru[...,None],110)/(B(ru,110)[...,None]+.02); g=np.clip((tb+4)/(lo+4),.6,1.7)**.85; k=np.clip(B(ru,3)*1.4-.2,0,1)[...,None]; g=1+(g-1)*k; return (f*cv2.resize(g,(w,h))).clip(0,255).astype(np.uint8)
b0=can(b0); cv2.imwrite('/root/qh/bd0c.jpg',b0,[1,93]); J=json.load(open(D0+'data.json'))['bd']; B=J['lop'][0]['b']; H,W=b0.shape[:2]
def ghep(x,z,R,Z,N,f,nen=None):      # ảnh nét cao khớp màu nền rộng, mép tan vào nền
    im=cv2.cvtColor(np.asarray(mieng(x,z,R,Z,'/tmp/tst/_.jpg',N)),cv2.COLOR_RGB2BGR).astype(np.float32); u=lambda a:(a-B[0])/(B[2]-B[0])*W; v=lambda a:(a-B[1])/(B[3]-B[1])*H
    M=np.float32([[ (u(x+R)-u(x-R))/N,0,u(x-R)],[0,(v(z+R)-v(z-R))/N,v(z-R)]]); ba=cv2.warpAffine(b0,M,(N,N),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP).astype(np.float32)
    if nen: n_,x_,z_,R_=nen; n_=cv2.imread(n_); k_=n_.shape[0]/(2*R_); ba=cv2.warpAffine(n_,np.float32([[2*R/N*k_,0,(x-R-x_+R_)*k_],[0,2*R/N*k_,(z-R-z_+R_)*k_]]),(N,N),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP).astype(np.float32)
    s=lambda a:cv2.resize(cv2.GaussianBlur(cv2.resize(a,(256,256),interpolation=cv2.INTER_AREA),(0,0),14),(N,N)); im=np.clip(im*np.clip((s(ba)+6)/(s(im)+6),.6,1.7),0,255)
    t=np.linspace(-1,1,N); d=np.maximum(np.abs(t)[None],np.abs(t)[:,None]); a=np.clip((.99-d)/.14,0,1)[...,None].astype(np.float32); a=a*a*(3-2*a); cv2.imwrite(f,(im*a+ba*(1-a)).clip(0,255).astype(np.uint8),[1,94])
TT=(1.8757,1.4354)
ghep(TT[0]+.12,TT[1]-.05,1.5,16,6000,'tt17.jpg'); ghep(TT[0]+.14,TT[1]-.02,.46,18,6000,'tt18.jpg',('tt17.jpg',TT[0]+.12,TT[1]-.05,1.5)); ghep(*J['ck'],1.2,16,4800,'ck16.jpg')
# mảng ảnh khác đợt chụp (xanh lơ) ngoài sông/hồ → trả về màu rừng xung quanh
S_=json.load(open('/root/vucut/buondon/s3d/t3d_mot_358f8706/data.json'))['song']
def sua(f,cx_,cz_,R,w):
    b=cv2.imread(f); N=b.shape[0]; g=b.astype(np.float32); k=np.zeros((N,N),np.uint8); q=lambda x,z:(int((x-cx_+R)/(2*R)*N),int((z-cz_+R)/(2*R)*N)); cv2.polylines(k,[np.array([q(x,z) for x,z in S_],np.int32)],False,1,int(w/(2*R)*N))
    a0,b0_=(Tn_[0]-.46+200*.92/1400,Tn_[1]-.46+10*.92/1400),(Tn_[0]-.46+1400*.92/1400,Tn_[1]-.46+295*.92/1400); d=((b0_[0]-a0[0]),(b0_[1]-a0[1])); cv2.line(k,q(*a0),q(b0_[0]+d[0],b0_[1]+d[1]),1,int(.06/(2*R)*N))
    m=((g[...,0]>g[...,2]+1)&(k==0)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); m=cv2.dilate(m,np.ones((9,9),np.uint8)); a=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)[...,None]; w_=(1-m)[...,None].astype(np.float32); sm=lambda q_:cv2.resize(cv2.GaussianBlur(cv2.resize(q_,(N//8,N//8),interpolation=cv2.INTER_AREA),(0,0),20),(N,N)); nen=sm(g*w_)/(sm(np.repeat(w_,3,2))+1e-3); L=g.mean(2,keepdims=True); r=np.clip(L/(sm(np.repeat(L,3,2))+1),.6,1.4); cv2.imwrite(f,(g*(1-a)+nen*r*a).clip(0,255).astype(np.uint8),[1,94]); print(f,m.mean())
Tn_=(TT[0]+.14,TT[1]-.02); sua('tt17.jpg',TT[0]+.12,TT[1]-.05,1.5,.13)
