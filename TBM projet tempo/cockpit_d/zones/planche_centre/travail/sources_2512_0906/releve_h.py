# -*- coding: utf-8 -*-
"""releve_h.py : hauteur d'un detail au-dessus de sa tole, par balayage de plans : deux photos redressees a la hauteur h se superposent le mieux quand h est la vraie hauteur.
mesure(plan, u, v, largeur, hauteur, paires) -> liste (paire, h, correlation)."""
import sys
sys.dont_write_bytecode = True
from redresse import *


def plaque(k, plan, u, v, l, h_, z, e=6):
    n, m = int(l * e), int(h_ * e); U, V = np.meshgrid(u - l / 2 + (np.arange(n) + .5) / e, v + h_ / 2 - (np.arange(m) + .5) / e); q = proj(CAM[k], H2P(pt(plan, -U.ravel() / 25.4, V.ravel(), z))); A = photo(k)
    if q[:, 0].min() < 1 or q[:, 1].min() < 1 or q[:, 0].max() > A.shape[1] - 2 or q[:, 1].max() > A.shape[0] - 2: return None
    g = A.mean(2) if k not in GRIS else GRIS[k]; GRIS[k] = g; return map_coordinates(g, [q[:, 1], q[:, 0]], order=1).reshape(m, n)


GRIS = {}


def corr(a, b, s=6):
    """Meilleure correlation a un petit decalage pres (en pixels de la plaque) ; rend (correlation, dx, dy)."""
    best = (-1, 0, 0); H, W = a.shape; a0 = a[s:-s, s:-s]; a0 = a0 - a0.mean(); na = np.sqrt((a0 ** 2).sum()) + 1e-6
    for dy in range(-s, s + 1):
        for dx in range(-s, s + 1):
            c = b[s + dy:H - s + dy, s + dx:W - s + dx]; c = c - c.mean(); r = float((a0 * c).sum() / (na * (np.sqrt((c ** 2).sum()) + 1e-6)))
            if r > best[0]: best = (r, dx, dy)
    return best


def mesure(plan, u, v, l, h_, paires=("EA", "ED", "EN", "NA"), zs=None, e=6, s=3):
    """Rend par paire la hauteur ou le decalage residuel est nul le long de la direction de parallaxe, et la correlation."""
    zs = np.arange(-6, 9.01, .5) if zs is None else zs; O = []
    for p in paires:
        r = []
        for z in zs:
            a, b = plaque(p[0], plan, u, v, l, h_, z, e), plaque(p[1], plan, u, v, l, h_, z, e)
            if a is None or b is None: break
            r.append(corr(a, b, s)[0])
        if len(r) < len(zs): continue
        r = np.array(r); i = int(np.argmax(r)); z = zs[i]
        if 0 < i < len(zs) - 1: d = r[i - 1] - 2 * r[i] + r[i + 1]; z = z + (zs[1] - zs[0]) * .5 * (r[i - 1] - r[i + 1]) / d if d else z
        O.append((p, round(float(z), 2), round(float(r[i]), 2)))
    return O


if __name__ == "__main__":
    import essai, bandeau as BA, ecrans as EC
    B = "bandeau"; T = [("texte HDG platine", B, BA.X_(3.94), 6.3 + BA.V_(18.93) + .0, 14, 5)]
    print("-- libelles des touches du GMC (platine a -1,2 dans le modele)")
    for n, (s, x, y) in BA.TOUCHES.items(): print("  touche %-5s %s" % (s, mesure(B, BA.X_(x), BA.V_(y), 9.0, 5.0)), flush=True)
