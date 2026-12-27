# -*- coding: utf-8 -*-
"""Lecture precise de points dans les deux grandes photos : D = photo officielle de face (5000x3333, F-WWRJ), E = photo oblique (6720x4480, F-HAHF)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
FIC = {"D": "dash.jpg", "E": "eb656.jpg"}; _a = {}
def arr(n):
    if n not in _a: _a[n] = np.asarray(Image.open(FIC[n]).convert("RGB"))
    return _a[n]
CR = dict(d1=("D", 1420, 1360, 1.72), d2=("D", 2120, 1360, 1.9), d3=("D", 2850, 1360, 1.8), d4=("D", 1180, 1860, 1.95), d5=("D", 1960, 2020, 1.95), d6=("D", 2640, 2020, 1.95), d7=("D", 3240, 1580, 1.75), d8=("D", 1120, 1580, 2.2), e1=("E", 560, 440, 1.), e2=("E", 560, 1800, 1.), e3=("E", 1900, 360, .87), e4=("E", 2600, 1000, .97))
def lu(c, u, v): n, x0, y0, k = CR[c]; return n, np.array([x0 + (u - 28) / k, y0 + (v - 28) / k])
def centre(n, p, r, s=1, tour=5):
    """barycentre d'une tache claire (s=1) ou sombre (s=-1) de rayon ~r"""
    A = arr(n); p = np.array(p, float)
    for _ in range(tour):
        x0, y0 = int(p[0] - 2 * r), int(p[1] - 2 * r); Z = A[y0:y0 + int(4 * r) + 2, x0:x0 + int(4 * r) + 2].astype(float).mean(2) * s; yy, xx = np.mgrid[0:Z.shape[0], 0:Z.shape[1]]; X = xx + x0 + .5; Y = yy + y0 + .5; d = np.hypot(X - p[0], Y - p[1])
        c = (d > 1.3 * r) & (d < 2 * r); base = np.median(Z[c]); m = d <= r; w = np.maximum(Z - base - .25 * (Z[m].max() - base), 0) * m
        if w.sum() <= 0: break
        q = np.array([(w * X).sum(), (w * Y).sum()]) / w.sum(); fin = np.hypot(*(q - p)) < .02; p = q
        if fin: break
    return p
def planche(L, out, r=None, k=6, h=16, W=8):
    """L : (image, xy, nom) ; petites loupes avec une croix au point"""
    f = ImageFont.load_default(11); T = []
    for n, p, nom in L:
        kk, hh = (k, h) if n == "D" else (k * .5, h * 2); x0, y0 = int(p[0]) - hh, int(p[1]) - hh; c = Image.fromarray(arr(n)[max(0, y0):y0 + 2 * hh, max(0, x0):x0 + 2 * hh]).resize((int(2 * hh * kk),) * 2, Image.BICUBIC); m = np.asarray(c).astype(float); m = np.clip((m - np.percentile(m, 1)) / (np.percentile(m, 99.5) - np.percentile(m, 1) + 1) * 255, 0, 255).astype(np.uint8); c = Image.fromarray(m); d = ImageDraw.Draw(c); u, v = (p[0] - x0) * kk, (p[1] - y0) * kk
        d.line((u - 14, v, u - 4, v), fill="lime"); d.line((u + 4, v, u + 14, v), fill="lime"); d.line((u, v - 14, u, v - 4), fill="lime"); d.line((u, v + 4, u, v + 14), fill="lime"); d.text((2, 2), "%s %s" % (n, nom), fill="yellow", font=f); T.append(c)
    w, hh = T[0].size; S = Image.new("RGB", (W * (w + 4), ((len(T) + W - 1) // W) * (hh + 4)), "white")
    for i, t in enumerate(T): S.paste(t, ((i % W) * (w + 4), (i // W) * (hh + 4)))
    S.save(out); print(out, S.size)
FIC.update(A="ao7.jpg", B="ao8.jpg", F="eb653.jpg", G="eb655.jpg", C="ao6.jpg")
CR.update(a1=("A", 1230, 980, 1.08), a2=("A", 2480, 800, 1.0), a3=("A", 3500, 950, .98), m1=("F", 1750, 2380, 1.4), m2=("F", 1900, 2750, 1.5))
CR.update(h1=("D", 2200, 1180, 2.5), h2=("E", 3560, 480, 3.), h3=("F", 2150, 2780, 4.), h4=("A", 2700, 780, 2.2), k5=("E", 2840, 860, 1.9), k6=("E", 2300, 2150, .82), k7=("E", 2900, 2380, 2.7), k8=("E", 3370, 2190, 2.9),
  o1=("D", 1070, 30, 1.48), o2=("D", 2060, 30, 1.72), o3=("D", 2860, 30, 1.46), o4=("F", 1860, 2440, 3.4), o5=("F", 2290, 2440, 3.3), p1=("D", 2180, 2340, 1.55), p2=("E", 2860, 2600, .93), p3=("B", 1500, 1000, .6), p4=("F", 2160, 3280, 2.5), b1=("B", 400, 0, .6), b2=("B", 2700, 0, .6))
CR.update(x1=("E", 600, 1800, .9), x2=("D", 1200, 1980, 1.45), x3=("D", 2650, 1980, 1.28), x4=("A", 4080, 1880, 1.75), x5=("D", 1150, 1550, 2.), x6=("D", 3550, 1550, 2.), y1=("D", 1080, 1150, 1.), y2=("D", 2480, 1150, 1.), y3=("A", 1100, 800, .75), y4=("A", 3000, 800, .75), y5=("E", 900, 0, .72), y6=("E", 2800, 100, .72),
  s1=("A", 2540, 1020, 2.9), s2=("A", 3020, 1020, 2.8), s3=("A", 3180, 1950, 2.), s4=("A", 2430, 1930, 2.4), s5=("A", 2530, 1250, 1.45), s6=("E", 2640, 1000, 1.1), s7=("D", 2130, 2340, 1.9), s8=("B", 1500, 1300, .5))
CR.update(q1=("F", 1980, 3350, 1.4), q2=("E", 2300, 2900, .7), q3=("D", 2100, 2850, 1.7), c1=("D", 3650, 2550, 1.75), c2=("E", 4080, 2800, 1.7))
CR.update(n1=("D", 1070, 30, 1.45), n2=("D", 2060, 30, 1.65), n3=("D", 2860, 30, 1.42), n4=("F", 1800, 2380, 1.4))
CR.update(m1=("E", 1750, 1200, .75), m2=("E", 3700, 1750, 1.1), m3=("D", 1180, 1820, 1.45), m4=("A", 1240, 1740, 1.2))
CR.update(u1=("E", 1950, 2650, 1.8), u2=("D", 950, 2230, 2.), u3=("D", 3700, 2230, 2.), u4=("E", 2380, 2250, 2.))
