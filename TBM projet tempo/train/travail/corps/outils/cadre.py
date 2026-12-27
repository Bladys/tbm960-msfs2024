# -*- coding: utf-8 -*-
"""cadre.py ecrit <json> q1 q2 ... : cadrages pour voir_ph.py ; cadre.py planche <sortie.jpg> q1 q2 ... : photo | aretes du rendu | rendu, plus courbes d'egale clarte si q finit par :bas:haut"""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from t71 import case, D
VU = os.path.normpath(os.path.join(H, "..", "vues")) + "/"; TA = 700
def base(q): return ":".join(q.split(":")[:4])
def nom(i): return "ph_%d" % i
if sys.argv[1] == "ecrit":
    L = []
    for i, q in enumerate(sys.argv[3:]):
        k, V, x0, y0, l, rot = case(base(q)); L.append(dict(nom=nom(i), vue=k, x0=x0, y0=y0, l=l, taille=TA, c=[float(v) for v in q.split(":")[1].split(",")]))
    json.dump(L, open(sys.argv[2], "w"))
else:
    def iso(im, lo, hi):
        a = np.clip((np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(3))).astype(float) - lo) / (hi - lo), 0, 1); n = np.floor(a * 14); e = (np.abs(np.diff(n, axis=0, prepend=n[:1])) + np.abs(np.diff(n, axis=1, prepend=n[:, :1]))) > 0; rgb = np.stack([a * 255] * 3, 2); rgb[e] = (60, 90, 255); return Image.fromarray(rgb.astype(np.uint8))
    R = []
    for i, q in enumerate(sys.argv[3:]):
        k, V, x0, y0, l, rot = case(base(q)); ph = V.im.crop((x0, y0, x0 + l, y0 + l)).rotate(rot, expand=True).resize((TA, TA), Image.LANCZOS); re = Image.open(VU + nom(i) + ".png").convert("RGB").rotate(rot, expand=True).resize((TA, TA), Image.LANCZOS)
        a = np.asarray(re.convert("L").filter(ImageFilter.GaussianBlur(1.2))).astype(float); g = np.hypot(np.gradient(a, axis=0), np.gradient(a, axis=1)); s = ph.copy(); s.paste((0, 220, 40), mask=Image.fromarray(((g > 7) * 255).astype(np.uint8))); P = [ph, s, re]; r = q.split(":")[4:]
        if len(r) >= 2: P.append(iso(ph, float(r[0]), float(r[1])))
        if len(r) >= 4: P.append(iso(re, float(r[2]), float(r[3])))
        for im in P[:1]:
            d = ImageDraw.Draw(im)
            for gx in range(100, TA, 100): d.line([(gx, 0), (gx, 7)], fill=(255, 0, 0)); d.line([(0, gx), (7, gx)], fill=(255, 0, 0))
            d.text((12, 8), q, fill=(255, 0, 0))
        R.append(P)
    n = max(len(P) for P in R); w = Image.new("RGB", (n * (TA + 6), len(R) * (TA + 6)))
    for j, P in enumerate(R):
        for i, im in enumerate(P): w.paste(im, (i * (TA + 6), j * (TA + 6)))
    w.save(D + sys.argv[2], quality=91); print(w.size)
