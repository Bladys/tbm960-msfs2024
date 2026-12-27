# -*- coding: utf-8 -*-
"""surf4.py : D (raccord) au joint du capot, brut et lisse ; contours des ouvertures en (theta, y) autour de 125 deg."""
import sys, os, numpy as np
sys.dont_write_bytecode = True
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import surface_fuselage as S, cotes_fuselage as F, tolerie as T
from PIL import Image, ImageDraw
z = np.load(os.path.join(SF, "raccord.npz")); D = z["D"] * 25.4; th = np.degrees(z["th"]); A = z["a"]
def g(D, s):
    k = np.arange(-int(4 * s), int(4 * s) + 1); w = np.exp(-.5 * (k / s) ** 2); w /= w.sum(); n = len(k) // 2; E = np.concatenate([D[n:0:-1], D, D[-2:-n - 2:-1]]); return np.stack([np.convolve(E[:, j], w, "valid") for j in range(D.shape[1])], 1)
im = Image.new("RGB", (1500, 900), "white"); d = ImageDraw.Draw(im); col = ["black", "red", "blue", "green", "orange", "purple"]
for k, a in enumerate((-73.0, -78.0, -84.0, -90.0, -97.0, -110.0)):
    j = int(np.argmin(np.abs(A - a))); y0 = 80 + 140 * k
    for E, c in ((D, "black"), (g(D, 3.), "red"), (g(D, 5.), "blue")): d.line([(20 + 8 * i, y0 - E[i, j] * 20) for i in range(181)], fill=c)
    d.line([(20, y0), (1460, y0)], fill=(200, 200, 200)); d.text((22, y0 - 60), "a %.1f (20 px par mm)" % A[j], fill="black")
im.save(sys.argv[2]); 
for s in (2., 3., 5.): e = np.abs(g(D, s) - D); print("sigma", s, "deg : ecart max %.2f mm, median %.3f, au capot max %.2f median %.3f" % (e.max(), np.median(e), e[:, -3:].max(), np.median(e[:, -3:])))
for n in ("soute", "pilote", "pare_brise_g", "F1", "panneau_droit", "vitre_droite", "issue"):
    q, c = F.contour(n); t = np.degrees(np.abs(T.tour(q.theta(c[:, 0], c[:, 1])))); y = S.point(q.theta(c[:, 0], c[:, 1]), c[:, 1])[:, 1]; print("%-14s theta %.1f a %.1f deg, y %.2f a %.2f, a %.1f a %.1f" % (n, t.min(), t.max(), y.min(), y.max(), c[:, 1].min(), c[:, 1].max()))
for k, v in F.JOINT_BAS.items(): v = np.array(v); print("joint bas", k, v[:, 0].round(1).tolist(), v[:, 1].round(1).tolist(), "theta", np.degrees(S.theta_y(v[:, 1], v[:, 0], 1)).round(1).tolist())
import pieces_fus_peau
