p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("R_OEIL = .53\n", "R_OEIL = .52                                      # oeil du genou [P]\n")
r("OEIL_B, OEIL_H = (-.64, -.12), (.05, .585) ", "OEIL_B, OEIL_H = (-.64, -.12), (.055, .60) ")
r('''def _i2r(a, b, r):''', '''def chant(gauche, L):
    """Bord oblique d'une branche, du pied (s = 1,47) au genou : presque droit, puis il se redresse devant la rondelle [P]. Rend les abscisses s et les x."""
    g = lambda s: gauche + (gauche + 1.885) / 2.95 * (s - 4.42); return [1.47, L - 1.5, L - .86, L - .70, 5.2], [-1.885, g(L - 1.5) - .012, g(L - .86) - .040, g(L - .70) - .022, g(L - .70) - .016]


def _i2r(a, b, r):''')
r("k = (gauche + 1.885) / 2.95; g = lambda s: gauche + k * (s - 4.42); D = 3.49 ", "SG, XG = chant(gauche, L); g = lambda s: float(np.interp(s, SG, XG)); cote = [(g(s), s) for s in SG[3:0:-1]]; D = 3.49 ")
r("(col, 5.2), (g(5.2), 5.2), (-1.885, 1.47), (-X_PIED[1], -.30), (-xi, -.30)] + arche(5, haut)", "(col, 5.2), (g(5.2), 5.2)] + cote + [(-1.885, 1.47), (-X_PIED[1], -.30), (-xi, -.30)] + arche(5, haut)")
r("RE = [0, 1.3, .40, 0, 0, .7] + [0] * (len(E) - 6)", "RE = [0, 1.3, .40, 0, 0, .15, .30, 2.0, .7] + [0] * (len(E) - 9)")
r("adouci(E[:7], RE[:6] + [0], 7)", "adouci(E[:10], RE[:9] + [0], 7)")
r("else [(col, u0), (g(u1) + .2, u0), (g(u1) + .2, u1), (g(u1), u1)]", "else [(col, L - .52), (col - .045, L - .52), (col - .045, u0), (g(u1) + .14, u0), (g(u1) + .14, u1), (g(u1), u1)]")
r("+ bout + [(-1.885, 1.47), (-1.89, .47), (-1.26, .47)]", "+ bout + cote + [(-1.885, 1.47), (-1.89, .47), (-1.26, .47)]")
r("[0, 1.3, .40] + [0] * len(bout) + [.7] + [0] * (len(C) - 4 - len(bout))", "[0, 1.3, .40] + [0] * len(bout) + [.15, .30, 2.0, .7] + [0] * (len(C) - 7 - len(bout))")
r("for u in (.64, fin))); return (e(P[:, :2])", "for u in (.64, fin))); k = k * (1 - np.clip((P[:, 1] - L + 1.02) / .28, 0, 1) * np.clip((-.35 - P[:, 0]) / .15, 0, 1)); return (e(P[:, :2])")
r("* np.clip((1.34 - np.abs(x)) / .12, 0, 1) * np.clip((1.60 - s) / .12, 0, 1)))", "* np.clip((1.34 - np.abs(x)) / .12, 0, 1) * np.clip((1.60 - s) / .12, 0, 1) - (0 if haut else .09) * np.clip((s - L + 1.0) / .20, 0, 1) * np.clip((-.45 - x) / .10, 0, 1)))")
i = s.index("    a, b = oeil[0] - .005, oeil[1] - .05; f = moins(f, prisme("); j = s.index("    c = enveloppe([(a + .15, L - .42, .15)")
s = s[:i] + "    a, b = oeil[0] + (.01 if haut else -.005), oeil[1] - .05\n" + s[j:]
i = s.index("    f = moins(f, inter(cylindre((oeil[0] - .17, L, 0)"); j = s.index("        f = moins(f, cylindre((a, L, 0), (b, L, 0), q, 0), r=.015)")
s = s[:i] + '''    f = moins(f, inter(cylindre((oeil[0] - .12, L, 0), (oeil[0], L, 0), .68, 0), plan((oeil[0] - .015, L - .56, 0), norme((-1.0, -.18, 0)))), r=.012)      # coins ouverts entre l'oeil et la fourche, etroits et profonds, combles de mastic sur l'inferieur [P]
    if haut:                                                                                                                           # fil de bavure ebarbe au bout de l'oeil [P]
        c = [(L + .47, wc - .016), (L + R_OEIL + .011, wc - .002), (L + .47, wc + .045)]; plaques.append((extrusion(c, oeil[0] + .02, oeil[1] - .035, fin="train_blanc").T(PYZ), prisme(c, PYZ, oeil[0] + .02, oeil[1] - .035, 0)))
    else: f = moins(f, inter(cylindre((oeil[1], L, 0), (oeil[1] + .07, L, 0), .68, 0), plan((oeil[1] + .008, L - .56, 0), norme((1.0, -.136, 0)))), r=.012)
    for a, b, q in ((-3.0, oeil[0] - .085, .49), (oeil[0] - .085, oeil[0], .545), (oeil[1], .04, .515), (.04, 3.0, .60)):              # degagement autour des rondelles, des joints du genou et de l'oeil de l'autre branche
''' + s[j:]
r('''def compas(haut):
''', '''def meplat_genou():
    """Bout de la nervure du compas inferieur, fraise a plat devant la tete du boulon [P] : outil droit, pose apres la reduction ; (Piece, champ)."""
    a = OEIL_B[0]; c = adouci([(-1.3, LB - .78), (a - .070, LB - .78), (a - .115, LB - .36), (a - .115, LB + .3), (-1.3, LB + .3)], [0, .05, 0, 0, 0], 30); return extrusion(c, .35, .95, fin="train_blanc"), prisme(c, np.eye(4), .35, .95, 0)


def compas(haut):
''')
r("3260 if haut else 3120)]", "3240 if haut else 3050)]")
r("M=K.T2H @ (MH if haut else MB), plaques=q, soin=soin,", "M=K.T2H @ (MH if haut else MB), plaques=q, soin=soin, outils=[] if haut else [meplat_genou()],")
i = s.index("def boulon_genou():"); j = s.index("# ================================================================== 7. demi-fourche")
s = s[:i] + '''def joint_genou(xo, qo, xr, qr, g, haut=0.0):
    """Cordon de mastic entre le bout d'un oeil du genou (xo, rayon qo) et une rondelle (xr, rayon qr), aux bords irreguliers ; haut : debord sur la rondelle, au sommet [P]."""
    c = 1 if xr > xo else -1; j = revx([(xo, .43), (xo, qo), (xr, qr), (xr, .43)][::c], YG, ZG, 24, "mastic_noir", ferme=True); o = np.abs(j.v[:, 0] - xo) < 1e-6; e = j.v - [0, YG, ZG]; R = np.hypot(e[:, 1], e[:, 2]); h = R > .45
    d = np.where(o, -.013 * c * _onde(j.v, 6.0, g), .010 * c * _onde(j.v, 6.0, g + 3) + c * haut * np.clip((e[:, 1] / R - .78) / .12, 0, 1)); w = 1 + h * .010 * _onde(j.v, 9.0, g + 1); j.v = np.stack([j.v[:, 0] + h * d, YG + e[:, 1] * w, ZG + e[:, 2] * w], 1); return j


def boulon_genou():
    """Boulon commun : tete ronde a droite, bague entre les deux yeux, rondelle et ecrou a gauche, dont le bout est noye dans le mastic ; cordons de mastic aux bouts des yeux [P]."""
    p = revx([(-.875, 0), (-.875, .40), (-.85, .43), (-.755, .43), (-.755, .475), (-.70, .475), (-.70, .28), (.665, .28), (.665, .455), (.748, .455), (.753, .43), (.757, .415), (.845, .415), (.856, .36), (.90, .355), (1.04, .27), (1.04, 0)], YG, ZG, 26, "acier_nu", seuil=20)
    p = p + revx([(-.088, .285), (-.088, .475), (.022, .475), (.022, .285)], YG, ZG, 26, "acier_nu", ferme=True)
    return p + joint_genou(-.608, .528, -.722, .487, .2) + joint_genou(-.150, .528, -.076, .487, 1.1) + joint_genou(.068, .528, .010, .487, 1.9) + joint_genou(.598, .528, .674, .470, 2.6, .05)


''' + s[j:]
i = s.index("def mastic_genou():"); j = s.index("def mastic_tete():")
s = s[:i] + '''def mastic_genou():
    """Cone de mastic noir bossele sur le bout de l'ecrou du genou."""
    y, z = YG, ZG; d = .55; droit = tourne([(.852, 0), (.852, .358), (.89, .354), (.962, .335), (1.048, .312), (1.139, .300), (1.215, .266), (1.27, .222), (1.33, .182), (1.37, .155), (1.41, .10), (1.433, 0)], repere((0, y, z), UX, UY), .0)
    cone = lambda P: droit(P - np.stack([0 * P[:, 0], np.interp(P[:, 0], [.88, 1.0, 1.15, 1.36], [.035, .02, 0, -.045]), 0 * P[:, 0]], 1))                                     # il releve la base et pique du nez [P]
    return coulee([(bosse(bosse(cone, .016, 6.5, 1.9), .008, 15.0, .6), (.78, y - d, z - d), (1.50, y + d, z + d), 480)], "BAS_MASTIC_GENOU", "mastic_noir", pas=.025, nettes=False)


''' + s[j:]
i = s.index("def bord(s, haut=False):"); j = s.index("def colliers_haut():")
s = s[:i] + '''def bord(s, haut=False):
    """|x| du bord exterieur du bras oblique, a l'abscisse s."""
    return -float(np.interp(s, *chant(-.88 if haut else -.93, LH if haut else LB)))


''' + s[j:]
r('''_A = [((0, 0), (.022, 0)''', '''def coins_genou():
    """Mastic qui comble les deux coins ouverts du compas inferieur, de part et d'autre de l'oeil [P]."""
    q = .548; c = [(LB - q * math.cos(t), q * math.sin(t)) for t in np.radians([50, 25, 0, -32])] + [(LB - .575, -.29), (LB - .575, .405)]; T = []
    for bas, haut in ((lambda s: -.659 - .18 * (s - LB + .56), lambda s: OEIL_B[0] + .004 + 0 * s), (lambda s: OEIL_B[1] - .004 + 0 * s, lambda s: -.108 + .136 * (s - LB + .56))):
        p = extrusion(c, 0, 1, fin="mastic_noir").T(PYZ); u, s = p.v[:, 0] > .5, p.v[:, 1]; p.v = np.stack([np.where(u, haut(s), bas(s)), s, p.v[:, 2]], 1); T.append(p)
    return (T[0] + T[1]).T(MB)


_A = [((0, 0), (.022, 0)''')
r("colliers_bas() + marque_forge(), \"Collier translucide et marque de forge du compas inférieur\"", "colliers_bas() + marque_forge() + coins_genou(), \"Collier translucide, marque de forge et mastic du compas inférieur\"")
r('"Boulon du genou, commun aux deux compas"', '"Boulon du genou, commun aux deux compas, et ses joints de mastic"')
r('"Mastic d\'étanchéité de l\'écrou et des joints du genou"', '"Mastic d\'étanchéité de l\'écrou du genou"')
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
