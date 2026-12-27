# -*- coding: utf-8 -*-
"""Trous du module coffre dans la peau : la petite porte polie du panneau du filtre a carburant (ventre gauche) ; le trou de la porte du coffre, agrandi en haut d'une encoche ou se loge la charniere a piano (le trait fin visible au-dessus du joint sur F-HAHF et N330KT)."""
import numpy as np
import tolerie as T
import cotes_fuselage as F
import mouv_fus_coffre as K
import surface_fuselage as S

E1, F0, F1 = .255, .178, .853                                                    # bord haut de l'encoche (pouces au-dessus du contour de la porte), a .020 des noeuds ; etendue en fraction de la largeur haute de la porte, depuis l'avant : 10,5 po, releve sur F-HAHF (deux photos) et N330KT [M]


def ligne(n=14, f0=F0, f1=F1):
    """points (u, a) du bord haut de la porte, de l'avant vers l'arriere, et directions sortantes."""
    C = T.serre(K.CS, .4, .4); W = T._dehors(C, True); m = W[:, 0] > .93; C, W = C[m], W[m]; o = np.argsort(-C[:, 1]); C, W = C[o], W[o]; a0, a1 = K.bord(6.2), K.bord(6.2, False); a = np.linspace(a0 + f0 * (a1 - a0), a0 + f1 * (a1 - a0), n)
    return np.stack([np.interp(-a, -C[:, 1], C[:, 0]), a], 1), np.stack([np.interp(-a, -C[:, 1], W[:, i]) for i in (0, 1)], 1)


def trou_porte():
    """(carte, contour) du trou de la peau pour la porte du coffre : F.trou("soute"), plus l'encoche de la charniere aux bouts en biais (F-HAHF, photo 651). La peau n'a pas de languette entre la porte et la charniere : la lame mobile y passe quand la porte s'ouvre."""
    k, C = F.trou("soute"); D = T.serre(C, .4, .4); L, W = ligne(9); m = (D[:, 0] > L[:, 0].min() - .4) & (D[:, 1] < L[0, 1]) & (D[:, 1] > L[-1, 1]); i = int(np.nonzero(m & ~np.roll(m, 1))[0][0]); n = int(m.sum()); assert np.roll(m, -i)[:n].all()
    R = np.roll(D, -i, 0)[n:]; N = np.r_[L[:1] + F.JEU * W[:1], L + E1 * W, L[-1:] + F.JEU * W[-1:]]; N[1, 1] -= .13; N[-2, 1] += .13; N = N if abs(R[-1, 1] - N[0, 1]) < abs(R[-1, 1] - N[-1, 1]) else N[::-1]; return k, T.direct(np.r_[R, N])


# ------------------------------------------------------------------ petite porte de purge du filtre, en forme de maison (x, a) [M] LVYd : contour projete sur le ventre, recale en x sur l'anneau de purge, en a sur le poussoir noir, 2,65 po derriere le papillon (F-HAHF 2,6 et 2,7 ; LVYd 2,6)
KV = T.Carte(150.0); MAISON = [(12.20, -87.83), (14.42, -87.81), (15.52, -88.34), (15.75, -88.49), (15.75, -88.77), (15.52, -89.03), (14.46, -89.75), (12.20, -89.77)]; R_MAISON = [.12, .22, .10, .12, .12, .10, .22, .12]


def ventre(Q):
    """points de la peau du ventre gauche aux (x, a) donnes -> (x, y, a)"""
    Q = np.asarray(Q, float).reshape(-1, 2); t = np.radians(np.linspace(112, 180, 341)); R = []
    for x, a in Q: P = S.point(t, np.full(len(t), a)); R.append((x, float(np.interp(x, P[::-1, 0], P[::-1, 1])), a))
    return np.array(R)


def maison(jeu=0.0):
    """contour (u, a) de la petite porte dans KV, agrandi de jeu."""
    C = T.direct(KV.de_points(ventre(T.arrondi(MAISON, R_MAISON, 3)))); return T.decale(C, jeu) if jeu else C


TROUS = [dict(nom="porte_filtre", theta0=150.0, contour=maison(.035).tolist())]
