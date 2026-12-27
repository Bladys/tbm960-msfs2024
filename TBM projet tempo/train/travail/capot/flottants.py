# flottants.py <x.npz> [seuil] [groupes] : coques (composantes connexes) dont la surface reste a plus de seuil de toute autre coque ; surface echantillonnee
import sys, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from carte import points
Z=np.load(sys.argv[1]); seuil=float(sys.argv[2]) if len(sys.argv)>2 else .06; P=[];L=[];I=[]; k=0
for n,g,o in Z["noms"]:
    v=Z["v_"+n].astype(float); t=Z["t_"+n]
    if not len(t): continue
    u,inv=np.unique(np.round(v,3),axis=0,return_inverse=True); inv=inv.reshape(-1); T=inv[t]; m=len(u); A=coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(m,m)); nc,lab=connected_components(A,directed=False); lt=lab[T[:,0]]
    for c in np.unique(lt):
        q=points(v[t[lt==c]].reshape(-1,3),np.arange((lt==c).sum()*3).reshape(-1,3),.12); P.append(q.astype(np.float32)); L.append(np.full(len(q),k)); I.append((n,q.min(0),q.max(0),int((lt==c).sum()))); k+=1
P=np.vstack(P); L=np.concatenate(L); print(k,"coques",len(P),"points"); A=cKDTree(P); F=[]
for c in range(k):
    q=np.where(L==c)[0]; q=q[::max(1,len(q)//4000)]; ok=False
    for d in (seuil,):
        # plus proche point d'une autre coque : voisinage croissant
        for i in np.array_split(q,max(1,len(q)//400)):
            V=A.query_ball_point(P[i],seuil)
            if any((L[w]!=c).any() for w in V if len(w)): ok=True; break
    if not ok: F.append(c)
for c in F: n,lo,hi,t=I[c]; print("FLOTTE %-22s x %.2f %.2f  y %.2f %.2f  a %.2f %.2f  %d tri"%(n,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],t))
