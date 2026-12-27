# -*- coding: utf-8 -*-
"""Mesures sur la peau deformee par l'outil commun (mouvement.deforme) : c'est ce que montrera le simulateur."""
from commun_cable import *
import mouvement as K, mouv_gb23_cable as C
def tube(n=16, r=None):
    r = r or C.R_CABLE; T_ = -C.TANGENTES; X = np.zeros_like(T_); x = np.array([0, 1., 0])
    for i in range(len(T_)): x = x - (x @ T_[i]) * T_[i]; x /= np.linalg.norm(x); X[i] = x
    Y = np.cross(T_, X); a = 2 * np.pi * np.arange(n) / n; return (C.ANNEAUX[:, None] + r * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None]))
if __name__ == "__main__":
    P = tube(); m, n = P.shape[:2]; L1 = C.S_ANNEAUX; ligne = []; prec = None; saut = 0
    for v in np.linspace(0, 1, 201):
        Q = K.deforme("CABLE", v, P.reshape(-1, 3)).reshape(m, n, 3); c = Q.mean(1); rr = np.linalg.norm(Q - c[:, None], axis=2); dehors = c[:, 2] < G.BOUCHE[2]; loin = c[:, 2] < G.BOUCHE[2] - C.GUIDE; e = np.diff(c, axis=0); l = np.linalg.norm(e, axis=1); t = e / np.maximum(l, 1e-9)[:, None]; pl = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))); pl = pl[loin[1:-1] & loin[2:]]
        # ecart a l'axe au ras de la tole et au bout du passe-cable
        g = []
        for a in (G.BOUCHE[2], G.BOUCHE[2] - C.GUIDE):
            o = np.argsort(c[:, 2]); o = o[c[o, 2] > a - 3]; o = o[np.argsort(-c[o, 2])]; g.append(np.hypot(np.interp(-a, -c[o, 2], c[o, 0]) - G.BOUCHE[0], np.interp(-a, -c[o, 2], c[o, 1]) - G.BOUCHE[1]))
        cul = np.linalg.norm(c[-1] - (C.fiche(v)[:3, 3] + C.LF * C.fiche(v)[:3, 2])); ligne.append((v, Q[dehors][:, :, 1].min() * 25.4, rr[dehors].min() / C.R_CABLE, rr[dehors].max() / C.R_CABLE, pl.max(), g[0], g[1], cul, c[dehors][:, 2].max(), Q[:, :, 2].max()))
    R = np.array(ligne)
    for i in list(range(0, 201, 20)) + [10, 24, 164, 180]: print("cable %.2f  point bas %.0f mm  rayon %.3f a %.3f  pli %.1f deg  hors d'axe tole %.3f bout %.3f  cul %.4f  a max %.2f" % (*R[i, :8], R[i, 9]))
    print("sur 201 valeurs : point bas %.0f mm (cable %.3f), a 1 : %.0f ; rayon %.3f a %.3f ; pli %.1f ; hors d'axe %.3f / %.3f ; cul %.5f" % (R[:, 1].min(), R[R[:, 1].argmin(), 0], R[-1, 1], R[:, 2].min(), R[:, 3].max(), R[:, 4].max(), R[:, 5].max(), R[:, 6].max(), R[:, 7].max()))
