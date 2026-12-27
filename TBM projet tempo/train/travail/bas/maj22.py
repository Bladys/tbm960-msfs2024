p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:130]); s = s.replace(a, b)
# ---- constantes : ceinture propre a chaque branche, arche lisse
r("EP, WC, AME = .10, .015, .10                      # ceinture de bavure : demi-largeur ; decalage de la ceinture et de l'ame vers l'avant ou le dessous [P] ; demi-epaisseur de l'ame [E]\n",
  """EP, WC, AME = .10, .015, .10                      # ceinture de bavure du compas inferieur : demi-largeur ; decalage de la ceinture et de l'ame vers l'avant [P] ; demi-epaisseur de l'ame [E]
EPH, WCH = .088, .05                              # la meme sur le compas superieur : decalage vers le dessous [P]
ARCHE = [(-1.21, .50), (-1.17, .76), (-1.05, .965), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.067), (1.08, .925), (1.17, .77), (1.21, .50)]      # passage entre les pieds, releve face depliee [P]
""")
r('''PASTILLE = (.25, .56, .312)                       # grandes pastilles du compas inferieur : s et w du dessus, rayon [P]
''', '''PASTILLE = (.25, .56, .312)                       # grandes pastilles du compas inferieur : s et w du dessus, rayon [P]


def arche(ang):
    """Courbe lisse du passage entre les pieds, un sommet tous les ang degres."""
    return [(x, y) for x, y, _ in allege(souple([(x, y, 0.0) for x, y in ARCHE], .04), ang)]
''')
r("def forge(L, oeil, col, gauche, ep, em, wc, plaque, pied=", "def forge(L, oeil, col, gauche, ep, em, wc, dc, plaque, pied=")
r("wc : plan de la ceinture ; plaque :", "wc, dc : plan et demi-largeur de la ceinture ; plaque :")
r("    arche = [(-1.21, .50), (-1.17, .76), (-1.05, .965), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.067), (1.08, .925), (1.17, .77), (1.21, .50)]\n", "")
r("(-X_PIED[0], -.30)] + arche + [(X_PIED[0], -.30)]", "(-X_PIED[0], -.30)] + arche(5) + [(X_PIED[0], -.30)]")
r("RE = [0, 1.3, .40, 0, 0, .7, 0, 0] + [.12] * len(arche) + [0]; ext", "RE = [0, 1.3, .40, 0, 0, .7] + [0] * (len(E) - 6); ext")
r("(-1.26, .38)] + arche[1:-1] + [(1.26, .38)]; ceinture = adouci(C, [0, 1.3, .40] + [0] * len(bout) + [.7, 0, 0] + [.12] * (len(arche) - 2) + [0], 9)", "(-1.26, .38)] + [q for q in arche(9.5) if q[1] > .70] + [(1.26, .38)]; ceinture = adouci(C, [0, 1.3, .40] + [0] * len(bout) + [.7] + [0] * (len(C) - 4 - len(bout)), 9)")
# ---- poche : levre du col plus etroite, haut de la poche ferme vers le coin de la plaque
r("d = .325; xp = col - .21; t = L - .95;", "d, d2 = (.42, .325) if haut else (.325, .325); xp = col - (.13 if haut else .16); t = L - .95;")
r("haut_g = (-1.55 + .302 * (t - 1.75), t); Q = [(xp, t), (xp, D - d - xp), (1.505, D - d - 1.505), (1.50, 1.12)] + fond + [(-1.53, 1.09), (-1.55, 1.75), haut_g]; poche = devant = fd._polygone(adouci(Q, [.10, .30, .14, .24] + [.30] * 7 + [.24, .14, .10], 8))",
  "haut_g = [(-1.55 + .302 * (L - 1.28 - 1.75), L - 1.28), (-.60, t)]; Q = [(xp, t), (xp, D - d - xp), (1.505, D - d2 - 1.505), (1.50, 1.12)] + fond + [(-1.53, 1.09), (-1.55, 1.75)] + haut_g; poche = devant = fd._polygone(adouci(Q, [.05, .30, .14, .24] + [.30] * 7 + [.24, .14, .25, .05], 8))")
