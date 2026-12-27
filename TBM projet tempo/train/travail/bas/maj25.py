p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
def rr(a, z, b):
    """remplace du debut a (inclus) a z (exclu)"""
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); i = s.index(a); j = s.index(z, i); s = s[:i] + b + s[j:]
# ---- finitions
rr('TRESSE = "tresse_brune" if', 'COSSE = "tresse_metal"', '''TRESSE = "tresse_claire" if "tresse_claire" in finitions.F else "soute_kaki"            # torons ternis, kaki clair ; finitions absentes de la palette commune : les plus proches des couleurs mesurees, en attendant [P]
LISIERE = "tresse_brune" if "tresse_brune" in finitions.F else "joint_brun"             # bords et creux de la tresse, brun sombre [P]
''')
# ---- compas
r("""def arche(ang):""", """def _i2r(a, b, r):
    \"\"\"Intersection arrondie, rayon variable d'un point a l'autre.\"\"\"
    return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


def arche(ang):""")
r("(-1.885, 1.47), (-1.86, .38), (-1.26, .38)]", "(-1.885, 1.47), (-1.89, .38), (-1.26, .38)]")
r("q = np.clip((s - .9) / 1.0, 0, 1); q = q * q * (3 - 2 * q)                # au droit des pieds, le flanc est droit et la ceinture s'efface [P]", "q = np.clip((s - .5) / .35, 0, 1); q = q * q * (3 - 2 * q)                # la ceinture se fond dans le bossage des pieds [P]")
r("dalle = fd._i2(lat, np.maximum(w - np.interp(s, S_E, ep), -w - np.interp(s, S_E, em)), .14)      # flancs en depouille, en retrait de la ceinture de bavure ; bords en boudin", "vif = haut & (w > wc); dalle = _i2r(lat, np.maximum(w - np.interp(s, S_E, ep), -w - np.interp(s, S_E, em)), np.where(vif, .06, .14))      # flancs en depouille, en retrait de la ceinture de bavure ; bords en boudin, plus vifs sur le dessus du compas superieur [P]")
r("return fd._i2(dalle, -fd._i2(dp, AME - a, .18), .09) ", "return _i2r(dalle, -fd._i2(dp, AME - a, .18), np.where(vif, .05, .09)) ")
r("f = moins(f, prisme([(-1.3, L - .84), (a - .06, L - .84), (a - .06, 7), (-1.3, 7)], np.eye(4), .33, 1.6, .08), r=.03) ", "f = moins(f, prisme([(-1.3, L - .79), (a - .012, L - .79), (a - .012, 7), (-1.3, 7)], np.eye(4), .285, 1.6, .05), r=.03) ")
r("c = rect(b - a, .68, .18, (a + b) / 2, L - .61, 18); f = union(", "c = enveloppe([(a + .15, L - .42, .15), (b - .15, L - .42, .15), (b - .23, L - .78, .17), (a + .175, L - .785, .165)], 20); f = union(")
r("# plaque plate a coins tres ronds sous l'oeil, en relief sur les deux faces [P]", "# plaque plate sous l'oeil, en relief sur les deux faces, plus etroite et plus ronde du bas [P]")
r("""    for a, b, q in ((-3.0, oeil[0] - .07, .505), (oeil[0] - .07, oeil[0], .60), (oeil[1], 3.0, .60)):""", """    f = moins(f, inter(cylindre((oeil[0] - .17, L, 0), (oeil[0], L, 0), .60, 0), plan((oeil[0] - .015, L - .60, 0), norme((-1.0, -.3, 0)))), r=.012)      # coin ouvert entre le bout de la nervure et l'oeil, rempli de mastic [P]
    for a, b, q in ((-3.0, oeil[0] - .07, .505), (oeil[1], 3.0, .60)):""")
