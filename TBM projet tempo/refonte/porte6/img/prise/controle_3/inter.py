exec(open("com.py").read())
exec("def croise"+open("tab2.py").read().split("def croise")[1].split("s_=np.load")[0])
M_=pickle.load(open("meca.pkl","rb"))
FIXE_M={"PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_FERRURES_CADRE","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_GACHES","PP_BAGUE_PICOTS"}
PV=V[np.load("pv.npy")]; lo,hi=PV.min(0)-.3,PV.max(0)+.3
g=((V[T].max(1)>=lo)&(V[T].min(1)<=hi)).all(1); A=V[T[g]]
for src,dct in (("porte",R),("meca",M_)):
    for n,o in dct.items():
        if n=="PP_GARNITURE_HAUT" or o["g"]=="FUSELAGE" or n in FIXE_M: continue
        t=o["v"][o["tv"]]; s=((t.max(1)>=lo)&(t.min(1)<=hi)).all(1)
        if not s.any(): continue
        k,p=croise(t[s],A); k2,p2=croise(A,t[s])
        print(n,"tri proches",s.sum(),"croisements",k,k2, "" if not len(p) else (p.min(0).round(2).tolist(),p.max(0).round(2).tolist()))
# auto-intersections de la garniture dans la zone (faces sans sommet commun a 0.02 mm)
W=cKDTree(V*MM).query_pairs(.02,output_type="ndarray"); gg=coo_matrix((np.ones(len(W)),(W[:,0],W[:,1])),(len(V),len(V))); _,lab=connected_components(gg,directed=False)
idx=np.flatnonzero(g); tl=lab[T[idx]]; P=V[T[idx]]; lo_,hi_=P.min(1),P.max(1); n=0; pts=[]
for i in range(len(idx)):
    m=((lo_<=hi_[i])&(hi_>=lo_[i])).all(1)&~np.isin(tl,tl[i]).any(1); m[:i+1]=False
    if not m.any(): continue
    B=P[m]; k,p=croise(P[i:i+1],B); k2,p2=croise(B,P[i:i+1])
    if k+k2: n+=1; pts.append(P[i].mean(0))
print("auto-intersections dans la zone : %d triangles"%n, "" if not n else (np.min(pts,0).round(2).tolist(),np.max(pts,0).round(2).tolist()))
j=R["PP_JOINT_GLACE"]; t=j["v"][j["tv"]]; s=((t.max(1)>=lo)&(t.min(1)<=hi)).all(1)
for a,b in ((t[s],A),(A,t[s])):
    k,p=croise(a,b); q,e=K.vers_carte(p,"X"); _,e2=K.vers_carte(p)
    print("profondeur sous la peau ext des croisements joint de glace : %.1f a %.1f mm ; sous S %.1f a %.1f"%(np.abs(e).min(),np.abs(e).max(),-e2.max(),-e2.min()))