r("Q = [(xp, t), (xp, D - d - xp), (1.97, D - d - 1.97),", "Q = [(xp, t), (xp, D - d - xp), (1.97, D - d2 - 1.97),")
r("(-1.97, 1.16), (-1.55, 1.78), haut_g]; devant = fd._polygone(adouci(Q, [.10, .30, 0, 0, 0, .14] + [.30] * 7 + [.14, 0, 0, 0, .20, .10], 8))", "(-1.97, 1.16), (-1.55, 1.78)] + haut_g; devant = fd._polygone(adouci(Q, [.05, .30, 0, 0, 0, .14] + [.30] * 7 + [.14, 0, 0, 0, .20, .25, .05], 8))")
r("lat = (ext(G) - .004 + .036 * q + tan * q * np.maximum(a - EP, 0))", "lat = (ext(G) - .004 + .026 * q + tan * q * np.maximum(a - dc, 0))")
# ---- pastilles entieres
r("f = union(f, prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .46)], PYZ, a, b, .08), r=.10); f = union(f, bos, r=.14); s0, w0, q = PASTILLE; n = 22", "f = union(f, prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .08), r=.10); f = union(f, bos, r=.14); s0, w0, q = PASTILLE; n = 28")
r("np.interp(P[:, 1], [s0 - .05, s0 + .15], [.02, .38])", "np.interp(P[:, 1], [s0 - .05, s0 + .15], [.02, .11])")
r("# gorge douce au-dessus de la pastille, arete nette dessous", "# conge au-dessus de la pastille, arete nette dessous")
# ---- plaque sous l'oeil : carre tres arrondi ; degagement plat au bout de la nervure
r("a, b = oeil[0], oeil[1] - .06; f = union(f, prisme(rect(b - a, .72, .12, (a + b) / 2, L - .98 + .36, 15), np.eye(4), plaque[0], plaque[1], .04), r=.025)                   # plaque plate sous l'oeil, en relief sur les deux faces [P]",
  "a, b = oeil[0], oeil[1] - .06; f = moins(f, prisme([(-1.3, L - .64), (a - .06, L - .64), (a - .06, 7), (-1.3, 7)], np.eye(4), .33, 1.6, .08), r=.03)                       # bout de la nervure abattu a plat devant la rondelle [P]\n    f = union(f, prisme(rect(b - a + .015, .68, .18, (a + b) / 2 - .003, L - .61, 15), np.eye(4), plaque[0], plaque[1], .04), r=.03)                                         # plaque plate a coins tres ronds sous l'oeil, en relief sur les deux faces [P]")
r('''        f = union(f, prisme(rect(1.10, .74, .06, -.485, 2.235, 15), np.eye(4), wc + AME - .02, PAVE, .008, 2.0), r=.015)                                          # pave de la marque de forge, bords en pente douce [P]
''', '''        c, z = rect(1.04, .68, .08, -.485, 2.235, 45), wc + AME - .012; plaques.append((colonne(c, [(z, 0), (PAVE, .062)], ["train_blanc"]), prisme(c, np.eye(4), z, PAVE, 0, 1.0)))                                       # pave de la marque de forge, bords en pente douce [P]
''')
r('S = np.diag([-1.0, 1, -1, 1]) if haut else np.eye(4); c = -WC if haut else WC; return extrusion(C, c - EP, c + EP, [cercle(*TROU, .115, 12)], "train_blanc").T(S), prisme(C, S, c - EP, c + EP, 0)', 'S, c, e = (np.diag([-1.0, 1, -1, 1]), -WCH, EPH) if haut else (np.eye(4), WC, EP); return extrusion(C, c - e, c + e, [cercle(*TROU, .115, 12)], "train_blanc").T(S), prisme(C, S, c - e, c + e, 0)')
r("qui depasse des flancs de 0,032", "qui depasse des flancs de 0,022")
r("*E_BAS, WC, (-.345, .47), trou", "*E_BAS, WC, EP, (-.345, .50), trou")
r("*E_HAUT, -WC, (-.475, .36), (.552", "*E_HAUT, -WCH, EPH, (-.475, .445), (.552")
# ---- bande du compas inferieur : normales du flanc oblique
i = s.index("    L = [((-.56, 2.93, .0), (1, 0, 0)),"); j = s.index("    q = bande(", i)
s = s[:i] + """    L = [((-.56, 2.93, .0), (1, 0, 0)), ((-.585, 2.935, .125), (.8, 0, .6)), ((-.69, 2.96, .20), (.35, 0, 1)), ((-.87, 3.04, .31), (.5, 0, 1)), ((-1.03, 3.13, .42), (.40, 0, 1)), ((-1.16, 3.20, .468), (-.05, 0, 1)), ((g(3.275) + .072, 3.275, .412), (-.66, .21, .72)),
         ((g(3.33) - .002, 3.33, .235), (-.93, .30, .22)), ((g(3.375) - .054, 3.375, .11), (-.951, .308, .05)), ((g(3.415) - .054, 3.415, .02), (-.951, .308, 0)), ((g(3.45) - .052, 3.45, -.08), (-.951, .308, -.05)), ((g(3.48) - .008, 3.48, -.18), (-.91, .295, -.28)), ((g(3.495) + .035, 3.495, -.272), (-.67, .22, -.71)), ((g(3.50) + .16, 3.50, -.326), (0, 0, -1)),
         ((-.93, 3.48, -.355), (0, 0, -1)), ((-.79, 3.42, -.365), (0, 0, -1)), ((-.675, 3.305, -.355), (0, 0, -1)), ((-.60, 3.155, -.30), (0, 0, -1)), ((-.565, 3.02, -.19), (0, -.45, -.9)), ((-.56, 2.935, -.05), (0, -1, -.1))]
""" + s[j:]
# ---- joints des axes : 16 pans
r("j = revx([(c * u, q) for u, q in P][::c], y, z, 20, m,", "j = revx([(c * u, q) for u, q in P][::c], y, z, 16, m,")
r("3440 if haut else 3340)", "3440 if haut else 3300)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
