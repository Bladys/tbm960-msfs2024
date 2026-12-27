# constats 7 (bord affine), 8, 10, 12
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src/"
def lit(n): t=open(D+n,encoding="utf-8",newline="").read(); return t.replace("\r\n","\n"),("\r\n" if "\r\n" in t else "\n")
def ecrit(n,t,nl): open(D+n,"w",encoding="utf-8",newline="").write(t.replace("\n",nl))
def rem(t,a,b,k=1): assert t.count(a)==k,(t.count(a),a[:90]); return t.replace(a,b)
t,nl=lit("pieces_capot.py")
# ---- bord avant : facettes deux fois plus fines
t=rem(t,"ss = np.arange(.25, 3.3, .25); return ss, np.array([haut(float(s)) for s in ss])","ss = np.arange(.25, 3.3, .25); return ss, np.array([haut(float(s), 2) for s in ss])")
t=rem(t,'''def _nez_capot():
    """Bord avant roule du capot, du plan incline jusqu'a la station droite S_RACC, et sa face avant."""
''','''def _eventail(na, nb, ferme=False):
    """Triangles entre une ligne fine de na points (les premiers) et une ligne nb points, dont chaque segment en couvre plusieurs de la fine."""
    F = []; m = nb if ferme else nb - 1; r = na // nb if ferme else (na - 1) // m; A = lambda i: i % na; B = lambda j: na + j % nb
    for j in range(m):
        F += [(A(r * j + i), A(r * j + i + 1), B(j)) for i in range(r // 2)] + [(A(r * j + r // 2), B(j + 1), B(j))] + [(A(r * j + i), A(r * j + i + 1), B(j + 1)) for i in range(r // 2, r)]
    return F


def _nez_capot():
    """Bord avant roule du capot, du plan incline jusqu'a la station droite S_RACC, et sa face avant ; deux fois plus de facettes autour du cone que plus loin."""
''')
a=t.index('        C = [_rang_av(c, *q) for q in R] + [np.c_[haut(S_RACC)'); b=t.index('    B = [(x, y, A_S - s) for x, y, s in av[1]]')
t=t[:a]+'''        C = [_rang_av(c, *q) for q in R]; Z = np.c_[haut(S_RACC), np.full(len(haut(S_RACC)), S_RACC)]; n = len(C[0]); L = [longueur(q[:, :2]) for q in C]; V, F, U = [], [], []; av[c] = C[0]
        for q in C + [Z]:
            V += [(c * x, y, A_S - s) for x, y, s in q]
        W = [(l, s - .25 * (i == 0)) for i, (q, m) in enumerate(zip(C, L)) for l, s in zip(m, q[:, 2])] + [(l, S_RACC) for l in longueur(Z[:, :2])]
        F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(C) - 1) for j in range(n - 1)] + [tuple(k + (len(C) - 1) * n for k in f) for f in _eventail(n, len(Z))]
        U = [[W[k] for k in f] for f in F]; p = p + Piece().ajoute(V, F, U, EXT)
'''+t[b:]
a=t.index('    n = len(_av(3.6)); i = sorted(set(list(range(0, n, pas)) + [n - 1])); A = [('); b=t.index('    R = [S_LEVRE - .4, S_LEVRE, 5.0, 6.0, 7.4, 8.6, 9.75]')
t=t[:a]+'''    n = len(_av(3.6)); i = 2 * np.array(sorted(set(list(range(0, n, pas)) + [n - 1])))
    tour = lambda d, k, f: (lambda g, h: np.vstack([g, (h * [-1, 1, 1])[1:-1][::-1]]) * [1, 1, -1] + [0, 0, A_S])(*(_rang_av(c, d, k)[f] for c in (1, -1)))
    fin_, gros = [tour(d, k, slice(None)) for d, k in B[:6]], [tour(d, k, i) for d, k in B[6:]]; q = loft(fin_[:5], EXT, bouts=(True, False)) + loft(fin_[4:], "interieur_noir")      # le retour visible suit les facettes fines du bord
    a, b = fin_[-1], gros[0]; F = _eventail(len(a), len(b), True); V = np.vstack([a, b]); q = q + Piece().ajoute(V, F, [[(V[k][0], V[k][1]) for k in f] for f in F], "interieur_noir") + loft(gros + S, INT, bouts=(False, True))
    out.append(q)
'''+t[b:]
# ---- prise NACA et sa platine
t=rem(t,"NACA = (41.4, -18.95, 7.7, 2.3, 1.15)                                                                      # a gauche seulement : N961PG, N4MD et D-FBNV n'en ont pas a droite ; place relevee sur F-HEGM et D-FBNV, porte gauche fermee",
"""NACA = (40.4, -18.51, 7.42, 2.13, 1.15)                                                                    # a gauche seulement : N961PG, N4MD et D-FBNV n'en ont pas a droite ; [P] reprise sur 98wab3 (160 px/in) et N330KT, d'accord a 0,2 in : pointe s 40,4, bouche s 47,6 a 48,05, large de 2,13
PLATINE = ([(39.50, -18.68), (39.55, -18.42), (39.72, -18.25), (40.05, -18.16), (41.2, -18.08), (43.05, -17.86), (44.4, -17.63), (45.4, -17.31), (46.4, -17.09), (47.35, -16.95), (48.60, -16.90), (48.84, -16.95), (48.93, -17.08)],
           [(48.93, -17.08), (49.06, -18.0), (49.22, -19.05), (49.29, -19.60), (49.24, -19.79), (49.08, -19.86)], [(49.08, -19.86), (48.45, -19.89), (47.35, -19.92), (46.45, -19.88), (45.5, -19.74), (43.7, -19.53), (42.4, -19.36), (40.4, -19.14), (39.85, -19.04), (39.60, -18.90), (39.50, -18.68)])      # [P] contour (s, y) de la platine rapportee : dessus, bout arriere, dessous ; moyenne de 98wab3 et N330KT. Aucune vis visible dessus.""")
