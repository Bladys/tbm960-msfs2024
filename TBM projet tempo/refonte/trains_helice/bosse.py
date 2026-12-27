"""porte basse fermee : hauteur de sa peau exterieure sous la surface du dessous de l'aile (surface ajustee autour de l'ouverture)"""
from composantes import *
import numpy as np
t = dict(TRAIN_PRINCIPAL_G=6.6667); K = composantes("TRAIN_GAUCHE", t); W = composantes("AILE_GAUCHE")
P = [c for c in K if c["mat"].endswith("VOILURE") and len(c["T"]) > 100]; print([(c["noeud"], len(c["T"]), c["V"].min(0).round(3).tolist(), c["V"].max(0).round(3).tolist()) for c in P])
A = np.concatenate([c["V"] for c in W if c["mat"].endswith("AILE")]); B = np.concatenate([c["V"] for c in P]); lo, hi = B.min(0) - .12, B.max(0) + .12; s = A[(A[:, 0] > lo[0]) & (A[:, 0] < hi[0]) & (A[:, 2] > lo[2]) & (A[:, 2] < hi[2]) & (A[:, 1] < -.38)]
print("sommets de peau d'aile autour :", len(s), "y", s[:, 1].min().round(3), s[:, 1].max().round(3))
def base(q): x, z = q[:, 0] - 1.5, q[:, 2] + 4.0; return np.c_[np.ones(len(q)), x, z, x * z, x * x, z * z]
w = np.ones(len(s), bool)
for _ in range(6): c, *_r = np.linalg.lstsq(base(s[w]), s[w, 1], rcond=None); r = s[:, 1] - base(s) @ c; w = np.abs(r) < .004
print("ajustement : %d sommets gardes, ecart type %.2f mm" % (w.sum(), 1e3 * r[w].std()))
for c1 in P: h = 1e3 * (c1["V"][:, 1] - base(c1["V"]) @ c); print(c1["noeud"], "hauteur par rapport a la peau de l'aile (mm, negatif = depasse vers le bas) : min %.1f, 5%% %.1f, median %.1f, max %.1f" % (h.min(), np.percentile(h, 5), np.median(h), h.max()))
