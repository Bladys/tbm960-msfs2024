# essai du nouveau contour d'embrasure, en dehors de Blender
import numpy as np, cotes_fuselage as F, surface_fuselage as S, tolerie as T
D_TEINTE = -1.05; MONTE = .40; RECUL = {"": -.20, "F3": -.40}
OUV = {"": (1.55, 1.35, 1.10, 1.30), "R4": (1.55, 1.35, 1.10, 1.05)}      # bord de l'embrasure sur la garniture, au-dela du bord de la vitre teintee : haut, bas, avant, arriere
R_HAUT, R_BAS = 1.0, 3.6
def bord_interieur(nom):
    k, c = F.contour(nom); m = c.mean(0); y = k.point(np.array([m, m + [.5, 0]]), D_TEINTE)[:, 1]; return k, T.serre(c, 2.4, 4.9) + [.5 * MONTE / (y[1] - y[0]), RECUL.get(nom, RECUL[""])]
def ouverture_conge(nom, C, ouv=None, rh=R_HAUT, rb=R_BAS):
    """bord de l'embrasure sur la garniture, un point pour chaque point de C : rectangle a coins hauts presque vifs, coins bas larges"""
    s = F.cote(nom); W = T._dehors(C); X, Y = C[:, 1], s * C[:, 0]; wx, wy = W[:, 1], s * W[:, 0]                       # X vers l'avant, Y vers le haut
    h, b, f, r = ouv or OUV.get(nom, OUV[""]); x0, x1, y0, y1 = X.min(), X.max(), Y.min(), Y.max(); ph = np.arctan2(wy, wx); q = np.floor((ph + 2 * np.pi) / (np.pi / 2)).astype(int) % 4
    G = np.array([x1 + f, x0 - r]); H = np.array([y1 + h, y0 - b]); t = (ph % (np.pi / 2)) / (np.pi / 2); R = np.empty_like(C); un = 12 / 90.0
    cx = {0: (1, 1), 1: (-1, 1), 2: (-1, -1), 3: (1, -1)}
    co = []
    for i in range(len(C)):
        sx, sy = cx[q[i]]; ra = rh if sy > 0 else rb; gx = G[0] if sx > 0 else G[1]; gy = H[0] if sy > 0 else H[1]; co.append((gx - sx * ra, gy - sy * ra, ra))
    co = np.array(co); px, py = co[:, 0] + co[:, 2] * wx, co[:, 1] + co[:, 2] * wy
    # points des cotes : au lieu du coin, la meme fraction du cote
    for axe, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
        w = (wx if axe == 0 else wy) * sg; m = w > np.cos(np.radians(12))
        if not m.any(): continue
        v = (Y if axe == 0 else X)[m]; a, z = v.min(), v.max()
        if axe == 0: g = G[0] if sg > 0 else G[1]; lo, hi = H[1] + rb * (1 - np.sin(np.radians(12))), H[0] - rh * (1 - np.sin(np.radians(12))); py[m] = lo + (v - a) / max(z - a, 1e-6) * (hi - lo); px[m] = g - (rb + (rh - rb) * (py[m] - H[1]) / (H[0] - H[1])) * (1 - w[m])
        else: g = H[0] if sg > 0 else H[1]; ra = rh if sg > 0 else rb; e = ra * (1 - np.sin(np.radians(12))); lo, hi = G[1] + e, G[0] - e; px[m] = lo + (v - a) / max(z - a, 1e-6) * (hi - lo); py[m] = g - sg * ra * (1 - w[m])
    return np.stack([s * py, px], 1)
