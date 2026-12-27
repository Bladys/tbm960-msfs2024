# -*- coding: utf-8 -*-
"""jeu entre le moteur et la peau intérieure du capot, minimum sur toute l'ouverture, par case de 20 mm : py jeux.py"""
import numpy as np, math
D = np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gb23/carrosserie/voisins.npz"); P, Q = [], []
for n in D.files:
    if not n.startswith("MOT_"): continue
    T = D[n]; l = np.max([np.linalg.norm(T[:, i] - T[:, i - 1], axis=1) for i in range(3)], axis=0); k = np.clip(np.ceil(l / 5), 1, 30).astype(int)
    for m in np.unique(k):
        U = T[k == m]
        for i in range(m + 1):
            for j in range(m + 1 - i): q = (U[:, 0] * i + U[:, 1] * j + U[:, 2] * (m - i - j)) / m; P.append(q); Q += [n] * len(q)
P = np.concatenate(P); Q = np.array(Q); O = np.array([603.0, 92.0]); print("points", len(P)); u = math.sqrt(.5)
np_ = np.array([89.0, 90.0]); np_ /= np.linalg.norm(np_); d0 = np_ @ np.array([128.0, 597.0])      # normale du pan dans (x, h)
def carte(nom, f, s, bornes, pas):
    R = {}; N = {}
    for th in np.arange(0, 62.1, 1.0):
        t = math.radians(-th); h, a = P[:, 1] - O[0], P[:, 2] - O[1]; hh, aa = O[0] + h * math.cos(t) + a * math.sin(t), O[1] - h * math.sin(t) + a * math.cos(t); X = np.stack([P[:, 0], hh, aa], 1); j, c = f(X), s(X); ok = (X[:, 2] > 98) & (c > bornes[0]) & (c < bornes[1]) & (X[:, 2] < 420)
        for i in np.nonzero(ok & (j < 40))[0]:
            k = (int((X[i, 2] - 100) // 20), int((c[i] - bornes[0]) // pas))
            if j[i] < R.get(k, 99): R[k] = j[i]; N[k] = (Q[i], th)
    print("\n" + nom, "(lignes : en travers depuis", bornes[0], "pas", pas, "; colonnes : a de 100 par 20)"); 
    for c in range(int((bornes[1] - bornes[0]) // pas)): print("%6.0f " % (bornes[0] + c * pas) + " ".join("%4s" % ("." if (a, c) not in R else "%.0f" % R[(a, c)]) for a in range(0, 15)))
    m = sorted(R.items(), key=lambda q: q[1])[:6]; print("  mini :", [(100 + 20 * k[0], bornes[0] + pas * k[1], round(v, 1), *N[k]) for k, v in m])
# rotation inverse : on ramène le moteur dans le repère du capot fermé (l'avant du capot monte : angle négatif autour de x)
carte("DESSUS", lambda X: 595.5 - X[:, 1], lambda X: X[:, 0], (-128, 128), 16)
carte("PAN DROIT", lambda X: d0 - 1.5 - (-X[:, 0] * np_[0] + X[:, 1] * np_[1]), lambda X: -X[:, 0], (128, 218), 15)
carte("PAN GAUCHE", lambda X: d0 - 1.5 - (X[:, 0] * np_[0] + X[:, 1] * np_[1]), lambda X: X[:, 0], (128, 218), 15)
carte("FLANC DROIT", lambda X: 216.5 + X[:, 0], lambda X: X[:, 1], (171, 508), 40)
carte("FLANC GAUCHE", lambda X: 216.5 - X[:, 0], lambda X: X[:, 1], (171, 508), 40)
