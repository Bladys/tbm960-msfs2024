# -*- coding: utf-8 -*-
"""Vues droites du poste avec une grille dans le plan d'une plaque, pour lire la place des reperes graves."""
import sys, numpy as np
import vue as V, cameras as C
from PIL import Image, ImageDraw
def repere(o, z, x):
    z = np.array(z, float); z /= np.linalg.norm(z); x = np.array(x, float); x -= z * (x @ z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M
m_inc = lambda x, y: repere((x, y, -113.2 + .45 * (y - 8.8)), (0, .4104, -.9119), (-1, 0, 0))
m_pla = lambda x, y: repere((x, y, -131.3 - .59 * (y - 30.2)), (0, -.5082, -.8613), (-1, 0, 0))
y_pont = lambda a: 2.16 + (a + 121.4) * .2075
H_PY = lambda x, a, h=.02: repere((x, y_pont(a) + h, a), (0, .97914, -.20317), (-1, 0, 0))
def projette(oeil, vise, g, L, H, P):
    K = C.camera(np.array([oeil], float), np.array([vise], float), np.array([g]))[0].astype(float); o, a, r = K[:3], K[3:6], K[6:9]; h = np.cross(r, a); d = np.asarray(P, float) - o; z = d @ a; return np.c_[(d @ r / z / (g * L / H) + 1) * L / 2, (1 - d @ h / z / g) * H / 2]
def mire(D, M, demi, dist, L, H, fichier, pas=.5, sans=()):
    """M : repere de la plaque ; demi : demi-hauteur vue (pouces) ; grille au pas donne en X et Y locaux."""
    c = M[:3, 3]; oeil = c + M[:3, 2] * dist + M[:3, 1] * .001; g = demi / dist; P, X = V.rend(D, oeil, c, g, L, H, fichier=None, nom="m"); im = Image.fromarray(P); d = ImageDraw.Draw(im); w = demi * L / H
    for i, l in ((0, w), (1, demi)):
        for t in np.arange(-np.floor(l / pas) * pas, l, pas):
            q = np.zeros((2, 4)); q[:, 3] = 1; q[:, i] = t; q[:, 1 - i] = (-demi if i == 0 else -w, demi if i == 0 else w); p = projette(oeil, c, g, L, H, (q @ M.T)[:, :3]); d.line([tuple(p[0]), tuple(p[1])], fill=(255, 60, 60) if abs(t) < 1e-9 else (90, 160, 255)); d.text((p[0][0] + 2, H - 12) if i == 0 else (2, p[0][1] - 11), "%g" % t, fill=(255, 255, 0))
    im.save(V.IMG + "/" + fichier, quality=90)
if __name__ == "__main__":
    D = V.Poste(); D.ajoute("TBM960_FUSELAGE", 0)
    mire(D, H_PY(0, -119.5), 3.6, 60, 1500, 1500, "mire_pylone.jpg", .5)
    mire(D, m_inc(9.0, 6.8), 2.2, 40, 1200, 1200, "mire_train.jpg", .25)
    mire(D, m_inc(12.4, 5.3), 1.8, 30, 1200, 1200, "mire_parc.jpg", .25)
