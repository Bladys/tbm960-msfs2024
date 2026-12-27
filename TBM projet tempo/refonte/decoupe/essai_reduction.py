# -*- coding: utf-8 -*-
"""Essai de reduction.exe sur geo.npz : python essai_reduction.py MODULE part [part...]"""
import sys, os, json, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "avion", "src"))
import numpy as np, reduction as R
from modules_essai import module
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "travail"); MODU = sys.argv[1]
g = np.load(D + "/geo.npz"); P, C, N, U, Q, vu, noms = [g[k] for k in ("P", "C", "N", "U", "Q", "vu", "noms")]; I = json.load(open(D + "/inventaire.json", encoding="utf-8")); PI = I["pieces"]
ok = np.array([module(n, I) == MODU and PI[n]["props"]["atlas"] not in "EVLIJ" and not PI[n]["etire"] for n in noms]); s = ok[Q]; vu = vu[s]; C, N, U, Q = C[s], N[s].reshape(-1, 9), U[s].reshape(-1, 6), Q[s]
nd = {n: i for i, n in enumerate([None] + sorted(I["noeuds"]))}; G = np.array([nd[PI[n]["noeud"]] for n in noms])[Q]; t0 = time.time(); case = R.ilots(C, U, Q); print(MODU, len(C), "triangles dont", vu.sum(), "vus,", case.max() + 1, "ilots, %.1f s" % (time.time() - t0))
def tri(f, X): open(f, "wb").write(np.array([len(X)], "<i4").tobytes() + np.ascontiguousarray(X, "<f4").tobytes())
tri(D + "/a.tri", P[C[vu]].reshape(-1, 9)); COU = np.array([1.0 if PI[n]["props"]["atlas"] in "ABQ" else .3 for n in noms])[Q]
for p in map(float, sys.argv[2:]):
    r = R.reduit(P, C, N, U, case, G, garde=vu, couture=COU, dossier=D, cible=p * vu.sum(), fils=6); print("part %.2f :" % p, r["texte"]); X = r["P"][r["T"]]; tri(D + "/b.tri", X.reshape(-1, 9)); taille = 4096
    for x, y, t in (("a", "b", "   original vers allege :"), ("b", "a", "   retour               :")): print(t, subprocess.run([R.outil(), "ecart", D + "/%s.tri" % x, D + "/%s.tri" % y, "40000", "6"], capture_output=True, text=True).stdout.strip())
    a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); o = np.argsort(r["glisse"]); c = np.cumsum(a[o]) / a.sum(); print("   glissement de l'image (px de 4096), part de la surface : 50%% %.2f 90%% %.2f 99%% %.2f 99,9%% %.2f" % tuple(r["glisse"][o][np.searchsorted(c, (.5, .9, .99, .999))] * taille))
