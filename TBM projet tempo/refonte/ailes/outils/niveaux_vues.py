# -*- coding: utf-8 -*-
"""Aile telle que le jeu la montre de 5 a 15 m (niveau 1, et 2 au dela), avant et apres, avec le rendu logiciel de la zone exterieure (rendu.py). Sans Blender.
python niveaux_vues.py <dossier model apres> <dossier d'images> [niveaux=1] [modes=jeu,zebre0] [livree=NOIR_INTEGRAL] [vues=av8,ar10,av13,bas8] [avant=1]"""
import os, sys, time
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail")
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); sys.argv = sys.argv[:1]
import rendu
from rendu import Scene, rend, regarde, FERME
V = dict(av8=((7.6, .35, 2.6), (3.8, -.05, -3.9), .30), ar10=((6.6, .35, -13.0), (3.4, -.15, -4.4), .26), av13=((8.6, .35, 7.6), (3.6, .1, -3.9), .21), bas8=((8.8, -.15, -9.6), (3.2, -.35, -4.2), .30), bout5=((8.6, .35, .6), (6.1, .15, -3.8), .20))
av = T + "refonte/atelier/travail/aile/projet/"; L = O.get("livree", "NOIR_INTEGRAL"); os.makedirs(A[1], exist_ok=True); t0 = time.time()
for nom, dos in ([("avant", av)] if O.get("avant") == "1" else []) + [("apres", os.path.dirname(A[0].replace("\\", "/").rstrip("/")) + "/")]:
    rendu.PROJET = dos; rendu._C.clear()
    for q in O.get("niveaux", "1").split(","):
        S = Scene(["AILE_GAUCHE", "TRAIN_GAUCHE"], {k: dict(v) for k, v in FERME.items()}, livree=L or None, niveau=int(q), q=2048, dossier=dos + "model")
        for n in O.get("vues", "av8,ar10,av13,bas8").split(","):
            for m in O.get("modes", "jeu,zebre0").split(","):
                rend(S, regarde(*V[n]), 1200, 700, "%s/n%s_%s_%s_%s.png" % (A[1], q, n, m, nom), soleil=(.6, .7, .3), mode="zebre" if m == "zebre0" else m, relief=m != "zebre0", ombres=m == "jeu", ss=2 if m == "jeu" else 1); print(nom, q, n, m, "%.0f s" % (time.time() - t0), flush=True)
