# -*- coding: utf-8 -*-
"""Bas de jupe sur toutes les photos calees de l'avion : zone de 7 pouces, contraste etire."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from trace import Vue, TR
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"; L = []
for n in json.load(open(TR + "/vues.json")):
    V = Vue(n, 1.0); a, b = V.px(np.array([(0, 15.6, 0), (0, 16.6, 0)])); u = np.hypot(*(a - b)); r = 3.4 * u; q = [int(a[0] - r), int(a[1] - r), int(a[0] + r), int(a[1] + r)]
    if a[0] < -r or a[1] < -r or a[0] > V.im.width + r or a[1] > V.im.height + r: print(n, "hors champ"); continue
    im = V.im.crop(q).resize((640, 640), Image.LANCZOS); A = np.asarray(im).astype(float); m = A.sum(2) > 0
    if m.sum() < 1000: print(n, "vide"); continue
    lo, hi = np.percentile(A[m], 3), np.percentile(A[m], 97); im = Image.fromarray((np.clip((A - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)); ImageDraw.Draw(im).text((6, 6), "%s  %.0f px/in" % (n, u), fill=(255, 0, 0)); L.append(im); print(n, "%.1f px/in" % u)
c = 5; w = Image.new("RGB", (c * 646, ((len(L) + c - 1) // c) * 646))
for i, im in enumerate(L): w.paste(im, ((i % c) * 646, (i // c) * 646))
w.save(D + "w42.jpg", quality=90); print(w.size)
