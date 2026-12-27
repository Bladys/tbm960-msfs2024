# -*- coding: utf-8 -*-
"""croquis de controle du trace (Pillow) : dessus (x, a), face (x, y), profil (a, y)"""
from PIL import Image, ImageDraw
import numpy as np


def croquis(f, courbes, pts=(), k=6.0, x=(-160, 45), a=(-90, 60), y=(-3, 40)):
    W = int((x[1] - x[0]) * k); H1 = int((a[1] - a[0]) * k); H2 = int((y[1] - y[0]) * k); im = Image.new("RGB", (W, H1 + H2 + H2 + 20), "white"); d = ImageDraw.Draw(im)
    def cadre(A, B, c): d.line([A, (B[0], A[1]), B, (A[0], B[1]), A], fill=c)
    U = lambda X: ((X[0] - x[0]) * k, (a[1] - X[2]) * k)                          # dessus : avant en haut, gauche du chariot a droite
    V = lambda X: ((X[0] - x[0]) * k, H1 + 10 + (y[1] - X[1]) * k); Z = lambda X: ((X[2] - a[0]) * k, H1 + H2 + 20 + (y[1] - X[1]) * k)
    for q in range(-160, 60, 10):
        d.line([U((q, 0, a[0])), U((q, 0, a[1]))], fill=(230, 230, 230)); d.line([U((x[0], 0, q)), U((x[1], 0, q))], fill=(230, 230, 230)); d.text(U((q, 0, a[1])), str(q), fill=(120, 120, 120)); d.text(U((x[0], 0, q)), str(q), fill=(120, 120, 120))
    cadre(U((-14.65, 0, 0)), U((14.65, 0, -81)), (90, 90, 90)); cadre(U((-23.2, 0, 1.34)), U((23.2, 0, -11.5)), (150, 90, 40)); d.line([U((-23.2, 0, 1.3)), U((-23.2, 0, -83))], fill=(150, 90, 40))
    cadre(U((-200, 0, -6)), U((-100, 0, 44)), (220, 0, 0)); d.line([U((-150, 0, -90)), U((-150, 0, 40))], fill=(0, 0, 200))
    d.line([V((x[0], 0, 0)), V((x[1], 0, 0))], fill=0); d.line([Z((0, 0, a[0])), Z((0, 0, a[1]))], fill=0); cadre(V((-23.2, 23.1, 0)), V((23.2, 15.8, 0)), (150, 90, 40)); cadre(Z((0, 23.1, -11.5)), Z((0, 15.8, 1.34)), (150, 90, 40))
    for C, col in courbes:
        for F in (U, V, Z): d.line([F(p) for p in C], fill=col, width=3)
    for p, col in pts:
        for F in (U, V, Z): q = F(p); d.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], outline=col, width=2)
    im.save(f)