# ---- mastic du genou
r("    cone = tourne([(.795, 0),", "    droit = tourne([(.795, 0),")
r("(1.41, 0)], repere((0, y, z), UX, UY), .0); d = .62; L = [(bosse(bosse(cone, .017, 5.5, 1.9), .005, 14.0, .6), (.72, y - d, z - d), (1.47, y + d, z + d), 520)]", "(1.41, 0)], repere((0, y, z), UX, UY), .0); d = .62; cone = lambda P: droit(P + np.stack([0 * P[:, 0], .09 * np.clip((P[:, 0] - .87) / .5, 0, 1) ** 1.5, 0 * P[:, 0]], 1))      # le bout pique du nez [P]\n    L = [(bosse(bosse(cone, .020, 6.5, 1.9), .009, 15.0, .6), (.72, y - d, z - d), (1.47, y + d, z + d), 560)]")
r("((-.692, -.632, .578, .2), (-.128, -.084, .572, .9), (.016, .058, .572, 1.6), (.578, .640, .572, 2.4))", "((-.722, -.615, .578, .2), (-.135, -.074, .572, .9), (.006, .060, .572, 1.6), (.566, .664, .572, 2.4))")
# ---- mastic de la tete
r("    e = lambda P: (np.linalg.norm((P - [.03, 8.985, 3.06]) / [.335, .285, .33], axis=1) - 1) * .29\n", "    e = inter(lambda P: (np.linalg.norm((P - [.03, 8.985, 3.06]) / [.335, .285, .33], axis=1) - 1) * .29, plan((0, 8.762, 0), (0, -1.0, .0)), r=.05)               # arase au bas de la fenetre [P]\n")
r("cos = bosse(boule((.05, 9.40, 3.0), .105), .02, 12.0, .9)", "cos = bosse(union(boule((.15, 9.44, 2.985), .135), boule((-.05, 9.45, 2.98), .105), r=.03), .022, 14.0, .9)")
# ---- tresse
r('''def tresse(points, l=.12, e=.045, tol=.010, n=6):
    """Tresse plate etamee : section aplatie le long d'une courbe lisse, grand axe suivant X au depart ; les points qui n'apportent rien sont retires."""''', '''def tresse(points, l=.12, e=.045, tol=.010, n=6, k=None):
    """Tresse plate etamee : section aplatie le long d'une courbe lisse, grand axe suivant X au depart ; les points qui n'apportent rien sont retires. k : grossissement a chaque point donne. Milieu clair, lisieres sombres [P]."""''')
