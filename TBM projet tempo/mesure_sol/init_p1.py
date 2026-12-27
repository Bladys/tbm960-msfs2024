import sys; sys.path.insert(0,'mesure_sol')
import numpy as np
from cam import *
S=np.array([0,.631,-117.998])
pts=[('arret',(143.465,-14.1,98.9),(1281,17)),('marche',(148.35,-15.05,98.0),(1325.5,25)),('bp arret',(152.75,-15.0,97.75),(1373,26)),('selecteur',(157.44,-14.5,98.5),(1424,22)),
('platine bg',(143.41,-30.65,99.0),(1275,196)),('platine bd',(156.59,-30.65,99.0),(1411,197)),('platine hg',(143.41,-19.68,99.0),(1283,78)),('platine hd',(156.59,-19.68,99.0),(1417,78)),
('moyeu AV_D',(128.7,-45.264,87.12),(1083,326)),('moyeu AR_D',(128.0,-42.53,32.0),(970,215)),
('fiche',(20.17,-23.05,-69.83),(62,80)),('roue princ G',(76.26,-45.9,-153.0),(583,162))]
P=np.array([np.array(q[1])+(S if q[0] not in('fiche','roue princ G') else 0) for q in pts],float); uv=np.array([q[2] for q in pts],float); best=None; rng=np.random.default_rng(1)
for k in range(150):
    oeil=np.array([rng.uniform(60,220),rng.uniform(-30,60),rng.uniform(30,220)]); vise=np.array([100,-40,-60.]); f=rng.uniform(900,2600)
    R=base(oeil,vise); p0=np.r_[oeil,vers_w(R),f,rng.uniform(400,1300),rng.uniform(100,900)]
    try: p,e,C,w=ajuste(P,uv,p0,libres=range(9),tours=80)
    except Exception as x: continue
    c=(e**2).sum()
    if profondeur(p,P).min()<0: continue
    if best is None or c<best[0]-1e-6: best=(c,p,e,C); print(k,c,np.round(p,3))
c,p,e,C=best
print('sigma',np.round(np.sqrt(np.diag(C)),2))
for q,x in zip(pts,e): print(q[0],q[2],np.round(x,1))
np.save('mesure_sol/p1_init.npy',p)
