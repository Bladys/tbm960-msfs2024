# @avant durites_arriere
def _bornes_demarreur():
    """Bornier du demarreur : repere de son socle (z : axe des goujons, x : arriere) et repere de chacun des quatre goujons, au ras du socle ; les cosses des quatre cables et les ecrous s'y posent."""
    N = repere((repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)) @ np.array([0, 0, 66.6, 1]))[:3], (.80, .60, 0), (0, 0, -1)); return N, [N @ tra(x, .35, 3.35) for x in (-1.1, -.37, .37, 1.1)]


# @avant durites_arriere
def _prises_demarreur():
    """Deux petites prises rondes sur le dessus du demarreur (excitation et capteur de tours) : reperes, axe z vers le haut [E]."""
    d = norme((-.10, .995, 0)); return [repere(pe(*AXE_DEM, e) + d * 3.0, d, (0, 0, -1)) for e in (65.05, 67.25)]


# @avant durites_arriere
def cable_des_gaines(A, B, r):
    """Cable de charge de la batterie, couche dans le creux des deux gaines rouges du montant [F] (877) : diametre .34 en haut, manchons etages jusqu'a .54 au niveau du collier, .38 dessous. Rend son axe, le cable, ses petites pieces."""
    import pieces_moteur as PM
    Y_, R_ = (1.4, 2.70, 2.74, 3.14, 3.18, 5.38, 5.42, 5.92, 5.96, 6.55, 6.60, 12), (.19, .19, .215, .215, .255, .268, .235, .225, .195, .185, .17, .17); K_ = [V(18.3, 10.7, 70.9), V(18.45, 10.55, 69.6), V(18.5, 10.2, 68.3), V(18.3, 9.7, 67.3)]
    for y in (8.75, 8.3, 7.9, 7.1, 6.3, 5.5, 4.7, 3.9, 3.2, 2.5, 1.9, 1.4):
        a, b = (X[int(np.argmin(np.abs(X[:, 1] - y) + 9 * (X[:, 0] < 17.3)))] for X in (souple(A, .1), souple(B, .1))); t = norme(np.array([.62, -.78, 0]) if y > 3 else np.array([.1, -1.0, 0])); e = b - a; n = norme(np.cross(t, e)); n = n if n @ np.array([1, .5, 0]) > 0 else -n
        w = float(np.interp(y, Y_, R_)); K_.append((a + b) / 2 + n * math.sqrt(max(.03, (r + w + (.05 if y > 7 else .015)) ** 2 - float(e @ e) / 4)))
    C = PM.chemin(K_, .2, .03, 16.0, 2.4, .9); C = np.vstack([C[:1]] + [np.array([p + (q - p) * k for k in sorted({(y - p[1]) / (q[1] - p[1]) for y in Y_[1:-1] if q[1] < y < p[1]} | {1.0})]) for p, q in zip(C[:-1], C[1:])]); h = balaye(C, np.interp(C[:, 1], Y_, R_), 14, "gaine_noire", lg=10.5)
    q = V(19.9, 6.95, 66.9); d = _depuis(C, q); n_ = PM.attache(*au_long(C, d), .185, (1, .3, .2)) + PM.gaine_sur(C, d - .20, d - .10, .172, "cable_blanc", 12, .015); return C, h, n_