r("    return balaye(P[sorted(garde)], 1.0, n, TRESSE, aplat=(l / 2, e / 2, UX))\n", """    garde = sorted(garde); a, b = longueur(np.array(points, float)), longueur(P); p = balaye(P[garde], 1.0 if k is None else np.interp(b[garde] / b[-1], a / a[-1], k), n, TRESSE, aplat=(l / 2, e / 2, UX))
    p.m = [m if len(f) == 4 and i % n in (1, 4) else LISIERE for i, (f, m) in enumerate(zip(p.f, p.m))]; return p
""")
rr("def cosse(p, u, n, l=.42, d=.10, fin=COSSE):", "# La tresse est faite de quatre morceaux", '''def cosse(p, u, n, l=.42, d=.10, fin=COSSE, lf=.165, hf=.185, creux=((-.035, 0, .030, .105), (.035, 0, .030, .105))):
    """Cosse sertie : anneau autour du boulon p, fut serti suivant u, large de lf et haut de hf, posee sur un plan de normale n ; creux : empreintes sombres du fut (x, y, largeur, hauteur) [P]."""
    M = repere(p, n, u); c = l * .55 + .12; q = extrusion(enveloppe([(0, 0, .15), (l * .55, 0, .07)], 16), 0, .035, [cercle(0, 0, d, 12)], fin)
    s = colonne(rect(hf, lf, .025, c, 0, 45), [(-.012, .01), (.0, 0), (.078, 0), (.098, .024)], [fin] * 3)
    return (q + s + somme([boite((c + y - h / 2, c + y + h / 2), (x - w / 2, x + w / 2), (.09, .1005), LISIERE) for x, y, w, h in creux])).T(M)


''')
r("cosse((0, 13.60, 3.12), (0, -1.0, 0), UZ) + tresse([(0, 13.34, 3.165), (0, 13.25, 3.205)] + arc_t((YH, ZH), 1.07, -7, -55, .02, 6))", "cosse((0, 13.60, 3.12), (0, -1.0, 0), UZ) + torons([((.0, 13.30, 3.163), UZ), ((.0, 13.155, 3.166), UZ)] + arc_n((YH, ZH), 1.07, -14, -62, .02, 7), [.115, .125, .15, .175, .19, .19, .19, .19, .19])")
r("""# La tresse est faite de quatre morceaux""", """def arc_n(c, q, a0, a1, x, n):
    \"\"\"Comme arc_t, avec la normale de chaque point.\"\"\"
    return [((x, c[0] + q * math.sin(a), c[1] + q * math.cos(a)), (0, math.sin(a), math.cos(a))) for a in np.radians(np.linspace(a0, a1, n))]


def torons(A, l, e=.045):
    \"\"\"Tresse vue de pres, a la sortie d'une cosse : trois torons clairs separes par des creux sombres [P]. A : [(point, normale)] ; l : largeurs.\"\"\"
    S = [(.5, 0), (.43, .5), (.21, .5), (.14, .05), (.075, .5), (-.09, .5), (-.155, .05), (-.225, .5), (-.43, .5), (-.5, 0), (-.41, -.5), (.41, -.5)]; c, o = TRESSE, LISIERE
    return ruban([a for a, _ in A], [n for _, n in A], l, e, [o, c, o, o, c, o, o, c, o, o, c, o], .12, S)


# La tresse est faite de quatre morceaux""")
r("""for t in np.radians(np.linspace(-5, 44, 6))]
    return tresse(a + [""", """for t in np.radians(np.linspace(0, 44, 6))]
    return tresse(a + [""")
