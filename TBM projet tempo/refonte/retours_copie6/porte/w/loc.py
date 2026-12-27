import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_porte as M
for nom,m in(("G",M.garniture_haut()),("D",M.haut(-1))):
    T=m.triangles(); P=m.V[T]*.0254; N=m.N[T]; f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(f,axis=1)/2*1e6; r=(f*N.sum(1)).sum(1)<0; z=np.linalg.norm(f,axis=1)<1e-13
    print(nom,"retournees",r.sum(),"nulles",z.sum())
    for i in np.flatnonzero(r): print("  R aire %.5f mm2 centre %s"%(a[i],P[i].mean(0).round(4)),"cotes mm",np.linalg.norm(P[i]-np.roll(P[i],1,0),axis=1).round(3)*1000//.001*.001)
    c=P[z].mean(1); 
    for q in c[np.lexsort(c.T)]: print("  Z",q.round(4))
