# course du verin et bras de levier pour plusieurs places de l'oeil arriere
from pz import *
A=np.array(K.AXE_VERIN); M=K.rx(K.RENTREE,K.PIVOT); B=(M@np.r_[A,1])[:3]; D=2*K.R_VERIN; print("oeil tige sorti",np.round(A,2),"rentre",np.round(B,2))
for k in ((-4.35,-19.5,-79.4),(-4.3,-16.3,-77.8),(-4.3,-16.9,-78.1),(-4.3,-17.5,-78.5)):
    k=np.array(k); ang=np.linspace(0,K.RENTREE,120); P=np.array([(K.rx(q,K.PIVOT)@np.r_[A,1])[:3] for q in ang]); L=np.linalg.norm(P-k,axis=1)
    def br(p): u=(k-p)/np.linalg.norm(k-p); return np.cross(p-np.array(K.PIVOT),u)[0]
    pente=np.degrees(np.arctan2(k[1]-P[:,1],P[:,2]-k[2])); print(np.round(k,2),"sorti %.2f rentre %.2f course %.2f rapport %.3f"%(L[0],L[-1],L[0]-L[-1],L[0]/L[-1]),"monotone",bool(np.all(np.diff(L)<0)),"bras de levier %.2f -> %.2f mini %.2f"%(br(P[0]),br(P[-1]),min(br(p) for p in P)),"pente",np.round(pente[[0,30,60,90,119]],1))
