import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
# 1. flasque du guignol : le code etait avale par le commentaire
r("[(30.5, 13), (31, 20), (24, 28.5)];      # flasque en os [C] ; sa rotule basse n'existe que si l'axe est assez haut au-dessus de la peau p = p + feraille(", "[(30.5, 13), (31, 20), (24, 28.5)]      # flasque en os [C] ; sa rotule basse n'existe que si l'axe est assez haut au-dessus de la peau\n    p = p + feraille(")
# 2. carter : section en cuvette a fond plat, 62 x 30 mm a la bouche (N2PD)
r("w=55 * MM, h=25 * MM)", "w=62 * MM, h=30 * MM)")
r("def goutte(x0, a0, a1, w, h, ep=.055, n=9, k=9):\n    \"\"\"coque en goutte posee sous la peau, ouverte derriere ; l'interieur est noir\"\"\"\n    S = []", "CUVETTE = [(1.0, -.06), (.955, .32), (.80, .82), (.56, 1.0)]      # demi-section de la bouche : flancs inclines, fond plat de 35 mm [M] N2PD\ndef goutte(x0, a0, a1, w, h, ep=.055, n=9):\n    \"\"\"coque en goutte posee sous la peau, ouverte derriere ; l'interieur est noir\"\"\"\n    S = []; C = CUVETTE + [(-u, v) for u, v in CUVETTE[::-1]]; k = len(C)")
r("q = np.radians(lin(-4, 184, k)); av = V3(0, 0, .19 * t ** 6); s = lambda W, H: [o + xd * W * math.copysign(abs(math.cos(z)) ** .72, math.cos(z)) + nr * H * math.copysign(abs(math.sin(z)) ** .85, math.sin(z)) + av * (1 - max(math.sin(z), 0.0) ** 1.5) for z in q]", "av = V3(0, 0, .19 * t ** 6); s = lambda W, H: [o + xd * W * u + nr * H * v + av * (1 - max(v, 0.0) ** 1.5) for u, v in C]")
r("[(-202.2, -177.20, .18), (-204.1, -177.16, .18)]", "[(-202.02, -177.20, .18), (-204.18, -177.16, .18)]")
# 3. guignol du compensateur : presque rien derriere, on voit deux parois et non une arche
r("[2.0, 4.0, 7.0, 17.5, 21.8, 23.6, 7.5]", "[2.0, 4.0, 7.0, 17.5, 21.8, 23.6, 3.6]")
# 4. fut de la charniere piano : sombre, la ligne se lit comme un trait fin
r("r = .050 if k % 2 == 0 else .042", "r = .046 if k % 2 == 0 else .038"); r('p = revolution(pr + [(l, 0)], 8, "alu_brut", seuil=80)', 'p = revolution(pr + [(l, 0)], 8, "acier_sombre", seuil=80)')
# 5. caisson : fond ferme a l'arriere devant la ferrure, creneau au droit de la nervure
r(''': p = p + coulee(bande_sp(X, [B(d) for d in D]), INT, [0, 1, 1, 1, 0, 2], dec=1600)
''', ''': p = p + coulee(bande_sp(X, [B(d) for d in D]), INT, [0, 1, 1, 1, 0, 2], dec=1600)
    p = p + coulee(bande_sp([xf - d1 - .27, xf + d1 + .27], [[(74.4, 1.2), (74.4, 12.9), (76.1, 12.9), (77.7, 11.5), (78.3, 1.2)]] * 2), INT, dec=1900)      # la paroi arriere du caisson passe sans coupure derriere la ferrure [M] N2PD
''')
r("([xf + d1, xf + d1 + .26, 168, 174, 180, 186, 191, x1 - .02], [6, 13, 13, 13, 13, 13, 13, 13])", "([xf + d1, xf + d1 + .26, xc - 1.02, xc - 1.0, xc + 1.0, xc + 1.02, 180, 187, x1 - .02], [6, 13, 13, 4, 4, 13, 13, 13, 13])")
r("EC = (0, 9, -4)\n    X = [x0,", "EC = (0, 9, -4); xc = G.X_CLOISON_SPOILER\n    X = [x0,")
# 6. charniere simple : ferrure en omega (deux ames rapprochees, deux semelles en oreilles)
r("for a, b in ((-24.0, -14.8), (14.8, 24.0)): p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, BLANC, .03)\n    p = p + feraille(MA, [(40, 1.0), (60, 1.0), (60, 7), (40, 7)], -15.5, 15.5, BLANC);", '''for a, b in ((-11.8, -7.3), (7.3, 11.8)): p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, BLANC, .02)
    oreille = lambda b: [(32.2, 9.6), (33.4, b + 1.4), (35.6, b), (39.5, b + 2.0), (56, 7.0), (56, 9.6)]      # semelle dont la pointe pend sous le bord avant de la plaque [M] N2PD
    for s in (1, -1): p = p + coulee([[(x * MM, y * MM, s * z * MM) for x, y in oreille(b)][::s] for z, b in ((11.4, 6.6), (17.5, 3.0), (24.0, 6.8))], BLANC).T(MA)
    p = p + feraille(MA, [(44, .5), (60, .5), (60, 7), (44, 7)], -7.6, 7.6, BLANC);''')
r('libelle="Charnière simple du spoiler : deux griffes en col de cygne", ref="[M] N2PD ; [E] col de cygne"', 'libelle="Charnière simple du spoiler : ferrure en oméga à deux âmes en col de cygne", ref="[M] N2PD ; [E] col de cygne"')
r("q(MA, 6.4, -24.0, 24.0)", "q(MA, 6.4, -11.8, 11.8)"); r("((G.X_SPOILER_COMMANDE, 9.3), (G.X_SPOILER_APPUI, 13.4))", "((G.X_SPOILER_COMMANDE, 9.3), (G.X_SPOILER_APPUI, 6.8))")
# 7. panneau du fond : bord avant releve derriere la levre, ouvertures serrees autour des ferrures
r("((149.2, 157.7), (160.95, 171.75), (172.05, 184.95), (187.45, 195.3))", "((149.2, 157.7), (160.65, 171.75), (172.05, 185.62), (186.78, 195.3))")
r("np.stack([np.full(10, x), y + np.array(Hm) - .036, a], 1)[::-1]]))", "np.stack([np.full(10, x), y + np.array(Hm) - .036, a + np.array([.036] + [0] * 9)], 1)[::-1], [(x, float(y_haut(x, AV(x))) - .37, a[0] + .036), (x, float(y_haut(x, AV(x))) - .37, a[0])]]))      # bord avant releve : il ferme le jour sous la levre, le fond du logement se voit gris et non noir [M] N2PD")
open(f, "w", encoding="utf-8").write(s)
