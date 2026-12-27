import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene
S=Scene(["CABINE"],{},livree=None,niveau=0,dossier=PR+"model")
def comps(tri):
    V=np.round(tri.reshape(-1,3),4); u,inv=np.unique(V,axis=0,return_inverse=True); inv=inv.reshape(-1,3); par=np.arange(len(u))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for t in inv:
        for b in t[1:]:
            x,y=f(t[0]),f(b)
            if x!=y: par[y]=x
    return np.array([f(t[0]) for t in inv])
for p in S.pieces:
    if p["mat"] not in ("TBM960_SIEGES_CUIR",): continue
    s=slice(p["deb"],p["deb"]+p["n"]); P=S.P[s]; G=S.G[s]; A=S.A[s]; c=comps(P)
    print("BANDES: morceaux (x>0, z<-5.3) ; aire cm2 ; part tournee vers le bas/arriere")
    for k in np.unique(c):
        g=c==k; Q=P[g].reshape(-1,3); m=Q.mean(0)
        if m[2]>-5.3 or A[g].sum()<60e-4 or m[0]<-.02: continue
        down=A[g][G[g][:,1]<-.2].sum()/A[g].sum(); up=A[g][G[g][:,1]>.2].sum()/A[g].sum()
        print(" x %.2f %.2f y %.2f %.2f z %.2f %.2f  %.0f cm2  bas %.0f%% haut %.0f%% tris %d"%(*np.ravel(np.c_[Q.min(0),Q.max(0)]),A[g].sum()*1e4,down*100,up*100,g.sum()))
