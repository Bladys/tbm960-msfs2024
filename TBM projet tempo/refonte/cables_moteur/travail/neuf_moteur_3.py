# @avant regulateur_carburant
def _prises_fcu():
    """Les deux grosses prises coudees de l'arriere du regulateur [P] : reperes, axe z vers l'arriere, x vers le cote ou sort le cable."""
    return [repere(pe(-.55, 5.35, 65.50), (0, 0, -1), (.35, -.94, 0)), repere(pe(-1.45, 4.25, 65.50), (0, 0, -1), (.55, -.84, 0))]


R_FCU = .40                                        # rayon du corps des deux prises


def regulateur_carburant():
    """Regulateur de carburant (FCU) et son alternateur a aimants, sur la semelle droite du boitier d'accessoires [P] : il dose le carburant des injecteurs sur ordre du calculateur. Fonderies noires a nervures, couvercle a huit vis, filtre et son bol, corps d'alternateur nickele, deux prises coudees, raccords de carburant."""
    f = "noir_brillant"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])                                                    # x, y, e
    B = lambda x0, x1, y0, y1, e0, e1, c=.10, r=.22, fin=f: bloc(adouci([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, 45), e0, e1, c, fin).T(Q); ar = lambda x, y, e: repere(pe(x, y, e), (0, 0, -1), (1, 0, 0))
    p = B(-4.7, -.2, -1.6, 4.3, 60.8, 61.3, .06) + B(-4.3, .35, .2, 5.75, 61.0, 64.8, .16, .35) + B(-4.75, -2.6, 1.0, 4.6, 61.4, 65.6, .16, .4) + B(-2.4, .9, 1.9, 5.65, 64.4, 65.5, .12, .3)
    p = p + B(-3.6, .8, -2.3, .9, 61.2, 64.2, .16, .35) + B(-1.6, 1.2, -1.7, 1.5, 63.9, 65.9, .14, .3)
    # couvercle du dessus : plaque a bord franc, huit colonnettes et leurs vis
    p = p + bloc(adouci([(-4.40, 61.0), (.45, 61.0), (.45, 64.75), (-4.40, 64.75)], .30, 45), 5.78, 6.02, .05, f).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_E], [0, 0, 0, 1.0]])); v = tete_vis(.17, 7)
    for x in (-4.12, -2.70, -1.28, .16):
        for e in (61.28, 64.47): p = p + (plein([(5.05, .25), (6.12, .23)], 7, f) + v.T(tra(0, 0, 6.12))).T(repere((x, 0, A_E - e), (0, 1, 0)))
    # flancs : poches a bord tombe et nervures, que montrent les deux vues officielles
    G = np.array([[0, 0, 1, .35], [0, 1, 0, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]])                                             # x : e, y : hauteur, z : vers la gauche
    for (e0, e1, y0, y1) in ((61.45, 62.85, 2.75, 4.75), (63.15, 64.5, .85, 2.05)): p = p + _poche([(e0, y0), (e1, y0), (e1, y1), (e0, y1)], .10, .14, f).T(G)
    for y in (.75, 2.35, 5.05): p = p + bloc(rect(3.0, .16, 0, 62.9, y), -.02, .11, .04, f).T(np.array([[0, 0, 1, .35], [0, 1, 0, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]]))
    for e in (61.75, 62.75, 63.75): p = p + bloc(rect(.16, 4.4, 0, -e, 3.0), -.02, .11, .04, f).T(np.array([[0, 0, -1, -4.3], [0, 1, 0, 0], [1, 0, 0, A_E], [0, 0, 0, 1.0]]))
    # pattes de fixation sur la semelle du boitier d'accessoires et vis de l'arriere
    for x, y in ((-4.95, 3.9), (-4.95, -1.2), (.05, 4.0), (.05, -1.2)): p = p + bloc(enveloppe([(0, 0, .30), (.42 if x < -2 else -.42, 0, .34)], 8), 0, .34, 0, f).T(ar(x, y, 60.86)) + boulon(.20, tige_=.16, rondelle=False).T(ar(x, y, 61.20))
    for x, y, e in ((-3.9, 4.9, 64.8), (-3.9, .8, 64.8), (.0, .75, 64.8), (.62, 2.25, 65.5), (.62, 5.3, 65.5), (-2.1, 2.25, 65.5), (-1.25, -1.35, 65.9), (.85, 1.15, 65.9), (.85, -1.35, 65.9)): p = p + (plein([(-.4, .23), (.05, .22)], 7, f) + v.T(tra(0, 0, .04))).T(ar(x, y, e))
    # doseur, filtre et son bol, corps nickele de l'alternateur a aimants
    p = p + plein([(0, .95), (1.62, .92), (1.70, .84)], 22, f, seuil=35).T(ar(-3.55, 2.6, 65.4)) + (bloc(rect(1.5, 1.1, .2, pas=45), 1.66, 2.0, .05, "nickel") + aux(tete_vis(.13, 6), [(x, y) for x in (-.56, .56) for y in (-.36, .36)], 2.0)).T(ar(-3.55, 2.6, 65.4))
    M = repere(pe(-5.05, 3.4, 61.9), (-.12, -.97, -.2)); p = p + plein([(0, .97), (2.55, .92), (2.60, 1.02), (2.95, 1.02), (3.10, .74)], 24, f, seuil=35).T(M) + six_pans(.62, .34, fin="nickel", z0=3.08).T(M)
    p = p + bloc(enveloppe([(0, 0, .30), (1.0, 0, .42)], 8), .35, .75, 0, f).T(M)
    M = repere(pe(-4.95, 3.55, 64.35), (-.10, -.98, -.10)); p = p + plein([(0, .71), (1.9, .68), (1.94, .76), (2.24, .74)], 20, f, seuil=35).T(M) + six_pans(.70, .30, fin="nickel", z0=2.22, deux_faces=True).T(M) + bloc(enveloppe([(0, 0, .30), (.62, 0, .34)], 8), .35, .70, 0, f).T(M)
    M = ar(-1.2, .6, 65.7); p = p + plein([(0, 1.35), (1.66, 1.30), (1.78, 1.18)], 28, "alu_brut", seuil=30).T(M) + aux(boulon(.17, tige_=0), [polaire(1.02, 60 * i) for i in range(6)], 1.78).T(M) + plein([(1.74, .50), (1.88, .46)], 14, "alu_brut").T(M)
    # les deux prises coudees de l'arriere [P] : un cable va au raccord du bas, l'autre a la pompe
    for K_, c in zip(_prises_fcu(), (.12, .10)): p = p + fiche(R_FCU, c, 13, embase=1.22, coudee=1.45, fin="inox", fine=False, cannelures=12).T(K_)
    # raccords de carburant : gros corps nickele de gauche et son coude, trois raccords orientes vers le bas, bouches par un ecrou borgne
    M = ar(1.55, -1.65, 61.0); p = p + plein([(-.35, .52), (2.42, .52), (2.46, .57), (3.34, .55), (3.38, .46), (3.60, .46), (3.64, .60), (4.12, .58)], 14, "nickel", seuil=25).T(M)
    K_ = PRISE_CARBURANT(); p = p + balaye(coude([pe(1.55, -1.65, 65.0), pe(1.55, -1.65, 65.62), (K_ @ np.array([0, 0, .06, 1]))[:3]], .30, 30), .30, 12, "nickel") + fiche(.27, .12, 12, embase=0, fin="nickel", fine=False).T(K_)
    for x, y, e, d in ((-2.9, -2.3, 62.1, (0, -1, -.1)), (-1.7, -2.3, 62.6, (0, -1, 0)), (-3.6, -2.0, 63.3, (-.5, -.8, -.2))):
        p = p + (six_pans(.62, .30, fin="inox", z0=-.02) + plein([(.26, .24), (.62, .24)], 9, "inox") + six_pans(.52, .30, fin="inox", z0=.60) + plein([(.88, .17), (.96, .14)], 7, "inox")).T(repere(pe(x, y, e), d))
    return p


