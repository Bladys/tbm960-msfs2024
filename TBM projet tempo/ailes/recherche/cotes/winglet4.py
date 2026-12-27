import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import json, numpy as np
from winglet3 import ymoy, moy, ext, inn, res_
from camera import Cam
from hfaile import versH
C=Cam('fhahf554'); J=json.load(open('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/winglet_hf554.json')); print({k:len(v) for k,v in J.items()})
eo=res_(ext,200)
def yext(h): o=np.argsort(eo[:,1]); return np.interp(h,eo[o,1],eo[o,0])
def pt(uv,zs,surf='moy',k=1.):
    """rayon de la photo F-HAHF coupe la surface extrudee |y| = g(h) ; zs : hauteur du sommet (m, repere plan) ; k : facteur d echelle vertical"""
    f=ymoy if surf=='moy' else yext; o=C.pos; d=C.dir([uv])[0]; best=None
    for h in np.linspace(.01,-.60,611):
        x=f(h)/.0254; t=(x-o[0])/d[0]; q=o+d*t; b=(47.80-q[2])/39.8203; z=(q[1]+.9306*b+58.68)/39.8203; b=(47.80-.9306*z-q[2])/39.8203; z=(q[1]+.9306*b+58.68)/39.8203; e=z-(zs+h)
        if best is None or abs(e)<abs(best[0]): best=(e,h,b,f(h))
    return best
# hauteur du sommet : imposee pour que le coin avant tombe a h=0
zs=None
for z in np.arange(2.10,2.20,.001):
    e=pt((2336.5,918),z)
    if zs is None or abs(e[1])+abs(e[0])<zs[0]: zs=(abs(e[1])+abs(e[0]),z,e)
print('sommet F-HAHF z =',round(zs[1],3),zs[2]); zs=zs[1]
T=[]
for n,surf in (('LE','moy'),('BF','moy')):
    L=[p[:2] for p in J[n]]; R=[pt(p,zs,surf) for p in L]; print(n); 
    for p,r in list(zip(L,R))[::max(1,len(L)//16)]: print('   px %s -> h %.3f |y| %.3f bras %.3f (ecart %.3f)'%(np.round(p,1),r[1],r[3],r[2],r[0]))
for uv in ((2457,929),(2429,1000),(2380,1100),(2319,1200),(2305,1228)): r=pt(uv,zs); print('BF main',uv,'h %.3f |y| %.3f bras %.3f'%(r[1],r[3],r[2]))
for uv in ((2336.5,918),(2246,1000),(2189,1050),(2131,1100),(2117,1112),(2100,1121),(2070,1132)): r=pt(uv,zs); print('BA main',uv,'h %.3f |y| %.3f bras %.3f'%(r[1],r[3],r[2]))
