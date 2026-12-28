"""Khớp 5 sơ đồ mặt bằng lên vệ tinh: điểm mốc (px sơ đồ → px ảnh vệ tinh) → affine + TPS làm mượt → PNG RGBA + khung Web Mercator"""
import cv2,json,numpy as np,sys
from scipy.interpolate import RBFInterpolator
R='/root/vucut/5duan/'; B='/home/claude/bv/'
# khoá: ảnh, zoom + gốc wm ảnh vệ tinh, zoom ra, mốc, đa giác giữ lại
D={
'ap':('ap-1.png',19,(107403408.41,62324973.22),20,[((1720,2540),(390,510)),((3410,2540),(390,1365)),((790,2540),(390,45)),((4340,2540),(390,1815)),((1720,1330),(1030,510)),((3410,1330),(1030,1365)),((4330,1330),(1030,1815)),((1720,890),(1270,510)),((3410,890),(1270,1365)),((4340,890),(1270,1815)),((860,890),(1270,45)),((1265,1900),(700,270)),((3905,1900),(700,1620)),((2090,1900),(700,693)),((2700,2210),(575,1000)),((3030,1600),(850,1180)),((1720,2900),(205,510)),((3410,2900),(205,1365)),((1760,390),(1530,525)),((1690,700),(1365,505)),((1230,600),(1412,275)),((2130,620),(1405,715))],
 [(770,2985),(770,900),(960,440),(1900,30),(2000,60),(2520,790),(4300,850),(4320,2985)]),
'eco':('eco-1.png',18,(53701172.71,31163641.85),20,[((1440,560),(653,762)),((2310,550),(1197,757)),((1910,720),(953,852)),((810,570),(263,773)),((2030,1160),(1014,1104)),((2400,1490),(1233,1356)),((2790,1800),(1508,1513)),((3330,1080),(1827,1042)),((1750,1930),(829,1614)),((1400,1440),(611,1306)),((2860,470),(1569,695)),((3160,330),(1721,600)),((3480,800),(1911,897)),((3740,300),(2068,617)),((2340,1240),(1227,1166)),((2190,910),(1121,966)),((930,660),(331,807)),((1530,1080),(678,1082)),((2750,1440),(1469,1328)),((1400,2100),(594,1704)),((2040,2310),(1015,1805))],
 [(70,335),(780,335),(2950,290),(3160,290),(3740,215),(3830,290),(3800,420),(3340,1090),(2800,1810),(2500,1655),(2070,2320),(2010,2320),(1760,2020),(1430,2160),(1070,1620),(1330,1480),(1090,1040),(780,540)]),
'era':('era.jpg',19,(107403355.97,62330694.61),20.5,[((2740,1755),(680,300)),((2740,3590),(250,600)),((4230,1755),(865,650)),((4230,3590),(465,924)),((5560,1120),(1235,835)),((6150,2640),(955,1205)),((4450,3560),(560,980)),((5600,2900),(800,1110)),((2740,2990),(395,500)),((2740,2375),(540,400))],
 [(2650,1100),(5330,1110),(5560,1200),(6120,2380),(6290,2600),(6330,2830),(4470,3900),(2660,3900)]),
'pal':('pal-1.png',19,(107388318.93,62344534.93),20.5,[((1165,1020),(60,335)),((2790,1020),(835,335)),((2790,1290),(835,470)),((1310,1290),(105,470)),((2790,1345),(830,500)),((1720,1345),(315,500)),((2790,1630),(815,640)),((1880,1630),(400,640)),((2800,1690),(850,680)),((2960,1810),(895,720)),((2350,2440),(620,1045)),((2130,2380),(505,1010)),((2880,1040),(860,345)),((3080,1700),(950,715)),((3670,1060),(1250,360))],
 [(1100,990),(3700,990),(3710,1080),(2420,2500),(2250,2490),(2060,2300),(1270,1420)]),
'cf':('cf.jpg',18,(53694602.71,31168040.73),19.5,[((3215,1515),(535,357)),((4960,1960),(893,880)),((4470,1370),(880,600)),((3590,1970),(530,550)),((3790,2190),(550,648)),((4030,2340),(600,748)),((3960,1510),(720,545)),((4290,1640),(775,640)),((4640,1800),(840,750)),((5330,1400),(1120,815)),((5170,2480),(830,1050)),((3880,1340),(735,445)),((4180,1220),(865,490)),((4740,1220),(1015,620)),((2650,1650),(325,235)),((2750,2060),(275,395)),((3130,1870),(440,420)),((2780,1500),(430,265)),((2870,1220),(555,235)),((3230,1990),(430,470)),((4060,2640),(520,830)),((4460,2200),(700,830))],
 [(620,1095),(6560,1095),(6560,1400),(6430,1720),(6130,2130),(5960,2520),(6130,2850),(6360,2790),(6360,2900),(6560,3040),(6100,3270),(5700,3270),(5420,3440),(5290,3760),(5290,3900),(5080,4320),(4460,4080),(4620,3800),(4300,3400),(3700,2660),(3240,2090),(2440,2750),(2500,2920),(1920,3380),(1230,2750),(870,2150),(620,1400)])}
