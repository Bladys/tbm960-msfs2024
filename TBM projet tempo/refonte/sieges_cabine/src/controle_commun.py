# -*- coding: utf-8 -*-
"""Controle des tuiles communes (refonte/commun/details) : ce qu'il reste du relief quand le jeu reduit l'image a 0,9 m (2,06 px/mm), a 0,5 m (3,7 px/mm) et a 0,3 m (6,2 px/mm) ; puis essai du cuir commun sur le siege, meme decor que essai_grain.py."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
import lumiere
from essai_densite import *
R = T + "refonte/commun/details/"; J = json.load(open(R + "details.json"))
def niveau(A, n):      # niveau fractionnaire : melange de deux reductions, comme le filtrage du jeu
    a = int(np.floor(max(n, 0))); f = max(n, 0) - a; p = reduit(A, a) / 127.5 - 1; q = reduit(A, a + 1) / 127.5 - 1; e = lambda v: np.degrees(np.arctan(np.sqrt((v[..., :2] ** 2).sum(-1).mean()))); return e(p) * (1 - f) + e(q) * f
print("tuile                 px/mm   pente pleine | 0,9 m | 0,5 m | 0,3 m (degres)")
L = [(k, R + "TBM960_DETAIL_%s_NORM.png" % k, v["pixels"] / v["cote_mm"]) for k, v in J.items()] + [("cuir n. 3 (la mienne)", O + "detail_cuir3_NORM.png", 16.), ("cuir n. 4 (la mienne)", O + "detail_cuir4_NORM.png", 8.)]
for k, f, d in L:
    A = np.asarray(Image.open(f).convert("RGB")); print("%-22s %4.0f   %5.1f        | %4.1f  | %4.1f  | %4.1f" % (k, d, niveau(A, 0), *[niveau(A, np.log2(d / v)) for v in (2.06, 3.7, 6.2)]))
def env2(d, flou=.35):
    az = np.degrees(np.arctan2(d[..., 0], d[..., 2])); el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))); so = 4 + 42 * flou; f = lambda v, h: 1 / (1 + np.exp((np.abs(v) - h) / (so / 3)))
    w = f((az + 200) % 62 - 31, 17) * f(el - 20, 15); return (np.array((.10, .10, .11)) + .10 * np.clip(d[..., 1:2], 0, 1) + w[..., None] * np.array((1.5, 1.8, 2.3)))
lumiere.env = env2; a, c = (reduit(np.asarray(Image.open(R + "TBM960_DETAIL_CUIR_%s.png" % q).convert("RGB")), 3) for q in ("NORM", "COMP"))
for t, f in ((noir, "noir"), (None, "beige")): im, _, _ = rend(SD, K, 1247, 871, None, x2=2, teinte=t, force=.12, detail=lambda s: dict(norm=a, comp=c, uvscale=4096 / (s["den"] * 128.), scale=1., masque=cuir)); im.save(O + "tmp_commun_%s.png" % f); print("cuir commun,", f, {k: float(round(contraste(im, z), 1)) for k, z in Z.items()})
