import numpy as np, os, geo as G, rend as R, vue as V
np.set_printoptions(precision=3, suppress=True)
o = G.OEIL; D = R.avion(); cap, tan, demi = -25., -25., 9.; g = np.tan(np.radians(demi)); L, H = 1100, 800; P, X = V.rend(D, o / .0254, V.direction(o / .0254, cap, tan), g, L, H, "co"); h, p = np.radians(cap), np.radians(tan); a = np.array([-np.sin(h) * np.cos(p), np.sin(p), np.cos(h) * np.cos(p)]); r = np.array([-np.cos(h), 0, -np.sin(h)]); u = np.cross(r, a); np.save("../travail/coin_X.npy", X)
t = np.empty(len(np.concatenate(D.M)), object)
for deb, k, mod, nd, (i, pr), nom, mat in D.T: t[deb:deb + k] = "%s|%s" % (nom, mat if isinstance(mat, str) else mat.get("name"))
for n, (x, y) in {"ICE LIGHT": (896, 622), "etiquette ICE": (897, 573), "AUTO": (930, 628), "vis basse": (857, 695), "vis haute": (888, 520), "cadre bas gauche": (822, 690), "bord panneau DE ICE": (846, 690), "bord y=500": (868, 500), "coin noir haut": (812, 330), "coin noir": (862, 350), "bouton CB": (972, 141), "colonne gauche": (884, 100), "mur": (700, 600), "bas planche": (835, 760)}.items():
    s = np.array([(x + .5) / L * 2 - 1, 1 - (y + .5) / H * 2]) * g * np.array([L / H, 1]); d = a + r * s[0] + u * s[1]; d /= np.linalg.norm(d); q = o + d * X[y, x, 3]; print("%-22s %s | cap %.1f site %.1f | %s" % (n, q, np.degrees(np.arctan2(-d[0], d[2])), np.degrees(np.arcsin(d[1])), t[int(X[y, x, 0])]))
