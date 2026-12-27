import re
p = "refonte/tuyaux/essais/neuf3.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
# collier a vis : version complete pres de l'oeil, version simple ailleurs
i = s.index("def _collier_vis("); j = s.index("def _silicone("); s = s[:i] + '''def _collier_vis(p, d, r, l=.34, tete=(0, 1, 0), fin="inox_poli", n=20, pres=True):
    """Collier a vis tangente FERME : bande, bout libre couche dessus, boitier, vis a tete six pans ; pres=False : sans le bout libre ni le corps de la vis, pour ce que l'on ne voit que de loin."""
    b = l / 2; q = _anneau([(-b, r - .03), (-b, r + .035), (b, r + .035), (b, r - .03)], n, fin) + boite((r - .01, r + .19), (-.23, .19), (-b * 1.08, b * 1.08), fin, .03 if pres else 0)
    if pres:
        A = [math.radians(a) for a in np.linspace(12, 78, 5)]; q = q + extrusion([((r + .062) * math.cos(a), (r + .062) * math.sin(a)) for a in A] + [((r + .022) * math.cos(a), (r + .022) * math.sin(a)) for a in A[::-1]], -b * .84, b * .84, [], fin)
    return (q + (six_pans(.26, .15, fin="acier_usine", z0=.18) + (tige(-.30, .20, .075, 7, "acier_usine", 0) if pres else Piece())).T(repere((r + .115, 0, 0), (0, 1, 0)))).T(repere(p, d, tete))


''' + s[j:]
# grande gaine rouge : 26 cotes pres de l'oeil, 16 dessous ; colliers avec les autres colliers
r("R, 28, plis=(80, 999), coupe=(V(14.72, -.95, 41.75), 18))", "R, 26, plis=(80, 999), coupe=(V(14.72, -.95, 41.75), 16))")
r("    r_ = r_ + _collier_vis(*at(L - .62), R, .30, (-1, .3, 0))", "    n_ = n_ + _collier_vis(*at(L - .62), R, .30, (-1, .3, 0))")
r('.125 if k > .5 else .105, .05) + _collier_vis(*at(d), R + (.125 if k > .5 else .105), .30, (.8, .2, -.5))', '.125 if k > .5 else .105, .05); n_ = n_ + _collier_vis(*at(d), R + (.125 if k > .5 else .105), .30, (.8, .2, -.5))')
r("r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), R) + _collier_vis(*at(.42), R, .30, (0, 1, .4))", "r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), R); n_ = n_ + _collier_vis(*at(.42), R, .30, (0, 1, .4), n=16, pres=False)")
# gaines annelees : colliers a part
r('_embase(V(15.63, -4.25, 26.95), (0, 1, .35), .90, "alu_brut") + _collier_vis(*au_long(X, .42), .96, .32, (1, .2, .4))', '_embase(V(15.63, -4.25, 26.95), (0, 1, .35), .90, "alu_brut"); n_ = n_ + _collier_vis(*au_long(X, .42), .96, .32, (1, .2, .4), pres=False)')
r('26, "gaine_noire", ang=10) + _collier_vis(*au_long(X, a_ - .35), .93, .32, (.8, .5, 0))', '26, "gaine_noire", ang=10); n_ = n_ + _collier_vis(*au_long(X, a_ - .35), .93, .32, (.8, .5, 0))')
r('_embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .82, "alu_brut") + _collier_vis(*au_long(X, lb - .30), .86, .30, (.9, .5, 0))', '_embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .82, "alu_brut"); n_ = n_ + _collier_vis(*au_long(X, lb - .30), .86, .30, (.9, .5, 0))')
r('.30, "alu_brut") + _collier_vis(*au_long(X, .45), .335, .26, (1, .3, 0)) + _collier_vis(*au_long(X, lc - .30), .60, .30, (-.4, 1, 0))', '.30, "alu_brut"); n_ = n_ + _collier_vis(*au_long(X, .45), .335, .26, (1, .3, 0), n=14, pres=False) + _collier_vis(*au_long(X, lc - .30), .60, .30, (-.4, 1, 0), n=16, pres=False)')
# dessus, dessous
r('(-.0, .44), (-.0, .36)], 24, "manchon_rose", 9, 3.2, relief=', '(-.0, .44), (-.0, .36)], 22, "manchon_rose", 11, 4.0, relief=')
r('.45, "silicone_orange", 24, .150, .012) + _collier_vis(*au_long(P, dd[0]), .60, .34, (.6, .7, 0))', '.45, "silicone_orange", 22, .150, .012); n_ = n_ + _collier_vis(*au_long(P, dd[0]), .60, .34, (.6, .7, 0), n=18, pres=False)')
r('''            r_ = r_ + _manche(P, d - .19, d + .19, .588, "cable_blanc", 22, .045, .008) + somme([_manche(P, d + e - .014, d + e + .014, .610, "interieur_noir", 22, .027, .004) for e in (-.10, 0, .10)])
''', '''            c, k = "cable_blanc", "interieur_noir"; r_ = r_ + _anneau([(-.19, .58), (-.19, .635), (-.115, .635), (-.085, .635), (-.015, .635), (.015, .635), (.085, .635), (.115, .635), (.19, .635), (.19, .58)], 16, c, 50, [c, c, k, c, k, c, k, c, c, c]).T(repere(*au_long(P, d)))
''')
r('(-.0, .44), (-.0, .30)], 20, "alu_coule", 10)', '(-.0, .44), (-.0, .30)], 18, "alu_coule", 14)')
r('V(-4.0, -7.75, 62.4)], .46, 20); r_ = r_ + q + _collier_vis(*au_long(P, float(longueur(P)[-1]) - .35), .46, .30, (-.7, .7, 0))', 'V(-4.0, -7.75, 62.4)], .46, 18, ang=14); r_ = r_ + q; n_ = n_ + _collier_vis(*au_long(P, float(longueur(P)[-1]) - .35), .46, .30, (-.7, .7, 0), n=16, pres=False)')
r("V(12.35, -16.95, 53.7), u1], .52, 22, plis=(0, 99))", "V(12.35, -16.95, 53.7), u1], .52, 18, ang=13)"); r("V(12.35, -16.95, 52.0), u2], .52, 22, plis=(0, 99))", "V(12.35, -16.95, 52.0), u2], .52, 18, ang=13)")
r("for d in (.42, l_ - .42): r_ = r_ + _collier_vis(*au_long(P, d), .52, .32, (.8, .5, .2))", "for d in (.42, l_ - .42): n_ = n_ + _collier_vis(*au_long(P, d), .52, .32, (.8, .5, .2), n=16, pres=False)")
open(p, "w", encoding="utf-8", newline="\n").write(s)