# @avant regulateur_carburant
def PRISE_CARBURANT(): return repere(pe(1.72, -1.28, 65.95), norme((.28, .86, -.42)), (1, 0, 0))      # prise du capteur, au bout du coude de carburant : z vers le cable


# @avant regulateur_carburant
def _poche(c, saillie, larg, fin):
    """Cadre en relief autour d'une poche de fonderie : contour c dans le plan z = 0."""
    c = c if aire(c) > 0 else c[::-1]; return garde_sens(bloc(adouci(c, .16, 45), -.02, saillie, .03, fin, trous=[adouci(rentre(c, larg), .10, 90)[::-1]]))


def echangeur_huile():
    """Rechauffeur de carburant par l'huile du moteur, bas arriere droit [P] : corps de fonderie a angles ronds, cylindre du regulateur de temperature au-dessus, deux conduits qui les joignent, equerre de tole vissee a la bride du boitier d'accessoires. L'huile chaude y empeche le carburant de givrer."""
    f = "nickel"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]); ar = lambda x, y, e: repere(pe(x, y, e), (0, 0, -1), (1, 0, 0))
    p = bloc(adouci([(-5.35, -9.35), (-2.65, -9.35), (-2.65, -6.95), (-5.35, -6.95)], .42, 30), 56.4, 60.9, .26, f, bas=.26).T(Q) + bloc(adouci([(-5.42, -9.42), (-2.58, -9.42), (-2.58, -6.88), (-5.42, -6.88)], .46, 45), 58.38, 58.62, 0, f).T(Q)
    p = p + plein([(57.0, .68), (57.08, .74), (61.36, .74), (61.41, .69), (61.46, .74), (61.98, .70)], 20, f, seuil=40).T(repere((-4.0, -5.85, A_E), (0, 0, -1)))
    for e in (58.0, 60.1): p = p + plein([(5.95, .31), (6.76, .31), (6.80, .42), (7.0, .42)], 10, f, seuil=40).T(repere(pe(-4.46, 0, e), (0, -1, 0)))
    # entree et sortie : raccord arriere ou se serre la gaine de carburant, bouchon de purge, raccord avant vers la pompe
    p = p + (six_pans(.95, .34, fin=f, z0=-.20, deux_faces=True) + plein([(.12, .36), (.60, .38)], 14, "inox") + six_pans(.86, .30, fin="inox", z0=.58, deux_faces=True) + plein([(.86, .44), (1.42, .43)], 14, "inox")).T(ar(-4.0, -7.75, 61.05))
    p = p + (six_pans(.62, .42, fin=f, z0=-.18) + six_pans(.40, .26, fin="inox", z0=.23)).T(repere(pe(-5.12, -9.1, 57.6), (-.5, -.86, 0))) + balaye(np.array([pe(-3.6, -8.2, 56.6), pe(-3.45, -8.4, 54.9)]), .34, 14, f)
    # equerre de tole : du cylindre a la bride du boitier d'accessoires
    A_, B_, C_ = (np.array(q) for q in (pe(-4.55, -5.62, 57.25), (*polaire(8.42, 212), A_E - 54.62), (*polaire(8.42, 236), A_E - 54.62))); n = norme(np.cross(B_ - A_, C_ - A_)); n = n if n[0] < 0 else -n; M = repere(A_, n, B_ - A_); I = np.linalg.inv(M); c = [tuple((I @ np.array([*q, 1]))[:2]) for q in (A_, B_, C_)]; c = c if aire(c) > 0 else c[::-1]
    p = p + bloc(adouci(rentre(c, -.30), .32, 45), -.03, .03, 0, "inox").T(M) + aux(boulon(.17, tige_=.08, rondelle=False), [tuple((I @ np.array([*q, 1]))[:2]) for q in (B_ * .97 + A_ * .03, C_ * .97 + A_ * .03)], .03).T(M)
    return p


