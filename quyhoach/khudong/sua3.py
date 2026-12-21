from hinh3 import *
import time,queue,threading
jd='/root/w3/d'; RA='/root/vucut/khudong/s3d/kd4'; os.makedirs(RA,exist_ok=True); W=864; s=V3(); s.nap(jd); s.chuan(); s.ghi3(jd); s.nap_xe()
GH={'dailo':1300,'nutgiao':2600,'sanbay':9000,'duongsat':4200}
def thieu(i):      # khung cần vật Blender mà chưa dựng xong
    t=i/30
    for k,(a,b) in B3D.items():
        if int(a*30)<=i<=int(b*30) and s.cam(t)[2]<GH[k] and not os.path.exists(f'/root/w3/{B4[k]}/{k}/{i:05d}.png'): return True
    return False
def dot(ks,cho=False):
    Q=queue.Queue(3); t0=time.time(); n=0
    def doc():
        for x in may3(jd,W,2,ks): Q.put(x)
        Q.put(None)
    threading.Thread(target=doc,daemon=True).start()
    while (x:=Q.get()) is not None:
        i,r,d=x; g=s.ve(r,d,i); t=f'{RA}/_{i}.jpg'; cv2.imwrite(t,g,[cv2.IMWRITE_JPEG_QUALITY,93]); os.replace(t,f'{RA}/{i:04d}.jpg'); n+=1
        if n%100==0: print('F',i,'%.2f s/khung con %d'%((time.time()-t0)/n,len(ks)-n),flush=True)
ks=[i for a,b in eval(sys.argv[1]) for i in range(a,b+1)]
dot(ks)
print('XONG SUA',flush=True)
