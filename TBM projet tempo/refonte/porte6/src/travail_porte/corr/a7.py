from com import *
V=npz("voisins"); B=pickle.load(open(T+"refonte/porte6/src/travail_porte/blend.pkl","rb"))[0]; v=K.verre("vitre_porte"); c=K.C("vitre_porte")
for n in ("VITRE_PILOTE","VITRE_PILOTE_AERATEUR","VITRE_PILOTE_CADRE_INT","VITRE_PILOTE_JOINT","VITRE_PILOTE_VIS","VITRE_DROITE_AERATEUR","VITRE_DROITE_JOINT"):
    X=V[n][0].reshape(-1,3); s=np.array([-1,1,1.]) if "DROITE" in n else 1; q,e=K.vers_carte(X*s); qx,ex=K.vers_carte(X*s,"X"); d=v.proche(qx)[1]; dc=c.proche(q)[1]
    print(n,"prof sous peau ext",ex.min().round(1),np.median(ex).round(1),ex.max().round(1),"| e/S",e.min().round(1),e.max().round(1),"| d au bord de glace",d.min().round(1),d.max().round(1),"| d ouverture S",dc.min().round(1),dc.max().round(1))