def pompe_recuperation():
    """Pompes de recuperation d'huile, sous le boitier d'accessoires [P] : elles ramenent l'huile du reducteur et l'envoient au radiateur par le gros coude de sortie."""
    f = "nickel"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]); ar = lambda x, y, e: repere(pe(x, y, e), (0, 0, -1), (1, 0, 0)); p = Piece()
    for x, y, r, e0, e1 in ((-3.35, -8.65, 1.02, 53.0, 55.0), (-2.55, -9.35, .78, 52.8, 55.2), (3.3, -5.4, 1.05, 60.1, 62.3), (4.35, -5.0, .82, 60.1, 62.9), (2.4, -5.85, .78, 60.1, 63.2)):
        p = p + plein([(e0, r - .04), (e1 - .50, r), (e1 - .47, r + .05), (e1 - .26, r + .05), (e1, r - .04)] if r > .9 else [(e0, r - .04), (e1 - .30, r), (e1, r - .06)], 18, f, seuil=35).T(repere((x, y, A_E), (0, 0, -1))) + aux(boulon(.17, tige_=0, rondelle=False), [polaire(r * .70, a) for a in (30, 150, 270)], e1).T(repere((x, y, A_E), (0, 0, -1)))
    p = p + bloc(adouci([(1.5, -6.6), (5.2, -6.3), (5.2, -4.2), (1.6, -4.4)], .4, 45), 60.1, 61.2, .1, f).T(Q) + bloc(adouci([(-4.3, -9.6), (-1.9, -10.05), (-1.8, -7.9), (-4.2, -7.7)], .5, 45), 53.4, 54.2, .08, f).T(Q)
    # coude de sortie vers le radiateur d'huile, ses deux ecrous ; la gaine se serre sur l'embout du bas
    P = coude([pe(4.35, -5.0, 62.7), pe(4.35, -5.0, 64.20), pe(4.50, -7.55, 64.25)], .85, 18); p = p + balaye(P, .46, 18, "inox") + six_pans(1.15, .34, fin="alu_brut", z0=.0, deux_faces=True).T(ar(4.35, -5.0, 62.86)) + anneau(-.10, .10, .45, .53, 20, "inox").T(repere(P[-1] - norme(P[-1] - P[-2]) * .55, P[-1] - P[-2]))
    p = p + (six_pans(1.25, .50, fin="alu_brut", z0=.0, deux_faces=True) + plein([(.49, .55), (1.38, .54)], 18, "alu_brut")).T(repere(pe(4.5, -7.45, 64.25), (.06, -1, 0)))
    M = ar(2.4, -5.85, 63.2); return p + fiche(.23, .10, 12, embase=0, fin="inox", fine=False).T(M)                             # prise du capteur de pression d'huile, au bout de la pompe


