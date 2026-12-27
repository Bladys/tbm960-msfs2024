# coupe dans le repere local de la nervure de fermeture (X vers l'avant negatif, Y haut), tranches de profondeur z ; dessine le trajet du guignol et de la bielle, la niche actuelle et les peaux
import sys, colorsys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw, ImageFont
D = np.load(sys.argv[2]); noms = [str(n) for n in D["noms"]]; E = [str(e) for e in D["etats"]]; O, n = G.plan_bout("saumon"); n = np.asarray(n, float) / np.linalg.norm(n); O = np.asarray(O, float); e = .040; X = np.cross(n, [0, 1.0, 0]); X /= np.linalg.norm(X); Y = np.cross(n, X); Y = Y if Y[1] > 0 else -Y; X = np.cross(Y, n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, n, O + e * n; I = np.linalg.inv(M)
loc = lambda P: np.asarray(P) @ I[:3, :3].T + I[:3, 3]
print("X", X.round(3), "Y", Y.round(3))
F = ImageFont.truetype("arial.ttf", 14); W = 1100; k = 190.0; x0, y1 = -5.6, 12.4; f = lambda q: ((q[0] - x0) * k, (y1 - q[1]) * k)
def coupe(P, t, z):
    d = P[:, 2] - z; S = []
    for a, b, c in t[(np.sign(d[t]).min(1) < 0) & (np.sign(d[t]).max(1) > 0)]:
        q = [P[i] + (P[j] - P[i]) * d[i] / (d[i] - d[j]) for i, j in ((a, b), (b, c), (c, a)) if d[i] * d[j] < 0]
        if len(q) == 2: S.append(q)
    return S
a = np.linspace(-162.0, -172, 60); xh, xb = G.x_bout("saumon", a, "h"), G.x_bout("saumon", a, "b"); H, B = loc(np.stack([xh, G.y_haut(xh, a), a], 1)), loc(np.stack([xb, G.y_bas(xb, a), a], 1))
for iz, z in enumerate([float(v) for v in sys.argv[4].split(",")]):
    im = Image.new("RGB", (W, 820), "white"); d = ImageDraw.Draw(im)
    for v in range(-6, 2): d.line([f((v, 0)), f((v, 20))], (225, 225, 225)); d.text((f((v, 0))[0] + 2, 2), str(v), (150, 150, 150), F)
    for v in np.arange(8, 13, .5): d.line([f((-9, v)), f((3, v))], (225, 225, 225)); d.text((2, f((0, v))[1]), str(v), (150, 150, 150), F)
    d.line([f(q) for q in H], (0, 0, 0), 2); d.line([f(q) for q in B], (0, 0, 0), 2)
    for i, nom in enumerate(noms):
        if nom.startswith(("TAB", "AILERON_CARTER", "AILERON_PASS")): continue
        mob = np.abs(D[nom + "|m"] - D[nom + "|m"][0]).max() > 1e-6
        for j, et in enumerate(E[:7]):
            if not mob and j: break
            m = D[nom + "|m"][j]; P = loc(D[nom + "|v"] @ m[:3, :3].T + m[:3, 3]); col = tuple(int(255 * v) for v in colorsys.hsv_to_rgb((i * .618) % 1, .5 + .08 * j, .85 - .06 * j)) if mob else (90, 90, 90)
            for q in coupe(P, D[nom + "|t"], z): d.line([f(q[0]), f(q[1])], col, 1)
        d.text((W - 260, 4 + 16 * i), nom, tuple(int(255 * v) for v in colorsys.hsv_to_rgb((i * .618) % 1, .9, .6)) if mob else (90, 90, 90), F)
    d.text((300, 4), "z = %.2f in" % z, (200, 0, 0), F); im.save(sys.argv[3] + "_%d.png" % iz)
# enveloppe haute du guignol et de ses vis, par tranche de z
for nom in ("AILERON_GUIGNOL", "AILERON_GUIGNOL_VIS", "COMMANDE_BIELLE_POUSSANTE"):
    for j, et in enumerate(E[:7]): m = D[nom + "|m"][j]; P = loc(D[nom + "|v"] @ m[:3, :3].T + m[:3, 3]); print("%-28s %-12s X %.2f..%.2f  Y %.2f..%.2f  z %.2f..%.2f" % (nom, et, P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()), " points Y>10 :", P[P[:, 1] > 10.05][:, 0].min().round(2) if (P[:, 1] > 10.05).any() else "-", P[P[:, 1] > 10.05][:, 0].max().round(2) if (P[:, 1] > 10.05).any() else "-")
