import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils")
from v28 import *
M0={c:K.etat(0,None,0,0)[n] for c,n in ((-1,"PORTE_D"),(1,"PORTE_G"))}; f=lambda m,p:(m@np.r_[p,1.0])[:3]
def pos(c,du=0,dv=0,da=0):
    b=K.BIELLE_PORTE[c]; K.BIELLE_PORTE[c]=dict(u=b["u"]+du,v=b["v"]+dv); w=f(np.linalg.inv(M0[c]),np.array(K.accroche(c),float)+(0,0,da)); K.BIELLE_PORTE[c]=b; return w
p2=vue("3l95vt")[0]; vus={"3l95vt":p2,"j7":CAMS["j7"][0],"j9":CAMS["j9"][0]}
for c in (-1,1):
    o=pos(c); print("cote",c,{k:np.round(p(o)[0]) for k,p in vus.items()})
    for d in ((.5,0,0),(0,.5,0),(0,0,1.0)): w=pos(c,*d); print("   d",d,{k:np.round(p(w)[0]-p(o)[0],1).tolist() for k,p in vus.items()})
# moindres carres : (du,dv,da) qui satisfont z1 (644,467) et 3l95vt (axe lu entre 430-520, 180-330 du recadrage : centre (475,215..260) -> px)
from itertools import product
for yy in (200,230,260):
    cible=np.array([344+(475-450)/3.0,793+(yy-450)/3.0]); best=None
    from scipy.optimize import least_squares
    r=lambda q: np.r_[(p2(pos(-1,*q))[0]-cible)/6,(CAMS["j7"][0](pos(-1,*q))[0]-(644,467))/8,(CAMS["j9"][0](pos(-1,*q))[0]-(644,467))/8,np.array(q)/np.array([2,1,3])*.5]
    s=least_squares(r,[0,0,0]); print("cible 960",np.round(cible),"du dv da",np.round(s.x,2),"restes",np.round(s.fun,2))
