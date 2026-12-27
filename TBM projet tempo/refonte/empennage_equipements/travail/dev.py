"""faces dont une normale de coin s'ecarte le plus de la face :  dev.py <npz> <piece> [seuil]"""
import sys, numpy as np
Z=np.load(sys.argv[1]); P,N,K=Z["P"].astype(float),Z["N"].astype(float),Z["K"]; noms=[str(x).split("|")[0] for x in Z["noms"]]; n=sys.argv[2]; s=float(sys.argv[3]) if len(sys.argv)>3 else 48
m=K==noms.index(n); T=P[m]; g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(g,axis=1); g/=np.maximum(a[:,None],1e-20); c=np.einsum("tkc,tc->tk",N[m],g); w=np.degrees(np.arccos(np.clip(c.min(1),-1,1)))
for i in np.argsort(-w*np.sqrt(a))[:24]:
    if w[i]>s: print("  ecart %4.0f aire %.5f "%(w[i],a[i]/2), " ".join(str(np.round(q,3)) for q in T[i]), " n", " ".join(str(np.round(q,2)) for q in N[m][i]))
