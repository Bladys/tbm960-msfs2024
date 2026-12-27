# -*- coding: utf-8 -*-
"""finesse reelle (pixels de couleur par mm) des seules faces vues, par groupe : mediane ponderee par l'aire, 10 % les plus floues ; et part de la planche couverte par les faces vues"""
from vus import *
from uv_atlas import masque
import glob
COTE = dict(TRAIN=(4096, 4096), SOUTE=(4096, 4096), ROUE=(2048, 2048), TRAIN_PRINCIPAL=(4096, 4096), HELICE=(4096, 4096), CONE=(2048, 2048), VOILURE=(4096, 4096)); G = {}
for quoi, MES, CENTRE in (("avant", ("TRAIN",), (0, -.6, -1.6)), ("gauche", ("TRAIN_GAUCHE", "AILE_GAUCHE"), (1.6, -.6, -4.0)), ("helice", ("HELICE",), (0, 0, 0))):
    F = sorted(glob.glob(MOI + "travail/vusf_%s_*.npz" % quoi)); Z = [np.load(f) for f in F]; vu = np.any([z["vu"][z["mo"]] for z in Z], axis=0); nom, S, K = scenes(quoi)[0]; Q = []
    for s in S:
        g = np.linalg.norm(s["V"].mean(1) - CENTRE, axis=1) < 1.7
        if g.any() and s["module"] in MES: Q.append(dict(s, V=s["V"][g], UV=s["UV"][g]))
    d = 0
    for s in Q:
        n = len(s["V"]); v = vu[d:d + n]; d += n; m = s["mat"].replace("TBM960_", "")
        if m not in COTE: continue
        U = s["UV"] * np.array(COTE[m]); e, f = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; b = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) / 2; a = np.linalg.norm(np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]), axis=1) / 2 * 1e6
        nom = m + (" / roue" if m == "TRAIN_PRINCIPAL" and s["noeud"].startswith("ROUE_") else " / logement" if m == "TRAIN_PRINCIPAL" and s["module"] == "AILE_GAUCHE" else " / jambe" if m == "TRAIN_PRINCIPAL" else "")
        q = G.setdefault(nom, [[], [], [], []]); q[0].append(np.sqrt(b[v] / np.maximum(a[v], 1e-9))); q[1].append(a[v]); q[2].append(dict(s, UV=s["UV"][v])); q[3].append(s)
    assert d == len(vu)
for n, (x, a, sv, st) in sorted(G.items()):
    x, a = np.concatenate(x), np.concatenate(a); o = np.argsort(x); c = np.cumsum(a[o]) / a.sum(); print("%-28s mediane %.2f px/mm, 10 %% les plus floues sous %.2f, 10 %% les plus nettes au-dessus de %.2f | planche couverte : tout %.0f %%, faces vues %.0f %%" % (n, x[o][np.searchsorted(c, .5)], x[o][np.searchsorted(c, .1)], x[o][min(np.searchsorted(c, .9), len(o) - 1)], 100 * masque(st).mean(), 100 * masque(sv).mean()))