# @avant durites_arriere
def tresses_arriere(HH, A, r):
    """Cables et petites tresses du coin arriere gauche. HH : axes des quatre gaines rouges (H1, H2, H3, H5) ; A, r : axe et rayon de la premiere gaine du montant. Rend (cables, petites pieces).
    Quatre cables noirs du demarreur : manchon etage et feuillard au bout de la gaine rouge, cosse sertie sur leur goujon. Trois petites tresses vertes [F] (865, 872) vers les deux prises du dessus du demarreur [E]. Deux gros cables noirs [F] vers les prises coudees du boitier dore. Petit fil noir et ses deux fils blancs [F], issus de la grosse tresse."""
    import pieces_moteur as PM
    h, n_ = Piece(), Piece(); F = PM.fil_souple; g = "gaine_noire"; N, G = _bornes_demarreur(); X4 = lambda M, *p: (M @ np.array([*p, 1.0]))[:3]; W = []
    SUITE = (([V(3.18, 11.9, 63.82), V(3.35, 10.2, 63.95), V(4.55, 8.45, 64.45)], .23, 0), ([V(13.52, 10.35, 65.0), V(12.75, 9.25, 65.15), V(11.0, 8.35, 65.5), V(9.0, 7.85, 65.85)], .23, 1), ([V(13.50, 9.95, 66.18), V(12.55, 8.75, 66.5), V(10.9, 7.95, 66.75), V(9.0, 7.55, 66.8)], .20, 2), ([V(14.52, 9.05, 66.45), V(13.35, 8.05, 67.1), V(11.2, 7.45, 67.55), V(9.0, 7.15, 67.6)], .20, 3))
    for X, w_, (S_, rc, i) in zip(HH, (.38, .345, .41, .33), SUITE):
        c, q, u = PM.cosse(.13, rc, 45); M = G[i] @ rot("Z", 90); h = h + c.T(M); q = X4(M, *q); u = M[:3, :3] @ u; ax = souple(X, .25); d = longueur(ax); k = ax[np.searchsorted(d, d[-1] - .9):]
        b, P = F([*k[::2], np.asarray(X[-1], float)] + S_ + [q + u * 1.15, q + u * .55, q], rc, 12, g, .5); h = h + b; W.append(P); m = _depuis(P, X[-1]); e = w_ - rc
        h = h + PM.gaine_sur(P, m - .42, m + 1.0, rc, g, 14, .04, [(0, e + .040), (.28, e + .045), (.31, e + .012), (.50, .085), (1, .035)]); a, t = au_long(P, m - .20); M = repere(a, t, (.3, 1, .2)); n_ = n_ + PM.anneau(-.13, .13, w_ + .040, w_ + .072, 16, "inox").T(M) + boite((w_ + .05, w_ + .13), (-.11, .11), (-.15, .15), "inox").T(M)

    # petites tresses vertes : la premiere et la troisieme se reunissent sous un manchon noir ; un lien toutes les deux mains
    vt = "tresse_verte"; K1, K2 = _prises_demarreur(); r1 = .30; L_ = PM.L_FICHE * r1; o1, o2 = (X4(K, 0, 0, L_ - .03) for K in (K1, K2)); u = K1[:3, 2]
    b, T1 = F([V(8.3, 13.55, 70.9), V(7.25, 14.05, 68.2), V(7.20, 14.13, 66.9), V(7.40, 13.99, 65.90), V(7.80, 13.72, 65.45), V(8.60, 13.25, 64.95), V(9.50, 12.75, 64.75), V(9.85, 11.8, 64.62), V(9.35, 10.5, 64.72), V(7.9, 9.35, 64.95), V(6.1, 8.75, 65.3), V(4.75, 8.05, 65.35), o1 + u * .55, o1], .135, 10, vt, .5); h = h + b
    b, T2 = F([V(11.90, 13.50, 67.1), V(12.12, 13.42, 66.72), V(12.45, 13.18, 66.22), V(12.72, 12.86, 65.86), V(12.92, 12.35, 65.66), V(12.88, 11.5, 65.52), V(12.1, 10.45, 65.25), V(10.6, 9.65, 65.25), V(8.8, 9.05, 65.6), V(6.9, 8.75, 66.2), V(5.0, 8.2, 66.9), o2 + u * .55, o2], .13, 10, vt, .5); h = h + b
    j = au_long(T1, _depuis(T1, V(9.2, 10.4, 64.75))); j2 = au_long(T1, _depuis(T1, V(8.6, 9.9, 64.85)))[0]
    b, T3 = F([V(12.35, 13.05, 70.9), V(12.45, 13.18, 67.6), V(12.62, 13.10, 66.85), V(12.78, 12.94, 66.45), V(12.80, 12.60, 66.05), V(12.70, 11.9, 65.93), V(12.45, 11.15, 65.55), V(11.4, 10.75, 65.05), V(10.2, 10.72, 64.80), j[0] + np.array([.18, .20, 0]), j2 + np.array([.02, .06, 0])], .12, 10, vt, .5); h = h + b
    d = _depuis(T1, j[0]); h = h + PM.gaine_sur(T1, d - .22, d + 1.05, .135, g, 12, .10, [(0, .13), (.38, .15), (.78, .05), (1, .025)])
    for K in (K1, K2): h = h + PM.fiche(r1, .135, 12).T(K)
    n_ = n_ + PM.attache(*au_long(T1, _depuis(T1, V(6.4, 8.85, 65.25))), .138, (0, 1, .2), l=.13) + PM.attache(*au_long(T2, _depuis(T2, V(9.6, 9.3, 65.45))), .133, (0, 1, .2), l=.13)
    # manchon gris froisse et sa cosse [F] : la troisieme tresse est mise a la masse sur une tige filetee de la cloison
    b, X = F([V(12.12, 13.42, 66.72), V(11.98, 13.50, 67.05), V(11.88, 13.55, 67.40), V(11.78, 13.60, 67.72)], .13, 12, "gaine_noire", .3); h = h + PM.gaine_sur(X, .001, longueur(X)[-1] - .001, .13, "gaine_noire", 12, .10, [(0, .05), (.22, .125), (.38, .095), (.55, .135), (.72, .105), (.88, .12), (1, .045)])
    N = repere(X[-1], (.35, .92, -.15), X[-1] - X[-2]); c = tra(.40, 0, 0); m = X4(N, .40, 0, 0); e = V(11.62, 13.12, 70.95); t = norme(e - m); M = repere(m, t, (0, 1, 0))
    n_ = n_ + bloc(enveloppe([(.40, 0, .22), (-.10, 0, .13)], 12), -.035, .035, 0, "nickel").T(N) + balaye(np.array([X4(N, -.22, 0, 0), X4(N, -.10, 0, 0), X4(N, .13, 0, 0)]), [.13, .16, .12], 10, "nickel")
    n_ = n_ + (six_pans(.34, .15, fin="visserie", z0=.03) + six_pans(.34, .15, fin="visserie", z0=-.20) + PM.plein([(-.05, .20), (-.02, .20)], 10, "visserie")).T(N @ c) + tige(-.30, .36, .095, 8, "acier_usine", 0).T(N @ c)
    n_ = n_ + balaye(coude([X4(N @ c, 0, 0, .30), X4(N @ c, 0, 0, .75), X4(N @ c, 0, 0, .75) * .3 + e * .7, e], .25, 40), .095, 8, "acier_usine")
    # deux gros cables noirs, de la cloison aux prises coudees du boitier dore ; [V] 865 : (1300, 265) a (1203, 314) et (1300, 299) a (1203, 356)
    for (y, s), D in zip(PRISES_DOREES, ([V(2.68, 13.60, 70.9), V(2.68, 13.60, 67.6), V(2.68, 13.38, 65.0), V(2.76, 12.80, 63.66), V(2.98, 12.36, 62.99), V(3.22, 12.14, 62.42)], [V(2.68, 13.05, 70.9), V(2.68, 13.03, 67.6), V(2.68, 12.82, 65.0), V(2.76, 12.27, 63.72), V(2.98, 11.72, 63.06), V(3.22, 11.42, 62.45)])):
        K = repere(V(2.42, y, s), (1, 0, 0), (0, 0, -1)); f = X4(K, 1.38, 0, 2.85 * .30); b, X = F(D + [f + np.array([0, 0, -.25]), f], .235, 12, g, .5); h = h + b + PM.fiche(.30, .235, 12, embase=1.25, fine=False, coudee=1.40).T(K)
        n_ = n_ + PM.attache(*au_long(X, _depuis(X, V(2.68, y + 1.3, 65.2))), .24, (.4, 1, 0)) if y > 12 else n_
    # petit fil noir : il quitte la grosse tresse sous le lien, longe la gaine rouge et finit par deux fils blancs a la cloison [F]
    T_ = souple(_grosse_tresse(), .3); q0 = T_[_plus_pres(T_, V(16.50, 10.79, 65.0))]
    b, X = F([q0, q0 + np.array([-.42, -.08, -.10]), V(15.55, 10.66, 65.60), V(15.74, 10.99, 66.15), V(16.15, 11.06, 66.62), V(16.55, 11.03, 67.08), V(16.92, 10.99, 67.58), V(17.10, 11.01, 67.97)], .10, 8, g, .3); h = h + b + PM.gaine_sur(X, -.62, -.004, .10, g, 10, .022)
    for D in ([X[-1] + np.array([-.03, .035, .10]), V(17.17, 11.07, 68.4), V(17.3, 11.10, 68.9), V(17.35, 11.0, 70.95)], [X[-1] + np.array([.03, -.035, .10]), V(17.22, 10.96, 68.4), V(17.42, 11.06, 68.9), V(17.62, 11.2, 70.95)]): h = h + F(D, .050, 6, "cable_blanc", .4)[0]
    n_ = n_ + PM.attache(*au_long(X, _depuis(X, V(16.93, 10.99, 67.6))), .125, (.6, .8, 0), l=.15)
    # petite tresse couchee entre la gaine rouge et le haut du bras [V] (865 : (1365, 512) a (1620, 556), puis manchon gris) ; elle quitte la grosse tresse derriere la gaine du montant [E]
    b, X = F([q0 + np.array([-.10, .01, -.02]), V(15.78, 10.50, 65.55), V(15.98, 10.36, 66.18), V(16.95, 10.72, 66.42), V(17.75, 10.88, 66.36), V(18.28, 10.88, 66.75), V(18.26, 10.88, 67.6), V(18.18, 10.92, 68.6), V(17.98, 11.20, 69.7), V(17.95, 11.28, 70.9)], .13, 10, vt, .4); h = h + b; d = _depuis(X, V(18.22, 10.90, 68.05)); h = h + PM.gaine_sur(X, d, d + 1.3, .13, "gaine_noire", 12, .03)
    # lien commun de la grosse tresse et de la gaine rouge du montant, pose de biais [V] : (1225, 475), (1262, 437), (1350, 510)
    n_ = n_ + PM.lien_groupe([(T_, R_TRESSE, V(16.35, 11.38, 65.03)), (A, r, V(17.05, 10.42, 65.60))], (1, -.55, .2))
    return h, n_


# @avant durites_arriere
def _plus_pres(P, q): return int(np.argmin(np.linalg.norm(np.asarray(P) - np.asarray(q, float), axis=1)))


# @avant durites_arriere
PRISES_DOREES = ((12.12, 60.45), (11.36, 60.45))      # y, s des deux prises coudees du boitier dore, sur sa face gauche (x 2,4)
