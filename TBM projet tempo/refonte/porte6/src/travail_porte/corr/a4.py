from com import *
# pattes de la tablette dans l'appui
H,m,meta=monte(); c=K.C("vitre_porte"); v=K.verre("vitre_porte")
for k,x in enumerate(meta):
    if x["noeud"].startswith("TAB_"):
        X=H[m==k].reshape(-1,3); g=(X[:,0]>23.5)
        if g.any():
            X=X[g]; q,e=K.vers_carte(X); l,d=v.proche(q); l2,d2=c.proche(q); qx,ex=K.vers_carte(X,"X"); o=ex>-200
            print(x["noeud"],x["mat"],g.sum(),X.min(0).round(2),X.max(0).round(2),"e S",e.min().round(1),e.max().round(1),"d verre",d.min().round(1),d.max().round(1),"d vitre_porte",d2.min().round(1),d2.max().round(1),"prof sous tole",ex.min().round(1),ex.max().round(1))
            for a0 in np.arange(-131,-123,.25):
                w=(X[:,2]>=a0)&(X[:,2]<a0+.25)
                if w.any(): print("  a",a0,w.sum(),X[w].min(0).round(2),X[w].max(0).round(2),"dverre min",d[w].min().round(1),"prof",ex[w].min().round(1),ex[w].max().round(1))
