import sys; sys.path[:0]=["outils","../socle"]; import degage as G, numpy as np, morceaux as MO
from scipy.spatial import cKDTree
V,K,N,M=G.triangles("TBM960_FUSELAGE_LOD0.gltf"); Vc,Kc,Nc,Mc=G.triangles("TBM960_COCKPIT_LOD0.gltf")
import tablette as TB
g=np.isin(Kc,[i for i,m in enumerate(Mc) if not m.startswith("CKP_COLL") and m!="CKP_OCCULTEUR" and m!="CKP_VERRE"]); P,ip=TB.seme(Vc[g],.15); arbre=cKDTree(P); kk=Kc[g]
P2,ip2=TB.seme(V[np.isin(K,[i for i,m in enumerate(M) if m in("TBM960_CABINE","TBM960_OUVRANTS","TBM960_FUSELAGE_AV")])],.3); a2=cKDTree(P2)
for i,(n,m) in enumerate(zip(N,M)):
    if m!="TBM960_ETIQUETTES": continue
    T=V[K==i]; X=T.reshape(-1,3); gr=MO.groupes(X,np.arange(len(X)).reshape(-1,3)); 
    # regroupe les lettres voisines
    c=np.array([T[gr==k].reshape(-1,3).mean(0) for k in range(gr.max()+1)]); d=np.linalg.norm(c[:,None]-c[None],axis=2)<1.2; lab=np.arange(len(c))
    for _ in range(50):
        l2=np.array([lab[d[k]].min() for k in range(len(c))])
        if (l2==lab).all(): break
        lab=l2
    for l in np.unique(lab):
        Z=T[np.isin(gr,np.nonzero(lab==l)[0])]; nn=np.cross(Z[:,1]-Z[:,0],Z[:,2]-Z[:,0]).sum(0); nn/=np.linalg.norm(nn)+1e-9; o=Z.reshape(-1,3).mean(0); r=np.array([o[0],o[1]-8,0]); dedans=nn@r<0
        if o[2]<-185 or o[2]>-95 or not dedans: continue
        e,q=arbre.query(o); e2,_=a2.query(o); print("%-20s %4d tri centre %s normale %s taille %s ; surface neuve a %.2f po (%s), ancienne a %.2f"%(n,len(Z),o.round(1).tolist(),nn.round(2).tolist(),np.ptp(Z.reshape(-1,3),axis=0).round(1).tolist(),e,Nc[kk[ip[q]]],e2))