t=rem(t,'''[.08, .11, .19, .33, .55, .80, .97, 1.0]) * larg / 2 + e; G = []
    for a, b in zip(t, w):
        s = s0 + lg * a + (e if a == 1 else 0) - (e if a == 0 else 0); l0 = abscisse(s, y=y0); G.append([(s, l0 + b * k) for k in (-1, -.5, 0, .5, 1)])
''','''[.08, .13, .24, .41, .60, .82, .97, 1.0]) * larg / 2 + e; G = []
    for a, b in zip(t, w):
        s = s0 + lg * a + (e if a == 1 else 0) - (e if a == 0 else 0); l0 = abscisse(s, y=y0 - .25 * (1 - a * a)); G.append([(s + .21 * b * k * a ** 3, l0 + b * k) for k in (-1, -.5, 0, .5, 1)])      # l'axe remonte de 0,25 in vers l'arriere, la bouche est un peu en biais
''')
t=rem(t,'''    return nappe(G, c, -.5, lambda i, j: .02 + e + prof * t[i] ** 1.25, fin, fin_bout=bout)
''','''    return nappe(G, c, -.5, lambda i, j: .02 + e + prof * t[i] ** 1.25, fin, fin_bout=bout)


def platine_naca(c=1):
    """Platine mince rapportee autour de l'entree NACA : pourtour chanfreine, bord d'ouverture arrondi, face un peu au-dessus de la peau."""
    s0, y0, lg, larg, _ = NACA; t = np.linspace(0, 1, 19); b = np.interp(t, np.linspace(0, 1, 12), np.interp(np.linspace(0, 1, 12), [0, .15, .3, .45, .6, .75, .9, 1], [.08, .13, .24, .41, .60, .82, .97, 1.0])) * larg / 2
    bord = lambda k: np.array([(s0 + lg * a + .21 * w * k * a ** 3, abscisse(s0 + lg * a, y=y0 - .25 * (1 - a * a)) + w * k) for a, w in zip(t, b)]); h, d = bord(-1), bord(1)
    r = lambda P, n: (lambda q, L: np.c_[np.interp(np.linspace(0, L[-1], n), L, q[:, 0]), np.interp(np.linspace(0, L[-1], n), L, q[:, 1])])(np.array(P, float), longueur(np.array(P, float)))
    O = np.vstack([np.array([(s, abscisse(s, y=y)) for s, y in r(P, n)])[:-1] for P, n in zip(PLATINE, (31, 9, 31))]); I = np.vstack([r(h, 31)[:-1], r([h[-1], d[-1]], 9)[:-1], r(d[::-1], 31)[:-1]])
    def rentre_(P, e):
        q = np.roll(P, -1, 0) - np.roll(P, 1, 0); m = np.c_[q[:, 1], -q[:, 0]] / np.linalg.norm(q, axis=1)[:, None]; m = m if ((P.mean(0) - P) * m).sum() > 0 else -m; return P + m * e
    A, B = rentre_(O, .11), rentre_(I, -.05); G = [(O, .02), (O, -.012), (A, -.045), (A * .67 + B * .33, -.047), (A * .33 + B * .67, -.047), (B, -.045), (I, -.028), (I, .006)]; n = len(O); V = [pt(s, l, c, z) for P, z in G for s, l in P]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(G) - 1) for j in range(n)]; U = [[(G[k // n][0][k % n][1] + 40, G[k // n][0][k % n][0] + 60) for k in f] for f in F]
    p = Piece().ajoute(V, F, U, EXT); p.angle = 30.0; return p
''')
# ---- loquets : 4,55 in
t=rem(t,'"""Loquet affleurant de 107 x 23 mm :','"""Loquet affleurant de 116 x 23 mm [P] :')
t=rem(t,'L, H, f = 2.10, .46, "inox"; p = Piece()','L, H, f = 2.275, .46, "inox"; p = Piece()')
t=rem(t,'lame(g + [-1.10], .035, .12, -.020, .02, f) + lame([.47, 1.2] + [-a for a in g], .035, .12, -.020, .02, f)','lame(g + [-1.19], .035, .12, -.020, .02, f) + lame([.51, 1.3] + [-a for a in g], .035, .12, -.020, .02, f)')
t=rem(t,'lame([-1.085, 0, .455], .035, .12, -.012, .02, "rouge_vif") + lame([-1.065, 0, .435], .035, .12, -.026, .02, f, .048, .004)','lame([-1.175, 0, .495], .035, .12, -.012, .02, "rouge_vif") + lame([-1.155, 0, .475], .035, .12, -.026, .02, f, .048, .004)')
t=rem(t,'for a in (-1.90, 1.90) for b in (-.375, .375)]','for a in (-2.06, 2.06) for b in (-.375, .375)]')
t=rem(t,'return p + _lame(c, s, y, (-1.95, 0, 1.95), lambda a: -.40','return p + _lame(c, s, y, (-2.12, 0, 2.12), lambda a: -.40')
# ---- goutte peinte
t=rem(t,'"""Petit event en demi-ogive, ouvert vers l\'arriere, en tole polie."""','"""Petit event en demi-ogive, ouvert vers l\'arriere, peint comme le capot [P] : saillie de 0,45 in relevee sur 98wab3 et 09juco."""')
t=rem(t,'S0, S1, Y0, l, h, e = 58.60, 60.40, -.30, .785, 1.05, .075','S0, S1, Y0, l, h, e = 59.00, 60.80, -.30, .785, .45, .060')
t=rem(t,'M.append("interieur_noir" if i > 7 else "inox_poli")','M.append("interieur_noir" if i > 7 else EXT)')
t=rem(t,'(S1 - .075, S1), lambda s: -l + .02, lambda s: l - .02, -.055, .02, "inox_poli", 0)','(S1 - .06, S1), lambda s: -l + .02, lambda s: l - .02, -.035, .02, EXT, 0)')
# ---- prise de parc : plus de trait ni de fausses vis ; la platine NACA prend leur place
t=rem(t,'''    q = plaque(1, 65.45, -20.6, np.linspace(-2.2, 2.2, 5), np.linspace(-2.45, 2.45, 6), -.016, .02, EXT, 0.0); l = abscisse(66.7, y=-19.2)
    out["CAPOT_INF"] = q + pose_vis(Piece(), 66.7, l, 1, .24).T(tra(*(normale(66.7, l, 1) * .016)))
    return out''','''    out["CAPOT_INF"] = platine_naca()
    return out''')
