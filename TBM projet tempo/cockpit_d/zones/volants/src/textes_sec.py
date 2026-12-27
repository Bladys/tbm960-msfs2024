# -*- coding: utf-8 -*-
"""Verifie les textes sans Blender : chaque lettre est dessinee a sa place sur l'apercu de la forme haute."""
import sys; import a_sec, numpy as np, math; from PIL import Image, ImageDraw, ImageFont
import textes, repere as R
g = textes.lot(); print(len(g.L), "elements"); [print({k: v for k, v in e.items() if k not in ("plan", "traces")}) for e in g.L[:4]]
from voir_haut import *
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 90)
def pose(im, oeil, vise, champ, W, H, L):
    o = np.asarray(oeil, float); d = np.asarray(vise, float) - o; d /= np.linalg.norm(d); r = np.cross(d, [0, 1., 0]); r /= np.linalg.norm(r); u = np.cross(r, d); f = W / 2 / math.tan(math.radians(champ / 2)); pr = lambda P: ((P - o) @ np.stack([r, u, d], 1)); D = ImageDraw.Draw(im); n = 0
    for e in L:
        M = np.array(e["plan"]["M"]) @ np.array([[1, 0, 0, e["u"]], [0, 1, 0, e["v"]], [0, 0, 1, e["n"]], [0, 0, 0, 1.]]); P0, nz = M[:3, 3], M[:3, 2]
        if (P0 - o) @ nz > 0: continue
        if e["genre"] == "texte":
            b = F.getbbox(e["t"]); w = (b[2] - b[0]) / (F.getbbox("H")[3] - F.getbbox("H")[1]) * e["h"] * (1. if "large" in e["style"] else .82); h = e["h"]; q = np.array([(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2, -h / 2)]); G_ = Image.new("L", (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(G_).text((-b[0], -b[1]), e["t"], font=F, fill=255); Q = np.array([pr((M @ [x, y, 0, 1])[:3]) for x, y in q]); X = np.c_[W / 2 + f * Q[:, 0] / Q[:, 2], H / 2 - f * Q[:, 1] / Q[:, 2]]; x0, y0 = np.floor(X.min(0)).astype(int) - 1; x1, y1 = np.ceil(X.max(0)).astype(int) + 1; A, B = [], []
            for (x, y), (a, c) in zip(X - [x0, y0], [(0, 0), (G_.width, 0), (G_.width, G_.height), (0, G_.height)]): A += [[x, y, 1, 0, 0, 0, -a * x, -a * y], [0, 0, 0, x, y, 1, -c * x, -c * y]]; B += [a, c]
            try: k = np.linalg.solve(np.array(A), np.array(B))
            except np.linalg.LinAlgError: continue
            m = G_.transform((int(x1 - x0), int(y1 - y0)), Image.PERSPECTIVE, k.tolist(), Image.BICUBIC); im.paste((255, 255, 255), (int(x0), int(y0)), m); n += 1
        else:
            for t in e["traces"]:
                Q = np.array([pr((M @ [x, y, 0, 1])[:3]) for x, y in t["poly"]]); D.polygon([(W / 2 + f * a / c, H / 2 - f * b / c) for a, b, c in Q], fill=(255, 255, 255))
    return im
H8 = lambda x, y, z: (XV + x / 25.4, YV + y / 25.4, AV + z / 25.4); from cotes import *
cams = dict(disc=(*cam(H8(125, 96, 0), 260, 0, 38), 26), check=(*cam(H8(-112, 100, 10), 260, 0, 30), 30), com2=(*cam(H8(-90, 100, 30), 150, -62, 10), 40), trim=(*cam(H8(101, 113, 30), 230, 0, 14), 22), droit=(*cam((-XV + 112 / 25.4, YV + 95 / 25.4, AV + 10 / 25.4), 300, 0, 28), 30), ptt=(*cam(H8(90, 100, 30), 150, 62, 10), 40))
if __name__ == "__main__":
    vs = sys.argv[1:]; W = Image.new("RGB", (900 * min(2, len(vs)), 600 * ((len(vs) + 1) // 2)))
    for i, v in enumerate(vs): o, p, c = cams[v]; W.paste(pose(rendh(o, p, c, W=900, H=600), o, p, c, 900, 600, g.L), (900 * (i % 2), 600 * (i // 2)))
    W.save(V + "crops/textes.png")
