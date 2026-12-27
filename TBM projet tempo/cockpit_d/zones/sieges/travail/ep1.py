import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src")
import sans_blender, numpy as np, siege as SG
from mailles import Noeud
np.set_printoptions(precision=1,suppress=True,linewidth=200)
c,ts,P,B=SG.dossier(); n=Noeud("dossier")
for p in P: n.panneau(p)
for b in B: print(b["nom"],len(b["f"]),"triangles") if isinstance(b,dict) else None; n.fermeture(**b) if isinstance(b,dict) else n.bouchon(*b)
n.fini(); o,tr,inv=n.controle(); v=n.d["v"]
for e in o: print(v[e[0]],v[e[1]]) if len(o)<80 else None
F=B[0]["surface"]
for s in (0,.5,.9,.95,1): print("s",s); print(F(np.linspace(0,1,8),np.full(8,s)))
