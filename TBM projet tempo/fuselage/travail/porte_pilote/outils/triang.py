# -*- coding: utf-8 -*-
"""triangulation des details de la porte ouverte dans le repere FERME, par les deux zooms (angles d'ouverture ajustes)"""
from commun import *
A, B, ang = F.AXES["PORTE_PILOTE"]
k, C = F.panneau("pilote"); C = T.serre(C, .25, .25); P0 = k.point(C)
def dpoly(q, P):
    a, b = P, np.roll(P, -1, 0); D = b - a; t = np.clip(((q[:, None] - a) * D).sum(2) / ((D ** 2).sum(1) + 1e-9), 0, 1); return np.linalg.norm(q[:, None] - (a + t[..., None] * D), axis=2).min(1)
LEV = {"ho": [(262,195),(200,250),(165,310),(135,390),(112,480),(100,560),(93,660),(90,760),(94,860),(105,960),(122,1060),(143,1160),(170,1260),(205,1340),(250,1400),(320,1460),(380,1500)],
       "dh": [(258,215),(222,262),(190,320),(168,380),(152,450),(142,520),(134,600),(127,690),(127,780),(132,860),(140,940),(150,1010),(163,1090),(175,1140),(205,1195),(240,1245)]}
def aj(z):
    q = np.array(LEV[z], float); best = []
    for an in np.arange(-125, -108, .25):
        d = dpoly(q, projz(z, F.applique(F.matrice(A, B, an), P0))); best.append((np.sqrt((d ** 2).mean()), an))
    return min(best)
if __name__ == "__main__":
    for z in ("ho", "dh"): print(z, "eqm (px zoom) et angle", aj(z))
def ligne(z, xy, an):
    o, d = rayonz(z, xy); M = np.linalg.inv(F.matrice(A, B, an)); return F.applique(M, o[None])[0], (d @ M[:3, :3].T)[0]
def croise(o1, d1, o2, d2):
    w = o1 - o2; a, b, c = d1 @ d1, d1 @ d2, d2 @ d2; d, e = d1 @ w, d2 @ w; den = a * c - b * b; s = (b * e - c * d) / den; t = (a * e - b * d) / den; p, q = o1 + s * d1, o2 + t * d2; return (p + q) / 2, np.linalg.norm(p - q)
def prof(P):
    """profondeur d sous la peau"""
    P = np.atleast_2d(P); th = np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])); X = S.point(th, P[:, 2]); N = S.normale(th, P[:, 2]); return ((P - X) * N).sum(1)
