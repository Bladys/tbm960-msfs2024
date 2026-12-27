import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente
import numpy as np
from collections import Counter
import pieces_fus_cabine as K, formes as X
def ouvert(p,nom):
    V=np.round(np.asarray(p.v,float)/2e-4).astype(int); u,inv=np.unique(V,axis=0,return_inverse=True); inv=inv.ravel(); c=Counter()
    for f in p.f:
        g=[int(inv[i]) for i in f]; g=[a for i,a in enumerate(g) if a!=g[i-1]]
        if len(g)<3: continue
        for a,b in zip(g,g[1:]+g[:1]): c[(min(a,b),max(a,b))]+=1
    o=[e for e,n in c.items() if n!=2]; tri=sum(len(f)-2 for f in p.f); print(nom,"aretes ouvertes",len(o),"triangles",tri)
    if o: P=np.array([(u[a]+u[b])/2*2e-4 for a,b in o]); print(np.round(P[:12],2))
import inspect
orig=K.X.bloc; n=[0]
def bloc(*a,**k):
    p=orig(*a,**k); n[0]+=1
    V=np.round(np.asarray(p.v,float)/2e-4).astype(int); u,inv=np.unique(V,axis=0,return_inverse=True); inv=inv.ravel(); c=Counter()
    for f in p.f:
        g=[int(inv[i]) for i in f]; g=[x for i,x in enumerate(g) if x!=g[i-1]]
        for x,y in zip(g,g[1:]+g[:1]): c[(min(x,y),max(x,y))]+=1
    o=[e for e,m in c.items() if m!=2]
    if o: print("  bloc",n[0],"ouvert",len(o),"points",len(a[0]),a[1:4],a[4:5],k, "contour",[tuple(np.round(q,2)) for q in a[0]][:8])
    return p
K.X.bloc=bloc
p=K.pied_siege(); ouvert(p,"arriere"); 
p=K.pied_siege(jambes=(-7.55, 2.55), dy=K.DY_M + .55, dh=K.DY_M - 1.1, yf=-12.0, lg=K.RECUL, xe=7.0, vu=-1); ouvert(p,"intermediaire")
