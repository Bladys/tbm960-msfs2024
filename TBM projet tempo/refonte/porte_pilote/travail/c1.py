import sys, os, json, time
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"); sys.path.insert(0, os.path.dirname(sys.path[0]))
import numpy as np, bpy
t=time.time()
import pieces_fus_porte_pilote as P
from pieces_fus_porte_pilote import *
print("import %.1f"%(time.time()-t)); t=time.time()
B=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json")); print(type(B), list(B.keys()) if isinstance(B,dict) else B[:2])
for k,v in (B.items() if isinstance(B,dict) else []): print(k, (len(v), v[0]) if hasattr(v,"__len__") and not isinstance(v,str) else v)
REL(np.zeros((1,3))+[21,20,-122]); print("relief %.1f"%(time.time()-t))
for n in ("PP_PENE_AR","PP_PENE_HAUT","PP_PENE_AV"):
    v=MV.PENES[n]; R=rep_pene(n); r=REL(np.array(v["p"])[None])[:,0]; print(n,"p: s %.2f e %.2f d %.2f"%(abs_ex(v["p"]),r[3],r[2]))
for n,s in zip(("PP_PENE_HAUT","PP_PENE_AV"),S_RECEPT):
    v=MV.PENES[n]; M=rep_chant(s,-1.92,.10)@RX; t_=np.linalg.inv(M)@rep_pene(n)@[v["bout"][0],v["y"],v["bout"][1],1]; print(n,"bout dans la gache",t_[:3])
    for y in (-1.28,-.46,.12,t_[1]+.42):
        q=(M@[t_[0],y,.1,1])[:3]; r=REL(q[None])[:,0]; print("   y %.2f -> H %s e %.2f d %.2f"%(y,np.round(q,2),r[3],r[2]))
