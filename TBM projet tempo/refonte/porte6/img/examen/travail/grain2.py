import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene
S=Scene(["CABINE"],{},livree=None,niveau=0,dossier=PR+"model")
for p in S.pieces:
    if p["mat"]!="TBM960_SIEGES_CUIR": continue
    s=slice(p["deb"],p["deb"]+p["n"]); d=S.dens[s]; A=S.A[s]; P=S.P[s].mean(1); G=S.G[s]
    g=1000/(d*12.59)>300
    print("aire grossiere %.2f m2 sur %.2f"%(A[g].sum(),A.sum()))
    for nom,f in [("dos des dossiers (face tournee a l'oppose du couloir avant/arriere)",np.abs(G[:,2])>.6),("dessus (assises)",G[:,1]>.6),("dessous",G[:,1]<-.6),("flancs",np.abs(G[:,0])>.6)]:
        print(nom,"%.2f"%A[g&f].sum())
    for z0,z1,n in [(-5.0,-3,"sieges intermediaires"),(-9,-5.0,"sieges arriere")]:
        h=g&(P[:,2]>z0)&(P[:,2]<z1); print(n,"%.2f m2"%A[h].sum(), "y med %.2f"%np.median(P[h,1]) if h.any() else "")
