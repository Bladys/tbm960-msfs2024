# -*- coding: utf-8 -*-
from parois import *
import parois
NAPPES = parois.NAPPES
def droite_haut():
    """paroi droite : couronne autour de la glace laterale droite, du verre au bord du plafond, a la limite beige et au bord arriere"""
    c = -1; C = contour("vitre_droite"); V = [(-114.57, 14.77), (-132.18, 27.80), (-144.44, 27.28), (-144.37, 14.41), (-116.92, 9.67)]; K = [np.array([float(s_y(y, a, c)), a]) for a, y in V]; B = Boucle(C, K, .35)
    pb = Boucle(contour("pare_brise_d"), [sP([(-24.9, 15.2, -108.2)])[0], sP([(-18.9, 28.6, -128.8)])[0], sP([(-1.5, 32.2, -121.9)])[0], sP([(-1.6, 19.7, -96.7)])[0]], .3)
    a_ = lambda y0, y1, n: np.linspace(y0, y1, n)
    mont = pb(np.linspace(.04, .955, 12), pch(np.linspace(0, 1, 12), [(0, 1.55), (.4, 1.9), (.8, 2.0), (1, 2.1)]))[:, :]                     # ligne de crete du montant, comptee depuis la glace du pare-brise
    cp = ligne_plafond(np.array([-129.6, -131.5, -134, -137, -140, -143.5, -147, -150, A_AR]), c); ar = np.stack([s_y(np.linspace(float(y_peau(-x_pan(A_AR), A_AR, 0.0)), 10.35, 7), np.full(7, A_AR), c), np.full(7, A_AR)], 1); ar[0] = cp[-1]
    bas_a = np.linspace(A_AR, -112.2, 11); bas = np.stack([s_y(y_limite(bas_a), bas_a, c), bas_a], 1); av = np.stack([np.linspace(bas[-1, 0], mont[0, 0], 5), np.linspace(-112.2, mont[0, 1], 5)], 1)
    R = Bord([mont, np.r_[mont[-1:], cp], ar, bas, av]); un = lambda U: np.ones(len(U))
    h = lambda U: table_u(U, [(0, 0), (.75, 0), (1.05, .9), (1.95, .9), (2.2, .0), (5, 0)]); lev = lambda U: table_u(U, [(0, .38), (1, .24), (2, .3), (2.3, .58), (2.8, .58), (3.1, .42), (4, .40), (4.6, .36), (5, .38)])
    pr = lambda U: [(-lev(U) - .16, -.40 * un(U)), (-lev(U) - .15, -.50 * un(U)), (-lev(U) - .02, -.56 * un(U)), (-lev(U), -.58 * un(U)), (-lev(U) + .06, -.66 * un(U)), (.18 * un(U), -1.25 * un(U)), (.55 + .5 * h(U), -1.82 * un(U)), (.86 + .85 * h(U), -2.13 * un(U)), (1.18 + h(U), -DG * un(U))]
    U = arcs([9, 5, 5, 9, 3]); anneau("COQ_PAROI_D", "vitre_d_joint", B, R, pr, 2, U, [0, 1, 2, 3], "joint", dv=(1, 3), vers=(0, 15, -128)); anneau("COQ_PAROI_D", "vitre_d", B, R, pr, 2, U, [3, 4, 5, 6, 7, 8, 9, 10], "creme", dv=(3,), vers=(0, 15, -128)); return B, pb, R
if __name__ == "__main__":
    import apercu as A; droite_haut(); print(sum(n.tris for n in NAPPES), boite(NAPPES)); A.vues(NAPPES, ["photoD", "droite", "montant"])
