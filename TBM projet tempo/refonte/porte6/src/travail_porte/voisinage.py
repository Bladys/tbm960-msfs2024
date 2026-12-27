import sys,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K
W=T+"refonte/porte6/src/travail_porte/"; D={n:K.Maille(*v) for n,v in pickle.load(open(W+"mailles.pkl","rb")).items()}; pas=.12
Z={}
rng=np.random.default_rng(1)
for n,m in D.items():
    if "JOINT" in n or n in("PP_LISERE",): continue
    t=m.triangles(); X=m.V[t]; a=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)/2; k=np.maximum(1,(a/.004).astype(int)); i=np.repeat(np.arange(len(t)),np.minimum(k,400)); u=rng.random((len(i),2)); f=u.sum(1)>1; u[f]=1-u[f]; P=X[i,0]+(X[i,1]-X[i,0])*u[:,:1]+(X[i,2]-X[i,0])*u[:,1:]; P=np.r_[P,m.V]
    q,e=K.vers_carte(P); g=e>-120
    for c,x in zip(np.floor(q[g]/pas).astype(int).tolist(),e[g]):
        c=tuple(c); 
        if x>Z.get(c,(-999,))[0]: Z[c]=(float(x),n)
print("cases",len(Z)); V=pickle.load(open(W+"voisins.pkl","rb"))
for i,mo,n,mat,v,q,e in V:
    if len(v)<8: continue
    h=np.array([Z.get(tuple(c),(np.nan,))[0] for c in np.floor(q/pas).astype(int).tolist()]); d=e-h; g=np.isfinite(d)
    if g.sum()<3: continue
    b=g&(d<1); 
    if not b.any(): continue
    j=np.flatnonzero(b); w={}
    for c in np.floor(q[j]/pas).astype(int).tolist(): w[Z[tuple(c)][1]]=w.get(Z[tuple(c)][1],0)+1
    print("%-16s %-26s %-26s derriere ma surface %4d/%4d  de %.0f a %.0f mm  y %.1f..%.1f a %.1f..%.1f %s"%(mo[:16],n[:26],mat[:26],b.sum(),len(v),d[b].min(),d[b].max(),v[b][:,1].min(),v[b][:,1].max(),v[b][:,2].min(),v[b][:,2].max(),w))
