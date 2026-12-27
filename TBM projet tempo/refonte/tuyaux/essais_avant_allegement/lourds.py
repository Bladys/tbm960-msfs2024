# coques les plus lourdes : lourds.py <dossier> PIECE,PIECE [n]  ; triangles gardes, centre (x,y,s), taille, matieres
import numpy as np, sys
z=np.load(sys.argv[1]+"/faces_vues.npz",allow_pickle=True); N=list(z["noms"]); k=int(sys.argv[3]) if len(sys.argv)>3 else 30
for n in sys.argv[2].split(","):
    i=N.index(n); X=z["X%d"%i]; v=z["v%d"%i]; m=z["m%d"%i]; f=[str(q) for q in z["f%d"%i]]; c=z["c%d"%i]; 
    if abs(X).max()<5: X=X/.0254
    u,inv=np.unique(np.round(X.reshape(-1,3),4),axis=0,return_inverse=True); T=np.asarray(inv).reshape(-1,3); p=np.arange(len(u))
    while True:
        q=p.copy(); mn=p[T].min(1)
        for j in range(3): np.minimum.at(q,T[:,j],mn)
        q=q[q]
        if (q==p).all(): break
        p=q
    g=p[T[:,0]]; L=[]
    for h in np.unique(g):
        s=g==h; Y=X[s].reshape(-1,3); a,b=Y.min(0),Y.max(0); L.append(((v[s]>0).sum(),s.sum(),(a+b)/2,b-a,sorted({f[int(e)] for e in m[s] if int(e)<len(f)})))
    L.sort(key=lambda e:-e[0]); print(n,(v>0).sum(),len(L),"coques"); w=0
    for a,b,q,d,e in L[:k]: w+=a; print("  %5d/%5d cumul %6d  (%.1f, %.1f, s %.1f) taille %.1f %.1f %.1f %s"%(a,b,w,q[0],q[2],q[1]-3.85,d[0],d[2],d[1],",".join(e)))