DI={'cf':dict(baotang=(5170,2480),zen=(3240,2070),ho=(5650,2500),mamnon=(3100,1870),tieuhoc=(2800,1480),lk=(3790,2150),shop=(4180,1220),lk2=(2500,1900),giua=(4000,1850)),
'ap':dict(cv=(2600,1950),nen=(2700,2380),shop=(2560,2800),noxh=(1700,700),mamnon=(2440,1600),nvh=(2830,1580),cv6=(1500,1930),giua=(2500,1800)),
'eco':dict(ho=(1880,590),shop=(2700,1150),lk=(1900,1650),bt=(1500,950),noxh=(2150,2000),qt=(1910,740),be=(2190,910),truong=(1880,1520),giua=(2150,1150)),
'pal':dict(thap=(2200,1250),ch=(3010,1300),ks=(3370,1200),noxh=(1650,1650),tttm=(3080,1580),pho=(2300,1760),giua=(2450,1550),be=(3040,1500)),
'era':dict(shop=(3400,2400),mall=(4830,2180),cv=(5260,1500),mamnon=(4560,2900),noxh=(3400,3770),giua=(4200,2400),cong=(6120,2600))}
SM={'cf':200000,'eco':20000,'era':1500000}
J={}
for k in (sys.argv[1:] or D):
    f,z,(X0,Y0),zo,G,P=D[k]; im=cv2.imread(B+f); s=2**(zo-z); a=np.array([g[0] for g in G],float); b=np.array([g[1] for g in G],float)
    def fit(src,dst):
        A,_=cv2.estimateAffine2D(src.astype(np.float32),dst.astype(np.float32),method=0) if 0 else (np.linalg.lstsq(np.c_[src,np.ones(len(src))],dst,rcond=None)[0].T,0); L=lambda p:(np.c_[p,np.ones(len(p))]@A.T); rb=RBFInterpolator(src,dst-L(src),kernel='thin_plate_spline',smoothing=SM.get(k,3000)*(1 if src is a else .3),degree=1); return L,(lambda p:L(p)+rb(p))
    La,F=fit(a,b); e=np.hypot(*(La(a)-b).T); e2=np.hypot(*(F(a)-b).T); mpp=.146*2**(20-z); print(k,'affine lệch TB %.1f m, max %.1f'%(e.mean()*mpp,e.max()*mpp),'| sau nắn TB %.1f max %.1f m'%(e2.mean()*mpp,e2.max()*mpp), 'xa nhất',G[int(e2.argmax())])
    pp=np.array(P,float); n=[]
    for i in range(len(pp)): q=pp[(i+1)%len(pp)]; n+= [pp[i]+(q-pp[i])*t for t in np.linspace(0,1,12,endpoint=False)]
    n=np.array(n); r=F(n); lo=r.min(0)-6; hi=r.max(0)+6; W,H=[int((hi-lo)[i]*s) for i in (0,1)]
    # nghịch đảo: khớp từ lưới dày để hai chiều nhất quán
    gx,gy=np.meshgrid(np.linspace(pp[:,0].min()-150,pp[:,0].max()+150,34),np.linspace(pp[:,1].min()-150,pp[:,1].max()+150,34)); gs=np.c_[gx.ravel(),gy.ravel()]; gd=F(gs); inv=RBFInterpolator(gd,gs,kernel='thin_plate_spline',smoothing=0)
    M=260; ux,uy=np.meshgrid((np.arange(M)+.5)*W/M-.5,(np.arange(M)+.5)*H/M-.5); q=inv(np.c_[ux.ravel()/s+lo[0],uy.ravel()/s+lo[1]]).astype(np.float32); mx=cv2.resize(q[:,0].reshape(M,M),(W,H),interpolation=cv2.INTER_LINEAR); my=cv2.resize(q[:,1].reshape(M,M),(W,H),interpolation=cv2.INTER_CUBIC)
    # tỉ lệ thu nhỏ: làm mờ trước cho khỏi răng cưa
    sc=np.sqrt(abs(np.linalg.det(np.linalg.lstsq(np.c_[a,np.ones(len(a))],b,rcond=None)[0][:2])))*s; src=cv2.GaussianBlur(im,(0,0),.45/sc) if sc<.8 else im
    al=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(al,[pp.astype(np.int32)],255,cv2.LINE_AA)
    if k in('eco','cf'):   # khoảng giấy trắng lớn → trong suốt
        w=(im.min(2)>250).astype(np.uint8); w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((23,23),np.uint8)); w=cv2.dilate(w,np.ones((23,23),np.uint8)); w&=(im.min(2)>246); al[w>0]=0
    if k in('eco','cf'):   # đường, sân màu xám trắng → xám nhựa cho khỏi cháy; hồ đậm hơn
        q=cv2.cvtColor(src,cv2.COLOR_BGR2HSV).astype(np.float32); w1=np.clip((38-q[...,1])/18,0,1)*np.clip((q[...,2]-150)/40,0,1); w1=cv2.GaussianBlur(w1,(0,0),1); q[...,2]*=1-.42*w1; q[...,1]=np.clip(q[...,1]*(1.35 if k=='eco' else 1.05),0,255); src=cv2.cvtColor(q.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR)
    o=cv2.remap(src,mx,my,cv2.INTER_CUBIC); A=cv2.GaussianBlur(cv2.remap(al,mx,my,cv2.INTER_LINEAR),(0,0),1.5); o=cv2.convertScaleAbs(o,alpha=1.0)
    np.savez('/tmp/map_%s.npz'%k,mx=cv2.resize(mx,(W//2,H//2)),my=cv2.resize(my,(W//2,H//2)))
    out=R+f'sodo/kh/{k}.png'; cv2.imwrite(out,np.dstack([o,A])); wm=[X0+lo[0],Y0+lo[1],X0+lo[0]+W/s,Y0+lo[1]+H/s]
    n_=256*2**z; ll=lambda x,y:(float((X0+x)/n_*360-180),float(np.degrees(np.arctan(np.sinh(np.pi*(1-2*(Y0+y)/n_)))))); J[k]={'anh':out,'wm':wm,'z':z,'ring':[ll(*p) for p in r[::3]],'tam':ll(*((lo+hi)/2)),'d':{q:ll(*F(np.array([p],float))[0]) for q,p in DI[k].items()},'co':[W,H]}
    sat=cv2.imread(R+f'tainguyen/n_{k}.jpg'); h_,w_=sat.shape[:2]; T=np.float32([[1/s,0,lo[0]],[0,1/s,lo[1]]]); v=cv2.warpAffine(np.dstack([o,A]),T,(w_,h_),flags=cv2.INTER_AREA); t=v[...,3:]/255.*.62; cv2.imwrite(f'/tmp/k_{k}.jpg',(sat*(1-t)+v[...,:3]*t).astype(np.uint8))
import os; f=R+'sodo/kh/kh.json'; Q=json.load(open(f)) if os.path.exists(f) else {}; Q.update(J); json.dump(Q,open(f,'w')); print({k:(v['tam'],v['co']) for k,v in J.items()})
