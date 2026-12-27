import sys,json,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src"]; import peau as K
from collections import defaultdict
Z=np.load(T+"refonte/porte6/src/travail/cab_montage/avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"]))
for n in ("SIE_023_02","SIE_023_01"):
    X=np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in meta if p["noeud"]==n]); V=X.reshape(-1,3); u,inv=np.unique(np.round(V,3),axis=0,return_inverse=True); inv=inv.ravel(); Tt=inv.reshape(-1,3)
    # composantes
    par=list(range(len(u)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for a,b,c in Tt: par[f(a)]=f(b); par[f(b)]=f(c)
    r=np.array([f(i) for i in range(len(u))]); q,e=K.vers_carte(u)
    for k in np.unique(r):
        g=r==k; print(n,"comp",int(g.sum()),"sommets", "s",q[g,0].min().round(1),q[g,0].max().round(1),"a",q[g,1].min().round(1),q[g,1].max().round(1),"e",e[g].min().round(1),e[g].max().round(1))
        if g.sum()<60: continue
        # grande coupe : tri par angle, profils
        o=(q[g].min(0)+q[g].max(0))/2; d=q[g]-o; th=np.degrees(np.arctan2(d[:,1],d[:,0])); rr=np.hypot(*d.T)*25.4; ee=e[g]
        for t0 in (0,40,90,135,180,-90,-45):
            w=np.abs((th-t0+180)%360-180)<7; j=np.argsort(-rr[w]); print("   angle",t0,[(round(float(x),1),round(float(y),1)) for x,y in zip(rr[w][j],ee[w][j])][:26])
