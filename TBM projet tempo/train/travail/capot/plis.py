# plis.py <x.npz> [ref.npz] : triangles replies sur leur voisin (normales opposees de part et d'autre d'une arete commune), par piece
import sys, numpy as np
def plis(Z,n):
    v=Z["v_"+n].astype(float); t=Z["t_"+n]
    if not len(t): return 0,[]
    u,inv=np.unique(np.round(v,3),axis=0,return_inverse=True); T=inv.reshape(-1)[t]; g=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]); T=T[g]; P=u[T]; N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(N,axis=1); N=N/np.maximum(ar,1e-12)[:,None]
    E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); f=np.tile(np.arange(len(T)),3); K=np.sort(E,axis=1); o=np.lexsort((K[:,1],K[:,0])); K=K[o]; f=f[o]; same=(K[1:]==K[:-1]).all(1); i=np.where(same)[0]; a,b=f[i],f[i+1]; d=(N[a]*N[b]).sum(1); q=(d<-.97)&(ar[a]>2e-4)&(ar[b]>2e-4); return int(q.sum()),[(P[x].mean(0).round(2).tolist(),round(float(min(ar[x],ar[y])/2),4)) for x,y in zip(a[q],b[q])]
Z=np.load(sys.argv[1]); R=np.load(sys.argv[2]) if len(sys.argv)>2 else None
for n,g,o in Z["noms"]:
    k,L=plis(Z,n); r=plis(R,n)[0] if R is not None and "v_"+n in R.files else 0
    if k>r: print("%-22s %4d plis (avant %d)"%(n,k,r),sorted(L,key=lambda q:-q[1])[:5])
