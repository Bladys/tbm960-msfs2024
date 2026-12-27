# -*- coding: utf-8 -*-
"""Pendant l'ouverture (2,6 s) : le pied de la barre gauche et de la barre droite tels que le jeu les affiche, face au vrai decroche (846 s). Compte aussi les triangles du crochet encore presents dans le jeu."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from scipy.spatial import cKDTree
g = pickle.load(open(TR + "sources.pkl", "rb")); jeu = {}
for c in "GD":
    S1 = [s for s in charge(["CAPOT"], dict(CAPOT={"CAPOT_PORTE_G": 3.33, "CAPOT_PORTE_D": 3.33})) if s["noeud"] == "TIGE_%s_MESH" % c]; W = np.concatenate([s["V"] for s in S1]) / IN; jeu[c] = W; s = g["TIGE_" + c]; print("TIGE_" + c, "jeu", len(W), "source", len(s["tri"]))
def capot(t, c): return [s for s in charge(["CAPOT"], dict(CAPOT={"CAPOT_PORTE_" + c: t})) if not s["noeud"].startswith("IMMAT")]
R_ = []
for c, sg in (("G", 1), ("D", -1)):
    S = capot(2.6, c); B = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"] == "TIGE_%s_MESH" % c]) / IN; bas = B[np.argsort(B[:, 1])[:400]].mean(0); print(c, "pied", bas.round(2), "s %.1f" % (-3.85 - bas[2]))
    for nom, off, h in (("de pres", np.array([sg * 26, 4., 14.]), 3.4), ("a hauteur d'homme", np.array([sg * 48, 10., 30.]), 13.0)):
        o = (bas + off) * IN; v = (bas + np.array([0, .8, 0])) * IN; im, Q, X = rend(S, regarde(o, v, h * IN / np.linalg.norm(o - v)), 760, 620, None, soleil=(.6 * sg, .5, .5)); R_.append(legende(im, "nous, porte %s a 2,6 s, %s" % ({"G": "gauche", "D": "droite"}[c], nom))); print(c, nom, flush=True); noms(S, Q, .004)
P = Image.new("RGB", (760 * 2 + 6, R_[0].height * 2 + 6), (255, 255, 255))
for i, r in enumerate(R_): P.paste(r, ((i % 2) * 766, (i // 2) * (r.height + 6)))
P.save(TR + "crochet_morceaux.png"); print(P.size)
