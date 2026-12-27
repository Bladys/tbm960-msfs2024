from com import *
H,m,meta=monte(); v=K.verre("vitre_porte"); X=np.concatenate([H[m==k].reshape(-1,3) for k,x in enumerate(meta) if x["noeud"].startswith("TAB_SUPPORT")]); X=np.unique(X.round(3),axis=0); X=X[X[:,0]>23.4]
q,ex=K.vers_carte(X,"X"); l,d=v.proche(q); g=(d>-14); print("L",v.longueur_mm)
for l0 in np.arange(np.floor(l[g].min()/5)*5,l[g].max()+5,5):
    w=g&(l>=l0)&(l<l0+5)
    if w.any(): i=np.flatnonzero(w)[d[w].argmax()]; print(l0,w.sum(),"d max",d[w].max().round(1),"prof a ce d",ex[i].round(1),"prof min/max",ex[w].min().round(1),ex[w].max().round(1),"pt",X[i])
V=npz("voisins"); 
for n in("VITRE_PB_CADRE_INT","VITRE_PB_MONTANT_INT","VITRE_PB_DEGIVRAGE"):
    P=V[n][0]; Xb=P.reshape(-1,3); q,e=K.vers_carte(Xb); s=abs(q[:,0]); k=(e>-1)&(s>13.5)&(s<40); print(n,"points a moins de 1 mm sous S ou devant, |s|>13.5 :",k.sum(),e[k].max().round(1) if k.any() else "", (Xb[k].min(0).round(1),Xb[k].max(0).round(1)) if k.any() else "")
