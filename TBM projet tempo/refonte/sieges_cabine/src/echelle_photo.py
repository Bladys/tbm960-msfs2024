# -*- coding: utf-8 -*-
"""Cale une camera sur la photo 11c (vrai siege pilote de F-HAHF, AOPA juin 2022) avec des reperes FIXES de l'avion (contour de la porte, gaches, vitre droite, bouche d'air du plafond), sans se servir du siege,
puis donne l'echelle locale sur le flanc de l'assise : largeur du ruban, ecart des coutures, pas des points, longueur de l'assise."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import ConvexHull
k = 1600 / 1120.; px = lambda x, y: np.array((1450 + x * k, 1650 + y * k)); inv = lambda q: (np.asarray(q) - (1450, 1650)) / k
pts = [((-.1765, .818, -3.5235), px(436, 289), 12, "bouche d'air droite"), ((.4975, .6145, -3.3065), px(425, 165), 14, "gache haute"), ((.5475, .444, -3.051), px(35, 378), 14, "gache avant"), ((.546, .58, -3.685), px(1022, 260), 16, "gache arriere")]
d = Modele(P + "model/TBM960_FUSELAGE_LOD0.gltf"); VV = {}
for n, _, ma, X, I in d.morceaux():
    if n == "VITRE_DROITE" or (n == "PORTE_PILOTE_MESH" and ma["name"] == "TBM960_OUVRANTS"): VV[n] = X
def bord(V, m):
    h = ConvexHull(V[:, [2, 1]]).vertices; b = V[h]; n = len(b); s = np.linspace(0, 1, m, endpoint=False); return np.concatenate([b[i] + (b[(i + 1) % n] - b[i]) * s[:, None] for i in range(n)])
C3 = bord(VV["VITRE_DROITE"], 8); D3 = bord(VV["PORTE_PILOTE_MESH"][VV["PORTE_PILOTE_MESH"][:, 0] > .49], 8)
cad = np.array([px(*p) for p in ((250, 533), (350, 543), (425, 556), (467, 620), (463, 720), (450, 830), (400, 892), (300, 908), (200, 922), (100, 938))])
ouv = np.array([px(*p) for p in ((540, 75), (640, 72), (760, 78), (880, 98), (960, 135), (1020, 180), (1060, 240), (1085, 330), (1100, 450), (1112, 560), (1105, 680), (1080, 800), (1045, 920), (1005, 1050), (965, 1170), (925, 1270), (860, 1325), (760, 1375), (640, 1430), (520, 1490), (430, 1545), (340, 1585), (0, 355), (120, 285), (250, 215), (380, 145))])
def proj(p, X): R = Rot.from_rotvec(p[3:6]).as_matrix(); c = (np.atleast_2d(X) - p[:3]) @ R.T; z = np.maximum(c[:, 2], .05); return np.c_[p[6] * c[:, 0] / z + p[7], p[6] * c[:, 1] / z + p[8]], c[:, 2]
A3 = np.array([a[0] for a in pts]); A2 = np.array([a[1] for a in pts]); sg = np.array([a[2] for a in pts])
pp = lambda o, w: np.linalg.norm(o[:, None] - w[None], axis=2).min(1)
def err(p):
    u, z = proj(p, A3); e = ((u - A2) / sg[:, None]).ravel(); return np.r_[e, pp(cad, proj(p, C3)[0]) / 20, pp(ouv, proj(p, D3)[0]) / 14, (p[7] - 1687) / 600, (p[8] - 2998) / 900, 0 if p[0] > 1.2 else (1.2 - p[0]) * 60]
best = None
for C in ((2.4, .5, -2.9), (2.0, .3, -2.7), (3., .3, -2.6), (3.5, .1, -3.0), (2.2, -.1, -3.1)):
    a = np.array((0., .25, -3.35)) - C; a /= np.linalg.norm(a); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); b = np.cross(a, r); R0 = np.stack([r, b, a]); L_ = np.linalg.norm(np.array((.6, .2, -3.3)) - C)
    for f in (2.0e3 * L_ * .9, 2.0e3 * L_ * 1.1):
        o = least_squares(err, np.r_[C, Rot.from_matrix(R0).as_rotvec(), f, 1687, 2998], loss="soft_l1", x_scale=np.r_[[.3] * 3, [.1] * 3, 500, 200, 200], max_nfev=300)
        if best is None or o.cost < best.cost: best = o
p = best.x; u, z = proj(p, A3); print("camera", p[:3].round(3), "focale %.0f px, centre %.0f %.0f, cout %.2f" % (p[6], p[7], p[8], best.cost)); print("ecarts des reperes (px) :", [(a[3], round(float(e), 1)) for a, e in zip(pts, np.linalg.norm(u - A2, axis=1))]); print("vitre :", pp(cad, proj(p, C3)[0]).round(0)); print("porte :", pp(ouv, proj(p, D3)[0]).round(0))
for nn, X in dict(masque=(-.49, .7015, -3.8325), boitier=(-.49, .707, -4.0375), epaule_g=(.53, .47, -3.80), ruban_avant=(.541, -.23, -3.23), crete_avant=(.45, -.09, -3.25), assise_arriere=(.541, -.12, -3.57), R1=(-.62, .52, -4.05)).items(): print("  predit", nn, inv(proj(p, X)[0][0]).round(0), "(repere de tmp_11c_siege.png)")
np.save(MOI + "src/camera_11c.npy", p)
for x, y, zz in ((.541, -.13, -3.50), (.541, -.13, -3.40), (.541, -.13, -3.30), (.541, -.20, -3.40)):
    a, _ = proj(p, (x, y, zz)); b, _ = proj(p, (x, y, zz + .01)); c, dd = proj(p, (x, y + .01, zz)); print("point", (x, y, zz), "-> crop couture", (a[0] - (1950, 3250)).round(0), " %.2f px/mm le long, %.2f px/mm en hauteur, distance %.2f m" % (np.linalg.norm(b - a) / 10, np.linalg.norm(c - a) / 10, dd[0]))
