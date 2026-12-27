# -*- coding: utf-8 -*-
"""Jours fins le long de la paroi basse droite : fond visible, ou piece claire derriere un joint ?"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy import ndimage as nd
O = MOI + "images/"; F = scene.charge(["FUSELAGE"], scene.FERME); F = [s for s in F if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
tri = np.concatenate([s["V"] for s in F]) if "V" in F[0] else None; print(list(F[0]))
V = {"prise": ((-.12, .22, -5.62), (-.57, .02, -5.74), .30), "paroi droite av": ((-.10, .25, -4.4), (-.6, .1, -4.45), .45), "paroi droite milieu": ((-.05, .25, -5.2), (-.6, .15, -5.2), .5), "paroi gauche av": ((.10, .25, -4.4), (.6, .1, -4.45), .5)}
for t, (o, v, g) in V.items():
    im, Q, X = scene.rend(F, regarde(o, v, g), 1240, 920, O + "tmp_eq.png", soleil=(.35, .8, .45)); f = Q < 0; l, n = nd.label(f, np.ones((3, 3))); s = nd.sum(f, l, range(1, n + 1)).astype(int); b = nd.find_objects(l); fin = [(int(s[i]), b[i][1].start, b[i][1].stop, b[i][0].start, b[i][0].stop) for i in range(n) if (b[i][0].stop - b[i][0].start) < 12 and s[i] < 4000]; print(t, "taches de fond :", n, "| fines :", len(fin), "pixels", sum(e[0] for e in fin), fin[:6])
    if t == "prise":
        A = np.asarray(Image.open(O + "tmp_eq.png").convert("RGB")).astype(int); y = np.arange(240, 300); 
        for x in (260, 400, 520, 600):
            k = max(range(240, 300), key=lambda q: A[q, x].sum()); print("  pixel clair", x, k, A[k, x], F[Q[k, x]]["noeud"] if Q[k, x] >= 0 else "FOND", F[Q[k, x]].get("mat", "") if Q[k, x] >= 0 else "")
