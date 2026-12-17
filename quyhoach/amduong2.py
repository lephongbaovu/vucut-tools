# 4 kiểu âm thanh tuyến đường: python amduong2.py <kieu> ra.wav   kieu = dienanh | gon | xe | banve
import numpy as np,wave,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; T=76.2; K=sys.argv[1]; R=np.random.default_rng(5); M=np.zeros((int(T*SR)+SR*4,2))
bp=lambda x,a,b,n=2: sosfilt(butter(n,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,f,n=2: sosfilt(butter(n,f,fs=SR,output='sos'),x); hp=lambda x,f,n=2: sosfilt(butter(n,f,'high',fs=SR,output='sos'),x)
def sm(x): x=np.clip(x,0,1); return x*x*x*(x*(6*x-15)+10)
IR=[lp(np.random.default_rng(20+c).normal(size=int(SR*1.6))*np.exp(-np.arange(int(SR*1.6))/SR*3.4),3800) for c in (0,1)]; IR=[h/np.sqrt((h**2).sum()) for h in IR]
def dat(x,t,p=0,g=1,w=.15):      # x mono, p = hướng (số hoặc mảng)
    q=(np.broadcast_to(p,x.shape)+1)*np.pi/4; y=np.stack([x*np.cos(q),x*np.sin(q)],1)*g; z=np.zeros((len(x)+len(IR[0])-1,2)); z[:len(x)]=y
    for c in (0,1): z[:,c]+=w*fftconvolve(y[:,c],IR[c])
    i=int(t*SR); j=min(len(M),i+len(z)); M[i:j]+=z[:j-i]
def hong(n): x=np.fft.rfft(R.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); x/=np.sqrt(np.maximum(f,30)); y=np.fft.irfft(x,n); return y/np.abs(y).max()
def gio(a,b,p,q,g=1,lo=220,hi=2600,w=.2):      # làn gió mềm theo tốc độ chạy của tuyến
    n=int((b-a+.5)*SR); t=np.arange(n)/SR; u=sm((t-.1)/(b-a)); e=np.exp(-((t-.1-(b-a)*.52)/((b-a)*.30))**2); x=hong(n); L=[bp(x,c*.7,c*1.45,1) for c in np.geomspace(lo,hi,7)]; y=sum(l*np.exp(-((np.sin(np.pi*np.clip(u,0,1))*6-i)/1.8)**2) for i,l in enumerate(L)); y=y/np.abs(y).max()*e; dat(y,a-.1,p+(q-p)*u,g,w)
def trong(t0,g=1,f=72,d=.9,p=0,w=.35):      # trống trầm điện ảnh, có hài để loa điện thoại vẫn nghe
    n=int(SR*d*1.6); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(f*(1+1.5*np.exp(-t*34)))/SR; x=.50*np.sin(ph)*np.exp(-t*5.5/d)+.85*np.sin(2.35*ph)*np.exp(-t*6.5/d)+.62*np.sin(4.1*ph)*np.exp(-t*9/d)+.95*bp(R.normal(size=n),220,1700)*np.exp(-t*26)+.22*bp(R.normal(size=n),1500,5000)*np.exp(-t*110); dat(np.tanh(1.5*x)*np.clip(t/.0015,0,1),t0,p,g,w)
def cham(t0,g=1,f=420,p=0):      # chạm gỗ khẽ
    n=int(SR*.22); t=np.arange(n)/SR; x=np.sin(2*np.pi*f*t)*np.exp(-t*48)+.5*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*85)+.25*bp(R.normal(size=n),800,3500)*np.exp(-t*160); dat(lp(x,4200),t0,p,g,.12)
def xe(t0,d,p,q,g=1,v=1.0,nang=0):      # một xe lướt qua: gió lốp + động cơ, Doppler thật theo hình học
    n=int(SR*d); t=np.arange(n)/SR-d*.5; V=30*v; h=7.; r=np.sqrt(h*h+(V*t)**2); vr=V*V*t/r; dop=340/(340+vr); amp=(h/r)**1.15; x=hong(n); ng=bp(x,260,1500,1)*1.0+bp(x,1500,5200,1)*.55*(amp**.8)+lp(x,220)*.5; f0=(62 if nang else 96)*dop; ph=2*np.pi*np.cumsum(f0)/SR; dc=sum(np.sin(k*ph+.7*k*k)/k**.9 for k in range(1,13)); dc=lp(dc,900)*.16*(1.8 if nang else 1); y=(ng/np.abs(ng).max()+dc)*amp; y*=np.clip((np.arange(n)/SR)/.12,0,1)*np.clip((d-np.arange(n)/SR)/.2,0,1); s=np.clip(V*t/26,-1,1); dat(y/np.abs(y).max(),t0-d*.5,(p+q)/2+(q-p)/2*s,g,.10)
def but(a,b,p,q,g=1):      # nét bút kỹ thuật chạy trên giấy + tách nhỏ theo tốc độ
    n=int((b-a+.1)*SR); t=np.arange(n)/SR; u=sm(t/(b-a)); v=np.gradient(u); v=np.clip(v/v.max(),0,1); x=R.normal(size=n); rg=lp(np.abs(R.normal(size=n)),55); rg=rg/rg.max(); y=(bp(x,2300,6800)*.9+bp(x,700,1600)*.5)*v**.7*(.45+.9*rg); dat(y/np.abs(y).max(),a,p+(q-p)*u,g*.55,.06)
    for k in np.linspace(.04,.96,9): i=int(np.searchsorted(u,k)); m=int(.02*SR); tt=np.arange(m)/SR; dat(np.sin(2*np.pi*(1500+500*k)*tt)*np.exp(-tt*320),a+i/SR,p+(q-p)*k,g*.28,.05)
def khoa(t0,g=1,p=0,cao=1):      # "khoá vị trí" 2 nấc
    for dt,f in ((0,640*cao),(.075,960*cao)): m=int(.11*SR); tt=np.arange(m)/SR; dat((np.sin(2*np.pi*f*tt)+.25*np.sin(4*np.pi*f*tt))*np.exp(-tt*42)*np.clip(tt/.002,0,1),t0+dt,p,g*.5,.12)
D=[(38.85,39.9,-.7,.5,39.25),(39.95,40.75,-.1,.6,40.25),(40.75,41.65,.7,-.3,41.0),(41.6,42.5,.3,-.1,41.95),(42.5,43.5,.1,-.7,42.9)]; CT=(43.6,44.2,.8,.1,43.75); H1=(45.3,47.2,-.6,.4,46.75); H2=(47.8,48.6,.6,-.1,48.15); H3=(48.48,48.98,.7,0,48.55)
if K=='dienanh':
    for i,(a,b,p,q,l) in enumerate(D): gio(a,b,p,q,.52); trong(l,.50+.05*i,f=66+3*i,p=(p+q)/4)
    gio(43.0,43.85,-.5,.3,.55,300,3600); trong(43.75,1.0,56,1.5,0,.5); trong(43.97,.35,78,.8,.1)
    gio(*H1[:4],.40); trong(45.42,.55,62,1.1); trong(46.75,.42,70); gio(*H2[:4],.32); trong(48.15,.50,68,p=.2); gio(48.3,48.9,.6,0,.40); trong(48.55,.80,58,1.3,0,.45)
    gio(27.1,27.95,-.6,.6,.36); [trong(t,g,f) for t,g,f in ((27.35,.34,66),(27.5,.38,70),(27.65,.50,62))]; gio(55.7,56.3,-.3,.4,.36); gio(62.8,64.3,-.6,.6,.34); trong(64.15,.50,60,1.2)
if K=='gon':
    for i,(a,b,p,q,l) in enumerate(D): gio(a,b,p,q,.50,260,2200,.12); cham(l,.34,390+22*i,(p+q)/3)
    gio(43.5,44.25,.7,0,.80,220,3000,.18); cham(43.75,.46,330); gio(*H1[:4],.50,240,2000,.12); cham(46.75,.34,400); gio(*H2[:4],.46,260,2200,.12); cham(48.15,.34,420,.2); gio(*H3[:4],.60,240,2600,.15); cham(48.55,.42,340)
    gio(27.15,27.97,-.5,.5,.46); gio(55.75,56.3,-.3,.4,.46); gio(62.8,64.3,-.6,.6,.44)
if K=='xe':
    for i,(a,b,p,q,l) in enumerate(D): xe((a+b)/2,1.7,np.sign(p-q+1e-3),-np.sign(p-q+1e-3),.55,[1,.9,1.05,.95,1][i],i in(1,4))
    xe(43.78,1.6,1,-1,.85,1.7); xe(44.05,1.5,-1,1,.55,1.6); xe(45.9,2.2,-1,1,.60,.8,1); xe(47.0,1.8,1,-1,.35,1); xe(48.15,1.6,1,-1,.50,1,1); xe(48.75,1.4,-1,1,.75,1.7)
    xe(27.45,1.5,-1,1,.45,1.1); xe(27.7,1.4,1,-1,.45,1.3); xe(55.95,1.5,1,-1,.5,1.5); xe(63.3,2.2,-1,1,.42,.9)
if K=='banve':
    for i,(a,b,p,q,l) in enumerate(D): but(a,b,p,q,.75); khoa(l,.55,(p+q)/2,[1,1.06,1.12,1.19,1.26][i])
    but(43.6,44.2,.8,.1,1.0); khoa(43.75,.75,.2,.89); khoa(43.95,.5,.2,1.33); but(*H1[:4],.65); khoa(46.75,.5); but(*H2[:4],.7); khoa(48.15,.5,.3,1.06); but(*H3[:4],.85); khoa(48.55,.65,.2,.89)
    but(27.2,27.95,-.6,.6,.6); [khoa(t,.38,p,c) for t,p,c in ((27.35,.2,1),(27.5,-.4,1.12),(27.65,.4,1.26))]; but(55.8,56.2,-.3,.4,.6); but(62.8,64.3,-.6,.6,.55)
M=hp(M[:int(T*SR)].T,45).T; w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); M=M/np.abs(M).max()*10**(-3/20); w.writeframes((M*32767).astype('<i2').tobytes()); w.close()
r=lambda a,b: round(20*np.log10(np.sqrt((M[int(a*SR):int(b*SR)]**2).mean())+1e-9),1); print(K,'6 tuyen',r(38.8,44.4),'CT23',r(43.5,44.3),'H',r(45.3,49))
