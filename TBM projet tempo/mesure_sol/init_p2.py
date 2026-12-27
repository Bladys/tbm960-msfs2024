import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, cam
from cam import *
# chariot -> avion (cotes_gpu.py), mm lus sur la planche -> pouces
IN=25.4
t=-.005345; u=np.array([0,t,1])/np.hypot(1,t); v=np.array([0,1,-t])/np.hypot(1,t)
def hauteur(h): h=np.asarray(h,float); return np.where(h>600,600+.805*(h-600),h)
O=np.array([150.,-54+(98.998+46.3)*t,98.998])
def pt(s,h,lat): return O+np.array([lat/IN,0,0])+v*float(hauteur(h))/IN+u*(-s/IN)
pts=[
 ('moyeu AR', pt(1703,302,466+92), (1074,672)),
 ('moyeu AV', pt(303,240,455+87), (386,751)),
 ('feu cote', np.array([164.68,-29.83,62.05]), (702,519)),
 ('phare g', np.array([172.8,-34.93,97.4]), (233,637)),
 ('anneau AV g', pt(427,1578+40/.805,308), (421,112)),
 ('anneau AR g', pt(1787,1572+45/.805,308), (1112,110)),
 ('anneau AV d', pt(427,1578+40/.805,-308), (425,83)),
 ('anneau AR d', pt(1787,1572+45/.805,-308), (1019,82)),
 ('dome AVd', np.array([137.48,.85,87.88]), (361,90)),
 ('dome ARg', np.array([162.52,.85,22.13]), (1193,123)),
 ('catadioptre', pt(398,506.5,566), (429,628)),
 ('oeillet loquet', pt(180,1099,376), (295,352)),
]
P=np.array([q[1] for q in pts]); uv=np.array([q[2] for q in pts],float)
best=None
rng=np.random.default_rng(0)
for k in range(60):
    oeil=np.array([rng.uniform(230,420),rng.uniform(0,90),rng.uniform(0,120)]); vise=np.array([150,-25,60.]); f=rng.uniform(700,3500)
    R=base(oeil,vise); p0=np.r_[oeil,vers_w(R),f,682,433]
    p,e,C,w=ajuste(P,uv,p0,libres=range(7)); c=(e**2).sum()
    if best is None or c<best[0]: best=(c,p,e); print(k,c,np.round(p,3))
c,p,e=best
p,e,C,w=ajuste(P,uv,p,libres=range(9)); print('9 param', (e**2).sum(), np.round(p,3)); print('sigma',np.round(np.sqrt(np.diag(C)),2))
for q,x in zip(pts,e): print(q[0],np.round(q[1],2),q[2],np.round(x,1))
np.save('mesure_sol/p2_init.npy',p)
