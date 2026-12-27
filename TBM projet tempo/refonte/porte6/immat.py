import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/exterieur/travail"); PR=T+"cockpit_d/integration/final/projet/"
from rendu import Scene
import rendu
S=Scene(["COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model",saute=("GPU_CABLE",))
k=[i for i,p in enumerate(S.pieces) if p["noeud"]=="CEN_006_IMMAT"]; print(k,[S.pieces[i]["mat"] for i in k]); Q=S.P[np.isin(S.M,k)]; print("tri",len(Q)); print(np.round(Q.reshape(-1,3)*1000,2)); n=np.cross(Q[0,1]-Q[0,0],Q[0,2]-Q[0,0]); n/=np.linalg.norm(n); c=Q.reshape(-1,3).mean(0); print("normale",n.round(3))
m=np.linalg.norm(S.P.mean(1)-c,axis=1)<.03
for i in np.unique(S.M[m]):
    X=S.P[(S.M==i)&m].reshape(-1,3); h=(X-c)@n*1000; print(i,S.pieces[i]["noeud"],S.pieces[i]["mat"],"cat",int(S.C[S.M==i][0]),"hauteur mm %.3f a %.3f"%(h.min(),h.max()),len(X)//3)
