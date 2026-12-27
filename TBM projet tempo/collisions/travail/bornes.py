import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/allege"]
import numpy as np
from gltf_np import Modele
D="H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/"
def b(mod,poses,filtre=None,lod=0):
    m=Modele(D+mod+"_LOD%d.gltf"%lod)
    R=[]
    for p in poses:
        d={}
        for n,c,ma,X,I in m.morceaux(p):
            x=X/.0254; lo,hi=x.min(0),x.max(0); d.setdefault(n,[]).append((lo,hi,len(I)))
        R.append({n:(np.min([q[0] for q in v],0),np.max([q[1] for q in v],0),sum(q[2] for q in v)) for n,v in d.items()})
    print("==",mod)
    for n in R[0]:
        if filtre and not any(f in n for f in filtre): continue
        s="  %-26s T%6d"%(n,R[0][n][2])
        for r in R:
            lo,hi,_=r[n]; s+=" | x %6.1f %6.1f y %6.1f %6.1f a %7.1f %7.1f"%(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])
        print(s)
F={"PORTE_CABINE":6.67,"PORTE_PILOTE":5.33,"PORTE_COFFRE":3.33,"ISSUE_SECOURS":4.0}
b("TBM960_FUSELAGE",[{},F],["PORTE","ESC","MP_","RAMPE","ISSUE","HUBLOT","VITR","PARE","GLACE","FUSELAGE","CABINE","KARMAN","QUEUE","GPU","OXY"])
b("TBM960_CAPOT",[{},{"CAPOT_PORTE_G":3.33,"CAPOT_PORTE_D":3.33}])
