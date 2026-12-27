import sys, os
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); L, V_, P = sys.argv[1], sys.argv[2].split(","), sys.argv[3]; sys.argv = sys.argv[:1]
import rendu
rendu.PROJET = P
from rendu import Scene, regarde, rend
V = dict(avg=((6.2, 1.6, 2.2), (0, .1, -4.6), .62), ard=((-6.6, 2.0, -13.4), (0, .5, -6.2), .6), flg=((7.5, .9, -5.6), (0, .4, -5.6), .75), dessous=((3.0, -4.2, -3.0), (0, 0, -5.6), .9))
M = ["FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "CAPOT", "HELICE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"]
S = Scene(M, livree=None if L == "base" else L, niveau=0, dossier=P + "model")
for v in V_: rend(S, regarde(*V[v]), 1300, 760, T + "refonte/assemblage/images_jours/liv_%s_%s.png" % (L, v)); print(L, v, flush=True)
