# -*- coding: utf-8 -*-
"""Epaisseur des bandes, chez lui (planches 4K) et chez nous, le long du flanc : coupe verticale tous les 2 % de la longueur, largeur a mi-rouge, corrigee de la pente (epaisseur perpendiculaire). En pouces, sur la meme echelle de longueur."""
import numpy as np, avion as A
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
V = A.ANCIEN + "/archive/Raystudio-TBM960-Black-Edition/01_Vues_4K/"


def rouge(i): x = np.asarray(i.convert("RGB")).astype(float); return np.clip((x[..., 0] - np.maximum(x[..., 1], x[..., 2]) - 20) / 130, 0, 1)


def passages(col, mini):
    """segments ou la somme de rouge depasse la moitie : (centre, largeur integree)"""
    m = col > .35; d = np.diff(np.r_[0, m.astype(int), 0]); s, e = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; return [((a + b) / 2, col[max(a - 4, 0):b + 4].sum()) for a, b in zip(s, e) if b - a >= mini]


def mesure(R, u, k, mini, y0, y1):
    """deux bandes a la colonne u : centres et largeurs verticales en pouces, y vers le bas"""
    p = [q for q in passages(R[:, u - 1:u + 2].mean(1), mini) if y0 < q[0] < y1]; return p


for cote, f, n in (("gauche", "01_Gauche.png", "pl_gauche.png"), ("droite", "02_Droite.png", "pl_droite.png")):
    a, b = rouge(Image.open(V + f)), rouge(Image.open(A.TRAVAIL + "/" + n)); ka, kb = 446.6 / 3640, 446.6 / 1500; u0 = 101
    print("==", cote, "   station | chez lui : epaisseurs perp. et ecart entre axes | chez nous")
    for s in (70, 90, 110, 130, 260, 285, 300, 315, 330, 345, 360):
        x = 35.3 + s if cote == "gauche" else 446.6 - 35.3 - s; L = []
        for R, k, o, mini in ((a, ka, u0, 3), (b, kb, 0, 2)):
            u = int(o + x / k); d = int(6 / k); q0, q1, q2 = (mesure(R, u + e, k, mini, 0, 1e9) for e in (-d, 0, d))
            # garde les deux passages consecutifs dont l'ecart est de 2 a 9 pouces
            def deux(q):
                c = [(i, (q[i + 1][0] - q[i][0]) * k) for i in range(len(q) - 1)]; c = [i for i, e in c if 2 < e < 9]; return (q[c[-1]], q[c[-1] + 1]) if c else None
            z0, z1, z2 = deux(q0), deux(q1), deux(q2)
            if z1 is None: L.append("      -          "); continue
            p = [((z2[j][0] - z0[j][0]) / (2 * d)) if z0 and z2 else 0. for j in (0, 1)]; co = [1 / np.hypot(1, q) for q in p]; L.append("%.2f %.2f  axe %.2f  pente %.2f" % (z1[0][1] * k * co[0], z1[1][1] * k * co[1], (z1[1][0] - z1[0][0]) * k * np.mean(co), abs(np.mean(p))))
        print("   %4d  | %s | %s" % (s, *L))
