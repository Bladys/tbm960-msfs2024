# -*- coding: utf-8 -*-
"""Redresse l'image du film dans un plan perpendiculaire a l'essieu : vue de face de la roue, a l'echelle, plan X donne.  redresse_1088.py <image 1172 px> X sortie [demi-largeur=3.4] [px/in=130]"""
import sys, os, json, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
MOI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(MOI, "..", "..", "avion", "src")); sys.dont_write_bytecode = True
import cotes_train as K
f, X, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; D = float(sys.argv[4]) if len(sys.argv) > 4 else 3.4; E = float(sys.argv[5]) if len(sys.argv) > 5 else 130
j = json.load(open(os.path.join(MOI, "cameras_moi.json"))); c = j["cameras"]["v1088"]; v = j["vues"]["v1088"]; R, t = np.array(c["R"]), np.array(c["t"]); im = np.asarray(Image.open(f).convert("RGB"), np.float32); G = im.shape[1] / v["w"]
n = int(2 * D * E); g = (np.arange(n) + .5) / E - D; U, W = np.meshgrid(-g, -g); P = np.stack([np.full(U.shape, X), W, K.AXE[2] + U], -1)      # vu de gauche : l'avant (z +) est a gauche
C = (P @ K.T2H[:3, :3].T + K.T2H[:3, 3]) @ R.T + t; x = (1920 + c["f"] * C[..., 0] / C[..., 2] - v["x0"]) * G; y = (1080 + c["f"] * C[..., 1] / C[..., 2] - v["y0"]) * G
o = np.stack([nd.map_coordinates(im[..., k], [y, x], order=1, mode="constant", cval=0) for k in range(3)], -1); q = Image.fromarray(o.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(q)
for r in (1.35, 1.5, 1.83, 2.02, 2.18, 2.335, 2.94, 3.25):
    for a in range(0, 360, 3): xx, yy = n / 2 + r * E * math.sin(math.radians(a)), n / 2 - r * E * math.cos(math.radians(a)); d.point((xx, yy), fill=(255, 60, 60) if r in (2.02, 2.335) else (255, 220, 0))
q.save(out)
