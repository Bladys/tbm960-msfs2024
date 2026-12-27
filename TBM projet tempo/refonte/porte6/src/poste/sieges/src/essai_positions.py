import sys, itertools, math; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K, croise as X
from scipy.spatial import cKDTree
K.finitions(); N={n.nom:n for n in K.siege()}; F=X.triangles([l for n in K.masques()+K.casque() for l in n.lots]); T={k:X.triangles(n.lots) for k,n in N.items()}; piv=np.array([0,-137.0,-75.0]); arb=cKDTree(F.reshape(-1,3))
def tourne(P,deg): t=math.radians(deg); c,s=math.cos(t),math.sin(t); q=P-piv; return np.stack([q[...,0],q[...,1]*c+q[...,2]*s,-q[...,1]*s+q[...,2]*c],-1)+piv
print("sens : le haut du dossier recule de", (tourne(np.array([[0,450.0,-200]]),15)-np.array([[0,450.0,-200]])).round(0))
pire={}
for av,ha,do in itertools.product((-125,-90,-60,-30,0,35,70),(-15,0,25),(0,7.5,15)):
    d=np.array([0,ha,av]); S=[T["SIE_005_01_DOSSIER"]]+([T["SIE_006_01"]] if "SIE_006_01" in T else []); A=np.concatenate([tourne(x,do) for x in S])+d; n,p=X.croise(A,F); m,_=arb.query(A.reshape(-1,3)[::3]); 
    if n or m.min()<8: print("avance %4d hauteur %3d inclinaison %4.1f : %4d croisements, distance %.1f mm %s"%(av,ha,do,n,m.min(),p.mean(0).round(0) if n else ""))
