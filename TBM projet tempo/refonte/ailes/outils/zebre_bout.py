# -*- coding: utf-8 -*-
"""Rayures de reflet de la SURFACE exacte du bout d'aile (sans maillage), en pur calcul : montre si une ondulation vient des courbes elles-memes. python zebre_bout.py <sortie.png> [source=pieces_aile_saumon.py] [pas=9]"""
import os, sys, math
os.environ["FAMILLE"] = "aile"; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "..", "atelier", "commun")); import chemin
import numpy as np
from PIL import Image
import cotes_aile as G, surface_aile as S
opt = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a); src = opt.get("source", os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_saumon.py")); t = open(src, encoding="utf-8").read(); t = t[t.index("# ================================================================== 1. SURFACE"):t.index("# ==== FIN DE LA SURFACE")]
M = dict(np=np, G=G, S=S, math=math); exec(compile(t, src, "exec"), M); nm = M["nm"]; pt = M["pt"]
q = np.linspace(233, 264, 1240); f = np.linspace(0, 1, 460); L = []
for face, oeil in (("h", np.array([.35, .60, -.72])), ("b", np.array([.55, -.70, -.45])), ("ext", np.array([.95, .15, .25]))):
    su, sl = S._long(q); lon = -su if face == "h" else sl; Q, FR = np.meshgrid(q, f); V = FR ** 1.25 * lon[None] * .985; N = nm(Q, V); oe = oeil / np.linalg.norm(oeil); r = 2 * (N @ oe)[..., None] * N - oe
    e = np.degrees(np.arctan2(r[..., 1], np.hypot(r[..., 0], r[..., 2]))); az = np.degrees(np.arctan2(r[..., 0], r[..., 2])); k = float(opt.get("pas", 9)); a = (np.floor(e / k) % 2 * 150 + 60).astype(np.uint8); b = (np.floor(az / k) % 2 * 150 + 60).astype(np.uint8); L += [a, b]
h = np.concatenate([np.concatenate([L[i], np.full((L[i].shape[0], 12), 255, np.uint8), L[i + 1]], 1) for i in (0, 2, 4)], 0); Image.fromarray(h).save(sys.argv[1]); print(h.shape)
