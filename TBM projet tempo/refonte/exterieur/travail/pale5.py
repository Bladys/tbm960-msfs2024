from rendu import *
S = Scene(["HELICE"], FERME, q=2048); k=[i for i,q in enumerate(S.pieces) if "DETAIL" in q["noeud"]][0]; g=S.M==k; P=S.P[g]; c=P.mean(1); r=np.hypot(c[:,0],c[:,1]); n=S.G[g]; a=S.A[g]
u=S.U[g].mean(1); pc=S.pieces[k]; lod=np.full(len(u),-8.)
al=pyr(S,pc["alb"],u,np.full(len(u),0.),2048); co=pyr(S,pc["comp"],u,np.full(len(u),0.),2048)
for nom,sel in (("face arriere (vue du pilote)",(r>.45)&(n[:,2]<-.5)),("face avant",(r>.45)&(n[:,2]>.5))):
    w=a[sel][:,None]; print(nom, "aire %.3f"%w.sum(), "AO/rugosite/metal", ((co[sel][:,:3]*w).sum(0)/w.sum()).round(3), "couleur srgb", ((al[sel][:,:3]*w).sum(0)/w.sum()*255).round(0))
