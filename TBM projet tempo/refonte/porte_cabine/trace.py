# -*- coding: utf-8 -*-
"""Dessine des coupes planes du fichier .npz ecrit par coupe.py.  python trace.py <.npz> <sortie.png> a:-207.7:16,26,-20,-10 y:4:... [ech=60]
Plan a : horizontal x, vertical y ; plan y : horizontal a, vertical x ; plan x : horizontal a, vertical y."""
import sys, numpy as np, colorsys, zlib
from PIL import Image, ImageDraw, ImageFont
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); Z = np.load(A[0]); noms = list(Z["noms"]); E = float(O.get("ech", 60)); F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13); IM = []
cache = tuple(O["cache"].split(",")) if "cache" in O else ()
for c in A[2:]:
    ax, v, cad = c.split(":"); v = float(v); h0, h1, w0, w1 = (float(q) for q in cad.split(",")); k = dict(x=0, y=1, a=2)[ax]; hz, vt = {"a": (0, 1), "y": (2, 0), "x": (2, 1)}[ax]; W, H = int((h1 - h0) * E), int((w1 - w0) * E); im = Image.new("RGB", (W + 230, H), "white"); d = ImageDraw.Draw(im); lg = []
    for g in np.arange(np.ceil(h0), h1 + .01): d.line([((g - h0) * E, 0), ((g - h0) * E, H)], fill=(228, 228, 228)); d.text(((g - h0) * E + 2, H - 16), "%g" % g, fill=(120, 120, 120), font=F)
    for g in np.arange(np.ceil(w0), w1 + .01): d.line([(0, H - (g - w0) * E), (W, H - (g - w0) * E)], fill=(228, 228, 228)); d.text((2, H - (g - w0) * E - 15), "%g" % g, fill=(120, 120, 120), font=F)
    for i, n in enumerate(noms):
        if cache and str(n).startswith(cache): continue
        V, T = Z["V%d" % i], Z["T%d" % i]; s = V[:, k] - v; S = s[T]; m = (S.min(1) < 0) & (S.max(1) >= 0)
        if not m.any(): continue
        col = tuple(int(255 * q) for q in colorsys.hsv_to_rgb((zlib.crc32(str(n).encode()) % 997) / 997, .9, .75)); vu = False
        for t in T[m]:
            P = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                sa, sb = s[t[a]], s[t[b]]
                if (sa < 0) != (sb < 0): f = sa / (sa - sb); P.append(V[t[a]] + f * (V[t[b]] - V[t[a]]))
            if len(P) == 2:
                q = [((p[hz] - h0) * E, H - (p[vt] - w0) * E) for p in P]
                if max(q[0][0], q[1][0]) < 0 or min(q[0][0], q[1][0]) > W or max(q[0][1], q[1][1]) < 0 or min(q[0][1], q[1][1]) > H: continue
                d.line(q, fill=col, width=2); vu = True
        if vu: lg.append((n, col))
    d.rectangle([W, 0, W + 230, H], fill="white")
    for j, (n, col) in enumerate(lg): d.text((W + 6, 4 + 15 * j), str(n), fill=col, font=F)
    d.text((W + 6, H - 18), c.split(":")[0] + " = %g" % v, fill="black", font=F); IM.append(im)
W = max(i.width for i in IM); S = Image.new("RGB", (W, sum(i.height + 6 for i in IM)), (60, 60, 60)); y = 0
for i in IM: S.paste(i, (0, y)); y += i.height + 6
S.save(A[1]); print(A[1], S.size)
