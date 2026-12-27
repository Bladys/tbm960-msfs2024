# -*- coding: utf-8 -*-
import runpy, sys, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/bouche.py")
import numpy as np
from PIL import Image, ImageDraw
M, t, b = G["M"], G["t"], G["b"]; O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
nous_t = np.array([20.65 - .1 * .0943, 10.60 + .1 * .0283, .0943, -.0283, .60]); k = (65.5 - 35.25) / 33.15; nous_b = np.array([11.42 + 9.53 * k, 6.86 + 3.54 * k, 9.53 / 33.15, 3.54 / 33.15, .64])
print("nous : tube", nous_t.round(2), "bras", nous_b.round(2)); print("mesure : tube", t.round(2), "bras", b.round(2))
def trace(d, p, im, s0, s1, col, box, k):
    s = np.linspace(s0, s1, 12); A = np.c_[p[0] + p[2] * (s - 65.5), p[1] + p[3] * (s - 65.5), s]; W = M.vraie(A); q = M.Q[M.nom(im)]; o = q[3:6]; dd = W[-1] - W[0]; dd /= np.linalg.norm(dd); v = W[0] - o; v = v - (v @ dd) * dd; D = np.linalg.norm(v); v /= D; w = np.cross(dd, v); a = np.arcsin(p[4] / D); x0, y0, kz = M.ZZ[im]
    for sg in (1, -1):
        n = -np.sin(a) * v + sg * np.cos(a) * w; U = M.pj(q, W + p[4] * n, M.nom(im)); P = (np.c_[(U[:, 0] - x0) * kz, (U[:, 1] - y0) * kz] - box[:2]) * k; d.line([tuple(z) for z in P], fill=col, width=3)
    c = W[0]; e1 = v; e2 = w; r = np.array([c + p[4] * (np.cos(f) * e1 + np.sin(f) * e2) for f in np.linspace(0, 2 * np.pi, 40)]); U = M.pj(q, r, M.nom(im)); P = (np.c_[(U[:, 0] - x0) * kz, (U[:, 1] - y0) * kz] - box[:2]) * k; d.line([tuple(z) for z in P], fill=col, width=2)
L = []
for im, box, k in (("865d", (1000, 420, 1500, 820), 1.2), ("877", (1290, 0, 1790, 400), 1.2), ("874", (1450, 40, 1900, 400), 1.33), ("876", (1360, 150, 1810, 510), 1.33)):
    I = Image.open("zz%s.png" % im).convert("RGB").crop(box).resize((600, 480), Image.LANCZOS); d = ImageDraw.Draw(I); trace(d, nous_t, im, 65.6, 70.9, (255, 0, 0), box, k); trace(d, nous_b, im, 62, 68.4, (255, 120, 0), box, k); trace(d, t, im, 65.65, 70, (0, 200, 0), box, k); trace(d, b, im, 62, 67, (0, 230, 230), box, k); d.text((6, 460), im, fill=(255, 0, 255)); L.append(I)
W = Image.new("RGB", (1206, 966), (255, 255, 255))
for i, q in enumerate(L): W.paste(q, ((i % 2) * 606, (i // 2) * 486))
W.save(O + "superpose.png")
