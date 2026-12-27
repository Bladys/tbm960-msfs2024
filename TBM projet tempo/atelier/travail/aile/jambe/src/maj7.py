# budget : facettes et rangs des petites pieces ; sommets seuls ; bords ouverts declares
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('''    """nombre de facettes limite selon le plus grand rayon : 12 a .12 in, 18 a .5 in, 29 a 2 in"""
    return _rev(profil, min(n, int(6.5 + 16 * math.sqrt(max(abs(q[1]) for q in profil)))), fin, **k)''','''    """nombre de facettes limite selon le plus grand rayon : 10 a .12 in, 14 a .5 in, 19 a 1.1 in, 24 a 2 in"""
    return _rev(profil, min(n, int(5.5 + 13.5 * math.sqrt(max(abs(q[1]) for q in profil)))), fin, **k)''')
# bagues : trois rangs, chanfrein seulement sur les epaisses
r('''    return revolution([(-l / 2, r * .96), (-l / 2, r + ep - ch), (-l / 2 + ch, r + ep), (l / 2 - ch, r + ep), (l / 2, r + ep - ch), (l / 2, r * .96)], n, fin).T(repere(p, t))''','''    c = [(-l / 2, r + ep - ch), (-l / 2 + ch, r + ep), (l / 2 - ch, r + ep), (l / 2, r + ep - ch)] if ch > .015 else [(-l / 2, r + ep), (l / 2, r + ep)]
    return revolution([(-l / 2, r * .94)] + c + [(l / 2, r * .94)], n, fin).T(repere(p, t))''')
r('''    for k in range(n):
        a = 360 * k / n; C = [polaire(r, a - 19), polaire(plat * .47, a - 21), polaire(plat * .47, a), polaire(plat * .47, a + 21), polaire(r, a + 19), polaire(r, a)]; q = q + bloc(C, h - e - .02, h, .02, fin)''','''    for k in range(n):
        a = 360 * k / n; q = q + bloc([polaire(r, a - 19), polaire(plat * .47, a - 21), polaire(plat * .47, a + 21), polaire(r, a + 19)], h - e - .02, h, 0, fin)''')
