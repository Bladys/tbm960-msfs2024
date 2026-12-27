# quelle piece est a tel pixel d'une vue (1200x680) : sans file longue, une seule passe
import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, regarde
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model")
# k1 : armature pres de la paroi gauche
for nom,o,t,c,pts in [("k1",(.20,.20,-3.25),(.55,-.20,-2.75),.55,[(160,500),(200,560),(290,600),(130,470),(60,250),(550,640),(320,420)])]:
    K=regarde(o,t,c); W,H=1200,680; I,_,_,Z=S.lance(S.C==0,K,W,H,True)
    for x,y in pts:
        i=I[y,x]
        if i>=0: p=S.pieces[S.M[i]]; P=S.P[i].mean(0); print((x,y),p["module"],p["noeud"],p["mat"],np.round(P,2))