def tubes_huile():
    """Les deux gros tubes inox du flanc gauche : retour d'huile du reducteur vers les pompes du boitier d'accessoires."""
    f = "inox"; a = [pe(3.0, -4.62, 9.6), pe(4.95, -5.95, 11.2), pe(5.35, -6.55, 16.0), pe(6.2, -7.15, 21.8), pe(6.95, -7.62, 24.9), pe(6.95, -7.62, 37.6), pe(6.35, -7.12, 42.6), pe(6.35, -7.12, 54.2), pe(6.0, -6.9, 57.6), pe(4.6, -6.05, 60.5)]
    b = [pe(6.7, -5.9, 25.7), pe(7.9, -6.70, 27.0), pe(7.95, -6.75, 37.6), pe(7.05, -6.45, 42.6), pe(7.05, -6.45, 54.2), pe(6.6, -6.2, 57.6), pe(4.8, -5.1, 60.5)]
    A_, B_ = coude(a, 1.1, 24), coude(b, 1.0, 24); p = balaye(A_, .40, 20, f) + balaye(B_, .30, 18, f) + bloc(rect(1.5, 1.1, .25, pas=45), -.2, .35, 0, "nickel").T(radial(25.9, -41.5, 8.95)) + aux(boulon(.15, tige_=0), [(-.55, 0), (.55, 0)], .35).T(radial(25.9, -41.5, 8.95))
    for P, r, e in ((A_, .40, 22.4), (A_, .40, 56.6), (B_, .30, 56.6)):                                                        # raccords a manchon
        i = int(np.argmin(abs(P[:, 2] - (A_E - e)))); p = p + garde_sens(revolution([(-.55, r * .96), (-.52, r + .08), (.52, r + .08), (.55, r * .96)], 20, f)).T(repere(P[i], norme(P[min(i + 1, len(P) - 1)] - P[i - 1])))
    return p + manchette((6.95, -7.62), .40) + manchette((7.95, -6.75), .30) + passe_paroi((6.35, -7.12), .40) + passe_paroi((7.05, -6.45), .30)


def passe_paroi(q, r):
    """Passe-paroi de caoutchouc dans la paroi arriere du plenum (rayon 12,1 a e = 49,45, puis 9,1 a e = 50,59)."""
    e = 50.59 - (math.hypot(*q) - 9.1) * .38
    return garde_sens(revolution([(-.22, r * .94), (-.18, r + .20), (.18, r + .20), (.22, r * .94)], 14, "gaine_noire", seuil=60)).T(repere((*q, A_E - e), (0, 0, 1)))


def manchette(q, r):
    """Manchette de caoutchouc autour d'un tube parallele a l'axe, a la traversee du cone avant du plenum (rayon 9,1 a e = 30,7 puis 0,43 in par pouce)."""
    e = 30.69 + (math.hypot(*q) - 9.1) / .4306; l = r / .4306 + .16
    return garde_sens(revolution([(-l, r * .94), (-l + .02, r + .09), (l - .02, r + .09), (l, r * .94)], 12, "gaine_noire", seuil=50)).T(repere((*q, A_E - e), (0, 0, 1)))


def tubes_droite():
    """Tubes inox du flanc droit et du dessous : drain et air des joints, de la bride C au boitier d'accessoires ; trois drains, du carter au boitier. Un raccord a chaque bout."""
    P = lambda th, R, e: pol(R, th, e); f = "inox_poli"
    Q = coude([P(236, 8.05, 55.1), P(236, 9.42, 55.1), P(236, 9.42, 50.6), P(233, 9.42, 41.2), P(232.3, 9.6, 39.6), P(232, 9.97, 37.6), P(232, 9.97, 32.3), P(229, 9.97, 27.0), P(222, 9.80, 25.35), P(220.5, 9.32, 24.75)], .8, 26); p = balaye(Q, .24, 14, f)
    p = p + (six_pans(.70, .34, fin="nickel", z0=-.34, deux_faces=True) + plein([(-.02, .27), (.42, .27)], 12, "nickel")).T(repere(P(220.5, 9.32, 24.80), Q[-1] - Q[-2])) + (six_pans(.74, .30, fin="nickel", z0=-.12, deux_faces=True) + bouchon_hex(.62, .30, .27, .62, "inox", 12).T(tra(0, 0, .17))).T(radial(55.1, 236, 7.98)) + bloc(rect(1.1, 1.0, .2, pas=90), 0, .62, .08, "alu_brut").T(radial(33.6, 232, 9.0))
    for th, R, r in ((262, 9.70, .15), (268, 9.75, .19), (275, 9.70, .15)):
        q = coude([P(th, 8.9, 25.6), P(th, R + .4, 26.1), P(th, R + .4, 31.5), P(th + 1, R + .4, 37.6), P(th, 9.36, 40.2), P(th, 9.36, 50.6), P(th - 1, 9.15, 54.4), P(th - 3, 7.95, 58.6)], .6, 32)
        p = p + balaye(q, r, 10, f) + bouchon_hex(3.4 * r, .22, 1.35 * r, .46, "inox", 10).T(repere(P(th, R + .4, 27.1), (0, 0, 1))) + (six_pans(3.4 * r, .26, fin="inox", z0=-.62)).T(repere(q[-1], q[-1] - q[-2])) + six_pans(3.4 * r, .24, fin="inox").T(radial(25.6, th, 9.03)) + manchette(polaire(R + .4, th), r) + passe_paroi(polaire(9.36, th), r)
    for e, a, b in ((27.9, 10.10, 10.15),):
        p = p + bride(P(262, a, e), (0, 0, 1), .15, polaire(1, 280) + (0,), l=.5, lp=.35, vis=False) + bride(P(268, b, e), (0, 0, 1), .19, polaire(1, 270) + (0,), l=.5, lp=.35)
    return p + manchette(polaire(9.97, 232), .24) + passe_paroi(polaire(9.42, 236), .24)


