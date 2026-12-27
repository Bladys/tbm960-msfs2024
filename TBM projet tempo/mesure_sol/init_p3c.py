import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue
from cam import *
# camera dans le repere propre des cales (pouces, origine = point de contact)
pts=[('AV sommet',(6.35,5.0,7.6),(345,600)),('AV pied avant',(6.3,.2,10.4),(235,714)),('AV pied arriere',(6.3,.2,4.8),(418,725)),('AV sommet loin',(-5.6,5.1,7.4),(340,385)),
('AR sommet',(6.3,5.0,-7.6),(835,630)),('AR pied avant',(6.3,.2,-4.8),(727,738)),('AR pied arriere',(6.3,.2,-10.4),(866,714)),('corde bas',(17.0,.3,0),(600,998))]
P=np.array([q[1] for q in pts],float); uv=np.array([q[2] for q in pts],float); rng=np.random.default_rng(2)
for lib,nom in (([0,1,2,3,4,5,7,8],'f = 1706'),(range(9),'f libre')):
    best=None
    for k in range(120):
        vise=np.array([0,3,0.]); oeil=vise+np.array([rng.uniform(20,130),rng.uniform(20,90),rng.uniform(-40,40)]); R0=base(oeil,vise); p0=np.r_[oeil,vers_w(R0),1706,rng.uniform(200,900),rng.uniform(200,900)]
        try: p,e,Cv,_=ajuste(P,uv,p0,libres=lib,tours=80)
        except Exception: continue
        if profondeur(p,P).min()<0: continue
        c=(e**2).sum()
        if best is None or c<best[0]-1e-6: best=(c,p,e,Cv)
    c,p,e,Cv=best; print(nom,round(c,2),np.round(p,3)); print('  sigma',np.round(np.sqrt(np.diag(Cv)),2))
    for q,x in zip(pts,e): print('  ',q[0],q[2],np.round(x,1))
    np.save('mesure_sol/p3c_init.npy',p)
