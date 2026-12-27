OVALE = [(2.14 + .285 * math.copysign(abs(math.cos(t)) ** .88, math.cos(t)), .56 * math.copysign(abs(math.sin(t)) ** .88, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]      # petites fenetres vues du fuselage : trou ovale de r 1,86 a 2,42 [P] photo b, face du voile redressee


def jante_int():
    """Voile a six bras : trois grandes fenetres traversantes, trois poches dont le fond est perce d'un trou ovale"""
    N = 48; n0 = 24; H = 48; p = tournee([(ZS, 3.594), (-JEU / 2, 3.76), (-JEU / 2, 3.862), (-1.20, 3.85), (-1.60, 4.0), (-2.29, 4.025), (-2.39, 4.13), (-2.39, 4.45), (-2.465, 4.70), (-2.61, 4.845), (-2.78, 4.88), (-2.885, 4.88), (-2.93, 4.84), (-2.93, 4.74), (-2.875, 4.63), (-2.54, 4.02), (-2.45, 3.89), (-2.21, 3.83), (-2.17, 3.77), (-1.36, 3.585), (ZF, 3.562)],
                                  [n0] * 7 + [N] * 14, [F] * 9 + [LV] * 5 + [F] * 6, seuil=40)
    p = p + tournee([(ZF, RH), (-1.28, 1.60), (-2.36, 1.50), (-2.41, 1.455), (-2.41, 1.345), (-2.08, 1.283), (-2.08, 1.072), (ZPO, 1.072)], [H] * 4 + [24] * 4, [F] * 4 + ["alu_brut"] * 3, seuil=40, dec0=20000)
    etoile, largeur, haut, fond, trous, trous_f = [], [], [], [], [], []; m_ = lambda P: [(x, -y) for x, y in P]
    for k in range(6):
        c = 45 + 60 * k; T = lambda P: tourne2(P, c); grand = k % 2 == 0; dec = 30000 + 200 * k; ha = T(sym((GRANDE if grand else PETITE) + COTE)); arc = [moyeu_pt(c + a) for a in np.arange(-22.5, 22.6, 7.5)]; h = z3(ha, ZS); n = len(ha)
        haut += ha + [T([BOUT])[0], polaire(POINTE, c + 30), tourne2(m_([BOUT]), c + 60)[0]]
        if grand:
            demi = GRANDE_F + COTE + PIED; w = [.045] * (len(demi) - 2) + [.035, .018]; w = w[:0:-1] + w; C = T(sym(demi)); m0, m1 = arc[0], arc[-1]; etoile += [m0] + C + [m1]; largeur += [0] + w + [0]
            fond += T(m_([COTE[-1], PIED[0], PIED[1]])) + arc + T([PIED[1], PIED[0], COTE[-1]]); b = z3(C, [ZF + v for v in w]); q = len(b); p = p + bande_ouverte(h[1:n - 1], b[3:q - 3], F, dec)      # parois de la fenetre
            for h0, h1, b0, b1 in ((h[1], h[0], b[3], b[2]), (h[-2], h[-1], b[-4], b[-3])): p = p + polygone([h0, h1, (*h1[:2], ZPO), b1, b0], F, dec + 60)
            for a, zz in (([m0, *C[:3]], [ZF, *[v[2] for v in b[:3]]]), ([*C[-3:], m1], [*[v[2] for v in b[-3:]], ZF])): p = p + bande_ouverte(z3(a, ZPO), z3(a, zz), F, dec + 70)      # pied du bras, sous le fond du moyeu
            p = p + bande_ouverte(z3(arc, ZPO), z3(arc, ZF), F, dec + 80)
        else:
            etoile += [moyeu_pt(c + a) for a in np.arange(-30, 30.1, 7.5)]; largeur += [0] * 9; fond += ha; p = p + bande_ouverte(h, z3(ha, ZPO), F, dec)
            o = T(OVALE); e = T([(2.14 + (x - 2.14) * 1.20, y * 1.10) for x, y in OVALE]); trous.append(o); trous_f.append(e); p = p + bande_ouverte(z3(o, ZPO), z3(o, ZF + .07), F, dec + 30, True) + bande_ouverte(z3(o, ZF + .07), z3(e, ZF), F, dec + 45, True)
        fond += [T([BOUT])[0], polaire(POINTE, c + 30), tourne2(m_([BOUT]), c + 60)[0]]
        e = [T(COTE[-1:])[0], T([BOUT])[0], polaire(POINTE, c + 30), *tourne2(m_([BOUT, COTE[-1]]), c + 60)]; p = p + bande_ouverte(z3(e, ZS), z3(e, ZPO), F, dec + 85)
    ch = decale(etoile, largeur); p = p + bande_ouverte(z3(ch, ZF), z3(etoile, [ZF + v for v in largeur]), F, 32000, True)
    bos = [boucle(.41, 14, *polaire(RT, t)) for t in T_TIRANTS]
    p = p + plan([boucle(3.562, N), ch] + bos + trous_f, ZF, F, 34000) + plan([boucle(3.594, n0), haut], ZS, F, 35000) + plan([fond, boucle(1.072, 24)] + trous, ZPO, F, 36000)
    for i, t in enumerate(T_TIRANTS): s = boucle(.375, 14, *polaire(RT, t)); p = p + paroi(bos[i], ZF, s, -1.36, F, 37000 + 20 * i) + plan([s], -1.36, F, 38000 + 5 * i)      # bossages sous les ecrous
    return lisse(p, 40)


def valve():
    """valve de gonflage au travers du voile : embase sombre, bague claire, bouchon jaune [P] photo b, zone agrandie"""
    q = revolution([(-.02, 0), (-.02, .36), (.17, .36), (.21, .31), (.21, 0)], 16, "acier_sombre", seuil=50) + revolution([(.20, 0), (.20, .175), (.43, .175), (.43, 0)], 10, "inox")
    return q + revolution([(.41, 0), (.41, .20), (.98, .195), (1.08, .13), (1.09, 0)], 14, "jaune_vif", seuil=40)


def champ_corps():
    I = np.eye(4); D = CONTOUR; C = adouci(D + [(-x, y) for x, y in D[:0:-1] if x > 0], [0, .0, .25, .25, .12, .10, .25, .25, .25, .3, .5, .5, .06, .12, .12, 0] + [.12, .12, .06, .5, .5, .3, .25, .25, .25, .10, .12, .25, .25, 0][:len([1 for x, y in D[:0:-1] if x > 0])], 15)
    f = prisme(C, I, -1.085, 0, .07); m = lambda x: (lambda g: (lambda Q: g(np.column_stack([np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]]))))(x)      # symetrie gauche-droite
    for a in A_PISTONS[:3]: x, y = polaire(3.52, a); f = union(f, m(cylindre((abs(x), y, -1.085), (abs(x), y, -.06), .95, .06, .74)), r=.05)      # chambres des pistons : cones plus larges au dos [O] contour arriere de la vue Parker
    f = union(f, m(cylindre((4.155, .77, -.97), (4.155, .77, -.23), .36, .05)), r=.10)                                                    # bossages des temoins d'usure
    P, A = np.array(PORT), np.array(AXE_PORT); f = union(f, m(pave(repere(P - .55 * A + (0, 0, -.03), A), 1.10, .96, 1.10, .09)), r=.03)      # raccords, en relief sur la face
    f = union(f, tourne([(-1.95, 0), (-1.95, 1.22), (-1.90, 1.27), (-1.0, 1.36), (-1.0, 0)], I), r=.12)                                    # moyeu arriere, sur l'essieu
    f = moins(f, tourne([(.5, 0), (.5, 3.19), (0, 2.81), (-.73, 2.13), (-.87, 1.95), (-.905, 1.82), (-1.03, 1.52), (-1.10, 1.46), (-1.32, 1.46), (-1.32, 0)], I), r=.05)      # cuvette
    f = moins(f, prisme([(-1.75, 0), (1.75, 0), (1.75, 4.5), (-1.75, 4.5)], I, -.845, .5, .02), r=.05)                                      # passage de la demi-fourche, 3,5 in
    f = moins(f, cylindre((0, 4.194, -2), (0, 4.194, 1), 1.484, .01), r=.05)                                                               # haut de la paroi arriere, creux
    f = moins(f, m(prisme(adouci([(1.60, 2.05), (2.68, 2.05), (2.68, 3.9), (1.60, 3.9)], [.10, .30, 0, 0]), I, -.25, .5, .02)), r=.03)      # logement des cales
    for a in A_BOULONS: x, y = polaire(1.99, a); f = moins(f, cylindre((x, y, -1.045), (x, y, .3), .30, .02), r=.03)
    f = moins(f, cylindre((0, 0, -2.2), (0, 0, 0), .835, .01), r=.02); f = moins(f, m(cylindre(P + .02 * A, P + .4 * A, .43, .01)), r=.02)
    return f, []