def raccords_superieurs():
    """Au sommet du reservoir [P] : raccord coude de mise a l'air, bouche, et sonde de temperature d'huile sur sa bride a deux ecrous."""
    b = K.E_VOYANT + .65; f = "alu_brut"; p = (six_pans(.86, .42, fin=f, z0=0, deux_faces=True) + plein([(.41, .40), (.62, .38)], 14, f)).T(repere(pe(-1.6, 8.5, b), (0, 1, 0)))
    p = p + balaye(coude([pe(-1.6, 9.0, b), pe(-1.6, 10.42, b), pe(-1.6, 10.42, b + .95)], .36, 30), .37, 14, f) + (plein([(-.10, .44), (.36, .42)], 14, f) + six_pans(.92, .30, fin="nickel", z0=.34, deux_faces=True) + plein([(.62, .34), (.70, .28)], 10, "nickel")).T(repere(pe(-1.6, 10.42, b + .75), (0, 0, -1)))
    M = repere(pe(.9, 8.62, b - .20), norme((.10, .93, .35)), (1, 0, 0)); p = p + bloc(enveloppe([(0, 0, .56), (-.66, 0, .20), (.66, 0, .20)], 10), -.16, .10, 0, f).T(M) + aux(boulon(.15, tige_=.08, rondelle=False), [(-.66, 0), (.66, 0)], .10).T(M)
    return p + plein([(.08, .46), (.76, .46), (.78, .52), (1.16, .50)], 16, f, seuil=40).T(M)


# ================================================================== harnais electriques
def passe_cable(a, r):
    """Passe-cable de caoutchouc au point a du cone avant du plenum."""
    return garde_sens(revolution([(-.13, r * .94), (-.11, r + .20), (.11, r + .20), (.13, r * .94)], 14, "gaine_noire", seuil=60)).T(repere(a, (*norme(np.array([a[0], a[1], 0]))[:2], .4306)))


# @avant harnais
def bride(p, d, r, patte=(0, 1, 0), fin="silicone_bleu", acier="inox", l=.42, lp=.42, vis=True, ep=.095, n=None):
    """Collier coussine leger : bourrelet de silicone a bords abattus et feuillard, enfonces dans ce qu'ils serrent, patte repliee et vis."""
    n = n or (10 if r < .2 else 13); M = repere(p, d, patte); R = r + ep; q = garde_sens(revolution([(-l / 2, r * .94), (-l * .46, R), (l * .46, R), (l / 2, r * .94)], n, fin, seuil=60)) + anneau(-l * .27, l * .27, R - .02, R + .025, n, acier)
    q = q + boite((R * .75, R + lp), (-.16, .16), (-.035, .035), acier); return (q + (tete_vis(.13, 7, "inox").T(tra(R + lp - .14, 0, .035)) if vis else Piece())).T(M)


# @avant harnais
CONNECTEURS_AR = ((-6.56, -10.58), (-8.02, -9.98)); S_CONNECTEURS = 58.1; R_CONNECTEURS = .60; PRISE_AGB = .42      # x, y et station des deux gros connecteurs du bas [P] ; faisceaux_cloison repart de leur dos


# @avant harnais
def _sondes_agb():
    """Les deux capteurs de tours, sur le flanc droit du boitier d'accessoires [P] : (pied, normale de la semelle, repere de la prise : z vers le cable)."""
    out = []
    for th, e, R1, d in ((206, 58.75, 7.75, (.02, .93, -.37)), (184, 58.45, 7.95, (.03, .96, -.27))):
        n = np.array((*polaire(1, th), 0)); a = np.array(pol(5.9, th, e)); b = np.array(pol(R1, th, e)); d = norme(d); out.append((a, n, b, repere(b + d * .62, d, n)))
    return out


