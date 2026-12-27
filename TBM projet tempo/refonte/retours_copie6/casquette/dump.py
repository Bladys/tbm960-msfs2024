# dump.py : triangles de l'avion assemble autour des deux bouts de la casquette, par piece (pouces, repere H)
import sys, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/avion/src"); import gltf_np as G
P=T+"cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; D={}
for q in ("COCKPIT","FUSELAGE","PORTES","CABINE"):
    m=G.Modele(P%q)
    for n,(i,k),mat,X,I in m.morceaux():
        if n.startswith(("TBM960_COL","COL_")): continue
        T_=X[I]/.0254; g=((np.abs(T_[:,:,0]).max(1)>12)&(T_[:,:,1].max(1)>8)&(T_[:,:,1].min(1)<26)&(T_[:,:,2].max(1)>-126)&(T_[:,:,2].min(1)<-94))
        if g.any(): D["%s|%s|%s|%d_%d"%(q[:3],n,mat["name"],i,k)]=T_[g].astype(np.float32)
np.savez_compressed("zone.npz",**D)
for k,v in D.items(): print(k,len(v),v.reshape(-1,3).min(0).round(1),v.reshape(-1,3).max(0).round(1))
