# -*- coding: utf-8 -*-
"""Trace des formes du repere T sur les photos calees de la fonderie."""
import sys, numpy as np
from PIL import Image, ImageDraw
import rayons as Ry
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; NOMS = dict(F="tr_front", R="tr_rear", A="tr_a", B="tr_b", T="tr_top", D="tr_below")
class VueF:
    def __init__(s, k, e=2.0):
        s.k = k; im = Image.open(W + "/bas/%s.jpg" % NOMS[k]).convert("RGB"); s.w0 = im.width; s.q = im.width / 1280.0; s.e = e; s.im = im.resize((int(1280 * e), int(im.height / s.q * e)), Image.LANCZOS); s.d = ImageDraw.Draw(s.im)
    def px(s, P): return np.array([Ry.proj(s.k, p) for p in np.atleast_2d(np.array(P, float))]) * s.e
    def ligne(s, P, c=(0, 255, 60), w=2): s.d.line([tuple(a) for a in s.px(P)], fill=c, width=w)
    def cercle(s, y, r, c=(0, 255, 60), a0=0, a1=360, cx=0, cz=0): t = np.radians(np.linspace(a0, a1, 121)); s.ligne(np.stack([cx + r * np.sin(t), np.full(121, y), cz + r * np.cos(t)], 1), c)
    def cercle_x(s, x, y, z, r, c=(0, 255, 60)): t = np.radians(np.linspace(0, 360, 91)); s.ligne(np.stack([np.full(91, x), y + r * np.cos(t), z + r * np.sin(t)], 1), c)
    def coupe(s, c, l, h):
        q = s.px([c])[0]; x0, y0 = int(q[0] - l / 2), int(q[1] - h / 2); return s.im.crop((x0, y0, x0 + l, y0 + h))
