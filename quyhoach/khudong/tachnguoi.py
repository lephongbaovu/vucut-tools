# tách người: mat.py t0 t1 thư mục → RGBA png (tiền cảnh đã khử nền)
import onnxruntime as ort,numpy as np,cv2,sys,os,subprocess,time
so=ort.SessionOptions(); so.intra_op_num_threads=2; S=ort.InferenceSession('/root/rvm/rvm.onnx',so)
def tach(a,b,ra,lam=12):
    os.makedirs(ra,exist_ok=True); n=int(round((b-a)*30)); a0=max(0,a-lam/30); k0=int(round((a-a0)*30)); p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a0:.4f}','-i','/root/vucut/khudong/cut/cut.mp4','-frames:v',str(n+k0),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); r=[np.zeros((1,1,1,1),np.float32)]*4; t=time.time()
    for i in range(n+k0):
        q=p.stdout.read(1080*1920*3)
        if len(q)<1080*1920*3: break
        x=np.frombuffer(q,np.uint8).reshape(1920,1080,3); s=x.transpose(2,0,1)[None].astype(np.float32)/255
        f,al,*r=S.run(None,{'src':s,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.3],np.float32)})
        if i>=k0: cv2.imwrite(f'{ra}/{i-k0:04d}.png',np.dstack([(f[0].transpose(1,2,0)[...,::-1]*255).clip(0,255),al[0,0]*255]).astype(np.uint8))
    print(ra,n,(time.time()-t)/(n+k0))
if __name__=='__main__': tach(float(sys.argv[1]),float(sys.argv[2]),sys.argv[3])
