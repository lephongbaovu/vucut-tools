"""Khối nhà theo PHỐI CẢNH thật từng dự án (hình khối, số tầng, màu mái, kiểu mặt đứng) trên nền móng lấy từ sơ đồ mặt bằng"""
import cv2,numpy as np,json,sys
B='/home/claude/bv/'; R='/root/vucut/5duan/sodo/kh/'; KH=json.load(open(R+'kh.json')); c=lambda n:np.ones((n,n),np.uint8)
pg=lambda s,*ps:[np.round(np.array(p,float)/s).astype(np.int32) for p in ps]
hs=lambda a,b:(np.array(a),np.array(b))
for k in (sys.argv[1:] or ['cf','ap','eco','pal','era']):
    f={'cf':'cf.jpg','ap':'ap-1.png','eco':'eco-1.png','pal':'pal-1.png','era':'era.jpg'}[k]; im=cv2.imread(B+f); H=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=np.load(f'/tmp/map_{k}.npz'); mx,my=m['mx'],m['my']; h,w=mx.shape; wm=KH[k]
    px=(wm['wm'][2]-wm['wm'][0])*156543.03*np.cos(np.radians(12.7))/2**wm['z']/w; r_=np.median(np.hypot(np.diff(mx,axis=1),np.diff(my,axis=1))); mp=px/r_   # mét / px sơ đồ
    sh=im.shape[:2]; hh=np.zeros(sh,np.float32); gg=np.zeros(sh,np.uint8); mm=np.zeros(sh,np.uint8); rr=np.zeros_like(im); rng=np.random.default_rng(4); G=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    def poly(*ps): q=np.zeros(sh,np.uint8); [cv2.fillPoly(q,[p],255) for p in ps]; return q
    def mau(rg,dong,mo,nho,le=False):
        q=cv2.inRange(H,*rg)
        if le: q=cv2.erode(q,np.uint8([[0,1,0],[1,1,1],[0,1,0]]))
        else: q=cv2.morphologyEx(cv2.morphologyEx(q,cv2.MORPH_CLOSE,c(dong)),cv2.MORPH_OPEN,c(mo))
        n,lb,st,_=cv2.connectedComponentsWithStats(q,connectivity=4); keep=np.zeros(n,np.uint8); keep[1:]=st[1:,4]*mp*mp>nho
        return keep[lb]*255,lb,st
    dt=lambda q:cv2.distanceTransform((q>0).astype(np.uint8),cv2.DIST_L2,5)*mp
    def dat(q,cao,g,mt,rgb):
        z=(q>0)&(hh==0) if np.ndim(cao)==0 or True else q>0; hh[z]=(cao if np.ndim(cao)==0 else cao[z]); gg[z]=g; mm[z]=mt; rr[z]=(np.array(rgb[::-1]) if np.ndim(rgb)==1 else rgb[z])
    def de(q,cao,g,mt,rgb): hh[q>0]=0; dat(q,cao,g,mt,rgb)
    gach=lambda rgb,q,do=.86:(np.array(rgb[::-1],np.float32)*np.where((cv2.morphologyEx(G,cv2.MORPH_BLACKHAT,c(7))>26)&(q>0),do,1.)[...,None]).astype(np.uint8)   # khe giữa các căn lấy từ nét chia lô
    DOI=lambda d,e,n,r:np.where(d<r,e+(n-e)*np.minimum(d,r-d*0)/r,n)   # mái dốc lên từ mép vào nóc
    if k=='era':   # 4 tầng, khung than chì + gỗ, mái dốc xám tím, sân thượng xanh ở giữa hai dãy
        kh_=[[(x0,y0),(x1,y0),(x1,y1),(x0,y1)] for a0,a1,b0,b1 in((228,264,275,315),(343,382,389,430),(457,498,504,544),(571,612,618,658)) for x0,x1,y0,y1 in((536,650,a0,a1),(536,650,b0,b1),(658,731,a0,a1),(658,731,b0,b1),(733,772,a0-1 if a0>300 else a1+2,b1))]
        kh_+=[[(731,228),(772,228),(772,264),(731,264)],[(811,614),(951,539),(968,574),(828,650)],[(955,537),(1086,467),(1103,501),(972,572)],[(1086,461),(1119,443),(1141,481),(1107,501)]]
        for p_ in kh_: q=poly(*pg(.1875,p_)); d=dt(q); dat(q,np.where(d<.5,13.,13.3+2.9*np.clip((d-.5)/4.,0,1)),1,8,np.full_like(im,(110,106,116)))
        z_=im//2; z_[hh>0]=z_[hh>0]+np.uint8([0,90,0]); cv2.imwrite('/tmp/era_q.png',z_[::2,::2])
        q=poly(*pg(.24,[(645,878),(828,878),(828,930),(645,930)],[(846,878),(993,878),(993,930),(846,930)],[(1058,872),(1265,767),(1283,815),(1080,922)],[(1277,760),(1480,648),(1508,688),(1298,808)])); d=dt(q); dat(q,13.2+2.6*np.clip(d/6,0,1),2,8,np.full_like(im,(110,106,116)))
        q=poly(*pg(.24,[(1066,426),(1145,392),(1160,410),(1254,598),(1176,640)])); dat(q,17.,3,16,(150,158,168)); q=poly(*pg(.24,[(1105,440),(1140,424),(1168,480),(1132,498)])); de(q,19.5,3,4,(128,136,148))
        dat(poly(*pg(.24,[(1068,715),(1125,668),(1145,690),(1080,745)])),8.5,4,2,(226,226,224))
        cay=[(28,70,40),(60,255,230)]
    if k=='pal':   # Indochine 5 tầng mái ngói xám tím; vườn mái giữa dãy; tháp 35 tầng trắng; khách sạn 25 tầng lưới trắng; NOXH mái cỏ
        a=mau(hs((36,90,190),(50,170,255)),25,19,300)[0]; b=mau(hs((15,80,220),(24,150,255)),25,19,300)[0]; v=mau(hs((97,60,200),(106,120,255)),25,19,300)[0]; U=cv2.morphologyEx(cv2.bitwise_or(a,b),cv2.MORPH_CLOSE,c(int(3.5/mp)|1)); U[v>0]=0
        n,lb,st,_=cv2.connectedComponentsWithStats(U); [U.__setitem__(lb==i,0) for i in range(1,n) if st[i,4]*mp*mp<500]; d=dt(U)
        nh=np.where(d<5.5,15.2+3.6*d/5.5,np.where(d<10.5,18.8-3.4*(d-5.5)/5,14.2)); cr=gach((142,124,130),U); vuon=(d>=10.5); cr[vuon]=(66,118,84); 
        for q,g in((cv2.bitwise_and(U,cv2.dilate(a,c(int(2/mp)|1))),1),(U,2)): dat(q,nh,g,9,cr)
        d=dt(v); dat(v,np.where(d<5,15.2+3.6*d/5,18.8-1.5*np.clip((d-5)/5,0,1)),3,9,gach((142,124,130),v))
        dat(poly(*pg(.41,[(1207,478),(1262,478),(1262,572),(1316,628),(1282,664),(1207,592)])),121.,4,14,(150,150,152)); de(poly(*pg(.41,[(1216,490),(1254,490),(1254,566),(1216,566)])),127.,4,14,(122,122,126)); dat(poly(*pg(.41,[(1186,436),(1262,436),(1268,570),(1322,634),(1262,696),(1186,606)])),9.,4,13,(86,126,66))
        dat(poly(*pg(.41,[(1338,452),(1415,447),(1428,488),(1385,552),(1348,518)])),88.,6,15,(224,228,232)); de(poly(*pg(.41,[(1350,464),(1404,460),(1412,488),(1380,532),(1356,508)])),94.,6,4,(238,240,242)); dat(poly(*pg(.41,[(1274,434),(1492,434),(1440,502),(1322,626),(1274,572)])),13.,6,13,(92,134,70))
        q=poly(*pg(.41,[(580,605),(630,560),(785,722),(738,775)],[(752,795),(800,748),(900,850),(850,900)])); dat(q,23.5,5,13,(98,146,62)); de(poly(*pg(.41,[(632,632),(652,614),(676,640),(656,658)],[(700,700),(720,682),(742,706),(722,724)],[(812,822),(834,802),(856,824),(834,846)])),27.,5,4,(232,232,228))
        cay=[(30,80,70),(60,255,230)]
    if k=='ap':   # 3 tầng tân cổ điển trắng, mái mansard xám đậm
        q=mau(hs((97,60,215),(106,110,255)),25,31,200)[0]; d=dt(q); dat(q,np.where(d<2.6,9.8+2.5*d/2.6,12.3),2,10,gach((78,80,90),q)); 
        q=poly(*pg(.38,[(530,155),(590,115),(755,115),(790,165),(750,195),(560,195)],[(400,265),(520,178),(545,200),(425,292)],[(545,245),(740,238),(742,292),(547,297)],[(760,200),(795,180),(850,265),(800,295)],[(380,418),(488,418),(488,480),(380,480)],[(505,388),(612,388),(612,448),(505,448)],[(685,388),(815,388),(815,450),(685,450)],[(832,415),(965,415),(965,480),(832,480)],[(988,390),(1112,390),(1112,450),(988,450)])); dat(q,19.5,3,11,(176,180,186)); d=dt(q); de(((d>4.2)&(q>0)).astype(np.uint8),21.,3,4,(150,154,162))
        q=mau(hs((165,120,150),(179,255,255)),25,31,60)[0]; d=dt(q); dat(q,6.5+2.6*np.clip(d/5,0,1),5,11,(178,74,62)); cay=[(30,80,60),(60,255,220)]
    if k=='cf':   # Tesla 1 trệt 3 lầu, Cantata 1 trệt 4 lầu: trắng kem, lam gỗ sẫm, mái bằng có giàn lam; khách sạn cong 10 tầng; bảo tàng mái cong nhà dài
        t=mau(hs((12,110,215),(20,170,255)),13,15,400)[0]; s=mau(hs((95,30,225),(107,95,255)),13,15,400)[0]
        for q,g,e in((t,1,14.2),(s,2,17.6)):
            d=dt(q); o=gach((206,172,146),q,.72); o[(d>1.2)&(d<4.6)]=(o[(d>1.2)&(d<4.6)]*np.array([.62,.60,.62])).astype(np.uint8); dat(q,np.where(d<1.2,e-1.6,np.where(d<4.6,e+1.2,e)),g,12,o)
        q=mau(hs((3,110,120),(14,190,190)),13,15,150)[0]; d=dt(q); bt=cv2.dilate(poly(*pg(.27,[(1330,600),(1465,600),(1465,740),(1330,740)])),c(3)); q1=cv2.bitwise_and(q,bt); dat(q1,6+7.5*np.clip(d/7,0,1)**.7,3,16,(176,166,152))
        dat(cv2.bitwise_and(q,~bt),7+2.6*np.clip(d/5,0,1),5,11,(150,92,66)); q=mau(hs((4,90,70),(16,190,135)),13,15,150)[0]; q[bt>0]=0; d=dt(q); dat(q,7+2.6*np.clip(d/5,0,1),5,11,(150,92,66))
        q=poly(*pg(.27,[(1412,312),(1440,308),(1458,330),(1456,380),(1438,462),(1424,455),(1418,400),(1410,350)])); q=cv2.GaussianBlur(q,(0,0),14); q=((q>127)*255).astype(np.uint8); d=dt(q); dat(q,np.where(d<1.5,37.,35.),4,13,(188,190,190))
        cay=[(36,70,120),(75,190,235)]
    if k=='eco':   # tân cổ điển trắng 4 tầng, mái ngói đất nung nhạt; biệt thự trắng mái ghi sáng
        a=cv2.bitwise_or(mau(hs((117,28,170),(132,75,235)),9,9,250)[0],mau(hs((50,18,205),(75,60,245)),9,9,250)[0]); a[380:660,2320:2620]=0; b=mau(hs((95,55,190),(104,130,250)),9,9,250)[0]; b[820:960,2120:2300]=0
        for q,g,e in((a,1,13.4),(b,2,13.0)): d=dt(q); dat(q,np.where(d<1.,e-.9,np.where(d<5.5,e+1.9*(d-1)/4.5,e+1.9-1.9*np.clip((d-5.5)/3.5,0,1))),g,11,gach((206,158,124),q,.8))
        q,lb,st=mau(hs((4,110,200),(11,190,250)),0,0,0,True); o=np.zeros(sh,np.uint8)
        for i in range(1,len(st)):
            x,y,A,Bb,s_=st[i]
            if s_<500 or A>140 or Bb>140: continue
            p=np.argwhere(lb[y:y+Bb,x:x+A]==i)[:,::-1].astype(np.float32)+np.float32([x,y]); r=cv2.minAreaRect(p); cv2.fillPoly(o,[cv2.boxPoints((r[0],(r[1][0]*.7,r[1][1]*.7),r[2])).astype(np.int32)],255)
        s=cv2.erode(mau(hs((0,60,130),(8,125,200)),9,9,200)[0],c(9)); s[o>0]=0
        for q in(o,s): d=dt(q); dat(q,np.where(d<1.6,11.2+1.6*d/1.6,12.8+.9*np.clip((d-1.6)/3,0,1)),3,11,gach((204,204,204),q,.84))
        q=poly(*pg(.46,[(785,728),(865,667),(880,680),(800,740)],[(828,758),(945,680),(958,695),(838,770)],[(895,648),(925,630),(958,680),(930,694)])); dat(q,17.,5,11,(196,190,182))
        q=poly(*pg(.46,[(515,765),(580,717),(592,740),(530,780)],[(562,790),(610,758),(622,775),(572,808)],[(870,910),(890,905),(918,960),(900,970)],[(922,885),(942,878),(985,945),(962,952)],[(955,865),(972,855),(1015,920),(990,925)],[(1003,830),(1025,822),(1048,865),(1025,875)],[(1035,805),(1075,785),(1085,803),(1045,828)],[(905,965),(925,957),(962,1015),(940,1022)])); dat(q,32.,4,11,(206,206,204)); cay=[(30,60,60),(70,255,235)]
    gr=cv2.inRange(H,*map(np.array,cay)); gr[cv2.dilate((hh>0).astype(np.uint8),c(9))>0]=0; A=cv2.resize(cv2.imread(R+k+'.png',cv2.IMREAD_UNCHANGED)[...,3],(w,h),interpolation=cv2.INTER_AREA)
    if k in('pal','era'): vv=cv2.erode(((hh>0)&(rr[...,1]>rr[...,2]+20)).astype(np.uint8)*255,c(5))
    rm=lambda a,t=cv2.INTER_NEAREST:cv2.remap(a,mx,my,t); vv=rm(vv) if k in('pal','era') else None; hh,gg,mm,rr,gr=[rm(a) for a in(hh,gg,mm,rr,gr)]; gr=cv2.morphologyEx(gr,cv2.MORPH_OPEN,c(3)); n=0
    def cay_(mask,S,r0,r1,bo,nen=False):
        global n
        for iy in range(int(h*px/S)):
            for ix in range(int(w*px/S)):
                x=(ix+rng.uniform(.1,.9))*S/px; y=(iy+rng.uniform(.1,.9))*S/px; r=rng.uniform(r0,r1)/px; X,Y=int(x),int(y); q=int(r)+1
                if X-q<0 or Y-q<0 or X+q>=w or Y+q>=h or mask[Y,X]==0 or A[Y,X]<250 or rng.random()<bo: continue
                s=np.s_[Y-q:Y+q+1,X-q:X+q+1]
                if not nen and ((hh[s]>0)&(gg[s]!=8)).any(): continue
                yy,xx=np.mgrid[-q:q+1,-q:q+1]; d=np.hypot(xx,yy)/r; i=d<1; b=np.clip(1-d*d,0,1)**.5; t=rng.uniform(.75,1.3); co=(np.array([40,92,58])*t+(b[...,None]-.5)*24).clip(0,255)
                if nen: i&=(mask[s]>0); hh[s][i]=hh[Y,X]+(r*px)*(.3+1.1*b[i]); rr[s][i]=co[i]
                else: v=(r*px)*(.8+1.5*b); i&=v>hh[s]; hh[s][i]=v[i]; gg[s][i]=8; mm[s][i]=5; rr[s][i]=co[i]
                n+=1
    cay_(gr,5.2,1.7,2.9,.3)
    if vv is not None: cay_(vv,2.6,.7,1.3,.35,True)
    hh[A<200]=0; print(k,'mét/px sơ đồ %.3f'%mp,'cây',n,{int(g):round(float((gg==g).mean()*100),1) for g in range(1,9)}); np.savez_compressed(R+k+'_khoi.npz',h=hh,g=gg,m=mm,r=rr[...,::-1]); cv2.imwrite(f'/tmp/kh_{k}.jpg',cv2.resize(np.where(hh[...,None]>0,rr,cv2.imread(R+k+'.png')[::2,::2][:h,:w]//2),None,fx=1100/max(h,w),fy=1100/max(h,w),interpolation=cv2.INTER_AREA))
