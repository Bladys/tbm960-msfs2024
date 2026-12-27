import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue
from cam import *
from avion import noeud, trs
t=float(sys.argv[1]) if len(sys.argv)>1 else 11.24
C=noeud('TBM960_TRAIN','TRAIN_COULISSANT',{'TRAIN_AVANT':t}); R=noeud('TBM960_TRAIN','TRAIN_ROUE',{'TRAIN_AVANT':t}); M=C@trs((0,-.3820,.0648))
g=lambda x,y,a:(M@np.array([x*.0254,y*.0254,a*.0254,1]))[:3]/.0254; w=lambda x,y,a:(R@np.array([x*.0254,y*.0254,a*.0254,1]))[:3]/.0254
pts=[('AV sommet',g(6.35,5.0,7.6),(345,600)),('AV pied avant',g(6.3,.2,10.4),(235,714)),('AV pied arriere',g(6.3,.2,4.8),(418,725)),('AV sommet loin',g(-5.6,5.1,7.4),(340,385)),
('AR sommet',g(6.3,5.0,-7.6),(835,630)),('AR pied avant',g(6.3,.2,-4.8),(727,738)),('AR pied arriere',g(6.3,.2,-10.4),(866,714)),
('corde bas',g(17.0,.3,0),(600,998)),('moyeu',w(3.0,0,0),(665,560))]
P=np.array([q[1] for q in pts]); uv=np.array([q[2] for q in pts],float); best=None; rng=np.random.default_rng(2)
for k in range(80):
    vise=np.array([0,-50,-46.]); oeil=vise+np.array([rng.uniform(40,130),rng.uniform(20,90),rng.uniform(-30,30)]); R0=base(oeil,vise); p0=np.r_[oeil,vers_w(R0),1706,rng.uniform(200,900),rng.uniform(200,900)]
    try: p,e,Cv,_=ajuste(P,uv,p0,libres=[0,1,2,3,4,5,7,8],tours=80)
    except Exception: continue
    if profondeur(p,P).min()<0: continue
    c=(e**2).sum()
    if best is None or c<best[0]-1e-6: best=(c,p,e,Cv); print(k,round(c,2),np.round(p,3))
c,p,e,Cv=best; print('sigma',np.round(np.sqrt(np.diag(Cv)),2))
for q,x in zip(pts,e): print(q[0],np.round(q[1],2),q[2],np.round(x,1))
np.save('mesure_sol/p3_init.npy',p)