t=rem(t,"l'attache, l'event en demi-ogive ; trappe basse a gauche.","l'attache, l'event en demi-ogive ; platine de l'entree NACA a gauche.")
# ---- drains : la paire reculee et rentree
t=rem(t,'.T(au_ventre(14.08, -62.4))','.T(au_ventre(13.25, -63.95))')
assert t.count('au_ventre(14.62, -63.6)')==2; t=t.replace('au_ventre(14.62, -63.6)','au_ventre(13.50, -64.87)')
t=rem(t,'"""Dessous du capot, a gauche, a l\'exterieur du joint longitudinal : mat de drainage noir, tube blanc, purge a corps six pans. Releves sur la photo de face de N964AR ; cotes de profondeur a 0,5 in pres."""','"""Dessous du capot, a gauche : mat de drainage noir, tube blanc, purge a corps six pans. Releves sur la photo de face de N964AR ; [P] mat et tube replaces sur 98wab3 et N330KT (tube a x 13,4 et a -65,2, a 0,4 in pres), devant la vis de la platine de sortie ; purge : profondeur a 0,5 in pres au mieux."""')
# ---- rivets du bord de levre
t=rem(t,'m = 76                                                 # une rangee de rivets affleurants devant la bague','m = 156                                                # [P] une rangee de rivets affleurants devant la bague, au pas de 0,6 in')
t=rem(t,'revolution([(-.012, .125), (.006, .122), (.006, .098), (.000, .090), (.004, .0)], 10, "levre_interieure")','revolution([(-.012, .112), (.007, .108), (.002, .086), (.004, .0)], 8, "levre_interieure")')
ecrit("pieces_capot.py",t,nl)
# ---- volets du separateur : noir mat, charniere discrete
t,nl=lit("pieces_alentour.py")
t=rem(t,'    f = "alu_brut"; X = lambda y, s: repere(ps(0, y, s), (1, 0, 0), (0, 0, -1)); p = Piece(); q = Piece(); xv = 9.0','    f = n_ = "interieur_noir"; X = lambda y, s: repere(ps(0, y, s), (1, 0, 0), (0, 0, -1)); p = Piece(); q = Piece(); xv = 9.0; xc = 7.05      # [V] fond du conduit tout noir ; xc : flanc du conduit, au dela les axes sont en acier nu')
t=rem(t,'tige(-7.9, xv + .22, .16, 10, "acier_usine").T(X(y1, s1))','(tige(-7.9, xc, .16, 10, n_) + tige(xc, xv + .22, .16, 10, "acier_usine")).T(X(y1, s1))')
t=rem(t,'aux(rivet(.09), [(x, y) for y in (-2.25, 2.35) for x in np.arange(-5.6, 5.7, 1.4)], .02).T(_rampe())','aux(rivet(.09), [(x, y) for y in (-2.25, 2.35) for x in np.arange(-5.6, 5.7, 1.4)], .02).finition(n_).T(_rampe())')
t=rem(t,'somme([tige(x - .55, x + .55, .17, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90)) for x in (-5.0, -1.7, 1.7, 5.0)]) + tige(-7.9, xv + .22, .10, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90))','somme([tige(x - .55, x + .55, .17, 10, n_).T(_rampe(-2.62, .12) @ rot("Y", 90)) for x in (-5.0, -1.7, 1.7, 5.0)]) + (tige(-7.9, xc, .10, 10, n_) + tige(xc, xv + .22, .10, 10, "acier_usine")).T(_rampe(-2.62, .12) @ rot("Y", 90))')
ecrit("pieces_alentour.py",t,nl); print("ecrit")
