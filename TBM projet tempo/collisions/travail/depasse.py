import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/allege"]
import numpy as np
from gltf_np import Modele
for f in ("TBM960_FUSELAGE_LOD4","TBM960_CAPOT_LOD0","TBM960_HELICE_LOD0","TBM960_AILE_GAUCHE_LOD0"):
    m=Modele("H:/TBM 980/TBM 960/TBM projet tempo/collisions/essai/"+f+".gltf"); V=[];C={}
    for n,c,ma,X,I in m.morceaux():
        if "ASOBO_material_invisible" in ma.get("extensions",{}): C[n]=X/.0254
        else: V.append(X/.0254)
    V=np.concatenate(V); lo,hi=V.min(0),V.max(0); print(f,"visible",lo.round(1),hi.round(1), "rayon m %.3f"%(np.linalg.norm(hi-lo)/2*.0254))
    a=np.concatenate(list(C.values())); l2,h2=np.minimum(lo,a.min(0)),np.maximum(hi,a.max(0)); print("   avec volumes rayon %.3f"%(np.linalg.norm(h2-l2)/2*.0254))
    for n,x in C.items():
        d=np.maximum(lo-x.min(0),x.max(0)-hi)
        if d.max()>0.05: print("   ",n,x.min(0).round(1),x.max(0).round(1),"depasse",d.round(2))
