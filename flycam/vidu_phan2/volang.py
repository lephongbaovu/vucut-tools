# giữ trọn vô lăng ở lớp tách nền (lúc còn lúc mất → luôn có), dò lệch từng khung
import cv2,numpy as np,glob,os
D='/root/vucut/phan2/'; c=cv2.VideoCapture(D+'cut/cut.mp4'); V={}
def src(i):
    c.set(1,i); ok,f=c.read(); return f
R0=src(int(126*30)); P=np.float32([(585,85),(500,170),(440,232),(380,320),(320,400),(270,480),(225,560),(185,640),(150,720),(125,800),(100,880),(88,940),(80,1000),(80,1075)])+[500,850]; P=np.vstack([P,[[1085,1925],[1085,930]]]).astype(np.float32)
g=lambda f: cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[1250:1900,640:1000],(0,0),2).astype(np.float32); w=cv2.createHanningWindow((360,650),cv2.CV_32F)
for d in sorted(glob.glob(D+'noi/*')):
    a=float(os.path.basename(d).split('_')[0]); i0=int(round(a*30)); fs=sorted(glob.glob(d+'/*.png')); c.set(1,i0); S=[]
    for k,f in enumerate(fs):
        ok,s=c.read(); 
        if not ok: s=last
        last=s; im=cv2.imread(f,-1); al=im[...,3].astype(np.float32)/255
        if k==0: q=al>.95; q[900:]=0; print(d,'lệch màu',np.abs(im[...,:3][q].astype(int)-s[q]).mean())
        (dx,dy),r=cv2.phaseCorrelate(g(R0),g(s),w); S.append((dx,dy))
        m=np.zeros((1920,1080),np.uint8); cv2.fillPoly(m,[np.round((P+[dx-2,dy])*16).astype(np.int32)],255,cv2.LINE_AA,4); m=cv2.GaussianBlur(m,(0,0),1.2).astype(np.float32)/255
        A=np.maximum(al,m); C=im[...,:3]*(1-m[...,None])+s*m[...,None]
        cv2.imwrite(f,np.dstack([C,A*255]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,3])
    S=np.array(S); print(len(fs),S.min(0).round(1),S.max(0).round(1))
