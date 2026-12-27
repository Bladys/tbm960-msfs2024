# niveaux_tp.py : les modeles exportes tels que le jeu les affiche, a 8, 10 et 13 m, niveau impose ; sans Blender (lanceur de rayons de l'examen).
#   python niveaux_tp.py <projet exporte> <sortie> [livree=NOM] niveaux=0,1,2 vues=cote8,cote10,cote13,... [train=0..6.67] [amorti=0..1.67] [modules=TRAIN_GAUCHE,AILE_GAUCHE] [champ=20]
import sys, os, json
sys.dont_write_bytecode = True; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "pause_2412/retour_2512")
import scene as S, numpy as np
from PIL import Image
P, SORTIE = sys.argv[1].replace("\\", "/").rstrip("/") + "/", sys.argv[2]; O = dict(a.split("=", 1) for a in sys.argv[3:]); S.P = P; S.ICI = T + "refonte/train_principal/travail/"
C = np.array((1.98, -.93, -4.05))                     # milieu du train gauche, metres
V = {"cote8": (C + (8.0, .55, 1.2), 0), "cote10": (C + (9.6, .85, 2.8), 0), "cote13": (C + (11.5, .9, 6.0), 0), "avant8": (C + (1.5, .4, 7.8), 0), "avant10": (C + (-3.5, .8, 9.3), 0), "avant13": (C + (-6.0, .9, 11.5), 0), "arriere10": (C + (2.0, .9, -9.7), 0), "dedans4": (C + (-2.6, .35, 3.0), 0), "dessous3": (C + (.4, -.35, 2.9), 0), "pres15": (C + (1.3, .45, .75), 0)}
for q in (int(x) for x in O.get("niveaux", "0,1,2").split(",")):
    M = O.get("modules", "TRAIN_GAUCHE,AILE_GAUCHE").split(","); t = {}
    for m in M: t[m] = dict(TRAIN_PRINCIPAL_G=float(O.get("train", 0)), AMORTISSEUR_PRINCIPAL_G=float(O.get("amorti", 1.07)))
    L = S.charge(M, t, O.get("livree", ""), niveau=q, dossier=P + O.get("dossier", "model")); n = sum(len(s["V"]) for s in L)
    for v in O.get("vues", "cote8,cote10,cote13").split(","):
        o, _ = V[v]; K = S.regarde(o, C, np.tan(np.radians(float(O.get("champ", 2 * np.degrees(np.arctan(.78 / np.linalg.norm(o - C)))) ) / 2))); f = os.path.join(SORTIE, "niv%d_%s%s.png" % (q, v, "_" + O["livree"] if O.get("livree") else "")); S.rend(L, K, 1000, 1000, f); print(f, "%.1f m" % np.linalg.norm(o - C), n, "triangles", flush=True)
