import sys,time; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_porte as M, pieces6_fente as PF
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/r2/"; t=time.time(); L=[]
for nom,m in(("G",M.garniture_haut()),("D",M.haut(-1))):
    print(nom,len(m.V),m.nb,sorted(set(m.T.astype(str))),round(time.time()-t))
    for tag in sorted(set(m.T.astype(str))):
        g=m.garde(tag); T=g.triangles(); P=g.V[T]*.0254; N=g.N[T]; f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); print("  ",tag,len(T),"retournes",int(((f*N.sum(1)).sum(1)<0).sum()),"nuls",int((np.linalg.norm(f,axis=1)<1e-13).sum()))
        L.append(dict(nom=nom+"|"+tag,P=P,N=N,U=np.zeros((len(T),3,2)),col=np.array([.55,.48,.38,1.]) if tag!="noir_mat" else np.array([.02,.02,.02,1.]),ru=.7,alb=None,comp=None,norm=None))
    # aretes libres pres du coin (jours)
    T=m.triangles(); q=np.round(m.V*IN/ .02).astype(int) if 0 else None
print(PF.mesures()); np.savez(D+"tf.npz",pieces=np.array(L,object))
