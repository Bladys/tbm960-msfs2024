# -*- coding: utf-8 -*-
"""agrandit la photo N330KT (6000 px) autour de vis du karman gauche, pour voir la tete vraie.   python vis_kar_photo.py <SF> <sortie.jpg>"""
import sys, os, json, numpy as np
from unittest.mock import MagicMock
SF, sortie = sys.argv[1:3]; sys.path[:0] = [SF, os.path.dirname(SF)]
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
import pieces_fus_karman as K
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
c = json.load(open(SF + "/photos_fus.json", encoding="utf-8"))["cameras"]["n330kt"]; R = np.array(c["R"], float)
def proj(P):
    q = (np.asarray(P, float) - c["pos"]) @ R.T; w = np.abs(q[:, 2:3]); u = q[:, :2] / w; r2 = (u ** 2).sum(1, keepdims=True); u = u * (1 + c["k1"] * r2); return np.c_[c["w"] / 2 + c["f"] * u[:, 0], c["h"] / 2 + c["f"] * u[:, 1]]
A = np.array(K.VIS_HAUT_G); y = K._rang_haut(A); P = K.nappe(A, K.s_de_y(A, y)); p = proj(P); X = np.array(K.VIS_NEZ); p2 = proj(X); print(np.round(p, 0).tolist(), np.round(p2, 0).tolist())
ech = np.linalg.norm(proj(P + (0, 0, 1.0)) - p, axis=1); print("px par pouce", np.round(ech, 1))
im = Image.open("ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg"); print(im.size, c["w"], c["h"]); k = im.size[0] / c["w"]
L = []; z = 10; r = 34
for q in list(p[1:9]) + list(p2): x, y_ = q * k; L.append(im.crop((int(x - r), int(y_ - r), int(x + r), int(y_ + r))).resize((2 * r * z // 2, 2 * r * z // 2), Image.LANCZOS))
S = Image.new("RGB", (5 * 345, 2 * 345)); [S.paste(v, ((i % 5) * 345, (i // 5) * 345)) for i, v in enumerate(L)]; S.save(sortie, quality=93)
