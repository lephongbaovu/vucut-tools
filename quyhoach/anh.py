import sys,json,math; sys.path.insert(0,'/root/.vucut/tools'); import vc as P
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
# hệ toạ độ chung: suy từ _t3d_bando
r=None
S=P._dtinh(); r=max(S[P._pick(S,'Buôn Đôn')]['r'],key=len); px=[P._wm(x,y,14) for x,y in r]; xs,ys=[p[0] for p in px],[p[1] for p in px]; m=(max(xs)-min(xs))*.02; x0,x1,y0,y1=min(xs)-m,max(xs)+m,min(ys)-m,max(ys)+m; k=16/(x1-x0); cx,cy=(x0+x1)/2,(y0+y1)/2
def inv(x,z):
    X,Y=x/k+cx,z/k+cy; n=256*2**14; return X/n*360-180, math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/n))))
def w2(x,z,Z): s=2**(Z-14); return (x/k+cx)*s,(z/k+cy)*s
def mieng(x,z,R,Z,f,W=None):      # ô vuông ±R đơn vị quanh (x,z)
    a=w2(x-R,z-R,Z); b=w2(x+R,z+R,Z); im=P._tiles(Z,a[0],a[1],b[0],b[1]); im=im.resize((W,W),Image.LANCZOS) if W else im; im.convert('RGB').save(f,quality=93); print(f,im.size,inv(x,z)); return im
if __name__=='__main__':
    print('km/đv',(1/k)*156543.03*.9747/2**14/1000, P._pick(S,'Buôn Đôn'))
    T=json.load(open('/root/vucut/buondon/s3d/t3d_mot_358f8706/data.json'))['sb']['tam']; J=json.load(open('/root/vucut/buondon/s3d/t3d_bd_45eff60d/data.json'))['bd']
    print('TT',T,inv(*T)); mieng(*T,.5,16,'/tmp/tst/m0.jpg',900); mieng(*J['ck'],.5,16,'/tmp/tst/m1.jpg',900); ll=lambda lo,la:((P._wm(lo,la,14)[0]-cx)*k,(P._wm(lo,la,14)[1]-cy)*k)
    mieng(*ll(107.786,12.893),.5,16,'/tmp/tst/m2.jpg',900)
