# bords.py <x.npz> NOM[,NOM] : composantes a bord ouvert de chaque objet (sommets soudes a 1e-3), avec leur place et leur nombre d'aretes libres
import sys, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
Z=np.load(sys.argv[1]); R=np.load(sys.argv[3]) if len(sys.argv)>3 else None
def comp(Z,n):
    v=Z["v_"+n].astype(float); t=Z["t_"+n]; u,inv=np.unique(np.round(v,3),axis=0,return_inverse=True); T=inv.reshape(-1)[t]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1); e,c=np.unique(E,axis=0,return_counts=True); lib=e[c==1]
    m=len(u); A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(m,m)); nc,lab=connected_components(A,directed=False); out=[]
    for k in np.unique(lab[lib[:,0]]) if len(lib) else []:
        q=u[lab==k]; w=u[lib[lab[lib[:,0]]==k].ravel()]; out.append((int((lab[lib[:,0]]==k).sum()),q.min(0),q.max(0),w.mean(0),int((lab[T[:,0]]==k).sum())))
    return out
for n in sys.argv[2].split(","):
    C=comp(Z,n); D=comp(R,n) if R is not None and "v_"+n in R.files else []
    vu={tuple(np.r_[a[1],a[2]].round(2)) for a in D}; N=[c for c in C if tuple(np.r_[c[1],c[2]].round(2)) not in vu]
    print("==",n,len(C),"composantes ouvertes, dont nouvelles",len(N),"; avant",len(D))
    for k,lo,hi,w,t in sorted(N,key=lambda c:-c[0])[:26]: print("   %4d aretes  %4d tri  x %.2f %.2f  y %.2f %.2f  a %.2f %.2f   centre du bord %s"%(k,t,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],w.round(2)))
