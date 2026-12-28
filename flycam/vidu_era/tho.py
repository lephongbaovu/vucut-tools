import json, os, subprocess, threading, math, numpy as np, cv2, glob, time
K=json.load(open('/tmp/pcera/khoa.json')); rw=K['raw']; W=K['W']; H=W*16//9; jd='/root/vucut/5duan/s3d/flye4317b4061'; LD=math.log(1e6)
exe=max(glob.glob('/root/.vucut/flycam_*'),key=os.path.getmtime)
xong=lambda i: os.path.exists(f'{rw}/{i}.k') and open(f'{rw}/{i}.k').read()==K['khoa'][str(int(i))]
ds=[int(x) for x in open('/tmp/pcera/khung.txt').read().split()]; ds=[i for i in ds if not xong(f'{i:04d}')]
print(exe,H,len(ds),flush=True); e=subprocess.Popen([exe,jd,str(W),str(K['mau'])],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
threading.Thread(target=lambda:(e.stdin.write('\n'.join(map(str,ds)).encode()),e.stdin.close()),daemon=True).start(); t=time.time()
for n,i in enumerate(ds):
    r=e.stdout.read(W*H*3); d=e.stdout.read(W*H*4)
    if len(d)<W*H*4: raise SystemExit('dung')
    f=f'{rw}/{i:04d}'
    for x in ('.k','.jpg','d.png'):
        if os.path.exists(f+x): os.remove(f+x)   # tránh ghi đè qua liên kết cứng
    cv2.imwrite(f+'.jpg',np.frombuffer(r,np.uint8).reshape(H,W,3)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96]); dep=np.frombuffer(d,np.float32).reshape(H,W)
    cv2.imwrite(f+'d.png',np.clip(np.log(np.maximum(dep,1))/LD*65535,0,65535).astype(np.uint16)); open(f+'.k','w').write(K['khoa'][str(i)])
    if n%20==0: print(i,n+1,f'{(time.time()-t)/(n+1):.2f} s',flush=True)
print('HET',flush=True)
