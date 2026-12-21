# mạng hạ tầng: OSM (tuyến có thật) + PDF quy hoạch enCity (tuyến quy hoạch) → lon/lat
import json,sys,math,heapq,collections,numpy as np; sys.path.insert(0,'/root/.vucut/tools'); import vc as P
G=json.load(open('/root/w3/geo.json')); J=json.load(open('/root/w3/pdf.json')); E=json.load(open('/root/w3/osm.json'))['elements']
def inv(X,Y): n=256*2**14; return X/n*360-180, math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/n))))
def ll(p): x,y=p; return inv(G[0]*x+G[1]*y+G[4],G[2]*x+G[3]*y+G[5])
def px(k): return [ll(p) for p in J[k]['p']]
def dai(L): L=np.array(L); d=np.diff(L,axis=0)*[111.32*math.cos(math.radians(12.67)),110.6]; return float(np.hypot(*d.T).sum())
def noi(loc,tu=None,den=None,ho=.0016,phat=lambda t:1.):      # đường ngắn nhất trên các đoạn OSM thoả loc, từ điểm gần `tu` tới gần `den`
    H=collections.defaultdict(dict); k=lambda g:(round(g['lon'],6),round(g['lat'],6)); ends=[]
    for e in E:
        t=e['tags']
        if 'highway' not in t or not loc(t): continue
        q=[k(g) for g in e['geometry']]; ends+=[q[0],q[-1]]; f=phat(t)
        for a,b in zip(q,q[1:]): w=math.dist(a,b)*f; H[a][b]=w; H[b][a]=w
    for i,a in enumerate(ends):
        for b in ends[i+1:]:
            if a!=b and math.dist(a,b)<ho: H[a].setdefault(b,math.dist(a,b)*3+1e-6); H[b].setdefault(a,math.dist(a,b)*3+1e-6)
    def dj(s):
        D={s:0};pr={};Q=[(0,s)]
        while Q:
            d,u=heapq.heappop(Q)
            if d>D[u]: continue
            for v,w in H[u].items():
                if d+w<D.get(v,1e9): D[v]=d+w;pr[v]=u;heapq.heappush(Q,(d+w,v))
        return D,pr
    gan=lambda p:min(H,key=lambda q:math.dist(q,p))
    if tu is None:
        D,_=dj(next(iter(H))); tu=max(D,key=D.get)
    s=gan(tu); D,pr=dj(s); e=gan(den) if den else max(D,key=D.get)
    if e not in D: print('  dut doan tai',min(D,key=lambda q:math.dist(q,e)),'->',e); e=min(D,key=lambda q:math.dist(q,e))
    o=[e]
    while o[-1]!=s: o.append(pr[o[-1]])
    return o[::-1]
ref=lambda *r:(lambda t:bool(set(r)&set(t.get('ref','').split(';'))))
M={}
tr=lambda t:'tránh Buôn Ma' in t.get('name','') or ref('QL.14')(t) and t.get('name') in ('Quốc lộ 14',)
M['QL14']=noi(lambda t:ref('QL.14')(t) and 'tránh' not in t.get('name',''),(107.905,12.595),(108.30,12.87))
M['QL26']=noi(ref('QL.26'),(108.045,12.684),(108.32,12.72))
M['QL27']=noi(ref('QL.27'),(108.06,12.676),(108.22,12.50))
M['TRANH']=noi(lambda t:'tránh Buôn Ma' in t.get('name',''),(107.96,12.622),(108.19,12.77))
M['CT24']=noi(ref('CT.24'),(108.155,12.662),(108.33,12.66))
M['TL1']=noi(ref('ĐT.697'),(108.03,12.685),(107.90,12.76))
M['TL5']=px('57_245'); M['TL8']=noi(ref('ĐT.688'),(108.035,12.685),(108.08,12.88))
M['VNG']=noi(lambda t:'Nguyên Giáp' in t.get('name','') or 'Đông Tây' in t.get('name',''))
M['VD2']=px('57_261'); M['VD2c']=px('57_246'); M['VD25']=px('57_305'); M['VD1']=px('57_258')
M['NOI']=noi(lambda t:'proposed' in t and 'Đường nối Sân bay' in t.get('name',''))
for k,v in M.items(): print(k,len(v),'%.1f km'%dai(v),[round(x,4) for x in (*v[0],*v[-1])])
M['SB_mr']=px('59_222'); M['SB_dt']=[ll(p) for p in J['59_289']['p']]; M['GA_h']=px('59_368'); M['GA_k']=px('59_372')
M['TT']=px('60_373'); M['SAT_']=px('59_302'); M['CT02_']=px('59_327'); M['CT02n']=px('57_322')
for k in('GA_h','GA_k','TT'): print(k,np.mean(M[k],0))
json.dump(M,open('/root/w3/mang.json','w'))
if __name__=='__main__':
    import cv2
    z=13; a=P._wm(107.90,12.86,z); b=P._wm(108.30,12.53,z); im=np.asarray(P._tiles(z,*a,*b))[...,::-1].copy(); q=lambda L:np.array([[P._wm(*p,z)[0]-a[0],P._wm(*p,z)[1]-a[1]] for p in L],np.int32)
    C={'QL14':(0,0,255),'QL26':(0,90,255),'QL27':(0,160,255),'TRANH':(255,0,255),'CT24':(255,0,120),'TL1':(0,255,0),'TL5':(80,255,80),'TL8':(0,200,100),'VNG':(0,255,255),'VD2':(255,255,0),'VD2c':(255,200,0),'VD25':(255,255,255),'VD1':(200,200,200),'NOI':(120,255,255),'SB_mr':(255,120,120),'SAT_':(40,40,160),'CT02_':(0,0,0),'GA_h':(0,0,255),'GA_k':(0,0,255)}
    for k,c in C.items(): cv2.polylines(im,[q(M[k])],False,c,3,cv2.LINE_AA); x,y=q(M[k])[len(M[k])//2]; cv2.putText(im,k,(int(x),int(y)),0,.7,c,2)
    print(im.shape); cv2.imwrite('/root/w3/mang.jpg',cv2.resize(im,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
