# -*- coding: utf-8 -*-
"""Rayures de reflet de la surface EXACTE du bout d'aile sous une camera libre (points serres, tampon de profondeur, sans Blender).
python zebre_vue.py <sortie.png> source=<pieces_aile_saumon.py> centre=238,4,-139 dir=.35,.35,1 large=22 pas=90"""
import os, sys, math
os.environ["FAMILLE"] = "aile"; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "..", "atelier", "commun")); import chemin
import numpy as np
from PIL import Image
import cotes_aile as G, surface_aile as S
opt = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a); src = opt.get("source", os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_saumon.py")); t = open(src, encoding="utf-8").read(); t = t[t.index("# ================================================================== 1. SURFACE"):t.index("# ==== FIN DE LA SURFACE")]
M = dict(np=np, G=G, S=S, math=math); exec(compile(t, src, "exec"), M); pt, nm = M["pt"], M["nm"]
f3 = lambda k, d: np.array([float(x) for x in opt.get(k, d).split(",")])
c, d, L = f3("centre", "238,4,-139"), f3("dir", ".35,.35,1"), float(opt.get("large", 22)); q0, q1, v0, v1 = f3("zone", "226,252,-14,9"); W, H = 1200, 800; d /= np.linalg.norm(d); x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x)
Q, V = np.meshgrid(np.arange(q0, q1, .02), np.arange(v0, v1, .02)); I = np.zeros((H, W)); Z = np.full((H, W), -1e9); im = np.full((H, W), 128, np.uint8)
for i in range(0, Q.shape[0], 40):
    qq, vv = Q[i:i + 40], V[i:i + 40]; P, N = pt(qq, vv).reshape(-1, 3), nm(qq, vv).reshape(-1, 3); r = 2 * (N @ d)[:, None] * N - d; e = np.arcsin(np.clip(r[:, 1], -1, 1)); w = np.sin(e * float(opt.get("pas", 90))) > 0
    X = np.round(W / 2 + (P - c) @ x / L * W).astype(int); Y = np.round(H / 2 - (P - c) @ y / L * W).astype(int); z = (P - c) @ d; g = (X >= 0) & (X < W) & (Y >= 0) & (Y < H) & (N @ d > 0); X, Y, z, w = X[g], Y[g], z[g], w[g]; o = np.argsort(z); X, Y, z, w = X[o], Y[o], z[o], w[o]
    m = z > Z[Y, X]; Z[Y[m], X[m]] = z[m]; im[Y[m], X[m]] = np.where(w[m], 235, 20)
Image.fromarray(im).save(sys.argv[1])
