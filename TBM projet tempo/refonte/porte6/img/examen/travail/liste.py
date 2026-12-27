import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
from rendu import Scene
for m in ["COCKPIT","CABINE","POSTE","PORTES","TABLETTE"]:
    S=Scene([m],{},livree=None,niveau=0,dossier=PR+"model")
    print("#####",m,len(S.P))
    for k,p in enumerate(S.pieces):
        P=S.P[p["deb"]:p["deb"]+p["n"]].reshape(-1,3); a=P.min(0);b=P.max(0)
        dens=S.dens[p["deb"]:p["deb"]+p["n"]]; A=S.A[p["deb"]:p["deb"]+p["n"]]
        print(k,p["noeud"],p["mat"],p["n"],"x %.2f %.2f y %.2f %.2f z %.2f %.2f"%(a[0],b[0],a[1],b[1],a[2],b[2]),p["alb"])
