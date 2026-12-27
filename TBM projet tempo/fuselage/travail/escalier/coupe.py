# -*- coding: utf-8 -*-
"""Coupes planes des maillages voisins (et des miens) : segments dans le plan (e1, e2) passant par o, normale n. Trace en PNG."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, colorsys
from PIL import Image, ImageDraw, ImageFont
T_ = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"


def charge(f):
    z = np.load(T_ + f); return [(n.split("|")[0], n.split("|")[1], n.split("|")[2], z["v_" + n.split("|")[0]].astype(float), z["t_" + n.split("|")[0]]) for n in z["noms"]]


def segments(V, T, o, e1, e2):
    o, e1, e2 = (np.asarray(q, float) for q in (o, e1, e2)); n = np.cross(e1, e2); d = (V - o) @ n; q = d[T]; s = q > 0; k = s.sum(1); g = (k == 1) | (k == 2); T, q, s = T[g], q[g], s[g]
    if not len(T): return np.zeros((0, 2, 2))
    seul = np.where((s.sum(1) == 1)[:, None], s, ~s).argmax(1); i = np.arange(len(T)); a, b, c = seul, (seul + 1) % 3, (seul + 2) % 3; P = V[T]; f = lambda x, y: P[i, x] + (P[i, y] - P[i, x]) * (q[i, x] / (q[i, x] - q[i, y]))[:, None]
    A, B = f(a, b) - o, f(a, c) - o; return np.stack([np.stack([A @ e1, A @ e2], 1), np.stack([B @ e1, B @ e2], 1)], 1)


def teinte(n):
    h = (hash(n) % 1000) / 1000 if False else (sum(ord(c) * (i + 3) for i, c in enumerate(n)) % 97) / 97; return tuple(int(255 * v) for v in colorsys.hsv_to_rgb(h, .85, .72))


def trace(L, sortie, cadre, ech=60, titre="", points=()):
    """L : [(nom, segments (n,2,2))] ; cadre x0,y0,x1,y1 en pouces ; points : [(contour, couleur, ferme)]."""
    x0, y0, x1, y1 = cadre; w, h = int((x1 - x0) * ech), int((y1 - y0) * ech); im = Image.new("RGB", (w, h), "white"); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15); p = lambda q: ((q[0] - x0) * ech, (y1 - q[1]) * ech)
    for i in range(int(np.ceil(x0)), int(x1) + 1): d.line([p((i, y0)), p((i, y1))], fill=(225,) * 3 if i % 5 else (180,) * 3); d.text(p((i, y0 + .28)), str(i), fill=(120,) * 3, font=f)
    for i in range(int(np.ceil(y0)), int(y1) + 1): d.line([p((x0, i)), p((x1, i))], fill=(225,) * 3 if i % 5 else (180,) * 3); d.text(p((x0 + .05, i)), str(i), fill=(120,) * 3, font=f)
    k = 0
    for n, S in L:
        S = np.asarray(S); m = S.reshape(-1, 2)
        if not len(m) or m[:, 0].max() < x0 or m[:, 0].min() > x1 or m[:, 1].max() < y0 or m[:, 1].min() > y1: continue
        c = teinte(n)
        for a, b in S: d.line([p(a), p(b)], fill=c, width=2)
        d.text((8, 8 + 17 * k), n, fill=c, font=f); k += 1
    for C, c, ferme in points:
        q = [p(a) for a in C]; d.line(q + ([q[0]] if ferme else []), fill=c, width=3)
    d.text((w // 2, 6), titre, fill=(0, 0, 0), font=f); im.save(T_ + sortie); print(sortie, im.size)
