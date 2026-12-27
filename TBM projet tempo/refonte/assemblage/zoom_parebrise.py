# -*- coding: utf-8 -*-
import sys, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
from rendu import Scene, regarde
from collections import Counter
from PIL import Image
D = T + "refonte/assemblage/controle_model"; S = Scene(["FUSELAGE", "PORTES", "CABINE", "CAPOT"], {}, livree=None, niveau=0, dossier=D); g = S.C == 0; D2 = np.array([p["deux"] for p in S.pieces])
def vue(o, v, c, n, W=1000, H=700):
    K = regarde(o, v, c); I, z = S.lance(g, K, W, H, deux=True)[:2]; J, y = S.lance(g, K, W, H)[:2]; o_ = np.asarray(o, float); m = I >= 0; dos = np.zeros(I.shape, bool); i = I[m]; w = S.P[i].mean(1) - o_; dos[m] = ((w * S.G[i]).sum(1) > 1e-4) & ~D2[S.M[i]]
    c1 = np.zeros(I.shape); trou = dos & ((J < 0) | (y > z + .12)); N = np.zeros((H, W, 3)); j = J >= 0; q = S.G[J[j]]; q = q / np.linalg.norm(q, axis=1, keepdims=True); N[j] = (90 + 130 * np.abs(q @ np.array([.55, .7, .45])))[:, None]; N[~j] = (70, 110, 170); N[trou] = N[trou] * .4 + np.array([255, 0, 0]) * .6
    Image.fromarray(N.clip(0, 255).astype(np.uint8)).save(T + "refonte/assemblage/images_jours/zoom_%s.png" % n)
    p = S.P[I[trou]].mean(1) if trou.any() else np.zeros((1, 3)); print(n, "px", trou.sum(), "ciel", (trou & (J < 0)).sum(), Counter((S.pieces[k]["noeud"], S.pieces[k].get("mat", "?")) for k in S.M[I[trou]]).most_common(4), "boite m", p.min(0).round(3), p.max(0).round(3), "derriere", Counter(S.pieces[k]["noeud"] for k in S.M[J[trou & j]]).most_common(3), flush=True)
    return p
p = vue((3.2, .9, -3.6), (0.4, .35, -3.0), .45, "pb1")
h = np.median(p, 0); print("centre", h.round(3)); vue(tuple(h + np.array([1.1, .35, -.1])), tuple(h), .5, "pb2"); vue(tuple(h + np.array([.9, .6, .7])), tuple(h), .5, "pb3")
