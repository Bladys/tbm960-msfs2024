import numpy as np
from scipy.spatial import cKDTree
a=np.load("reprise/mod_porte_pilote.npz"); f=np.load("reprise/fus1.npz"); B_=lambda X:X[(X[:,:,0].max(1)>13)&(X[:,:,2].min(1)<-98)&(X[:,:,2].max(1)>-123)&(X[:,:,1].max(1)>10)&(X[:,:,1].min(1)<25)]
print("module porte",[k for k in a.files][:60]); print("vitres",[k for k in f.files if "VITRE" in k])
def seme(X,p):
    n=np.clip(np.ceil(np.linalg.norm(X-np.roll(X,1,1),axis=2).max(1)/p),1,80).astype(int); o=[]
    for m in np.unique(n):
        i,j=np.mgrid[0:m+1,0:m+1]; g=i+j<=m; u,v=i[g]/m,j[g]/m; t=X[n==m]; o.append((t[:,None,0]*(1-u-v)[:,None]+t[:,None,1]*u[:,None]+t[:,None,2]*v[:,None]).reshape(-1,3))
    return np.concatenate(o)
def d(A,B,nom):
    dd,i=cKDTree(B).query(A); k=dd.argmin(); print("%-46s %.1f mm en %s"%(nom,dd.min()*25.4,A[k].round(2)))
P={}
for nom,p in (("avant","pose_v6.npz"),("apres","pose.npz")):
    z=np.load(p); T=z["T"].astype(float); P[nom]=(seme(B_(T[z["F"]==0]),.15),seme(B_(T[z["F"]==1]),.15))
for s in f.files:
    if s.startswith("VITRE_PB_G") or s.startswith("VITRE_PB_D") and "GIVR" not in s:
        G=f[s].astype(float); G=B_(G) if s.startswith('VITRE_PB_G') else G[:0]; G=seme(G,.15) if len(G) else G
        if not len(G): continue
        for n,(c,b) in P.items(): d(c,G,s+" cuir "+n); d(b,G,s+" noir "+n)
for s in a.files:
    X=a[s].astype(float)
    if X.ndim==3 and len(X) and not s.startswith(("PP6_MONTANT","PP6_PARE")):
        g=(np.abs(X[:,:,0]).max(1)>17)&(X[:,:,2].max(1)>-124)&(X[:,:,1].max(1)>10); 
        if g.any():
            G=seme(X[g],.2); A=P["apres"][0]; dd=cKDTree(G).query(A)[0]
            if dd.min()*25.4<20: d(A,G,"module porte neuf : "+s)
