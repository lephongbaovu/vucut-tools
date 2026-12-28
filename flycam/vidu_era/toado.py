import numpy as np, json, math
K=json.load(open('/root/vucut/5duan/sodo/kh/kh.json'))['era']; m=np.load('/tmp/map_era.npz'); mx,my=m['mx'].astype(float),m['my'].astype(float); h,w=mx.shape
G5=(108.0600,12.7045); wm0=lambda lo,la,z:((lo+180)/360*256*2**z,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*256*2**z)
k=156543.03392*math.cos(math.radians(G5[1]))/2**19; g=wm0(*G5,19); X0,Y0,X1,Y1=K['wm']; tam=wm0(*K['tam'],19); E0=((tam[0]-g[0])*k,-(tam[1]-g[1])*k)
j,i=np.meshgrid(np.arange(w),np.arange(h)); U=(X0+(j+.5)/w*(X1-X0)-tam[0])*k; V=-(Y0+(i+.5)/h*(Y1-Y0)-tam[1])*k   # mét quanh tâm Era
s=np.s_[::12,::12]; P=np.c_[mx[s].ravel(),my[s].ravel()]*1500/8000; Q=np.c_[U[s].ravel(),V[s].ravel()]
ok=(P[:,0]>490)&(P[:,0]<1290)&(P[:,1]>180)&(P[:,1]<790); P,Q=P[ok],Q[ok]
A=np.c_[P[:,0],P[:,1],np.ones(len(P))]
# đồng dạng: x' = a x + b y + c ; y' = b x − a y + d (trục y sơ đồ đi xuống)
M=np.r_[np.c_[P[:,0],P[:,1],np.ones(len(P)),np.zeros(len(P))],np.c_[-P[:,1],P[:,0],np.zeros(len(P)),np.ones(len(P))]]; t=np.r_[Q[:,0],Q[:,1]]
sol=np.linalg.lstsq(M,t,rcond=None)[0]; a,b,c,d=sol; e=(M@sol-t).reshape(2,-1); print('dong dang: ti le',np.hypot(a,b),'goc',math.degrees(math.atan2(b,a)),'lech TB',np.hypot(*e).mean(),'max',np.hypot(*e).max()); 
def pl(x,y): return a*x+b*y+c, -a*y+b*x+d
if __name__=='__main__':
    af=np.linalg.lstsq(A,Q,rcond=None)[0]; print('affine',af, np.hypot(*(A@af-Q).T).max(), 'E0',E0)
    json.dump(dict(a=a,b=b,c=c,d=d,E0=E0,ti=float(np.hypot(a,b))),open('/root/era/td.json','w'))
    print(pl(1000,900*0+400),pl(536,228))
