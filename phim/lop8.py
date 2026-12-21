from ve import *
c=(108.1262,12.6292); n=8; s=Canh(); s.nap('/root/w3/d',True); R,m0=s.L[n]; TN,HN=LOP[n][2:]; m=tuple(s.xy(c))
def o(z,R,m): k=2**(14-z); x,y=(m[0]/s.mpp+s.w0[0])/k,(-m[1]/s.mpp+s.w0[1])/k; h=R/s.mpp/k; return x-h,y-h,x+h,y+h
z=min(19,int(math.ceil(14+math.log2(TN/(2*R/s.mpp))-.35))); a=cv2.resize(np.asarray(P._tiles(z,*o(z,R,m)).convert('RGB')),(TN,TN),interpolation=cv2.INTER_AREA); print(z,a.mean())
R_,m_=s.L[2]; A=np.fromfile('/root/w3/d/t2.bin',np.uint8).reshape(LOP[2][2],-1,3); f=A.shape[0]/(2*R_); w=2*R*f; nh=cv2.getRectSubPix(A,(int(w),)*2,((m[0]-m_[0]+R_)*f,(m_[1]-m[1]+R_)*f)); mo=lambda q:cv2.GaussianBlur(cv2.resize(q,(256,256),interpolation=cv2.INTER_AREA),(0,0),10).astype(np.float32)
g=np.clip((mo(nh)+8)/(mo(a)+8),.5,2.)
for y in range(0,TN,512): gg=cv2.warpAffine(g,np.float32([[TN/256,0,0],[0,TN/256,-y]]),(TN,512),borderMode=cv2.BORDER_REPLICATE); a[y:y+512]=np.clip(a[y:y+512]*gg,0,255).astype(np.uint8)
a.tofile('/root/w3/d/t8.bin')
x=(np.arange(HN)+.5)/HN*2*R-R+m[0]; y=R-(np.arange(HN)+.5)/HN*2*R+m[1]; X,Y=np.meshgrid(x,y); L_=s.L; s.L=L_[:8]; e=s.cao(X,Y).astype(np.float32); s.L=L_
nen=np.load('/root/w3/d/nen.npz'); q={k:nen[k] for k in nen.files}; q[nen.files[8]]=e; np.savez('/root/w3/d/nen.npz',**q)
g=cv2.resize(a,(HN,HN),interpolation=cv2.INTER_AREA).astype(np.float32); l=g.mean(2); ex=g[...,1]-g[...,0]; px=HN/(2*R); d=cv2.GaussianBlur(np.clip((ex+2)/14,0,1)*np.clip((105-l)/40,0,1),(0,0),max(1.,1.8*px)); w=np.ones_like(e); K=lambda L:(np.array([[((x-m[0])/R+1)*.5*HN,(1-(y-m[1])/R)*.5*HN] for x,y in L])*16).astype(np.int32)
for k in('TRANH','CT24','QL27'): cv2.polylines(w,[K(s.xy_(M[k]))],False,0.,int(60*px),8,4)
T=sg.LineString(s.xy_(SAT)); u=T.project(sg.Point(s.xy(GK))); L=sg.LineString([T.interpolate(u+d_) for d_ in np.linspace(-200,200,20)]).buffer(165,cap_style=2); cv2.fillPoly(w,[K(L.exterior.coords)],0.,8,4); cv2.polylines(w,[K(s.xy_(SAT))],False,0.,int(40*px),8,4)
w=cv2.GaussianBlur(w,(0,0),max(1.,8*px)); (e+d*w*(4+np.clip((l-cv2.GaussianBlur(l,(0,0),9))*.12,-3,4))).astype(np.float32).tofile('/root/w3/d/h8.bin')
dg,day=json.load(open('/root/w3/d/lop.json')); dg[8]=f'{m[0]:.2f} {m[1]:.2f} {R:.2f} {TN} {HN}'; json.dump([dg,day],open('/root/w3/d/lop.json','w'))
