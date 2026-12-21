from may3 import *
import ve as O
jd='/root/w3/d'; s=P3(); s.nap(jd); s.vung=[]; s.may_quay()
old=json.load(open('/root/w3/bl.json')); n_={'dailo':'dailo','nutgiao':'nutgiao','sanbay':'sanbay','duongsat':'duongsat'}
c0=np.fromfile(jd+'/cam_cu.bin',np.float32).reshape(3799,-1)
new={k:dict(goc=v['goc'],f=[]) for k,v in old['canh'].items()}; tong=0
for k,(a,b) in B3D.items():
    os.makedirs(f'/root/w3/{B4[k]}/{k}',exist_ok=True); cu=old['canh'][k]['f']; dlt=[]; new[k]['t0']=cu[0][1]; A=np.array([f[2:9] for f in cu]); ok=0; need=[]
    for i in range(int(a*30),int(b*30)+1):
        (C,T),ex,d=s.cam(i/30); v=np.array([*C,*T,ex]); e=np.abs(A-v).max(1); j=int(e.argmin()); f=f'/root/w3/{B4[k]}/{k}/{i:05d}.png'
        src=f'/root/w/b/{k}/{cu[j][0]:05d}.png'
        if k!='duongsat' and e[j]<max(.03,d*2e-4) and os.path.exists(src):
            os.path.lexists(f) and os.remove(f); os.link(src,f); ok+=1; dlt.append(cu[j][1]-i/30)
        else: need.append(i); new[k]['f'].append([i,i/30,*map(float,C),*map(float,T),ex,d])
    D_=float(np.median(dlt)) if dlt else -.47; new[k]['f']=[[f[0],f[1]+D_,*f[2:]] for f in new[k]['f']]; print('lech',D_,len(dlt))
    print(k,'trung',ok,'can',len(need),need[:1],need[-1:],[ (round(need[q]/30,2),round(new[k]['f'][q][-1])) for q in range(0,len(need),25)])
old['canh']={k:(v if v['f'] else old['canh'][k]) for k,v in new.items()}; json.dump(old,open('/root/w3/bl3.json','w'))
