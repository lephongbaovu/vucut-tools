import sys,math,json,cv2,numpy as np; sys.path.insert(0,'/root/.vucut/tools'); import vc as P
G=(108.10,12.68)   # gốc mét chung
K=lambda z:156543.03392*math.cos(math.radians(G[1]))/2**z
def xy(lo,la): a=P._wm(lo,la,18); g=P._wm(*G,18); return (a[0]-g[0])*K(18),-(a[1]-g[1])*K(18)
def ll(x,y):
    g=P._wm(*G,18); q=2**18*256; wx=g[0]+x/K(18); wy=g[1]-y/K(18); return wx/q*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*wy/q))))
def anh(cx,cy,R,z,N):   # ảnh vuông N px, tâm (cx,cy) mét, nửa cạnh R mét
    g=P._wm(*G,z); k=K(z); x0,x1=g[0]+(cx-R)/k-2,g[0]+(cx+R)/k+2; y0,y1=g[1]-(cy+R)/k-2,g[1]-(cy-R)/k+2
    im=np.array(P._tiles(z,x0,y0,x1,y1).convert('RGB'))[...,::-1]; s=im.shape[1]/(x1-x0)
    j,i=np.meshgrid(np.arange(N),np.arange(N)); X=cx-R+(j+.5)*2*R/N; Y=cy+R-(i+.5)*2*R/N
    return cv2.remap(im,((g[0]+X/k-x0)*s).astype(np.float32),((g[1]-Y/k-y0)*s).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
def luoi(im,cx,cy,R,b):
    N=im.shape[0]
    for v in np.arange(math.ceil((cx-R)/b)*b,cx+R,b): p=int((v-cx+R)/2/R*N); cv2.line(im,(p,0),(p,N),(255,255,255),1); cv2.putText(im,f'{v:.0f}',(p+2,12),0,.42,(0,255,255),1)
    for v in np.arange(math.ceil((cy-R)/b)*b,cy+R,b): p=int((cy+R-v)/2/R*N); cv2.line(im,(0,p),(N,p),(255,255,255),1); cv2.putText(im,f'{v:.0f}',(2,p-3),0,.42,(0,255,255),1)
    return im
