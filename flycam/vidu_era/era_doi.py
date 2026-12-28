import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'; import cv2,numpy as np
def tone(x): x=x*1.02; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)*255
def doi(src,dst):
    e=cv2.imread(src,-1)
    if e is None: return False
    e=np.nan_to_num(e.astype(np.float32)); A=np.clip(e[...,3],0,1); x=np.maximum(e[...,:3],0)/np.maximum(A,1e-3)[...,None]; L=x@np.float32([.07,.72,.21]); x=L[...,None]+(x-L[...,None])*.86; c=tone(np.maximum(x,0)); q=np.dstack([c,A*255]).clip(0,255).astype(np.uint8)
    if q.shape[:2]!=(1920,1080) and dst.find('/khung/')>0: q=cv2.resize(q,(1080,1920),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(dst+'.tmp.png',q,[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(dst+'.tmp.png',dst); return True
