# ÂM TUYẾN ĐƯỜNG NƯƠNG THEO GIỌNG: gió mềm vào khoảng nghỉ trước tên đường, chạm trầm khẽ khi biển hiện; tự hạ khi có giọng, chừa dải 1–4 kHz cho lời
import numpy as np,wave,sys,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000; DA='/root/vucut/buondon/'; T=75.8; N=int(T*SR); R=np.random.default_rng(8)
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',DA+f,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,'<i2')/32767
fit=lambda x:np.pad(x,(0,max(0,N-len(x))))[:N]
V=fit(rd('voice.wav')); B=fit(rd('out_v1.mp4'))
bp=lambda x,a,b,n=2: sosfilt(butter(n,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,f,n=2: sosfilt(butter(n,f,fs=SR,output='sos'),x)
H=int(.01*SR); e=np.sqrt(np.convolve(V**2,np.ones(int(.04*SR))/int(.04*SR),'same'))[::H]; db=20*np.log10(e+1e-6); tt=np.arange(len(db))*.01
NG=np.percentile(db[(tt>38)&(tt<50)],85)-16      # dưới ngưỡng này coi là khoảng nghỉ
def nghi(a,b):      # khoảng nghỉ dài nhất trong [a,b] → (bắt đầu, kết thúc)
    k=(tt>=a)&(tt<=b)&(db<NG); best=(a,a); i=None
    for t,q in zip(tt[(tt>=a)&(tt<=b)],k[(tt>=a)&(tt<=b)]):
        if q: i=t if i is None else i; best=(i,t) if t-i>best[1]-best[0] else best
        else: i=None
    return best
S=np.zeros((N+SR*2,2)); C=np.zeros_like(S)
def dat(D,x,t,p,g):
    q=(np.broadcast_to(p,x.shape)+1)*np.pi/4; i=int(t*SR); j=min(len(D),i+len(x)); D[i:j]+=(np.stack([x*np.cos(q),x*np.sin(q)],1)*g)[:j-i]
def hong(n): x=np.fft.rfft(R.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); y=np.fft.irfft(x/np.sqrt(np.maximum(f,40)),n); return y/y.std()
def gio(dinh,dai,tat,p,q,g):      # dâng trong khoảng nghỉ, đỉnh tại `dinh`, tan dần dưới giọng
    n=int((dai+tat)*SR); t=np.arange(n)/SR; e=np.where(t<dai,np.sin(np.pi/2*np.clip(t/dai,0,1))**2,np.exp(-((t-dai)/tat*2.1)**2)); u=np.clip(t/(dai+tat),0,1); x=hong(n); y=bp(x,190,520,1)*(1-u)+bp(x,320,900,1)*u+.16*bp(x,4500,9000,1); dat(S,y*e*.16,dinh-dai,p+(q-p)*u,g)
def cham(t0,p,g,f=176):      # chạm trầm mềm, không có tiếng lách cách
    n=int(.42*SR); t=np.arange(n)/SR; x=(np.sin(2*np.pi*f*t*(1+.10*np.exp(-t*30)))*np.exp(-t*15)+.45*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*24)+.35*np.sin(2*np.pi*f*.5*t)*np.exp(-t*12))*np.clip(t/.006,0,1); dat(C,x*.30,t0,p,g)
L=[('QL.14C',38.6,39.15,39.25,-.4,.3),('QL.29',39.7,40.12,40.25,-.1,.4),('697',40.55,40.95,41.0,.4,-.2),('696B',41.3,41.85,41.95,.2,-.1),('696C',42.2,42.75,42.9,.1,-.4),('CT.23',43.3,43.95,43.75,.5,0),('QL.14C*',44.6,45.5,None,-.4,.2),('QL.29*',47.5,48.0,48.15,.4,0),('Đông Tây',48.2,48.65,48.55,.5,.1)]
for i,(n,a,b,bien,p,q) in enumerate(L):
    s,k=nghi(a,b); co=k-s>=.05; d=k if co else b-.12; to=1.12 if n in('CT.23','Đông Tây') else 1.; gio(d,.34 if to==1 else .46,.42 if to==1 else .55,p,q,to)
    if bien: cham(bien,(p+q)/3,.80 if to==1 else .50,176 if to==1 else 147)
    print(f'{n:9s} nghỉ {s:.2f}–{k:.2f}' if co else f'{n:9s} không nghỉ', f'đỉnh gió {d:.2f} biển {bien}')
gio(27.12,.35,.5,-.4,.4,.8); gio(55.72,.4,.5,-.3,.3,.8); gio(62.72,.45,.8,-.4,.4,.75)
a=np.clip((db-(NG-4))/14,0,1); a=np.convolve(a,np.hanning(13)/np.hanning(13).sum(),'same'); hoat=np.interp(np.arange(N)/SR,tt,a)      # mức hoạt động của giọng 0..1
X=S[:N]*(1-.62*hoat)[:,None]+C[:N]*(1-.30*hoat)[:,None]
X=X-np.stack([bp(X[:,c],1100,3800,1) for c in (0,1)],1)*(.85*hoat)[:,None]; X=sosfiltfilt(butter(2,70,'high',fs=SR,output='sos'),X,axis=0)
G=float(sys.argv[2]) if len(sys.argv)>2 else 0; X*=10**(G/20); w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(X,-1,1)*32767).astype('<i2').tobytes()); w.close()
m=X.mean(1)*1.414; r=lambda x,a,b:20*np.log10(x[int(a*SR):int(b*SR)].std()+1e-6); vb,xb=bp(B,1000,4000),bp(m,1000,4000)
for n,a,b,bien,p,q in L: t=bien or b; print(f'{n:9s} nền+giọng {r(B,t-.3,t+.4):6.1f} | hiệu ứng {r(m,t-.3,t+.4):6.1f} | dải lời: cách {r(vb,t-.3,t+.4)-r(xb,t-.3,t+.4):5.1f} dB | đỉnh {20*np.log10(np.abs(m[int((t-.4)*SR):int((t+.5)*SR)]).max()+1e-6):5.1f}')
