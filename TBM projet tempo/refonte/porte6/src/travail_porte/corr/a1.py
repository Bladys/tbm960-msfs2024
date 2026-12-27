from com import *
E_=npz("escalier")
for n,(p,_,m,o) in E_.items(): X=p.reshape(-1,3); print(n,len(p),X.min(0).round(1),X.max(0).round(1),o["mats"][:4],o["props"].get("os"))
V=npz("voisins"); p=V["COQ_CASQUETTE"][0]; X=p.reshape(-1,3); q,e=K.vers_carte(X); l,d=K.C("porte_pilote").proche(q); g=(q[:,0]>0)&(d<25)&(e>-40)&(e<60)
print("casquette pres porte",g.sum()); 
b=np.c_[l,d,e,X][g]; b=b[np.argsort(b[:,0])]
L=K.C("porte_pilote").longueur_mm
for lo in list(range(0,260,20))+list(range(2700,2920,20)):
    k=(b[:,0]>=lo)&(b[:,0]<lo+20)
    if k.any(): w=b[k]; i=w[:,1].argmin(); print(lo,k.sum(),"d min",w[i].round(1),"e",w[:,2].min().round(1),w[:,2].max().round(1))
H,M,meta=monte(); 
for i,m in enumerate(meta):
    if m["noeud"].startswith("TAB_SUPPORT"): X=H[M==i].reshape(-1,3); print(m["noeud"],m["mat"],(M==i).sum(),X.min(0).round(2),X.max(0).round(2))
    if m["noeud"] in("GAU_034","PP_BOUCHE_AIR"): X=H[M==i].reshape(-1,3); print(m["noeud"],m["mat"],(M==i).sum(),X.min(0).round(2),X.max(0).round(2))
