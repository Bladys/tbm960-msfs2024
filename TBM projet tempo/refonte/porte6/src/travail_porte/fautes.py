import sys,pickle,numpy as np
D=pickle.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_porte/mailles.pkl","rb"))
for n in sys.argv[1:]:
    V,N,F,U,T=D[n]; F=np.asarray(F); tr=np.concatenate([F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]); tg=np.concatenate([T,T[F[:,3]>=0]]) if len(T)==len(F) else np.full(len(tr),"?")
    g=np.cross(V[tr[:,1]]-V[tr[:,0]],V[tr[:,2]]-V[tr[:,0]]); a=np.linalg.norm(g,axis=1); c=(g[:,None]/np.maximum(a,1e-15)[:,None,None]*N[tr]).sum(2).min(1); b=(c<.6)&(a>1e-7)
    print(n,"mauvais",b.sum(),"sur",len(tr),{t:int((tg[b]==t).sum()) for t in np.unique(tg[b])}); P=V[tr[b]].mean(1)
    o=np.argsort(P[:,2]); print(np.c_[P[o],c[b][o],a[b][o]*322][::max(1,b.sum()//14)].round(2).tolist())
