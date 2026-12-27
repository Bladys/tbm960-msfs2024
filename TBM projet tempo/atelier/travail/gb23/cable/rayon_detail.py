# -*- coding: utf-8 -*-
from commun_cable import *
import mouvement as K, mouv_gb23_cable as C
from peau import tube
P = tube(); m, n = P.shape[:2]
for v in (0.0, .165, .3):
    c = K.deforme("CABLE", v, P.reshape(-1, 3)).reshape(m, n, 3).mean(1); ok = np.nonzero(c[:, 2] < G.BOUCHE[2] - .3)[0]; c = c[ok]; e = np.diff(c, axis=0); l = np.linalg.norm(e, axis=1); t = e / np.maximum(l, 1e-9)[:, None]; pli = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)))
    print("cable", v, "anneaux dehors", len(c)); print("   pas mm", np.round(l * 25.4).astype(int).tolist()); print("   pli deg", np.round(pli, 1).tolist()); print("   rayon mm (pli reparti sur les deux demi-pas)", np.round(25.4 * (l[:-1] + l[1:]) / 2 / np.radians(np.maximum(pli, .01))).astype(int).tolist())
    print("   h mm", np.round(c[:, 1] * 25.4).astype(int).tolist())
