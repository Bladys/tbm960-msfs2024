import sys,collections,numpy as np
sys.path.insert(0,"outils"); sys.argv=["x"]; import image as I, vue as V, vues
D=I.decor(); 
print([k for k in D.__dict__])
P,X=V.rend(D,np.array([9.8,24.4,-137.8]),np.array([24.4,7.9,-116.1]),.45,1280,720,"px")
t=X[...,0].astype(int); M=np.concatenate(D.M)
for x0,x1,y0,y1 in ((605,675,95,170),(500,660,0,100)):
    q=t[y0:y1,x0:x1].ravel(); q=q[q>=0]; C=collections.Counter(D.mj[M[i]]["name"] for i in q); print((x0,x1),C.most_common(6))
    s=np.cumsum([0]+[len(m) for m in D.M]); G=collections.Counter(int(np.searchsorted(s,i,side="right")-1) for i in q); N=getattr(D,"noms",None) or getattr(D,"N",None); print([(k,(N[k] if N and k<len(N) else "?"),c,D.mj[D.M[k][0]]["name"]) for k,c in G.most_common(8)])
