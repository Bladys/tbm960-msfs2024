# -*- coding: utf-8 -*-
"""Pour chaque anneau : pli le plus grand sur la course (hors du passe-cable), a quel instant, et a cable 0 et 1."""
from commun_cable import *
import mouvement as K, mouv_gb23_cable as C
from peau import tube
P = tube(); m, n = P.shape[:2]; V = np.linspace(0, 1, 101); A_ = np.zeros((len(V), m))
for q, v in enumerate(V):
    c = K.deforme("CABLE", v, P.reshape(-1, 3)).reshape(m, n, 3).mean(1); e = np.diff(c, axis=0); l = np.linalg.norm(e, axis=1); t = e / np.maximum(l, 1e-9)[:, None]; p = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))); ok = (c[1:-1, 2] < G.BOUCHE[2] - .2) & (l[:-1] > .05); A_[q, 1:-1] = np.where(ok, p, 0)
S_ = C.S_ANNEAUX * 25.4
for i in range(1, m - 1): print("%2d os %5.2f  s %5.0f mm  pas %4.0f/%4.0f  pli max %4.1f a %.2f   a 0 : %4.1f   a 1 : %4.1f" % (i, C.OS_ANNEAUX[i], S_[i], S_[i - 1] - S_[i], S_[i] - S_[i + 1], A_[:, i].max(), V[A_[:, i].argmax()], A_[0, i], A_[-1, i]))