def harnais():
    """Faisceaux blancs du moteur, colliers bleus et connecteurs. Trois maillages : cables, colliers, connecteurs. Chaque cable va d'une prise a une prise, a un passage de la cloison ou se fond dans le grand faisceau sous un manchon noir."""
    c, k, q = Piece(), Piece(), Piece(); P = lambda th, R, e: pol(R, th, e); g = "gaine_noire"

    def fil(pts, r, cols=(), pas=None, n=None, fin="cable_blanc", patte=None):
        nonlocal c, k
        n = n or (14 if r > .235 else 12 if r > .098 else 8); S = chemin(pts, r, .055 if r > .1 else .07, 20.0); c = c + balaye(S, r, n, fin, lg=10.5)
        for f in cols:
            a, t = au_long(S, f * longueur(S)[-1]); pt = patte or tuple(-np.array([a[0], a[1], 0]) / max(np.hypot(a[0], a[1]), 1e-6)); pose_ = 37.4 < A_E - a[2] < 50 and np.hypot(a[0], a[1]) > 12; k = k + bride(a, t, r, pt, lp=.10 if pose_ else .42, vis=not pose_)      # pose_ : couche sur la virole du plenum
        return S
    X = lambda M, *v: (M @ np.array([*v, 1.0]))[:3]; L1 = L_FICHE * R_CONNECTEURS - .04
    # avant : un seul cable, du reducteur au grand manchon noir (ce qui precede ne se voit jamais) ; deux fils des sondes T5 et leurs bornes dorees, en haut a droite de la bride C
    G0 = fil([P(213, 6.6, 9.5), P(215, 8.0, 10.6), P(222, 9.6, 13.5), P(228, 10.1, 18.5)], .26, n=8)
    F1, F2 = ([X(repere((*CONNECTEURS_AR[i], A_S - S_CONNECTEURS), (0, 0, 1)), 0, 0, z) for z in (L1 + .55, L1)] for i in (0, 1))
    G1 = fil([P(228, 10.1, 18.5), P(218, 10.25, 22.0), P(200, 10.2, 24.4), P(180, 10.0, 25.0), P(160, 10.0, 25.3), P(142, 10.2, 26.4), P(133, 11.1, 30.0), P(129, 11.6, 33.0), P(128, 12.05, 35.85), P(128, 12.68, 38.2), P(129, 12.66, 41.0), P(134, 12.64, 45.4), P(144, 12.64, 47.4), P(157, 12.64, 48.3), P(174, 12.64, 48.6), P(190, 12.64, 48.7), P(204, 12.6, 48.9), P(216, 12.5, 50.2), P(230, 12.95, 51.6), P(237.2, 12.85, 53.4)] + F1,
        .33, (.13, .22, .30, .40, .48, .60, .69, .76))
    AG = radial(57.35, 92, 7.05); ag = PRISE_AGB * L_FICHE     # il part d'une prise droite au sommet du boitier d'accessoires [E]
    G2 = fil([X(AG, 0, 0, ag - .04), X(AG, 0, 0, ag + .55), P(96, 10.5, 57.0), P(105, 11.1, 56.2), P(116, 12.1, 54.4), P(135, 12.35, 52.3), P(160, 12.1, 51.3), P(182, 12.05, 51.3), P(204, 12.05, 51.1), P(216, 12.4, 51.6), P(226, 12.85, 52.6), P(230.6, 12.85, 53.9)] + F2, .33, (.42, .60))
    a, b = au_long(G0, longueur(G0)[-1] - 1.0)[0], au_long(G0, longueur(G0)[-1] - .85)[0]; q = q + balaye(np.array([a, b, au_long(G0, longueur(G0)[-1] - .3)[0], G1[0], au_long(G1, .45)[0], au_long(G1, 1.05)[0], au_long(G1, 1.2)[0]]), [.30, .42, .44, .44, .43, .42, .35], 14, g)      # manchon de jonction, dans l'axe des deux cables
    q = q + fiche(PRISE_AGB, .33, 14, embase=1.2, fin="nickel", fine=False).T(AG) + gaine_sur(G2, .12, 1.45, .33, g, 14, .06)      # les deux cables des capteurs de tours le rejoignent sous ce manchon
    # rameau de la vanne de decharge : du grand faisceau, par le passe-cable du plenum, a sa prise droite, vue par la grille
    fil([P(128, 12.0, 35.7), P(128, 11.6, 36.3), P(131, 10.95, 37.4), P(141, 10.8, 38.2), P(154, 11.0, 38.55), P(166, 11.15, 38.75), P(172, 10.9, 38.8), P(172, 10.12, 38.8)], .165, n=10); q = q + passe_cable(P(128, 11.6, 36.35), .165) + fiche(.30, .165, 11, embase=1.25, fine=False, fin="inox").T(radial(38.8, 172, 8.74))
    # cables des deux allumeurs, de leur manchon aux deux sorties haute tension du boitier d'allumage
    (oa, da), (ob, db) = _allumeurs(); (h1, h2) = _sorties_ht()
    fil([ob - db * .12, ob + db * .55, P(223, 11.5, 30.0), P(226, 12.4, 33.2), P(226, 13.08, 35.85), P(225.6, 12.6, 38.3), P(225.4, 12.46, 42.0), P(225.2, 12.45, 47.0), P(225, 12.42, 50.0), P(225, 12.15, 53.4), P(224.6, 12.15, 60.0), pe(-8.55, -8.2, 63.6), pe(-8.45, -7.4, 66.4), pe(-8.55, -6.78, 68.2)] + [X(h2, 0, 0, .55), X(h2, 0, 0, 0)], .17, (0.4742, 0.6502, 0.8064), n=10)
    fil([oa - da * .12, oa + da * .55, P(-22, 11.2, 27.6), P(-34, 11.6, 28.6), P(-42, 12.0, 31.2), P(-45, 12.6, 33.6), P(-45.4, 13.08, 35.85), P(-45.4, 12.6, 38.3), P(-45.3, 12.47, 42.0), P(-45.2, 12.46, 47.0), P(-44.6, 12.42, 50.2), P(-43, 12.1, 53.4), P(-41.5, 12.3, 60.0), pe(8.75, -7.7, 63.2), pe(6.9, -7.05, 65.7), pe(3.2, -6.8, 66.8), pe(-2.0, -6.7, 66.9), pe(-6.2, -5.9, 67.4), pe(-8.0, -5.15, 68.5)] + [X(h1, 0, 0, .55), X(h1, 0, 0, 0)], .175, (0.404, 0.5313, 0.6487), n=10)
    # cable des capteurs du reducteur, du reducteur au passage gauche de la cloison
    fil([P(-54, 7.0, 10.7), P(-55, 8.3, 11.6), P(-57, 8.9, 14.0), P(-57, 9.6, 21.0), P(-54, 10.7, 25.5), P(-51, 11.6, 30.5), P(-49.8, 12.6, 33.6), P(-49.6, 13.08, 35.85), P(-49.4, 12.6, 38.3), P(-49.3, 12.47, 42.0), P(-49.2, 12.46, 47.0), P(-48.6, 12.42, 50.2), P(-47, 12.1, 53.4), P(-45.6, 12.05, 60.0), P(-44.8, 12.03, 66.0), (8.55, -8.45, A_S - 69.6), (8.55, -8.45, A_S - 71.0)], .175, (.10, .5561, .7579), n=10)
    # alimentation du boitier d'allumage : de sa prise au passage droit de la cloison
    K_ = _prise_allumage(); fil([X(K_, 0, 0, L_FICHE * .36 - .03), X(K_, 0, 0, L_FICHE * .36 + .30), pe(-15.35, -9.75, 69.1), pe(-14.2, -9.95, 68.9), pe(-11.4, -9.45, 68.9), pe(-9.5, -8.75, 69.3), (-8.75, -8.45, A_S - 70.1), (-8.7, -8.45, A_S - 71.0)], .13, (.45,), fin=g)
    for i, (t, col) in enumerate(((124, "rouge_vif"), (128, "vert_vif"), (134, "or_anodise"), (138, "or_anodise"))):
        a = np.array(P(t, 9.75, 24.75)); q = q + (boite((-.21, .21), (-.15, .15), (-.30, .14), "or_anodise") + boulon(.13, tige_=.08, fin="or_anodise", rondelle=False).T(tra(0, 0, .14))).T(repere(a, (*polaire(1, t), 0), (0, 0, 1))) + plein([(-.05, .075), (.42, .075)], 7, col).T(repere(a + np.array((*polaire(.12, t), 0)), (0, 0, -1)))
        fil([a + np.array((*polaire(.12, t), -.36)), P(t, 10.1, 25.8), P(t * .5 + 66, 10.6, 27.4), P(132, 11.0, 29.8)], .07, pas=.6, n=6)
    q = q + boite((-.8, .8), (-1.8, 1.8), (9.35, 9.55), "noir_satin").T(radial(24.9, 131))
    # les deux gros connecteurs du bas [P] : equerre commune serree sur le tube bas droit du bati [E], une fiche devant, une derriere
    (x1, y1), (x2, y2) = CONNECTEURS_AR; Y = repere((0, 0, A_S - S_CONNECTEURS), (0, 0, 1), (1, 0, 0)); T_ = repere((-9.63, -10.72, A_S - S_CONNECTEURS), (.0106, -.156, -1)); r = R_CONNECTEURS
    q = q + bloc(enveloppe([(x1, y1, .84), (x2, y2, .84), (-9.10, -10.48, .34)], 14), -.05, .05, 0, "inox").T(Y) + anneau(-.32, .32, .60, .655, 18, "inox").T(T_) + bloc(rect(.62, .60, .08, -9.12, -10.49, pas=90), -.34, -.04, 0, "inox").T(Y) + aux(boulon(.15, tige_=.05), [(-9.10, -10.30), (-9.10, -10.68)], .05).T(Y)
    for x, y in CONNECTEURS_AR:
        for s_ in (1, -1): q = q + fiche(r, .33, 16, embase=1.12, fin="acier_usine", cannelures=14, fine=s_ > 0).T(repere((x, y, A_S - S_CONNECTEURS + .05 * s_), (0, 0, s_)))
    # capteurs de tours du boitier d'accessoires [P] : pied noir, ecrou frein, coude nickele, fiche a large bague, cable blanc jusqu'au faisceau du dessus
    for (a, n, b, K_), rf, suite in zip(_sondes_agb(), (.16, .20), ([pe(-6.7, 3.4, 61.3), pe(-5.8, 6.4, 61.2), pe(-4.0, 8.5, 59.3), P(99, 9.85, 57.7), P(94, 9.80, 57.35)], [pe(-7.3, 5.1, 59.8), pe(-5.4, 7.6, 59.2), P(108, 9.7, 58.1), P(93, 9.70, 57.40)])):
        M = repere(a, n); w = K_[:3, 2]; q = q + plein([(-.3, .56), (.66, .48)], 14, "fonte_sombre").T(M @ tra(0, 0, .35)) + six_pans(.78, .34, fin="nickel", z0=1.02, deux_faces=True).T(M) + balaye(coude([a + n * 1.2, b, b + w * .66], .40, 30), .27, 12, "nickel") + bloc(enveloppe([(0, 0, .30), (.62, 0, .16)], 10), .80, .98, 0, "nickel").T(M) + boulon(.13, tige_=0).T(M @ tra(.62, 0, .98))
        q = q + plein([(-.05, .41), (.44, .41)], 14, "nickel").T(K_) + fiche(.42, rf, 14, embase=0, fin="nickel", fine=False, cannelures=13).T(K_ @ tra(0, 0, .38)); z = .38 + L_FICHE * .42; fil([X(K_, 0, 0, z - .04), X(K_, 0, 0, z + .6)] + suite, rf, (.62,))
    q = q + plein([(-.02, .24), (.25, .38), (1.5, .39), (1.7, .34)], 12, g, seuil=50).T(repere(P(91, 9.62, 57.55), np.subtract(P(103, 10.7, 56.3), P(92, 9.6, 57.2))))
    # du regulateur de carburant : un cable a la prise du coude de carburant, l'autre au capteur de la pompe d'huile
    A_, B_ = _prises_fcu(); o1, o2 = (X(M, u, 0, 2.85 * R_FCU) for M, u in ((A_, 1.44), (B_, 1.44))); u1, u2 = A_[:3, 0], B_[:3, 0]; E_ = PRISE_CARBURANT(); z = L_FICHE * .27
    fil([o1, o1 + u1 * .4, pe(.75, 2.4, 67.95), pe(1.55, 1.2, 67.75), X(E_, 0, 0, z + .45), X(E_, 0, 0, z - .03)], .12, (.38,), patte=(1, 0, 0)); fil([o2, o2 + u2 * .4, pe(.1, 1.4, 68.2), pe(.8, -1.8, 68.0), pe(1.9, -4.4, 66.8), pe(2.4, -5.85, 65.0), pe(2.4, -5.85, 63.2 + L_FICHE * .23 - .02)], .10)
    return c, k, q


