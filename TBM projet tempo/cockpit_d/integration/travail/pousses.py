import sys; sys.path[:0]=["outils","../socle"]; import numpy as np, gltf_ecrit, morceaux as MO, cabine as C
def lit(f,n):
    d=gltf_ecrit.Doc(f+"/TBM960_FUSELAGE_LOD0.gltf"); t=MO.positions(d); M=[m["name"] for m in d.j["materials"]]; no=next(x for x in d.j["nodes"] if x["name"]==n)
    return next((np.asarray(d.D[p["attributes"]["POSITION"]],float)/.0254+t[n],np.asarray(d.D[p["indices"]]).reshape(-1,3).astype(int)) for p in d.j["meshes"][no["mesh"]]["primitives"] if M[p["material"]]=="TBM960_OUVRANTS")
for n in ("PORTE_PILOTE_MESH","FUSELAGE_MESH"):
    X,T=lit(C.SRC+"model",n); 
    Y,U=lit(C.FAIT+"/model",n)
    # sommets : le tableau n'a pas change de taille sauf anneaux retires (remet) : comparer par rang quand possible
    print(n,len(X),len(Y),len(T),len(U))
    if len(X)!=len(Y):
        from scipy.spatial import cKDTree
        # X apres retrait des anneaux
        V=X[T]; g=np.zeros(len(T),bool)
        for a,b in C.ANNEAUX: g|=((V>np.array(a))&(V<np.array(b))).all((1,2))
        T2=T[~g]; u=np.unique(T2); X=X[u]; inv=np.full(u.max()+1,-1); inv[u]=np.arange(len(u)); T=inv[T2]
    k=np.linalg.norm(Y-X,axis=1)*25.4; gr=MO.groupes(X,T); m=gr.max()+1; vg=np.zeros(len(X),int); vg[T.reshape(-1)]=np.repeat(gr,3)
    L=[]
    for q in range(m):
        s=(vg==q)&np.isin(np.arange(len(X)),T[gr==q]); d=k[s]
        if d.max()>.5: P=X[s]; L.append((d.max(),int((d>.5).sum()),int(s.sum()),P.min(0).round(1).tolist(),P.max(0).round(1).tolist()))
    for l in sorted(L,key=lambda l:-l[1])[:16]: print("   course max %.1f mm, %d sommets sur %d, boite %s %s"%l)
    print("   distribution",np.histogram(k[k>.01],bins=[0,.5,1,2,3,5,8,12,16,25])[0].tolist())
