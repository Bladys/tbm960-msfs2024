import numpy as np
d=np.load("refonte/retours_copie6/lumiere/reprise/geo.npz"); g=np.load("refonte/retours_copie6/lumiere/reprise/joint_geo.npz")
for q in ((9.5,29.2,-125.2),(-7,29.5,-124.1),(1.2,28.7,-120.9),(.9,-15.6,-151.7)):
    q=np.array(q)*.0254; print("==",(q/.0254).round(1))
    for k in ("coque","C","M"):
        p,n=d[k+"|p"],d[k+"|n"]; r=np.linalg.norm(p-q,axis=1); w=r<.03; x=d[k+"|x"].reshape(-1,3); print(k,"vus",w.sum(), "normales",np.unique(n[w].round(1),axis=0,return_counts=True)[0][:4].tolist() if w.any() else "", "plus proche point vu %.4f"%r.min(),"sommet %.4f"%np.linalg.norm(x-q,axis=1).min())
    P,N,M=g["P"],g["N"],g["M"]; w=np.linalg.norm(P-q,axis=1)<.03
    for m in np.unique(M[w]): k=w&(M==m); print("  vues :",g["noeud"][m],g["comp"][m],k.sum(),"n",np.median(N[k],0).round(2),"etendue mm",(1000*(P[k].max(0)-P[k].min(0))).round())
