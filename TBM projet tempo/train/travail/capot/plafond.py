# plafond.py : point le plus bas des pieces au-dessus du conduit, par case (x, s) ; echantillonne les triangles
import numpy as np, sys
D=np.load("avant/m0.npz",allow_pickle=True); N=[n for n,g,o in D["noms"]]
EX={"CONDUIT_ADMISSION","CONDUIT_BRIDES","VOLETS_SEPARATEUR","VERIN_SEPARATEUR","GAINES_ANTIFEU","COLLIERS_DURITES","PLENUM_RACCORD","RADIATEUR_HUILE"}
xs=np.arange(-9,9.01,1.0); ss=np.arange(28,54.1,1.0); Y=np.full((len(ss)-1,len(xs)-1),0.0); Q=np.full(Y.shape,"",object)
rng=np.random.default_rng(0)
for n,g,o in D["noms"]:
    if n in EX or g=="CAPOT": continue
    v=D["v_"+n]; t=D["t_"+n]; s=-3.85-v[:,2]; 
    k=(v[:,1]<-6)&(np.abs(v[:,0])<10)&(s>27)&(s<55)
    if not k.any(): continue
    tt=t[k[t].any(1)]; A,B,C=v[tt[:,0]],v[tt[:,1]],v[tt[:,2]]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; m=np.maximum(1,np.minimum(400,(ar*40).astype(int)+2))
    idx=np.repeat(np.arange(len(tt)),m); r=rng.random((len(idx),2)); f=r.sum(1)>1; r[f]=1-r[f]; P=A[idx]+(B-A)[idx]*r[:,:1]+(C-A)[idx]*r[:,1:]; P=np.vstack([P,v[k]]); S=-3.85-P[:,2]
    i=np.floor((S-ss[0])/1.0).astype(int); j=np.floor((P[:,0]-xs[0])/1.0).astype(int); q=(i>=0)&(i<Y.shape[0])&(j>=0)&(j<Y.shape[1])
    for a,b,y in zip(i[q],j[q],P[q,1]):
        if y<Y[a,b]: Y[a,b]=y; Q[a,b]=n
print("  s \\ x "+" ".join("%6.1f"%(x+.5) for x in xs[:-1]))
for a in range(Y.shape[0]): print("%5.1f  "%(ss[a]+.5)+" ".join("%6.2f"%y for y in Y[a])+"   "+",".join(sorted(set(Q[a])-{""}))[:150])
