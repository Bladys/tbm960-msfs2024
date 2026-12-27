import sys
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); L, P, N, SO = sys.argv[1:5]; sys.argv = sys.argv[:1]
import rendu
rendu.PROJET = P
from rendu import Scene, regarde, rend
V = dict(aile=((-6.6, 2.0, -9.5), (-5.0, .1, -5.4), .35), flanc=((6.0, 1.2, -2.6), (0, .1, -3.6), .5), queue=((-5.0, .3, -9.6), (0, -.1, -7.6), .4))
import json, os
M = [m for m in ["FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE"] if os.path.exists(P + "model/TBM960_%s_LOD0.gltf" % m)]
S = Scene(M, livree=None if L == "base" else L, niveau=0, dossier=P + "model")
for v in N.split(","): rend(S, regarde(*V[v]), 1200, 700, T + "refonte/assemblage/images_jours/z_%s_%s.png" % (SO, v))
