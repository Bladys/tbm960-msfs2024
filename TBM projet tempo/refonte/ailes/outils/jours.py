# -*- coding: utf-8 -*-
"""jours.py <model> [niveaux=0,1,2] : sur les fichiers EXPORTES, pixels ou la premiere face rencontree est vue de dos (le jeu ne la dessine pas : on voit au travers), par vue, par etat des volets et par noeud. Sans Blender."""
import os, sys, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); sys.argv = sys.argv[:1]
from rendu import Scene, regarde, FERME
from collections import Counter
V = dict(av8=((7.6, .35, 2.6), (3.8, -.05, -3.9), .30), ar10=((6.6, .35, -13.0), (3.4, -.15, -4.4), .26), bas8=((8.8, -.15, -9.6), (3.2, -.35, -4.2), .30), bout2=((8.0, .35, -2.6), (6.1, .2, -3.9), .5), volet2=((3.4, .35, -6.9), (3.2, -.3, -4.4), .75), volet2e=((5.6, .35, -6.6), (4.9, -.1, -4.4), .6), volet2i=((1.3, .35, -6.8), (1.2, -.6, -4.5), .6), sous=((3.6, -1.35, -5.9), (2.9, -.4, -4.0), .7), sous_e=((5.4, -1.3, -2.6), (5.0, 0, -4.0), .7), haut=((3.6, 3.2, -4.6), (3.4, -.2, -4.2), .9), radar=((5.4, .3, -1.6), (4.6, -.05, -3.1), .4))
for q in O.get("niveaux", "0,1,2").split(","):
    for nom, t in (("rentre", 0.0), ("mi", .294), ("sorti", 1.0)):
        f = {k: dict(v) for k, v in FERME.items()}; f.setdefault("AILE_GAUCHE", {})["VOLET_G"] = t * 11.33; S = Scene(["AILE_GAUCHE"], f, livree=None, niveau=int(q), dossier=A[0]); tot = Counter()
        g = np.ones(len(S.P), bool); g &= S.C == 0
        for n, (o, v, c) in V.items():
            I = S.lance(g, regarde(o, v, c), 1100, 700, deux=True)[0]; m = I >= 0; i = I[m]; dos = ((S.P[i].mean(1) - np.asarray(o)) * S.G[i]).sum(1) > 1e-4
            for k, x in Counter(S.pieces[p]["noeud"] for p in S.M[i[dos]]).items(): tot[(n, k)] += x
        L = [(x, k) for k, x in tot.items() if x >= 6]; print("niveau %s volet %-6s : %5d pixels de dos ; %s" % (q, nom, sum(tot.values()), ", ".join("%s %s %d" % (*k, x) for x, k in sorted(L, reverse=True)[:12])), flush=True)
