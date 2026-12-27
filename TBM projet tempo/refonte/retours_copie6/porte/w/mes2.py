import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_porte as M, pieces6_prise as PR
IN=25.4
c=K.C("vitre_porte"); L=c.longueur_mm
for y,a in ((11.6,-129.76),(9.3,-120.34)): print("plaque l",float(c.proche(M._vers_q(y,a))[0][0]),L)
for nom in("vitre_porte","vitre_droite"):
    c=K.C(nom); L=c.longueur_mm; l=np.arange(-160,260,10.) if nom=="vitre_porte" else np.arange(1850,2140,10.); t=c.tangente(l); th=np.unwrap(np.arctan2(t[:,1],t[:,0])); print(nom,[(int(a),round(np.degrees(b-th[0]))) for a,b in zip(l,th)])
    q=c.a(l); print("distance chant",K.C("porte_pilote").proche(q)[1].round(0) if nom=="vitre_porte" else [ (x,K.C(x).proche(q)[1].round(0)) for x in("avant_d","ceinture_d")])
for y,a in M.places_voyants() if 0 else []: pass
for q,r in M.places_voyants()[:3]: l,d=K.C("vitre_porte").proche(q); print("voyant",l,d,K.C("porte_pilote").proche(q)[1],r)
cp=K.C("porte_pilote"); ext,_=K.decoupe("porte_haut",1.5,M.COINS); l=np.arange(0,ext.longueur_mm,60.); P=ext.p(l); print("ext"); print([(int(a),*p.round(1)) for a,p in zip(l,P[:,1:])])
_,tr=K.decoupe("poste_haut_d",1.5,5.0); print("trous d",[(t.nom,round(t.longueur_mm)) for t in tr]); _,tr=K.decoupe("porte_haut",1.5,M.COINS); print([(t.nom,round(t.longueur_mm)) for t in tr])
