import pymupdf as fitz,numpy as np,math,json,sys
from ve import *
from scipy.optimize import least_squares
d=fitz.open('/mnt/user-data/uploads/260612__enCity_UDI_BMT__Bao_Cao_Cuoi_Ky.pdf'); p=d[58]
def pts(q):
    o=[]
    for it in q['items']:
        if it[0]=='l': o+=[it[1],it[2]]
        elif it[0]=='c': o+=[fitz.Point(*[(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e for a,b,c,e in zip(*it[1:5])]) for t in np.linspace(0,1,12)]
    return np.array([(z.x,z.y) for z in o])
for i,q in enumerate(p.get_drawings()):
    r=q['rect']
    if r.x0>590 and max(r.width,r.height)>60 : print(i,q['type'],[round(v) for v in r],len(q['items']),'mau',[round(v,2) for v in q['color'] or ()],'day',[round(v,2) for v in q.get('fill') or ()],q.get('width'),q.get('dashes'))
    elif r.x0>590 and q.get('fill') and min(q['fill'])>.95 and 8<r.width<20: print('tron',i,[round(v,1) for v in r])
