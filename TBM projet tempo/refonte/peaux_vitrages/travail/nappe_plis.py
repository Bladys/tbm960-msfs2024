# -*- coding: utf-8 -*-
"""mesure des plis de la nappe du karman : python nappe_plis.py <src fuselage> [lisse]   (lisse : sur surface_lisse)
angle entre normales voisines rapporte a la distance ; imprime les zones ou la normale tourne plus vite que ses voisines, et l'image des normales (t, s)."""
import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = ([os.path.join(os.path.dirname(os.path.abspath(__file__)), 'neuf')] if 'neuf' in sys.argv else []) + [SF, os.path.dirname(SF)]; import numpy as np
import pieces_fus_karman as K
if "lisse" in sys.argv:
    import surface_lisse as SL
    K.S = SL.Peau()
T_ = K._table(); print("T_BAS", T_["T_BAS"], "stations", T_["t"][0][0], T_["t"][1][-1], T_["t"][2][-1])
t = np.arange(-160, T_["T_BAS"] + 150, .25); s = np.linspace(0, 5, 101); A, B = np.meshgrid(t, s, indexing="ij"); P = K.nappe(A, B); N = K.normale(A, B)
an = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))
du = an(N[1:], N[:-1]); lu = np.linalg.norm(P[1:] - P[:-1], axis=2); dv = an(N[:, 1:], N[:, :-1]); lv = np.linalg.norm(P[:, 1:] - P[:, :-1], axis=2)
ku, kv = du / np.maximum(lu, .02), dv / np.maximum(lv, .02)       # degres par pouce
# defaut : la courbure normale change brusquement ; difference seconde des normales le long de t
d2 = np.linalg.norm(N[2:] - 2 * N[1:-1] + N[:-2], axis=2); print("difference seconde le long de la nappe : p50 %.4f p95 %.4f max %.4f" % (np.median(d2), np.percentile(d2, 95), d2.max()))
q = np.argwhere(d2 > .03); print("pics", len(q)); vu = []
for i, j in sorted(q.tolist(), key=lambda x: -d2[x[0], x[1]]):
    if all(abs(i - a) + abs(j - b) > 14 for a, b in vu): vu.append((i, j)); print("  t %.2f s %.2f  point %s  d2 %.3f" % (t[i + 1], s[j], np.round(P[i + 1, j], 2), d2[i, j]))
    if len(vu) > 18: break
from PIL import Image
im = ((N * .5 + .5) * 255).astype(np.uint8); Image.fromarray(im.transpose(1, 0, 2)[::-1]).resize((im.shape[0] * 2, 606), Image.NEAREST).save(sys.argv[2]); e = np.clip(d2 / .04, 0, 1); Image.fromarray((e.T[::-1] * 255).astype(np.uint8)).resize((im.shape[0] * 2, 606), Image.NEAREST).save(sys.argv[2].replace(".png", "_d2.png"))
np.savez(sys.argv[2].replace(".png", ".npz"), t=t, s=s, P=P, N=N)
