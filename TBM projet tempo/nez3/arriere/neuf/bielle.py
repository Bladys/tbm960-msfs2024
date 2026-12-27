# bielle verte, dans le plan perpendiculaire a l'axe de l'avion [F] : bord exterieur puis bord interieur, aretes reprojetees des vues 872, 877 et 892 ; la partie cachee par les gaines (x 13 a 14.6) est estimee
CONTOUR_BIELLE = [(11.52, 9.72), (12.12, 10.12), (12.52, 9.60), (12.98, 9.29), (13.70, 9.04), (14.45, 8.80), (15.15, 8.48), (15.62, 8.14), (15.93, 7.80), (16.09, 7.48), (16.13, 7.18), (16.07, 6.98), (15.94, 6.91), (15.80, 6.98), (15.58, 7.18), (15.30, 7.50), (14.95, 7.90), (14.55, 8.20), (13.60, 8.44), (12.50, 8.64), (11.72, 8.84), (11.38, 9.05), (11.42, 9.40)]
POCHE_BIELLE = [(11.98, 9.58), (12.36, 9.28), (12.96, 9.05), (13.66, 8.86), (14.40, 8.62), (15.06, 8.30), (15.52, 7.96), (15.80, 7.62), (15.88, 7.36), (15.70, 7.33), (15.44, 7.60), (15.06, 8.02), (14.62, 8.33), (13.64, 8.58), (12.54, 8.78), (11.82, 8.98), (11.56, 9.14), (11.66, 9.44)]


def bras_tendeur():
    """Bielle vert clair en S [F], entre les oreilles du support et celle de l'alternateur : tete fendue serree par une vis, coude a angles vifs, bras a deux evidements a fond gris, bout arrondi."""
    f = "vert_pale"; X = repere(_clim(0, 0, 0), (0, 0, 1), U_CLIM); s0, s1, g0, g1 = 55.78, 56.30, 56.94, 57.55
    # tete : elle entoure l'axe ; fente au-dessus de l'axe, vis verticale brune a trait rouge
    p = bloc(adouci([(2.60, 1.04), (2.60, 1.72), (3.66, 1.78), (3.72, 1.10), (3.42, .84), (2.86, .86)], [.22, .03, .04, .10, .10, .25]), -s1, -s0, .025, f, bas=.025).T(X) + bloc([(2.98, 1.535), (3.70, 1.535), (3.70, 1.557), (2.98, 1.557)], -s1 - .006, -s0 + .006, 0, "interieur_noir").T(X)
    N = repere(_clim(3.24, 1.755, 56.03), norme(W_CLIM - .056 * U_CLIM), (.3, 0, -.95)); p = p + _tete_hexa(.50, .22, "bronze", ((.30, .045),), "bronze").T(N)
    p = p + bloc(rect(.40, .075, .02), .264, .272, 0, "rouge_vif").T(repere((N @ np.array([0, 0, 0, 1]))[:3], N[:3, 2], U_CLIM) @ tra(.09, 0, 0)) + bloc(rect(.075, .40, .02), 0, .006, 0, "rouge_vif").T(repere(_clim(3.70, 1.60, 56.03), norme(U_CLIM + .05 * W_CLIM), (0, 0, -1)))
    # bras inferieur : deux ames ajourees de part et d'autre d'un fond gris
    Y = repere(np.array([0, 0, A_S]), (0, 0, -1), (-1, 0, 0)); T_ = lambda c: [(-x, y) for x, y in c]; c, t = T_(CONTOUR_BIELLE), T_(adouci(POCHE_BIELLE, .06)); m = (g0 + g1) / 2
    p = p + bloc(c, m + .10, g1, .025, f, trous=[t]).T(Y) + bloc(T_(CONTOUR_BIELLE)[::-1], -(m - .10), -g0, .025, f, trous=[t]).T(Y @ np.diag([1.0, 1, -1, 1])) + extrusion(t, m - .10, m + .10, fin="gris_boitier").T(Y)
    p = p + extrusion(c, m - .101, m + .101, [t], f).T(Y)
    # bras superieur : de la tete au coude, faces planes
    H = []
    for o_, i_, za, zb in ((_clim(3.60, 1.50, 0), _clim(3.28, .94, 0), s0 + .012, s1 - .012), (_clim(3.71, 1.48, 0), _clim(3.40, .86, 0), s0 + .012, s1 - .012), ((12.12, 10.12, 0), (11.52, 9.72, 0), g0, g1), ((12.20, 9.98, 0), (11.50, 9.55, 0), g0 + .03, g1 - .03)):
        A_, B_, C_, D_ = (np.array([q[0], q[1], A_S - z]) for q, z in ((o_, za), (o_, zb), (i_, zb), (i_, za))); r = []
        for a, b, e in ((D_, A_, B_), (A_, B_, C_), (B_, C_, D_), (C_, D_, A_)): r += [b + norme(a - b) * .03, b + norme(e - b) * .03]
        H.append(r)
    p = p + loft(H, f, bouts=(True, True))
    # rondelle epaisse entre le pied et l'oreille
    return p + revolution([(g1 - .02, .16), (g1 - .02, .27), (g1 + .12, .27), (g1 + .12, .16)], 20, "acier_sombre").T(repere(np.array([15.76, 7.24, A_S]), (0, 0, -1)))
