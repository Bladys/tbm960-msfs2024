import sys; sys.modules["scipy"] = None
from unittest.mock import MagicMock
for m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry","formes"): sys.modules[m]=MagicMock()
sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
import numpy as np, pieces_fus_peau as P, pieces_fus_vitrage as PV, rubans as RB
print({k:RB.B[k]["haut_mm"] for k in ("rivets_peau_19","rivets_peau_28","rivets_peau_16","joint_tole","mastic_peint")})
q=np.concatenate([PV.K0.point(np.asarray(c,float)) for c,_,_ in PV.joints_cadre()]); print("cadre x",q[:,0].min().round(1),q[:,0].max().round(1),"a",q[:,2].min().round(1),q[:,2].max().round(1))
n=0; perdu=0
for l in P.traces():
    Q=np.array(l["P"]); 
    if l["genre"]=="joint" or len(Q)<3: continue
    R=P._hors_cadre([Q],"rivets"); a=np.linalg.norm(np.diff(Q,axis=0),axis=1).sum(); b=sum(np.linalg.norm(np.diff(r,axis=0),axis=1).sum() for r in R)
    if a-b>.05: n+=1; perdu+=a-b; print("coupe %.1f sur %.1f po en %d morceaux, points %d -> %d, vers"%(a-b,a,len(R),len(Q),sum(map(len,R))),Q[len(Q)//2].round(1))
print(n,"rangs coupes",round(perdu,1),"po")