r("d / 2, 5, fin, bouts=True)","d / 2, 4, fin, bouts=True)")
# tourillons
r('''q = revolution([(-1.9, 0), (-1.9, .80 * a), (-.10, .80 * a), (-.10, .98), (.05, .98), (.08, .95), (.08, a + .10), (.14, a + .04), (.18, a), (e - .10, a), (e, a - .10), (e, .22), (e - .30, .22), (e - .30, 0)], 28, "acier_usine").T(M1)''','''q = revolution([(-.10, 0), (-.10, .98), (.05, .98), (.08, .95), (.08, a + .10), (.18, a), (e - .10, a), (e, a - .10), (e, .22), (e - .30, .22), (e - .30, 0)], 28, "acier_usine").T(M1)''')
r('''(-.10, .74), (.03, .74), (.06, .71), (.46, b + .05), (.52, b), (g - .10, b), (g, b - .10), (g, .26), (g - .35, .26), (g - .35, 0)]''','''(-.10, .74), (.03, .74), (.06, .71), (.52, b), (g - .10, b), (g, b - .10), (g, .26), (g - .35, .26), (g - .35, 0)]''')
r('''revolution([(0, .30), (0, .72), (.05, .72), (.07, .70), (.07, .30)], 24, "inox", ferme=True)''','''revolution([(0, .30), (0, .72), (.07, .72), (.07, .30)], 24, "inox", ferme=True)''')
# axes de compas, bagues des pieds
r('''rx([(-2.30, .275), (-2.30, .37), (-2.28, .39), (2.31, .39), (2.31, .20), (-1.55, .20), (-1.55, .275)], y, z, 24, "acier_usine", ferme=True) + rx([(-1.62, 0), (-1.62, .30), (-1.58, .30), (-1.58, 0)], y, z, 12, "acier_sombre")''','''rx([(-1.62, 0), (-1.62, .275), (-2.30, .275), (-2.30, .37), (-2.28, .39), (2.31, .39), (2.31, 0)][::-1], y, z, 24, "acier_usine")''')
r('''q = q + rx([(s * 1.215, .42), (s * 1.215, .665), (s * 1.24, .665), (s * 1.24, .42)][::s], y, z, 32, "noir_satin", ferme=True)''','''q = q + rx([(s * 1.215, .42), (s * 1.215, .665), (s * 1.24, .665), (s * 1.24, .42)][::s], y, z, 16, "noir_satin", ferme=True)''')
r('''revolution([(1.27, .40), (1.27, .468), (2.17, .468), (2.17, .565), (2.215, .58), (2.245, .58), (2.255, .565), (2.255, .40)], 28, "acier_sombre", ferme=True)''','''revolution([(2.13, .41), (2.13, .565), (2.20, .58), (2.245, .58), (2.255, .565), (2.255, .41)], 28, "acier_sombre", ferme=True)''')
r('''revolution([(0, 0), (0, .145), (.10, .145), (.125, .12), (.125, .06), (.07, .06), (.07, 0)], 12, "bronze").T(M @''','''revolution([(0, 0), (0, .145), (.125, .13), (.125, .06), (.07, .06), (.07, 0)], 10, "bronze").T(M @''')
r('''balaye(souple(f, .55), .03, 5, "gaine_noire").T(MCH) + bloc(rect(.24, .20, .06), -.05, .03, .008, "inox")''','''balaye(souple(f, .7), .03, 4, "gaine_noire").T(MCH) + bloc(rect(.24, .20), -.05, .03, 0, "inox")''')
# conduits
r("k = int(L_[-1] / .13); d = np.linspace(0, L_[-1], k + 1);","k = int(L_[-1] / .15); d = np.linspace(0, L_[-1], k + 1);")
r('balaye(allege(Q[:i + 1], 9), .235, 8, "tuyau_annele")','balaye(allege(Q[:i + 1], 9), .235, 7, "tuyau_annele")')
r('return balaye(souple(C2, .55), .175, 8, "gaine_noire")','return balaye(allege(souple(C2, .3), 11), .175, 8, "gaine_noire")')
r('bloc(rect(.72, .74, .07), -.27, .24, .03, "nylon_bleu", bas=.03)','bloc(rect(.72, .74, .07, n=2) if False else rect(.72, .74, .07), -.27, .24, .03, "nylon_bleu")')
# flexibles
r('return balaye(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), .245, 12, "flexible_noir", bouts=True, lg=8.0)','return balaye(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), .245, 10, "flexible_noir", bouts=True, lg=8.0)')
r('q = balaye(Q[L_ < L_[-1] - .95], .225, 12, "flexible_noir", lg=8.0)','q = balaye(allege(Q[L_ < L_[-1] - .95], 6, 3.0), .225, 10, "flexible_noir", lg=8.0)')
r('A = souple(tv([(2.02, YH, 12.40)','A = _al(tv([(2.02, YH, 12.40)'); r('(1.50, YH, 3.02)]), .6); B = souple(tv([(2.96, -.44, 1.05)','(1.50, YH, 3.02)])); B = _al(tv([(2.96, -.44, 1.05)'); r('(2.74, -.44, -1.35)]), .5); q = balaye(A, .17, 10, "flexible_noir", bouts=True) + balaye(B, .17, 10, "flexible_noir", bouts=True)','(2.74, -.44, -1.35)])); q = balaye(A, .17, 9, "flexible_noir") + balaye(B, .17, 9, "flexible_noir")')
r('YH = -.80 ','def _al(P_, a=9): return allege(souple(P_, .3), a, 3.5)                                    # trajet lisse, points seulement dans les coudes\n\n\nYH = -.80 ')
# faisceau, ligatures
i=s.index('    q = balaye(souple(tv([(2.86, 0, 13.74)'); j=s.index('    h = [((.925 if',i)
s=s[:i]+'''    g = "gaine_noire"; q = balaye(_al(tv([(2.86, 0, 13.74), (3.08, .02, 13.62), (3.10, .06, 13.20), (2.60, .14, 12.3), (1.95, .20, 11.4), (1.42, .24, 10.4), (1.22, .24, 9.4)]), 14), .125, 7, g) + balaye(_al(tv([(1.56, 0, 4.05), (1.54, .06, 4.7), (1.36, .22, 5.6), (1.20, .30, 6.8), (1.20, .26, 7.6)]), 12), .125, 7, g)
    q = q + balaye(_al(tv([(1.24, .20, 9.6), (1.27, .22, 8.2), (1.22, .24, 7.0), (1.40, .34, 5.8), (1.72, .46, 4.8), (2.06, .52, 4.0), (2.42, .42, 3.0), (2.62, .22, 2.0), (2.78, .10, 1.0), (3.05, .06, .20)])), .22, 9, g)
    q = q + revolution([(0, 0), (0, .265), (.17, .25), (.17, .295), (.52, .295), (.55, .24), (.95, .21), (1.15, .19), (1.45, .13), (1.45, 0)], 12, None, fins=["soute_kaki"] * 6 + [g] * 3, seuil=30).T(xv(1.12, .82, 8.35, UZ)) + revolution([(-.36, 0), (-.36, .20), (-.30, .235), (.02, .235), (.02, 0)], 12, "manchon_rouge").T(xv(1.12, .82, 8.35, UZ))
    q = q + balaye(_al(tv([(1.12, .82, 9.75), (1.16, .74, 10.3), (1.38, .42, 10.9)]), 14), .11, 7, g) + balaye(_al(tv([(1.12, .82, 8.02), (1.16, .70, 7.4), (1.22, .40, 6.8)]), 14), .11, 7, g)
'''+s[j:]
r("z, a in ((4.2 + 8.2 * k / 34, math.radians(200 + 360 * 2.3 * k / 34)) for k in range(35))]","z, a in ((4.2 + 8.2 * k / 32, math.radians(200 + 360 * 2.3 * k / 32)) for k in range(33))]")
r('balaye(np.array(tv(h)), .040, 5, "plastique_blanc")','balaye(np.array(tv(h)), .042, 4, "plastique_blanc")')
r('def p_verin_ligatures():','''def lien(p, d, r, tete, fin="plastique_blanc", l=.16, ep=.035):
    """collier de serrage en nylon : ruban et tete"""
    return (revolution([(-l / 2, r * .97), (-l / 2, r + ep), (l / 2, r + ep), (l / 2, r * .97)], 16, fin) + boite((r - .01, r + .15), (-.12, .12), (-l * .72, l * .72), fin)).T(repere(p, d, tete))


def p_verin_ligatures():''')
r('q = q + ligature((0, 0, 0), (0, 0, 1), r, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0), "plastique_blanc", .16, .035)','q = q + lien((0, 0, 0), (0, 0, 1), r, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0))')
r('q = q + ligature(T_(a), norme(T_(b) - T_(a)), .225, (.2, 1, .3), "plastique_blanc", .15, .03)','q = q + lien(T_(a), norme(T_(b) - T_(a)), .225, (.2, 1, .3), l=.15, ep=.03)')
# contacts
r('q = q + revolution([(0, 0), (0, .125), (.10, .125), (.125, .10), (.125, .05), (.07, .05), (.07, 0)], 12, "bronze").T(xv(1.35','q = q + revolution([(0, 0), (0, .125), (.10, .125), (.125, .10), (.125, 0)], 10, "bronze").T(xv(1.35')
r('for a, c in rect(l + .02, 1.06, .10)], 1.235, 1.37, .025, b)','for a, c in rect(l + .02, 1.06, .10, n=2)], 1.235, 1.37, .025, b)') if 'def rect(' and False else None
# piston, essieu, bouchons, rotules
i=s.index('    return rh([(9.94, 0), (9.94, 1.40)'); j=s.index('\n',i); s=s[:i]+'    return rh([(9.97, 0), (9.97, 1.82), (10.02, 1.88), (11.16, 1.88), (11.18, 1.83), (11.28, 1.83), (11.30, 1.88), (11.42, 1.88), (11.48, 1.82), (11.48, 1.20), (10.60, 1.14), (10.60, 0)], 24, "train_blanc")'+s[j:]
r("filet = [(x, y) for k in range(6) for x, y in ((-1.86 - .085 * k, r - .01), (-1.90 - .085 * k, r - .055))]","filet = [(x, y) for k in range(3) for x, y in ((-1.86 - .10 * k, r - .01), (-1.91 - .10 * k, r - .055))]")
r("revolution([(1.06, 0), (1.06, .21), (1.215, .21), (1.235, .17), (1.30, .17), (1.33, .13), (1.33, .07), (1.27, .07), (1.27, 0)], 14, \"noir_satin\")","revolution([(1.06, 0), (1.06, .21), (1.215, .21), (1.235, .17), (1.30, .17), (1.33, .13), (1.33, 0)], 12, \"noir_satin\")")
r("(-demi - .010, R * .80), (-demi - .010, R - .03), (-demi + .02, R + .02), (demi - .02, R + .02), (demi + .010, R - .03), (demi + .010, R * .80), (demi - .06, R * .77), (-demi + .06, R * .77)], 32,","(-demi - .010, R * .79), (-demi - .010, R - .03), (-demi + .02, R + .02), (demi - .02, R + .02), (demi + .010, R - .03), (demi + .010, R * .79)], 32,")
r("np.linspace(-demi - .02, demi + .02, 7)]; return","np.linspace(-demi - .02, demi + .02, 5)]; return")
# liste : sommets seuls retires, bords ouverts au dedans des tuyaux
r('def a(nom, p, g, lib, ref, ecl, T=None, **k): L_.append(dict(p=p if hasattr(p, "data") else p.T(MJ if T is None else T),','def a(nom, p, g, lib, ref, ecl, T=None, **k): L_.append(dict(p=p if hasattr(p, "data") else propre(p).T(MJ if T is None else T),')
for n in ("COLLIERS_FUT","COLLIER_FLEXIBLE","BAGUES_FLEXIBLE","VERIN_VALVE","VERIN_FLEXIBLES","VERIN_FAISCEAU","VERIN_LIGATURES"):
    i=s.index('    a("%s",'%n); j=s.index('\n',i); assert s[j-1]==')'; s=s[:j-1]+', ouvert=1)'+s[j:]
r("    L_ = []; I = np.eye(4)\n","    L_ = []; I = np.eye(4)      # ouvert=1 : bagues et raccords enfiles sur un tuyau, leurs bords sont noyes dedans\n")
r('bloc(rect(.72, .74, .07, n=2) if False else rect(.72, .74, .07), -.27,','bloc(rect(.72, .74, .07), -.27,')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