BOITIER_A = (-14.2, -5.75)            # [E] place du boitier d'allumage sur la face avant de la cloison, cote droit, entre le puits du train et le condenseur


# @avant boitier_allumage
def _sorties_ht():
    """Sorties des deux cables haute tension : reperes, z vers le cable, origine au bout du manchon."""
    x, y = BOITIER_A; return [repere(pe(x + 2.80 + 2.12, y + dy, 69.2), (1, 0, 0), (0, 1, 0)) for dy in (.78, -.78)]


# @avant boitier_allumage
def _prise_allumage(): return repere(pe(BOITIER_A[0] - 1.5, BOITIER_A[1] - 1.655, 69.2), (0, -1, 0), (1, 0, 0))      # prise d'alimentation, sous le boitier


def boitier_allumage():
    """Boitier d'allumage haute energie [P], sur quatre plots contre la face avant de la cloison pare-feu [E] : il envoie les etincelles aux deux allumeurs pendant le demarrage. Deux sorties haute tension blindees, une prise d'alimentation, une tresse de masse."""
    x, y = BOITIER_A; M = repere(pe(x, y, 71.19), (0, 0, 1), (1, 0, 0)); g = "noir_satin"
    p = bloc(rect(7.0, 3.1, .30, pas=45), .34, .46, 0, "alu_brut").T(M) + bloc(rect(5.6, 3.3, .18, pas=45), .46, 3.45, .10, g).T(M) + bloc(rect(5.75, 3.45, .20, pas=45), 2.66, 2.78, 0, g).T(M) + bloc(rect(5.75, 3.45, .20, pas=45), .46, .62, 0, g).T(M)
    # nervures verticales du boitier [P] et vis du couvercle
    p = p + somme([bloc(rect(.22, 3.42, .05, x_, 0, pas=45), .60, 2.68, .03, g).T(M) for x_ in (-1.4, 0, 1.4)]) + aux(creuse(.13), [(a * 2.5, b * 1.36) for a in (-1, 0, 1) for b in (-1, 1)], 3.45).T(M)
    p = p + aux(plein([(-.02, .35), (.32, .35)], 12, "gaine_noire") + plein([(.44, .28), (.49, .27)], 9, "visserie") + tete_vis(.19, 8).T(tra(0, 0, .48)), [(a * 3.16, b * 1.12) for a in (-1, 1) for b in (-1, 1)], 0).T(M)
    for K_ in _sorties_ht():                                                                                                  # origine de K_ : le bout du manchon, a 2,12 in de la face du boitier
        p = p + (plein([(-2.14, .46), (-2.03, .45)], 14, "inox") + six_pans(.78, .40, fin="inox", z0=-2.04, deux_faces=True) + plein([(-1.65, .30), (-1.15, .30)], 12, "inox") + molette(-1.34, -.86, .36, 11, .07, .02, "inox", deux=False) + plein([(-.88, .29), (0, .19)], 11, "gaine_noire")).T(K_)
    p = p + fiche(.36, .13, 14, fin="nickel").T(_prise_allumage())
    # tresse de masse, du plot bas gauche a la cloison
    a, b = (M @ np.array([-3.16, -1.12, .72, 1]))[:3], (M @ np.array([-3.95, -1.75, .10, 1]))[:3]; w = balaye(souple([a, a * .6 + b * .4 + np.array([0, .10, .30]), b], .25), .11, 8, "tresse_metal")
    return p + w + (plein([(0, .20), (.05, .20)], 12, "nickel") + boulon(.16, tige_=.06, n=8).T(tra(0, 0, .05))).T(M @ tra(-3.95, -1.75, .04)) + plein([(0, .20), (.06, .20)], 12, "nickel").T(M @ tra(-3.16, -1.12, .69))


OTE = ["nez_reducteur", "boulons_bride_a", "couvercles_lateraux", "brides_reducteur", "bride_arriere", "capteurs_beta", "capteur_couple", "balais_degivrage", "detecteur_limaille", "ferrures_conduit", "bossage_p3", "entree_air", "joints_bleus", "calculateur"]
