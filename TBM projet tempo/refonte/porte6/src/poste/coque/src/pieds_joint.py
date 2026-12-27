# -*- coding: utf-8 -*-
"""pieds_joint.py ($PY) : joint entre COQ_PIEDS et PP6_PAROI_BASSE, coupe par coupe (aretes coupees par le plan y = constante : exact)."""
import sys, json, numpy as np; T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; sys.path.insert(0, T + "src"); import peau as K
n = np.load(T + "essai_montage/c3/neuf.npz"); k = json.loads(str(n["K"])); z = np.load(T + "src/poste/coque/travail/pieds.npz")
def coupe(P, y):
    o = []
    for i in range(3): A, B = P[:, i], P[:, (i + 1) % 3]; m = (A[:, 1] - y) * (B[:, 1] - y) < 0; t = ((y - A[m, 1]) / (B[m, 1] - A[m, 1]))[:, None]; o.append(A[m] + t * (B[m] - A[m]))
    return np.concatenate(o)
for g, c in (("G", 1), ("D", -1)):
    P = n["P"][np.isin(n["I"], [i for i, x in enumerate(k) if x["nom"] == "PP6_PAROI_BASSE_" + g])] / .0254; P = P[P[:, :, 2].min(1) > -113.5]; F = z[g + "_panneau_F"]; F = np.r_[F[:, :3], F[F[:, 3] >= 0][:, [0, 2, 3]]]; V = z[g + "_panneau_V"][F]; V = V[V[:, :, 2].max(1) < -108]; R = []
    for y in (-14, -11, -8, -5, -3.6, 2.8, 4, 5.5):
        a, b = coupe(P, y), coupe(V, y); ea, eb = K.vers_carte(a)[1], K.vers_carte(b)[1]; f = lambda lim: (b[eb > lim][:, 2].min() - a[ea > lim][:, 2].max()) * 25.4; R.append((y, round(f(-.3), 2), round(f(-1.6), 2), round(f(-4), 2), round(float(ea[np.argsort(-a[:, 2])[:40]].max() - eb.max()), 2)))
    print(g, "y, joint mm entre dessus (e>-0,3), entre flancs (e>-1,6), (e>-4), marche mm :", R)
