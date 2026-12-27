import sys; sys.path[:0]=["outils","../socle"]; import degage as G, numpy as np
from scipy.spatial import cKDTree
import tablette as TB
print(G.MOD if hasattr(G,"MOD") else "")
V,K,N,M=G.triangles("TBM960_FUSELAGE_LOD0.gltf"); Vc,Kc,Nc,Mc=G.triangles("TBM960_COCKPIT_LOD0.gltf")
i=[k for k,n in enumerate(N) if n=="CABINE_MESH"]; T=V[np.isin(K,i)]; c=T.mean(1)
for nom,g in (("ancien",(c[:,2]>-166)&(c[:,2]<-150)&(c[:,1]<-12.5)),):
    A=T[g]; print(nom,len(A),"y",np.unique(A[...,1].round(1)).tolist()[:40]); print("x",np.unique(A[...,0].round(0)).tolist())
z=np.zeros(len(Vc),bool); c2=Vc.mean(1); g2=(Vc[...,2].min(1)<-150)&(c2[:,1]<-12.5)
for k in np.unique(Kc[g2]):
    X=Vc[g2&(Kc==k)]; print("neuf",Nc[k],Mc[k],len(X),X.reshape(-1,3).min(0).round(2).tolist(),X.reshape(-1,3).max(0).round(2).tolist())
B=Vc[g2]; P,_=TB.seme(B,.1); ar=cKDTree(P); A=T[(c[:,2]>-166)&(c[:,2]<-152.3)&(c[:,1]<-12.5)]
Q,iq=TB.seme(A,.3); e,_=ar.query(Q); m=(e<.08)&(Q[:,2]<-152.6); print("points de l'ancien a moins de 2 mm d'une surface neuve, derriere la jonction :",m.sum(),"sur",len(Q)); 
if m.any(): print(Q[m].min(0).round(2),Q[m].max(0).round(2)); h,xe=np.histogram(Q[m][:,0],bins=12); print(h.tolist(),xe.round(1).tolist()); h,xe=np.histogram(Q[m][:,2],bins=10); print(h.tolist(),xe.round(1).tolist())
