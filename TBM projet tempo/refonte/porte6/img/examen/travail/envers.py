import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene
S=Scene(["CABINE","COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model")
d=(S.G*S.N.mean(1)).sum(1)
# signe attendu : celui de la grande majorite
print("part globale de triangles avec d<0 :",float(S.A[d<0].sum()/S.A.sum()))
for k,p in enumerate(S.pieces):
    s=slice(p["deb"],p["deb"]+p["n"]); b=d[s]<-0.3; a=S.A[s]
    if b.any() and a[b].sum()>3e-4:
        P=S.P[s][b].reshape(-1,3)
        print(p["module"],p["noeud"],p["mat"],"envers %d/%d tris, %.0f cm2 sur %.0f ; deux faces=%s ; x %.2f %.2f y %.2f %.2f z %.2f %.2f"%(b.sum(),p["n"],a[b].sum()*1e4,a.sum()*1e4,p["deux"],*np.ravel(np.c_[P.min(0),P.max(0)])))
