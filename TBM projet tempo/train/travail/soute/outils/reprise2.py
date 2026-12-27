p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def bloc_(debut,fin,neuf):
    global s
    i=s.index(debut); j=s.index(fin,i+1); s=s[:i]+neuf+s[j:]
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:90]))
    s=s.replace(a,b)
r('OUV_G = [(4.52, -14.30), (4.52, -22.58), (6.64, -22.58), (6.64, None)]  ','OUV_G = [(4.52, -14.30), (4.52, -22.58), (6.64, -22.58), (6.64, -23.55), (6.84, -23.55), (6.84, None)]  ')
r('OUV_D = [(-6.64, None), (-6.64, -22.58), ','OUV_D = [(-6.84, None), (-6.84, -23.55), (-6.64, -23.55), (-6.64, -22.58), ')
r('le cran de droite est releve de 0,28 : le corps du verin rentre y passe','le cran de droite est releve de 0,28 : le corps du verin rentre y passe ; en bas, passage des cornieres de charniere')
r(' @ rot("Z", 180) @ rot("X", 0)))',' @ rot("Z", 180)))')
r('; r = -G_A + A_PAN + 3.28 - 1.8 + 1.8; r = 1.45','; r = 1.45')
r('P = souple([(6.72, -16.55, -73.55), (6.50, -17.28, -72.6),','P = souple([(6.95, -16.40, -74.07), (6.78, -16.80, -73.45), (6.50, -17.28, -72.6),')
r('(1.95, -16.62, a - .16), (2.02, -16.45, a - .20)]','(1.95, -16.72, a - .14), (2.00, -16.60, a - .18)]')
r('''        if not -15.75 < y < -13.35: P.append(m.T(MPD @ tra(-A_LACE, y, .045)))                                   # interrompu sous la platine des deux raccords du module verin
''','''        if not -18.75 < y < -13.25: P.append(m.T(MPD @ tra(-A_LACE, y, .045)))                                   # interrompu par la platine des raccords du verin [E]
''')
r('''    for k in range(int(12.3 / pas)): P.append(m.T(MPL @ tra(-A_LACE, 6.05 - pas * k, .045)))
    return somme(P)
''','''    for k in range(int(12.3 / pas)): P.append(m.T(MPL @ tra(-A_LACE, 6.05 - pas * k, .045)))
    pl = bloc(rect(1.80, 5.30, .22, 86.84, -16.05), -.03, .075, .025, KAKI); q = vis_croix(.14, .03, VISS); return somme(P) + (pl + somme([q.T(tra(86.84 + u, -16.05 + w, .075) @ rot("Z", 40 * u + 30 * w)) for u in (-.68, .68) for w in (-2.4, 2.4)])).T(MPD)
''')
# ---- passe-cloison
bloc_("def passe_cloison():","def _bute(p):",'''def _ovale(r, n=32):
    """Contour allonge vers la droite de l'avion : il contient les positions du tube a ressort d'un braquage a l'autre (x -4,37 a -5,09)."""
    return [((-4.42 if math.cos(t) > 1e-9 else -5.05) + r * math.cos(t), var(-23.0) + r * math.sin(t)) for t in (2 * math.pi * (i + .5) / n for i in range(n))]


def passe_cloison():
    """Passe-cloison de caoutchouc a deux levres [P] ; allonge et a fond rentre, pour que le tube s'y deplace au braquage sans couper les levres [E]."""
    P = [(-.045, 1.00), (.10, 1.00), (.135, .965), (.15, .915), (.225, .895), (.235, .845), (.165, .82), (.215, .795), (.225, .745), (.19, .725), (-.02, .725), (-.05, .70)]
    p = anneaux([[(x, y, z) for x, y in _ovale(r)] for z, r in P], CAOUT).T(MAR)
    for x, y in ((-6.35, -23.72), (-3.02, -23.72)): p = p + boulon(.34, .17, rond=1.3).T(MAR @ tra(x, var(y), .055))
    for x, y in ((-6.25, -20.6), (-4.15, -20.55), (-6.25, -25.05), (-2.6, -24.95), (.9, -24.95), (4.4, -24.95), (-3.05, -21.9)): p = p + vis_croix(.15, .03, VISS).T(MAR @ tra(x, var(y), .055) @ rot("Z", 31 * x))
    return p


''')
r('PASSE = [(-4.40, -23.0, 1.0), (-4.95, -23.0, .90)]  # membrane du passe-cloison : couvre aussi le deplacement lateral du tube au braquage (jusqu\'a x -5,09)','PASSE = [(-4.42, -23.0, 1.0), (-5.05, -23.0, 1.0)]  # contour du passe-cloison')
bloc_("def coin_arriere():","# ================================================================== tuyaux, tige, fil",'''def coin_arriere():
    """Tuyau noir vertical du coin arriere droit : raccord rond en haut, collier, bossage creme, manchon noir, sortie basse [P] [V]."""
    x, a = -6.98, -91.56; O = MAR @ tra(-6.72, var(-10.98), .10); V = lambda pr, n, f, xx=-6.95, aa=-91.52: _bute(revolution(pr, n, f, seuil=50).T(repere((xx, 0, aa), (0, 1, 0), (1, 0, 0))))
    p = revolution([(-.05, 0), (-.05, .58), (.06, .60), (.10, .56), (.10, .46), (.36, .45), (.40, .41), (.40, 0)], 18, "gris_boitier").T(O) + six_pans(.56, .24, fin="gris_boitier").T(O @ tra(0, 0, .37))
    p = p + tuyau([(-6.72, -10.98, -91.35), (-6.72, -10.98, -91.02), (x, -11.9, -91.30), (x, -12.9, a), (x, -20.6, a)], .20, .30, 10, FLEX)
    M = repere((x, -14.80, a), (0, -1, 0), (.55, 0, -.6)); p = p + revolution([(-.22, .17), (-.22, .28), (-.18, .30), (.18, .30), (.22, .28), (.22, .17)], 12, CAOUT, ferme=True).T(M) + revolution([(-.11, .27), (-.11, .33), (.11, .33), (.11, .27)], 12, "inox", ferme=True).T(M) + boite((.28, .82), (-.03, .03), (-.11, .11), "inox").T(M)
    p = p + six_pans(.25, .15, fin=VISS).T(repere(tuple((M @ v_(.66, .01, 0, 1))[:3]), tuple(M[:3, 1])))
    p = p + V([(-21.90, 0), (-21.88, .42), (-21.74, .58), (-21.50, .74), (-21.18, .80), (-20.86, .76), (-20.58, .63), (-20.40, .44), (-20.34, .30), (-20.34, 0)], 20, "mastic_creme", aa=-91.50)
    p = p + V([(-23.02, 0), (-23.02, .40), (-22.96, .45), (-22.66, .45), (-22.60, .41), (-22.46, .41), (-22.40, .45), (-21.95, .45), (-21.80, .40), (-21.80, 0)], 16, CAOUT)
    # bas du tuyau : il se deporte pour passer derriere le bout de la corniere de charniere, et sort par une petite platine
    p = p + tuyau([(-6.95, -22.9, -91.52), (-7.09, -23.55, -91.58), (-7.13, -24.2, -91.60), (-7.13, -25.02, -91.60)], .19, 1.0, 10, FLEX) + V([(-25.05, 0), (-25.05, .25), (-24.86, .25), (-24.80, .215), (-24.80, 0)], 12, CAOUT, -7.13, -91.60)
    return p + bloc(rect(.62, .72, .10, -7.05, -91.56), 0, .06, .015, "alu_brut").T(repere((0, sol(7.05, -91.56, .095), 0), (0, 1, 0), (1, 0, 0)) @ np.diag([1, -1, 1, 1.0]))


''')
bloc_("def _angle(","def seuil():",'''def _bride(c, r, d, s):
    """Collier d'un tuyau sous le plafond : bande caoutchoutee, patte et vis ; c centre, d distance au plafond, s cote du tuyau."""
    p = revolution([(-.19, r - .02), (-.19, r + .07), (.19, r + .07), (.19, r - .02)], 14, CAOUT, ferme=True) + revolution([(-.10, r + .05), (-.10, r + .10), (.10, r + .10), (.10, r + .05)], 14, "inox", ferme=True); p = p.T(repere(c, (0, 0, 1), (-s, 0, 0)))
    return p + boite((-.27, .27), (-.12, .12), (-.03, .03), "inox").T(repere(c + (-s * (r + .30), d - .115, 0), (0, -1, 0), (1, 0, 0))) + six_pans(.24, .15, fin=VISS).T(repere(c + (-s * (r + .40), d - .14, 0), (0, -1, 0)))


def tuyaux():
    """Tuyaux longitudinaux dans les angles du plafond [V] : a droite flexible noir, raccord brillant puis tube gris ; a gauche tube gris et manchon noir. Colliers et bouts [E]."""
    xd, xg = -6.50, 6.62; d0, d1 = .50, .58; Y = lambda a, d: y_plaf(a) - d
    p = balaye([(xd, Y(-90.2, d0) + .30, -91.20), (xd, Y(-90.2, d0), -90.0), (xd, Y(-85, d0), -85.0), (xd, Y(-81, d0), -80.15)], .345, 12, FLEX)
    p = p + (revolution([(0, 0), (0, .36), (.04, .40), (.30, .40), (.34, .36), (.42, .36), (.42, 0)], 12, "inox") + six_pans(.86, .36, fin="inox", z0=.40) + six_pans(.74, .26, fin="inox", z0=.82) + tige(.70, 1.16, .32, 12, "inox")).T(repere((xd, Y(-80.25, d0), -80.25), (0, 0, 1), (1, 0, 0)))
    p = p + balaye(coude([(xd, Y(-79.4, d0), -79.4), (xd, Y(-77.6, d0), -77.4), (xd, -10.95, -74.93)], 1.2, 24), .30, 12, GRIS)
    p = p + balaye([(xg, Y(-90.2, d1) + .30, -91.20), (xg, Y(-90.2, d1), -90.0), (xg, Y(-85, d1), -84.5), (xg, Y(-77.3, d1), -77.2)], .43, 14, GRIS)
    p = p + balaye(coude([(xg, Y(-77.7, d1), -77.7), (xg, Y(-77.2, d1), -77.15), (xg, -10.88, -74.93)], .8, 24), .41, 14, GRIS)
    m = coude([(xg, Y(-77.4, d1), -77.4), (xg, Y(-77.2, d1), -77.15), (xg, -10.56, -75.47)], .8, 24); r = np.full(len(m), .52); r[0] = r[-1] = .47; p = p + balaye(m, r, 14, CAOUT)
    for x, d, r, a in ((xd, d0, .345, -83.3), (xd, d0, .345, -87.9), (xg, d1, .43, -80.9), (xg, d1, .43, -86.0)): p = p + _bride(v_(x, Y(a, d), a), r, d, np.sign(x))
    # passe-fils : panneau avant et pan coupe arriere
    b = lambda r: revolution([(-.09, r - .02), (-.09, r + .13), (0, r + .17), (.09, r + .13), (.09, r - .02)], 14, CAOUT, ferme=True); n = norme((0, -.75, .66))
    for x, r, y, rr, d in ((xd, .30, -10.62, .345, d0), (xg, .41, -10.66, .43, d1)): p = p + b(r).T(repere((x, y, A_PAN - .02), (0, .30, -1))) + b(rr).T(repere((x, Y(-90.2, d) + .27, -91.08), (0, .55, -1)))
    return p


def tige_rotule():
    """Petite tige noire a rotule, tenue par une equerre sur le panneau avant : direction lue sur la photo officielle, profondeur [E]."""
    a, b = v_(-3.97, -10.90, A_PAN + .10), v_(-.59, -14.87, -71.5); d = norm = norme(b - a); f = "acier_phosphate"; B = repere(a - (0, 0, .02), (0, 0, 1))
    p = balaye([a - d * .02, b - d * .30], .155, 10, f) + tige(-1.35, -.55, .235, 10, f, .03).T(repere(b, d)) + six_pans(.46, .24, fin=f).T(repere(b - d * 1.62, d))
    s = [(.41 * math.sin(math.radians(t)), .41 * math.cos(math.radians(t))) for t in np.linspace(-90, 90, 9)]; s[0] = (s[0][0], 0); s[-1] = (s[-1][0], 0); p = p + revolution(s, 16, f, seuil=60).T(repere(b, d))
    return p + bloc(rect(1.1, 1.1, .2), -.01, .10, .03, f).T(B) + tige(.05, .42, .30, 10, f).T(repere(B[:3, 3], d)) + aux(six_pans(.22, .14, fin=VISS), [(.38, .38), (-.38, .38), (.38, -.38), (-.38, -.38)], .09).T(B)


def fil_paroi():
    """Fil brillant qui sort de la fente de la paroi droite et descend vers le bord de l'ouverture [V], avance avec elle."""
    q = lambda a, y, w: (-XI + w, y, a); P = souple([q(-76.36, -21.2, -.25), q(-76.42, -21.75, .10), q(-76.75, -22.6, .20), q(-77.10, -23.3, .16), q(-77.25, -24.0, .15), q(-77.28, -24.75, .20)], .5); a, t = au_long(P, 1.9)
    return balaye(P, .045, 6, VISS) + revolution([(-.10, .035), (-.10, .09), (.10, .09), (.10, .035)], 8, CAOUT, ferme=True).T(repere(a, t)) + rivet(.10, .06, "acier_nu").T(MPD @ tra(83.4, -18.1, .07))


# ================================================================== seuil avant
''')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
