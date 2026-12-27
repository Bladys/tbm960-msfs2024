# -*- coding: utf-8 -*-
"""Profondeur de la tablette (photo officielle calee) contre la notre ; longueurs des leviers ; surfaces a texturer."""
from cale_vrai import *
L, H = 1518, 1260; f = L / 1100
X = [(0.595, 0.252, -5.206), (0.596, 0.253, -5.12), (.566, .262, -5.30), (.566, .262, -5.575), (.575, .330, -4.928), (.60, .337, -5.46), (.60, .358, -4.69)]
Y = [(465, 640), (541, 655), (378, 570), (212, 548), (825, 480), (328, 442), (1385, 592)]
K = cale(X, Y, L, H, (-.10, .60, -4.4), (.58, .28, -5.2), champ0=.45, poids=.3)
def rayon(px):
    px = np.array(px, float); a, r = K[3:6] / np.linalg.norm(K[3:6]), K[6:9]; r = r / np.linalg.norm(r); u = np.cross(r, a); u /= np.linalg.norm(u)
    if u[1] < 0: u = -u
    x = (px[0] - L / 2) / (H / 2) * K[9]; y = (H / 2 - px[1]) / (H / 2) * K[9]; d = a + x * r + y * u; return K[:3].astype(float), d
# controle du rayon : le point 3D reprojete doit retomber sur le pixel
for P in ((.595, .252, -5.206), (.575, .330, -4.928)):
    q = projette(K, np.array([P], float), L, H)[0]; o, d = rayon(q); t = (P[0] - o[0]) / d[0]; print("controle", P, (o + t * d).round(3))
dec = 1108; tete = 26
for nom, arr, av in (("milieu", (1400, 505), (1390, 545)), ("arriere", (1547, 560), (1480, 572))):
    pa = ((arr[0] - dec) * f, (arr[1] - tete) * f); pv = ((av[0] - dec) * f, (av[1] - tete) * f); o, d = rayon(pa); t = (.60 - o[0]) / d[0]; A = o + t * d; o, d = rayon(pv); t = (A[1] - o[1]) / d[1]; V = o + t * d; print(nom, "bord contre l'habillage", A.round(3), "bord libre", V.round(3), "profondeur %.0f mm" % (1000 * (A[0] - V[0])))
S = charge(["FUSELAGE", "COCKPIT"], {})
def aire(V): return float(np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1).sum() / 2)
g = {}
for s in S:
    if s["noeud"].startswith(("PORTE_", "PC_", "PP_", "ESC", "RAMPE", "MP_", "SOUTE", "POR_", "GPU_TR", "GPU_LO", "GPU_GA", "VERIN_CAB")): g[(s["noeud"], s["mat"])] = (len(s["V"]), aire(s["V"]))
for k, v in sorted(g.items()): print("%-24s %-20s %6d t %.4f m2" % (*k, *v))
for s in S:
    if s["noeud"] == "PORTE_CABINE_MESH" and s["mat"] == "TBM960_CABINE":
        V = s["V"]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-20; c = V.mean(1); k = (n[:, 1] > .9) & (c[:, 1] > .10) & (c[:, 1] < .30)
        for y in np.unique(c[k][:, 1].round(2)):
            q = k & (np.abs(c[:, 1] - y) < .006); W = V[q].reshape(-1, 3); print("face tournee vers le haut y=%.2f : %d t, x %.3f a %.3f, z %.3f a %.3f" % (y, q.sum(), W[:, 0].min(), W[:, 0].max(), W[:, 2].min(), W[:, 2].max()))
    if s["noeud"] in ("POR_011", "PC_LEVIER_INT_MESH"): W = s["V"].reshape(-1, 3); print(s["noeud"], "boite", W.min(0).round(3), W.max(0).round(3), "taille mm", ((W.max(0) - W.min(0)) * 1000).round(0))
