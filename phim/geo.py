# khớp ranh đỏ trong PDF (mở rộng đô thị BMT) với ranh thật các phường → phép biến đổi PDF→lon/lat
import json,sys,numpy as np; sys.path.insert(0,'/root/.vucut/tools'); import vc as P
from shapely.geometry import Polygon; from shapely.ops import unary_union
from scipy.optimize import least_squares; from scipy.spatial import cKDTree
J=json.load(open('/root/w3/pdf.json')); R=np.array(J['60_40']['p'] if 0 else J['57_209']['p'])
D=P._dtinh(); ten=['Buôn Ma Thuột','Tân An','Tân Lập','Thành Nhất','Ea Kao','Hòa Phú']
pl=[]
for t in ten:
    k=P._pick(D,t); r=max(D[k]['r'],key=len); print(k,D[k].get('full'),len(r)); pl.append(Polygon([P._wm(*p,14) for p in r]).buffer(1))
U=unary_union(pl); U=max(U.geoms,key=lambda g:g.area) if hasattr(U,'geoms') else U
def deu(p,n):
    p=np.array(p); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,d[-1],n); return np.c_[np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1])]
A=deu(R,3000); B=deu(U.exterior.coords,9000); T=cKDTree(B)
s0=(B.max(0)-B.min(0))/(A.max(0)-A.min(0)); print('ty le x,y',s0); x0=[s0[0],0,0,s0[1],*(B.min(0)-A.min(0)*s0)]
f=lambda q:A@np.array([[q[0],q[2]],[q[1],q[3]]])+q[4:]
for it in range(60):
    d,i=T.query(f(x0)); w=d<max(3,np.percentile(d,90)); M=np.c_[A[w],np.ones(w.sum())]; s,*_=np.linalg.lstsq(M,B[i[w]],rcond=None); x0=[s[0,0],s[1,0],s[0,1],s[1,1],s[2,0],s[2,1]]
d,_=T.query(f(x0)); m=156543.03392*np.cos(np.radians(12.67))/2**14; print('sai so (m): tb %.0f  p90 %.0f max %.0f'%(d.mean()*m,np.percentile(d,90)*m,d.max()*m),x0); json.dump(list(map(float,x0)),open('/root/w3/geo.json','w'))
