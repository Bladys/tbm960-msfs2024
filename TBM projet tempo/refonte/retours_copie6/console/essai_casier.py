import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/planche_centre/src"]
import essai as ES, construit as CN, numpy as np
h="haut" in sys.argv; CN.HAUTES=h; CN.construit(); ou="HAUT" if h else "BAS"; L=[o for o in ES.OBJ if o.ou==ou and ES.noir(o)]
for o in L:
    if o.name.startswith("DRO_012"): print(o.name,{k:v for k,v in ES.topologie(o.piece).items() if v})
D=T+"refonte/retours_copie6/console/vues/"; m=lambda *p: np.array(p)/.0254
S=[o for o in L if not o.name.startswith("CEN_001")]
ES.rend(S,m(.02,.52,-3.45),m(-.29,.42,-2.93),50,D+"num_casier_%s.jpg"%ou,taille=(1200,800))
ES.rend(S,m(.32,.566,-3.62),m(-.29,.47,-2.90),24,D+"num_casier_oeil_%s.jpg"%ou,taille=(1200,800))
ES.rend(S,m(-.27,.52,-3.25),m(-.27,.475,-2.80),46,D+"num_casier_face_%s.jpg"%ou,taille=(1200,800))