r("ph(X_TRESSE, 4.76, .522)] + [_oeil(LH, X_TRESSE, f, .565) for f in (60, 67)])", "ph(X_TRESSE, 4.76, .522)] + [_oeil(LH, X_TRESSE, f, .565) for f in (60, 67)], e=.036, k=[1.5] * 6 + [1.4, 1.35, 1.3, 1.2, 1.1] + [1.0] * 13)")
i = s.index("    x = X_TRESSE; a = np.radians([56, 42, 28, 14, 2]);"); j = s.index("    R = MB[:3, :3]\n", i)
s = s[:i] + """    x = X_TRESSE; a = np.radians([56, 40, 24, 8, -8, -22, -34]); A = [((x, LB - .5535 * math.cos(t), -.5535 * math.sin(t)), (0, -math.cos(t), -math.sin(t))) for t in a]                       # arc autour du genou
    A += [((x, LB - u, w), n) for x, u, w, n in ((.32, .585, .285, (0, -.904, .425)), (.207, .705, .25, (0, -.983, .176)), (.094, .835, .20, (0, -.989, -.136)), (.025, .95, .145, (-.1, -.866, -.497)),
        (-.004, 1.06, .065, (-.45, -.6, -.66)), (-.030, 1.20, -.07, (-1, -.1, -.1)), (-.045, 1.32, -.16, (-1, 0, 0)), (-.062, 1.42, -.215, (-1, 0, 0)), (-.112, 1.55, -.258, (-.7, 0, .7)), (-.22, 1.64, -.303, (0, 0, 1)), (-.30, 1.68, -.30, (0, 0, 1)), (-.38, 1.70, -.262, (0, 0, 1)))]      # vue par la tranche au bas de l'oeil, de face au bord du col [P], puis glissee le long du col, passe derriere lui
""" + s[j:]
r("(-.21, .98, -1.165), (-.13, .82, -1.07), (-.07, .715, -.96), (-.03, .69, -.84), (-.01, .73, -.73))] + [pb(x_, 1.018 * math.cos(t), -1.018 * math.sin(t)) for x_, t in zip(np.linspace(0, .03, 5), np.radians(np.linspace(38, 7.5, 5)))]", "(-.21, .97, -1.18), (-.13, .80, -1.11), (-.07, .685, -1.01), (-.03, .635, -.895))] + [pb(x_, 1.018 * math.cos(t), -1.018 * math.sin(t)) for x_, t in zip(np.linspace(0, .03, 5), np.radians(np.linspace(50.3, 22.3, 5)))]")
r("    return bande([pb(*q) for q, _ in A], [R @ np.array(n, float) for _, n in A], .14, .045, TRESSE, .14) + tresse(F) + ", "    l = [.11] * 7 + [.10, .11, .12, .12, .115] + [.11] * 7; c, o = TRESSE, LISIERE; q = ruban([pb(*q) for q, _ in A], [R @ np.array(n, float) for _, n in A], l, .032, [o, c, o, o, c, o], .10, [(.5, 0), (.27, .5), (-.27, .5), (-.5, 0), (-.27, -.5), (.27, -.5)], 11)\n    return q + tresse(F, e=.036) + ")
r("cosse((.03, 9.06, 3.09), (0, 1.0, -.10), (0, .10, 1.0)) + tresse([(.03, 9.30, 3.12), (.03, 9.40, 3.20)] + arc_t((YB, ZB), 1.0, 39, 72.5, .03, 5))", "cosse((.03, 9.06, 3.09), (0, 1.0, -.10), (0, .10, 1.0), lf=.19, hf=.24, creux=((0, .055, .115, .07),)) + torons([((.03, 9.36, 3.105), (0, .1, 1.0)), ((.03, 9.532, 3.088), (0, .1, 1.0))] + arc_n((YB, ZB), 1.0, 50, 86, .03, 6), [.12] * 8)")
# ---- colliers translucides
rr("def bande(P, N, l, e, fin, pas=.17):", "def bord(s, haut=False):", '''def ruban(P, N, l, e, fins, pas=.17, S=None, ang=None):
    """Ruban souple : points de sa ligne moyenne et normales de la surface qui le porte ; largeur l et epaisseur e, fixes ou donnees a chaque point ; S : section (u, v) pour une largeur et une epaisseur de 1 ; fins : une finition, ou une par cote ;
    ang : retire les points ou il tourne de moins de ang degres."""
    S = S or [(.5, -.10), (.40, .5), (-.40, .5), (-.5, -.10), (-.42, -.5), (.42, -.5)]; P, N = np.array(P, float), np.array(N, float); Q = souple(P, pas); Q = Q if ang is None else allege(Q, ang, .32)
    a, b = longueur(P), longueur(Q); t = lambda y: np.interp(b / b[-1], a / a[-1], np.broadcast_to(np.asarray(y, float), len(P))); N = np.stack([t(N[:, i]) for i in range(3)], 1); l, e = t(l), t(e)
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N -= (N * T).sum(1)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None]; U = np.cross(N, T); V = [q + u * l[i] * U[i] + v * e[i] * N[i] for i, q in enumerate(Q) for u, v in S]; m, n = len(S), len(Q)
    s = [(u * l.mean(), v * e.mean()) for u, v in S]; arc = np.r_[0, np.cumsum([math.dist(s[i], s[(i + 1) % m]) for i in range(m)])]; fins = [fins] * m if isinstance(fins, str) else fins; F, UV, M = [], [], []
    for k in range(n - 1):
        for i in range(m):
            j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(arc[i], b[k]), (arc[i + 1], b[k]), (arc[i + 1], b[k + 1]), (arc[i], b[k + 1])]); M.append(fins[i])
    for k, sens in ((0, -1), (n - 1, 1)):
        F.append(tuple(k * m + i for i in range(m))[::sens]); UV.append([(20 + 5 * k + s[i % m][0], s[i % m][1]) for i in F[-1]]); M.append(fins[0])
    return Piece().ajoute([tuple(v) for v in V], F, UV, M)


def pose(champ, L, e):
    """Trajet d'une bande serree autour d'un forgeage : [(point, normale)] ; normale None : point ramene sur la surface, une demi-epaisseur au-dessus."""
    A = []
    for q, n in L:
        q = np.array(q, float)
        if n is None: P = fd._projette(champ, q[None], 14, .05); n = fd.gradient(champ, P, .03)[0]; q = P[0] + n * (e / 2 + .003)
        A.append((q, norme(n)))
    return A


''')
rr("def colliers_haut():", "_A = [((0, 0), (.022, 0)", '''def colliers_haut():
    """Collier translucide du compas superieur : il sort du trou de l'ame, passe sur le bras gauche et serre la tresse contre l'ame ; grosse tete ronde a l'exterieur [P]."""
    c, C = champ_haut(); c = union(c, C[0][1]); x = bord(3.22, True); xs, ys = -TROU[0], TROU[1]
    A = pose(c, [((xs, ys, .05), (-1, 0, 0)), ((xs + .035, ys + .012, -.10), (-.6, .3, -.8)), ((.78, 3.02, -.255), (-.35, .5, -.8)), ((.97, 3.10, -.335), (-.1, .5, -.85)), ((1.12, 3.155, -.335), (.15, .4, -.9)), ((1.26, 3.21, -.24), None),
        ((bord(3.25, True) + .038, 3.25, .05), (.947, .3225, 0)), ((1.24, 3.27, .41), None), ((1.09, 3.24, .47), None), ((.90, 3.16, .472), (0, 0, 1)), ((.72, 3.045, .37), (-.45, 0, .9)), ((xs + .035, ys + .012, .20), (-.8, 0, .6)), ((xs, ys, .08), (-1, 0, 0))], .05)
    tete = revolution([(0, 0), (0, .10), (.05, .15), (.12, .155), (.18, .11), (.21, 0)], 12, "teflon", seuil=60).T(repere((x + .01, 3.23, -.13), (.93, .33, -.10), UZ)); return (ruban([a for a, _ in A], [n for _, n in A], .15, .05, "teflon", .05, None, 13) + tete).T(MH)


def colliers_bas():
    """Collier translucide du compas inferieur : du trou de l'ame, la bande traverse la poche, monte sur le bord droit, longe son chant en tournant, puis passe derriere et serre la tresse gainee [P]."""
    c, C = champ_bas(); c = union(c, C[0][1]); g = lambda s: -bord(s); xs, ys = TROU
    A = pose(c, [((xs, ys, -.01), (1, 0, 0)), ((xs - .03, ys + .01, .13), (.7, 0, .7)), ((-.78, 3.02, .27), (.4, -.1, .9)), ((-1.0, 3.125, .42), None), ((-1.13, 3.20, .43), None), ((g(3.275) + .055, 3.275, .38), None), ((g(3.40) - .034, 3.40, .03), (-.951, .308, 0)),
        ((g(3.49) + .05, 3.49, -.25), None), ((g(3.50) + .16, 3.50, -.312), (0, 0, -1)), ((-.93, 3.48, -.342), (0, 0, -1)), ((-.79, 3.42, -.352), (0, 0, -1)), ((-.675, 3.305, -.342), (0, 0, -1)), ((-.60, 3.155, -.29), (0, 0, -1)), ((-.565, 3.02, -.18), (0, -.45, -.9)), ((xs, ys + .005, -.05), (0, -1, -.1))], .05)
    return (ruban([a for a, _ in A], [n for _, n in A], .165, .05, "teflon", .05, None, 13) + bloc(rect(.24, .20, .03), 0, .12, .02, "teflon").T(repere((-.735, 3.35, -.395), (0, 0, -1.0), (.74, -.67, 0)))).T(MB)


''')
r("(X1M + .02, Y1F + .05, 3.18), 5860)]", "(X1M + .02, Y1F + .05, 3.18), 5740)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
