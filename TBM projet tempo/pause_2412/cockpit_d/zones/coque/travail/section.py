# -*- coding: utf-8 -*-
"""section.py U,U,... [avant] : coupes du montant (vitre_d ou entourage_porte, puis pb) a U constant, vues dans le plan de la coupe ; reperes tous les V entiers. avant : sans les arrondis"""
import sys, math, numpy as np, haut, bas, porte, conges, noyau, io, contextlib
from PIL import Image, ImageDraw
A = sys.argv[1:]; us = [float(x) for x in A[0].split(",")]
with contextlib.redirect_stdout(io.StringIO()): haut.tout(); bas.tout(); porte.tout(); ("avant" in A) or conges.tout()
L, H = 560, 470; W = Image.new("RGB", (L * min(3, len(us)), H * 2 * ((len(us) + 2) // 3)), "white"); d = ImageDraw.Draw(W)
for r, (no, il, v0, v1, pbn) in enumerate((("COQ_PAROI_D", "vitre_d", 3, 11, "pb"), ("COQ_PAROI_G", "entourage_porte", 0, 7, "pb_M"))):
    n, m = conges.nap(no, il), conges.nap("COQ_PLAFOND", pbn); f = m.f
    if pbn == "pb_M" and "avant" in A: g = conges.nap("COQ_PLAFOND", "pb").f; f = lambda U, V: g(U, V) * [-1, 1, 1]
    for k, u in enumerate(us):
        S = []; eps = np.array([u - 2e-3, u, u + 2e-3])
        for fn, a, b in ((n.f, v0, v1), (f, 1, 7)): V = np.linspace(a, b, int((b - a) * 24) + 1); S.append((V, fn(eps, V)))
        T = S[0][1][2, -1] - S[0][1][0, -1]; T /= np.linalg.norm(T); c = S[0][1][1, -1]; w = np.array([0, 24.0, -135]) - c; w -= (w @ T) * T; w /= np.linalg.norm(w); s = np.cross(T, w); ox, oy = (k % 3) * L, (k // 3) * H + r * H * ((len(us) + 2) // 3); e = 62.0
        q = lambda P: (ox + L / 2 + (P - c) @ s * e, oy + H * .35 - (P - c) @ w * e)
        for (V, P), col in zip(S, ("red", "blue")):
            x, y = q(P[1]); d.line(list(zip(x, y)), fill=col, width=2)
            for j in np.nonzero(np.abs(V - np.round(V)) < 1e-6)[0]: d.ellipse([x[j] - 3, y[j] - 3, x[j] + 3, y[j] + 3], outline=col); d.text((x[j] + 5, y[j] + 3), "%d" % round(V[j]), fill=col)
        d.text((ox + 6, oy + 4), "%s U %.3f   (62 px = 1 po)" % (il, u), fill="black"); d.rectangle([ox, oy, ox + L - 1, oy + H - 1], outline="gray")
W.save("images/section.png")
