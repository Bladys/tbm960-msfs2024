p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
def bloc_(debut,fin,neuf):
    global s
    i=s.index(debut); j=s.index(fin,i+1); s=s[:i]+neuf+s[j:]
r("r, 4, KAKI, aplat=(2.55, .85, (0, 0, 1)))","r, 4, KAKI, aplat=(.85, 2.2, (0, 0, 1)))")
r("sol(XI - .1, a, .13 + .3 * e), a) for a, e in zip(A, r)], r, 7, MASTIC, aplat=(1.25, .85, (0, 1, 0))))","sol(XI - .1, a, .06 + .95 * e), a) for a, e in zip(A, r)], r, 7, MASTIC, aplat=(.95, 1.2, (0, 1, 0))))")
r('''    return somme(P)


# ================================================================== gaine orange''','''    # joint sombre au pli du haut de la paroi arriere : trait noir de la photo officielle, 13,8 in au-dessus du passe-cloison [P]
    return somme(P) + balaye([(x, -9.00, -90.47) for x in (-7.36, 0, 7.36)], .085, 6, MASTIC, aplat=(.7, 1.1, (0, .75, -.66)))


# ================================================================== gaine orange''')
i=s.index("def coin_arriere():"); j=s.index("def tige_rotule():")
s=s[:i]+'''def _bride(c, r, d, s):
    """Collier d'un tuyau sous le plafond : bande caoutchoutee, patte et vis ; c centre, d distance au plafond, s cote du tuyau."""
    p = revolution([(-.19, r - .02), (-.19, r + .07), (.19, r + .07), (.19, r - .02)], 12, CAOUT, ferme=True) + revolution([(-.10, r + .05), (-.10, r + .10), (.10, r + .10), (.10, r + .05)], 12, "inox", ferme=True); p = p.T(repere(c, (0, 0, 1), (-s, 0, 0)))
    return p + boite((-.27, .27), (-.12, .12), (-.03, .03), "inox").T(repere(c + (-s * (r + .30), d - .115, 0), (0, -1, 0), (1, 0, 0))) + six_pans(.24, .15, fin=VISS).T(repere(c + (-s * (r + .40), d - .14, 0), (0, -1, 0)))


def _passe_fil(x, y, r): return revolution([(-.09, r - .02), (-.09, r + .13), (0, r + .17), (.09, r + .13), (.09, r - .02)], 12, CAOUT, ferme=True).T(repere((x, y, A_PAN - .02), (0, 0, -1)))


def tuyau_droit():
    """Tuyau de droite : tube gris, raccord brillant et flexible noir dans l'angle du plafond [V], qui descend ensuite dans le coin arriere, avec son collier, son bossage creme et son manchon [P] [V].
    La video montre le haut, la photo officielle le bas : que ce soit un seul tuyau est une deduction [E]."""
    x, a, xd, d = -6.98, -91.56, -6.50, .50; yh = y_plaf(-84) - d; V = lambda pr, n, f, xx=-6.95, aa=-91.52: _bute(revolution(pr, n, f, seuil=50).T(repere((xx, 0, aa), (0, 1, 0), (1, 0, 0))))
    p = balaye(coude([(xd, yh, -79.4), (xd, yh - .02, -77.5), (xd, -10.62, -75.9), (xd, -10.62, -74.96)], [1.2, .7], 24), .30, 12, GRIS) + _passe_fil(xd, -10.62, .30)
    p = p + (revolution([(0, 0), (0, .36), (.04, .40), (.30, .40), (.34, .36), (.42, .36), (.42, 0)], 12, "inox") + six_pans(.86, .36, fin="inox", z0=.40) + six_pans(.74, .26, fin="inox", z0=.82) + tige(.70, 1.16, .32, 12, "inox")).T(repere((xd, yh, -80.25), (0, 0, 1), (1, 0, 0)))
    C = coude([(xd, yh, -80.15), (xd, yh, -91.32), (x, -12.9, a), (x, -20.6, a)], [2.0, .9], 15); L = longueur(np.array(C)); p = p + balaye(C, np.interp(L, [8.5, 13.5], [.345, .30]), 12, FLEX, lg=8.0) + _bride(v_(xd, yh, -84.6), .345, d, -1)
    M = repere((x, -14.20, a), (0, -1, 0), (.55, 0, -.6)); p = p + revolution([(-.22, .17), (-.22, .28), (-.18, .35), (.18, .35), (.22, .28), (.22, .17)], 12, CAOUT, ferme=True).T(M) + revolution([(-.11, .32), (-.11, .38), (.11, .38), (.11, .32)], 12, "inox", ferme=True).T(M) + boite((.33, .86), (-.03, .03), (-.11, .11), "inox").T(M)
    p = p + six_pans(.25, .15, fin=VISS).T(repere(tuple((M @ v_(.70, .01, 0, 1))[:3]), tuple(M[:3, 1])))
    p = p + V([(-21.90, 0), (-21.88, .42), (-21.74, .58), (-21.50, .74), (-21.18, .80), (-20.86, .76), (-20.58, .63), (-20.40, .44), (-20.34, .30), (-20.34, 0)], 18, "mastic_creme", aa=-91.50)
    p = p + V([(-23.02, 0), (-23.02, .40), (-22.96, .45), (-22.66, .45), (-22.60, .41), (-22.46, .41), (-22.40, .45), (-21.95, .45), (-21.80, .40), (-21.80, 0)], 16, CAOUT)
    # bas du tuyau : il se deporte pour passer derriere le bout de la corniere de charniere, et sort par une petite platine
    p = p + balaye(coude([(-6.95, -22.9, -91.52), (-6.98, -23.35, -91.54), (-7.19, -23.95, -91.665), (-7.19, -25.02, -91.665)], .8, 24), .235, 10, FLEX)
    return p + bloc(rect(.62, .72, .10, -7.05, -91.56), 0, .06, .015, "alu_brut").T(repere((0, sol(7.05, -91.56, .095), 0), (0, 1, 0), (1, 0, 0)) @ np.diag([1, -1, 1, 1.0]))


def tuyau_gauche():
    """Tuyau de gauche, dans l'angle du plafond : tube gris et manchon noir [V] ; bouts et colliers [E]. Il entre a l'arriere dans le pan coupe par un passe-fils ovale."""
    x, r, d = 6.62, .43, .58; yh = y_plaf(-84) - d; m = norme((0, -.746, .666)); q = v_(x, PLAFOND[6][1], PLAFOND[6][0]); u = norme((0, .10, -1)); o = v_(x, yh, -88.0); c = o + u * (((q - o) @ m) / (u @ m)); e = 1 / abs(u @ m)
    p = anneaux([rond((x, yh, a), (0, 0, -1), r, 14) for a in (-77.2, -82.5)] + [rond(o, (0, .05, -1), r, 14), rond(c - m * .05, -m, (r, r * e), 14)], GRIS, lg=8.0)
    p = p + anneaux([rond(c + m * h, m, (r + g, r * e + g), 14) for h, g in ((-.04, .17), (.03, .17), (.09, .11), (.10, .02))], CAOUT) + _bride(v_(x, yh, -80.9), r, d, 1) + _bride(v_(x, yh, -86.0), r, d, 1)
    p = p + balaye(coude([(x, yh, -77.7), (x, yh, -77.25), (x, -10.66, -75.75), (x, -10.66, -74.96)], [.8, .5], 24), .41, 14, GRIS) + _passe_fil(x, -10.66, .41)
    C = coude([(x, yh, -77.6), (x, yh, -77.25), (x, -10.45, -75.95)], .8, 24); R = np.full(len(C), .52); R[0] = R[-1] = .47; return p + balaye(C, R, 14, CAOUT)


'''+s[j:]
r("# ================================================================== tuyaux, tige, fil\n","",0) if "# ================================================================== tuyaux, tige, fil\n" not in s else r("# ================================================================== tuyaux, tige, fil\n","")
i=s.index('        d(coin_arriere(), "PUITS_TUYAU_COIN"'); j=s.index('        d(tige_rotule(), "PUITS_TIGE_ROTULE"')
s=s[:i]+'''        d(tuyau_droit(), "PUITS_TUYAU_D", "Tuyau de droite : tube gris, raccord, puis flexible noir qui descend dans le coin arrière avec son bossage crème et son manchon", "[V] haut ; [P] bas ; continuité et colliers [E]", (-9, 6, -6), 40, densite=1.0),
        d(tuyau_gauche(), "PUITS_TUYAU_G", "Tuyau de gauche, dans l'angle du plafond : tube gris et manchon noir", "[V] ; bouts et colliers [E]", (9, 8, -3), densite=1.0),
'''+s[j:]
r("P.append(vis_croix(r, .03, n=8).T(sur_peau","P.append(vis_croix(r, .03).T(sur_peau")
s=s.replace(", .03, VISS, 8)",", .03, VISS)")
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
