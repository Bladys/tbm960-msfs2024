import sys,numpy as np; sys.argv=["x"]; import maille as M
f=np.load("reprise/fus1.npz"); m=np.load("reprise/mod_porte_pilote.npz"); print([k for k in f.files if k.startswith("PP6")]); print([k for k in m.files if k.startswith("PP6")])
for c in (1,-1):
    W=M.mur(c); X=dict(fus1=f,mod=m)
    from scipy.spatial import cKDTree
    for n,z in X.items():
        ks=[k for k in z.files if k in("PP6_MONTANT_G","PP6_MONTANT_D")]
        for k in ks:
            T=z[k].astype(float)*[c,1,1]; g=(T[:,:,0].min(1)>19)&(T[:,:,1].min(1)>11)&(T[:,:,1].max(1)<20)&(T[:,:,2].min(1)>-120)&(T[:,:,2].max(1)<-112); T=T[g]
            if not len(T): continue
            P=T.reshape(-1,3); d,_=M.signee(P,W); print(c,n,k,len(T),"ecart mm p50 p95 max",np.percentile(np.abs(d),[50,95,100]).round(3))
