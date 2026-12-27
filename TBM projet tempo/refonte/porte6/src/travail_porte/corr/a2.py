from com import *
V=npz("voisins"); 
for n in("GAU_034","POR_013"): print(n,V[n][3]["parent"],V[n][3]["props"],V[n][3]["mats"])
H,M,meta=monte()
for i,m in enumerate(meta):
    X=H[M==i]
    if not len(X): continue
    c=X.mean(1); g=(c[:,0]>19)&(c[:,1]>3)&(c[:,1]<7.5)&(c[:,2]>-122)&(c[:,2]<-116.5)
    if g.sum(): print(m["module"],m["noeud"],m["mat"],m["g"],g.sum())
