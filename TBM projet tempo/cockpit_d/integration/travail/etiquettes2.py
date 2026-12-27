import sys; sys.path[:0]=["outils","../socle"]; import degage as G, numpy as np, morceaux as MO, cabine as C, tablette as TB
from scipy.spatial import cKDTree
G.MOD=C.SRC+"model/"; V,K,N,M=G.triangles("TBM960_FUSELAGE_LOD0.gltf")
peau=[i for i,(n,m) in enumerate(zip(N,M)) if m in ("TBM960_FUSELAGE_AV","TBM960_FUSELAGE_AR","TBM960_FUSELAGE","TBM960_OUVRANTS") ]; print(sorted({(n,m) for n,m in zip(N,M) if "FUSELAGE" in m or "OUVR" in m})[:20])
E=V[np.isin(K,peau)]; nn=np.cross(E[:,1]-E[:,0],E[:,2]-E[:,0]); r=E.mean(1)[:,:2]-(0,8); ext=(nn[:,:2]*r).sum(1)>0; P,_=TB.seme(E[ext],.25); arbre=cKDTree(P)
for i,(n,m) in enumerate(zip(N,M)):
    if m!="TBM960_ETIQUETTES" or n not in("PORTE_PILOTE_MESH","FUSELAGE_MESH"): continue
    T=V[K==i]; X=T.reshape(-1,3); I=np.arange(len(X)).reshape(-1,3); g=C.dedans(X,I); gr=MO.groupes(X,I); c=np.array([T[gr==k].reshape(-1,3).mean(0) for k in range(gr.max()+1)]); o=np.array([g[gr==k][0] for k in range(gr.max()+1)]); e,_=arbre.query(c); w=np.array([np.cross(T[gr==k][:,1]-T[gr==k][:,0],T[gr==k][:,2]-T[gr==k][:,0]).sum(0) for k in range(gr.max()+1)]); w/=np.linalg.norm(w,axis=1)[:,None]
    print(n,"retires",o.sum(),"distance mini a la peau exterieure %.2f"%e[o].min(),"; les plus proches :",[(c[k].round(1).tolist(),w[k].round(1).tolist(),round(e[k],2)) for k in np.nonzero(o)[0][np.argsort(e[o])[:6]]])
    r=c[:,:2]-(0,8); l=np.linalg.norm(r,axis=1); z=~o&(c[:,2]>-160)&(c[:,2]<-104)&((w[:,:2]*r).sum(1)/l<.35)&(l<25.6); print("   gardes suspects",z.sum(),[(c[k].round(1).tolist(),w[k].round(1).tolist(),round(e[k],2)) for k in np.nonzero(z)[0][:14]])
