import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
from rendu import Scene
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],{},livree=None,niveau=0,dossier=T+"cockpit_d/integration/final/projet/model",q=64)
R={}
for i,p in enumerate(S.pieces):
    g=S.M==i
    if not g.any(): continue
    V=S.P[g].reshape(-1,3)/.0254; k=(p["module"],p["noeud"],p["mat"]); R[k]=(int(g.sum()),V.min(0).round(1).tolist(),V.max(0).round(1).tolist())
for k,(n,a,b) in sorted(R.items()):
    if n>300 and (max(b[0]-a[0],b[1]-a[1],b[2]-a[2])>14): print(*k,n,a,b)
np.savez(T+"refonte/porte6/src/travail/modele_actuel.npz",P=S.P.astype(np.float32),M=S.M.astype(np.int32),noms=np.array(["%s|%s|%s"%(p["module"],p["noeud"],p["mat"]) for p in S.pieces]))
