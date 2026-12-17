# âm thanh tuyến đường: vệt sáng chạy (quét + gió xe lướt, đi trái→phải theo hướng tuyến) + "ting" khi biển số hiện, mỗi tuyến 1 nốt lên dần
import numpy as np,wave,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; R=np.random.default_rng(3); T=74.12; M=np.zeros((int(T*SR)+SR*3,2))
def sm(x): x=np.clip(x,0,1); return x*x*x*(x*(6*x-15)+10)
def bp(x,a,b,n=2): return sosfilt(butter(n,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def vang(x,d=1.1,w=.22):
    n=int(SR*d); t=np.arange(n)/SR; o=[]
    for c in (0,1): h=np.random.default_rng(10+c).normal(size=n)*np.exp(-t*5.2/d); h=lp(h,6500); h/=np.sqrt((h**2).sum()); o.append(np.r_[x[:,c],np.zeros(n-1)]+w*fftconvolve(x[:,c],h))
    return np.stack(o,1)
def dat_(x,t): i=int(t*SR); j=min(len(M),i+len(x)); M[i:j]+=x[:j-i]
def chay(a,b,f0,p0,p1,g=1,lon=0):      # vệt chạy từ a→b
    tr=.14; d=b-a+tr+.30; n=int(d*SR); t=np.arange(n)/SR; u=sm((t-tr)/(b-a)); v=np.gradient(u); v/=v.max()+1e-9; env=np.clip(v,0,1)**.6*np.clip(t/.10,0,1); w=R.normal(size=n)
    k=16; ng=np.zeros(n); C=np.geomspace(380,5200,k)      # nhiễu quét tần số theo đầu vệt
    for i,c in enumerate(C): ng+=bp(w,c*.82,c*1.22)*np.exp(-((u*(k-1)-i)/1.5)**2)
    ng/=np.abs(ng).max()+1e-9; f=f0*2**(u*7/12); ph=2*np.pi*np.cumsum(f)/SR; tone=(np.sin(ph)+.35*np.sin(2*ph)+.18*np.sin(3.005*ph))*(.75+.25*np.sin(2*np.pi*11*t))
    f2=92*(1.16-.30*u); p2=2*np.pi*np.cumsum(f2)/SR; xe=lp(sum(np.sin(q*p2)/q for q in range(1,9))+.5*bp(w,90,420)*3,620); xe/=np.abs(xe).max()      # tiếng xe lướt qua, tụt cao độ kiểu Doppler
    x=1.75*env*(ng*.62+tone*.15+xe*(.34+.25*lon)); p=(p0+(p1-p0)*u+1)*np.pi/4; dat_(vang(np.stack([x*np.cos(p),x*np.sin(p)],1)*g,.9,.16),a-tr)
def ting(t0,f,p=0,g=1,lon=0):
    n=int(SR*1.5); t=np.arange(n)/SR; x=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in ((1,1,4.2),(2.0,.42,6),(2.76,.22,9),(5.4,.10,16)))*np.clip(t/.002,0,1); x+=.5*bp(R.normal(size=n),2500,9000)*np.exp(-t*90)
    h=np.sin(2*np.pi*(62*t+26*(1-np.exp(-t*26))/26))*np.exp(-t*(9-3*lon))*(.75+.7*lon); x=x*.42+h; q=(p+1)*np.pi/4; dat_(vang(np.stack([x*np.cos(q),x*np.sin(q)],1)*g*1.1,1.3,.26),t0)
N=[587.33,659.25,783.99,880.0,987.77]      # Rê Mi Sol La Si
G=[(38.85,39.9,-.7,.5,39.25),(39.95,40.75,-.1,.6,40.25),(40.75,41.65,.7,-.3,41.0),(41.6,42.5,.3,-.1,41.95),(42.5,43.5,.1,-.7,42.9)]
for i,(a,b,p,q,l) in enumerate(G): chay(a,b,146.83*2**(i*2/12),p,q,.92); ting(l,N[i],(p+q)/2,.50)
chay(43.6,44.2,220,.8,.1,1.15,1); ting(43.75,1174.66,.3,.46,1); ting(43.77,783.99,.3,.30)      # CT.23 lớn nhất
chay(45.3,47.9,130.8,-.6,.4,.85); ting(46.75,587.33,0,.48)                                       # QL.14C dọc biên giới
chay(47.8,48.6,164.8,.6,-.1,.80); ting(48.15,659.25,.3,.46); chay(48.48,48.98,220,.7,0,1.0,1); ting(48.55,1174.66,.2,.42,1)
chay(27.2,27.95,146.83,-.7,.1,.6); chay(27.22,27.97,220,.7,0,.6); [ting(t,f,p,.36) for t,f,p in ((27.35,587.33,.2),(27.5,783.99,-.4),(27.65,987.77,.4))]   # 3 trục
chay(55.75,56.25,196,-.3,.5,.7,1); chay(62.8,64.3,130.8,-.6,.6,.62)
M=M[:int(T*SR)]; print('dinh',np.abs(M).max()); M*=10**(float(sys.argv[2] if len(sys.argv)>2 else -13)/20)/np.abs(M).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M*32767).astype('<i2').tobytes()); w.close()
