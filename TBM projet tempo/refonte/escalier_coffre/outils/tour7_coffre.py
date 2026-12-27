# -*- coding: utf-8 -*-
"""tour 7, module coffre : applique les corrections du juge sur la sauvegarde avant/tour7_*.py (relancable)."""
import re, sys
R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; A = R + "escalier_coffre/avant/tour7_"; D = R + "avion/src/fuselage/"
def lis(n): return open(A + n + ".py", encoding="utf-8").read()
def ecrit(n, s): open(D + n + ".py", "w", encoding="utf-8", newline="\n").write(s)
def change(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)
s = lis("pieces_fus_coffre")

# 1. doublure de la porte
i = s.index('    L.append(d_(une_face(T.tole("SOUTE_PORTE_DOUBLURE"'); j = s.index("\n", i); s = s[:i] + "    L += doublure()" + s[j:]
s = change(s, "def porte():\n", '''def doublure():
    """panneau interieur de la porte : plaque garnie de le meme feutre que le coffre, deux grands creux emboutis separes par une nervure, galon cousu au pourtour, vis a cuvette. Plaque feutree, bord clair, placard [V] LVYd ; creux, galon, vis [E] : la photo est trop sombre pour les montrer ou les exclure."""
    C = T.direct(T.decale(echantillon(CS, PAS_C, 2.4), -.95)); Z = lambda o: -1.045 if o <= 0 else None; F_ = "garniture_grise"
    def nappe_(ext, trous, d): P, t, _, _ = T.triangule(ext, trous, (2.8, 4.2)); return Piece().ajoute(KS.point(P, d), [tuple(int(i) for i in q)[::-1] for q in t], [[(-P[int(i)][0], P[int(i)][1]) for i in q[::-1]] for q in t], F_)
    def rang(C0, prof):
        n = len(C0); L_ = [T.decale(C0, e) for e, _ in prof]; V = np.concatenate([KS.point(c, d) for c, (_, d) in zip(L_, prof)]); f, u = [], []
        for q in range(len(prof) - 1):
            for i in range(n): k = [(q, i), (q + 1, i), (q + 1, (i + 1) % n), (q, (i + 1) % n)]; f.append(tuple(a * n + b for a, b in k)); u.append([(-L_[a][b][0], L_[a][b][1]) for a, b in k])
        return Piece().ajoute(V, f, u, F_)
    cr = [T.serre(T.direct(T.arrondi([(u0, -77.80), (u1, -77.80), (u1, -89.10), (u0, -89.10)], CREUX_R, .52)), 2.8, 4.2) for u0, u1 in CREUX]
    p = nappe_(C, cr + fentes(), -1.045) + rang(C, [(0, -1.045), (.016, -1.035), (.022, -.985)][::-1])
    for c in cr: p += rang(c, [(0, -1.045), (-.035, -1.036), (-.080, -1.000), (-.150, -.868), (-.200, -.822), (-.300, -.800)][::-1]) + nappe_(T.decale(c, -.300), [], -.800)
    p = B.propre(p); v = np.asarray(p.v)                                          # toutes les faces regardent le coffre
    for i, f in enumerate(p.f):
        q = v[list(f)]; w = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0)
        if w[0] > 0 and abs(w[0]) > .15 * np.linalg.norm(w): p.f[i] = tuple(f)[::-1]; p.uv[i] = list(p.uv[i])[::-1]
    p.sens = True; p.angle = 55.0; L = [d_(p, "SOUTE_PORTE_DOUBLURE", PO, "Panneau intérieur de la porte : feutre gris sur une plaque emboutie de deux creux, fendue au droit des loquets", "[V] LVYd plaque feutrée ; [E] teinte (dans l'ombre sur la photo), creux et nervure", (5, 0, 0), ouvert=1, **FEUTRE)]
    G_ = T.decale(C, -.30); N = -KS.normale(G_); r = RB.ruban(KS.point(G_, -1.045), N, "passepoil_sombre", section=RB.bombe(.36, .060, 3), ferme=True); L.append(d_(r, "SOUTE_PORTE_GALON", PO, "Galon tissé cousu tout autour du panneau de la porte", "[E]", (4.6, 0, 0), atlas="R", ouvert=1))
    Q = T.decale(C, -.78); Q = np.r_[Q, Q[:1]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = (np.arange(16) + .5) * l[-1] / 16; X = np.stack([np.interp(t, l, Q[:, k]) for k in (0, 1)], 1); X = X[[min(abs(x[0] + 10.4) + 9 * (min(abs(x[1] + 77.0), abs(x[1] + 89.5)) > 1.2), 9) > .75 for x in X]]
    L.append(d_(tetes([(q, n, 37 * i) for i, (q, n) in enumerate(zip(KS.point(X, -1.046), -KS.normale(X)))], .30), "SOUTE_PORTE_VIS", PO, "Vis à cuvette du panneau de la porte", "[E]", (4.4, 0, 0), atlas="U", ouvert=1)); return L


CREUX, CREUX_R = [(-2.75, 2.95), (-9.05, -3.75)], 1.30                            # etendue (u, u) des deux creux ; la bande du haut garde le placard et la ferrure du compas, celle du bas les loquets


def porte():
''')
s = change(s, "cais = cais + oriente(lame(Q, X)) + oriente(somme([corps.T(R) for R, _ in PENES]))", '''entree = couronne(T.decale(T.direct(np.array(rect(.86, .34, .07, .64, 0, 45))), .125), T.direct(np.array(rect(.86, .34, .07, .64, 0, 45))), -1.120, -1.000, "alu_brosse")      # entree de pene : platine claire autour de la fente
    cais = cais + oriente(lame(Q, X)) + oriente(somme([corps.T(R) + entree.T(R) for R, _ in PENES]))''')

# 6. ferrure du compas
i = s.index("    pl = bloc([(-.52, 0)"); j = s.index("    w = Q + [0, 0, F.A_PAREFEU", i)
s = s[:i] + '''    lug = np.array([[0, 0, 1.0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]); Mo = repere(X, -N, (0, 0, 1)) @ tra(-.47, 0, .035)      # la platine reste a plat sur le panneau, la patte penche
    pl = bloc([(-.46, .02), (.46, .02), (.42, .22), (.29, h - .12), (.28, H - .20), (.17, H - .05), (.07, H), (-.07, H), (-.17, H - .05), (-.28, H - .20), (-.29, h - .12), (-.42, .22)], -.095, .095, .030, "alu_brosse", bas=.030).T(Mp @ lug)
    pl += bloc(rect(1.62, 1.46, .20, -.12, 0, 30), .0, .185, .035, "alu_brosse").T(Mo) + bloc(rect(.50, .98, .12, 0, 0, 45), .16, .33, .09, "alu_brosse").T(Mo) + somme([VIS6(.125, .17, .27).T(Mo @ tra(x, y, 0)) for x in (-.70, .47) for y in (-.50, .50)]) + ecrou_(.36, .14).T(Mp @ repere((-.090, q[1], q[2]), (-1, 0, 0)))
    e = float(q[0]); pl += rotule_male(P, (0, 0, -1), e - .02) + tige(.200, e - .080, .165, 12, "visserie", .02).T(repere(P, (0, 0, -1))); L.append(d_(pl, "SOUTE_COMPAS_FERRURE_PORTE", PO, "Ferrure du compas sur la porte : patte épaisse en alliage sur sa platine à quatre vis, rotule d'acier, à 80 mm du bord avant", "[M] LVYd : place, hauteur, inclinaison ; [E] épaisseur, platine, vis", (7, 0, 2)))
''' + s[j:]

# 11. cadre : filet de joint sombre sur l'arete interieure de la levre, vis
s = change(s, 'fins = ["joint_noir"] * 3 + ["cadre_porte_gris"] * 9 +', 'fins = ["joint_noir"] * 3 + ["cadre_porte_gris"] * 5 + ["joint_caoutchouc"] * 3 + ["cadre_porte_gris"] +')
s = change(s, "return L\n\n\n# ================================================================== 2. porte", '''
    X = T.serre(CS, .2, .2); W = T._dehors(X, True); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; i = [int(np.argmin(np.abs(k - v))) for v in (np.arange(18) + .5) * k[-1] / 18]; i = [a for a in i if min(abs(X[a, 0] - u_de(R)) + (3 if (X[a, 1] > -83) != av else 0) for R, av in PENES) > .8 and W[a, 0] < .55]
    o = KS.point(X[i] - .516 * W[i], -.785); n = KS.point(X[i] - .80 * W[i], -.785) - o; n /= np.linalg.norm(n, axis=1, keepdims=True); L.append(d_(tetes([(a, b, 53 * c) for c, (a, b) in enumerate(zip(o, n))], .26), "SOUTE_CADRE_VIS", FU, "Vis de fixation du cadre du coffre, sur la face intérieure de la lèvre", "[E]", (6.5, 0, 0), atlas="U", ouvert=1)); return L


# ================================================================== 2. porte''')

# 3. feutre : bordures
s = change(s, '"bord_moquette", section=s)', '"passepoil_sombre", section=s)', 3)
s = change(s, '    L.append(d_(p, "SOUTE_MOQUETTE_BORD"', '''    c2 = np.r_[[(x0 - .20, Y_SOL)], q[1:-1]]; w = np.gradient(c2, axis=0); w /= np.linalg.norm(w, axis=1, keepdims=True); w = np.stack([w[:, 1], -w[:, 0]], 1); w *= np.sign(w[:, 1:].sum()); u8 = c2[(c2[:, 0] > -9.6)]; w = w[(c2[:, 0] > -9.6)]; ro = [(.085 * math.sin(math.radians(b)), .085 * math.cos(math.radians(b)) - .02) for b in (-95, -48, 0, 48, 95)]      # galons au pied des parois et le long des aretes de la bosse
    p += RB.ruban(np.c_[u8 + .03 * w, a_arriere(u8[:, 1]) + .03], np.c_[w, np.ones(len(w))], "passepoil_sombre", section=ro) + RB.ruban(np.c_[u8 + .03 * w, np.full(len(w), A_AV - .03)], np.c_[w, -np.ones(len(w))], "passepoil_sombre", section=ro)
    b0 = np.array(BOSSE); k = len(b0) // 2; m0, m1 = k // 2, k + k // 2; d0 = np.gradient(b0, axis=0); d0 /= np.linalg.norm(d0, axis=1, keepdims=True); d0 = np.stack([-d0[:, 1], d0[:, 0]], 1); d0 *= np.sign(d0[-1, 1])
    for i in (m0, m1): p += RB.ruban(np.array([(b0[i, 0], b0[i, 1], A_AV - .12 + f * (float(a_arriere(b0[i, 1])) - A_AV + .24)) for f in (0, .5, 1)]), np.c_[np.tile(d0[i], (3, 1)), np.zeros(3)], "passepoil_sombre", section=[(-.17, -.02), (-.13, .035), (0, .050), (.13, .035), (.17, -.02)])
    L.append(d_(p, "SOUTE_MOQUETTE_BORD"''')
s = change(s, '"Bordure tissée du feutre, le long de l\'ouverture du coffre", "[V] LVY1 ; [E] largeur"', '"Galon tissé du feutre : ouverture, pied des parois, arêtes de la bosse", "[V] LVY1 ouverture ; [E] largeur, pied des parois et arêtes"')

# 5. appareillage electrique : chaque fil a ses deux bouts
i = s.index("    p += tige(0, 3.24, .11, 10, \"soute_kaki\")"); j = s.index("    s = oriente(elec + p); s.sens = True; L.append(d_(s, \"SOUTE_ELEC\"", i)
s = s[:i] + '''    M = repere((13.10, Y_TAB + .08, -86.95), (0, 1, -.188), (1, 0, 0)); p += tige(0, 5.80, .11, 8, "soute_kaki").T(M) + revolution([(0, 0), (0, .30), (.10, .30), (.16, .16), (.16, 0)], 10, "soute_kaki").T(M); elec += p      # tringle : du dessus de la tablette au plafond
    p = Piece(); W4 = ((-.08, 0), (.06, .10), (.33, .02), (.45, .13)); T4 = lambda dy, da: [(16.75, 9.42 + dy, A_AV - .28), (15.6, 8.96 + dy, -77.39 + da), (14.6, 8.55 + dy, -78.85 + da), (13.95, 8.36 + dy, -79.85 + da), (13.32, 8.20 + max(0.0, dy) * .55, -80.88 + da), (12.8, 7.99 + max(0.0, dy) * .55, -81.6 + da), (11.9, 7.96 + max(0.0, dy) * .55, -82.6 + da)]
    for dy, da in W4: p += B.cable(T4(dy, da), .085, 6, "cable_blanc", 1.1)
    p += revolution([(-.02, 0), (-.02, .56), (.09, .56), (.11, .44), (.40, .42), (.44, .36), (.44, 0)], 12, "nickel", seuil=40).T(repere((16.75, 9.61, A_AV + .03), (0, 0, -1), (0, 1, 0)))      # passe-cloison du faisceau
    A4 = [np.array(souple([np.array(q) for q in T4(.19, .06)], .5))]
    for f in (.22, .52): a = A4[0]; i = int(f * len(a)); p += revolution([(-.09, .375), (-.09, .425), (.09, .425), (.09, .375)], 10, "noir_satin", ferme=True).T(repere(a[i], a[i + 1] - a[i - 1], (0, 1, 0)))
    for c, d, Q in (((13.05, 9.18, -80.76), (.39, .57, -.72), [(13.98, 9.98, -82.10), (13.85, 9.20, -82.55), (13.42, 8.50, -82.05), (12.98, 8.32, -81.45), (12.3, 8.30, -81.9)]), ((12.95, 9.06, -83.68), (.73, .68, -.08), [(14.10, 10.06, -83.78), (14.15, 9.30, -83.30), (13.52, 8.42, -82.85), (12.95, 8.26, -82.35), (12.2, 8.24, -82.5)]), ((12.95, 8.91, -85.50), (.87, .15, -.46), [(14.25, 8.98, -86.12), (14.15, 8.52, -85.40), (13.55, 8.25, -84.30), (13.00, 8.20, -83.30), (12.2, 8.20, -83.0)])):
        g = B.norme(np.array(d)); e = np.array(c); p += B.cable([e + .80 * g, e + 1.12 * g] + Q, .115, 7, "gaine_noire", .55) + revolution([(.0, .22), (.0, .19), (.10, .17), (.30, .135), (.30, .10)], 10, "noir_satin").T(repere(e + 1.0 * g, g))      # le cable de chaque fiche rejoint le faisceau blanc et passe sous le coffret
    af = float(a_arriere(8.55)); pc = np.array([20.15, 8.55, af])                                       # les deux fils du contact de porte et du plafonnier : du bandeau a la paroi arriere
    for x, da in ((22.75, 0.0), (22.35, .22)): p += B.cable([(x, 7.44, -87.75 + da), (x - .10, 7.78, -87.95 + da), (x - .75, 8.12, -88.45 + da), (20.95 - .3 * da, 8.34 + .3 * da, -89.35 + da), (20.25 + .4 * da, 8.50 + .4 * da, af + .75), (20.15 + .4 * da, 8.50 + .4 * da, af - .02)], .050, 6, "cable_blanc", .6) + revolution([(0, 0), (0, .13), (.10, .12), (.16, .06), (.16, 0)], 8, "noir_satin").T(repere((x, 7.42, -87.75 + da), (0, 1, 0), (1, 0, 0)))
    p += revolution([(-.02, 0), (-.02, .32), (.06, .32), (.09, .27), (.16, .24), (.16, 0)], 12, "caoutchouc_noir", seuil=40).T(repere(pc + [.04, .0, 0], (0, 0, 1), (0, 1, 0)))
''' + s[j:]
s = change(s, "avec ses connecteurs blancs, sa tringle et son faisceau de fils blancs", "avec ses trois fiches, sa tringle et son faisceau de fils blancs qui sort par un passe-cloison")

# 11. sangles : surpiqures
s = change(s, '    L.append(d_(s, "SOUTE_SANGLES", FU', '''    L.append(d_(sp, "SOUTE_SANGLES_COUTURE", FU, "Surpiqûres claires des sangles d'arrimage", "[E]", (0, 5.2, 0), atlas="U", ouvert=1))
    L.append(d_(s, "SOUTE_SANGLES", FU''')
s = change(s, "        xk = 15.65; yk = float(plat_(xk))", '''        for w_ in (-.36, .36): k = slice(10, 9 + 9 + 13); z = q[k]; sp += RB.ruban(np.c_[z + .054 * n[k], np.full(len(z), a + w_)], np.c_[n[k], np.zeros(len(z))], "couture_claire")
        xk = 15.65; yk = float(plat_(xk))''')
s = change(s, "    p = Piece(); s = Piece(); lg = [(-.5, 0)", "    p = Piece(); s = Piece(); sp = Piece(); lg = [(-.5, 0)")

# 4. housses
i = s.index("    def g2(P): x, y, a = P[:, 0], P[:, 1], P[:, 2]; return g(P)"); j = s.index("\n\ndef verrou():", i)
s = s[:i] + '''    ys = np.array([yb, yb + .5, yb + 1.6, -4.6, -2.2, -.7, .35, 1.0, 1.35, 1.75, 2.35, 2.75]); ra = np.array([2.7, 3.25, 3.55, 3.60, 3.25, 2.45, 1.45, .72, .58, .78, 1.12, 1.20]); rx = np.array([1.7, 2.05, 2.2, 2.2, 2.0, 1.65, 1.10, .62, .52, .66, .92, .96]); yc = 1.35; ac = -82.15
    def sac(P):
        """sac a coulisse : ventre mou, col serre par un cordon, collerette froncee au-dessus."""
        x, y, a = P[:, 0], P[:, 1], P[:, 2]; X = x + 6.35 + .10 * np.sin(.9 * y); Y = a - ac - .18 * np.sin(.7 * y + .6); t = np.arctan2(X, Y); fr = np.exp(-np.abs(y - yc) / 1.15); m = 1 + fr * (.17 * np.cos(9 * t + .7 * np.sin(2 * t)) + .07 * np.cos(17 * t)) + .035 * np.sin(3 * t + 1.1 * y) * (1 - fr) + .03 * np.sin(5 * t - .8 * y)
        A_, X_ = np.interp(y, ys, ra) * m, np.interp(y, ys, rx) * m; r = ((np.abs(Y) / A_) ** 2.4 + (np.abs(X) / X_) ** 2.4) ** (1 / 2.4); return np.maximum((r - 1) * np.minimum(A_, X_) * .9, np.maximum(yb - y, y - 2.62 - .16 * np.sin(4 * t)))
    V6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    o = soude(c.coule(h, (-4.6, yb - .37, -87.04), (1.0, 1.4, -75.9), "SOUTE_HOUSSES", 1500, "silicone_rouge", pas=.125, directions=V6), 38.0); o2 = soude(c.coule(sac, (-9.4, yb - .25, -86.3), (-3.6, 2.95, -78.0), "SOUTE_HOUSSES_SAC", 760, "rouge_vif", pas=.125, directions=V6), 38.0); s, z, u = Piece(), Piece(), Piece()
    sur = lambda L_, pas=.45: RB.sur_maillage(o, devant(o, np.array(souple([(.9, y, -a) for a, y in L_], pas))), dehors=(1, 0, 0))
    bord_ = [(77.05, -7.4), (77.18, -4.6), (77.72, -2.1), (78.50, -.62), (80.1, -.02), (82.1, .40), (83.9, .34), (85.62, -.28), (85.36, -2.6), (85.04, -4.9), (84.86, -7.4)]
    s += RB.ruban(*sur(bord_, .5), "passepoil_clair", section=RB.demi_rond(.060, 4, 200), leve=.01)                                                      # jonc clair cousu dans le bord
    fz = [(78.75, -1.75), (80.2, -1.22), (82.0, -.86), (83.7, -.98), (84.9, -1.40)]; Pz, Nz = sur(fz, .5); s += RB.ruban(Pz, Nz, "sangle_sombre", section=[(-.27, 0), (-.25, .035), (.25, .035), (.27, 0)]) + RB.ruban(Pz, Nz, "tresse", section=[(-.075, .03), (-.05, .065), (.05, .065), (.075, .03)])      # fermeture a glissiere : ruban et dents
    k = 2; e = Pz[k + 1] - Pz[k - 1]; Mz = repere(Pz[k] + .05 * Nz[k], Nz[k], e); z += bloc(rect(.42, .24, .05, pas=45), 0, .10, .025, "alu_brut").T(Mz) + bloc(rect(.60, .15, .05, -.42, 0, 45), .07, .11, .012, "alu_brut").T(Mz)
    ag = np.linspace(77.0, 85.05, 24); xs_ = []
    for dy in (-.45, -.2, 0, .2, .45): z_ = devant(o, np.array([(.9, -5.5 + dy, -a) for a in ag])); xs_.append(np.interp(ag, -z_[:, 2], z_[:, 0]))
    xs_ = np.max(xs_, 0); e_ = [0]                                                    # sangle tendue : elle passe de crete en crete, sans suivre les plis
    while e_[-1] < len(ag) - 1: i = e_[-1]; e_.append(i + 1 + int(np.argmax([(xs_[k] - xs_[i]) / (ag[k] - ag[i]) for k in range(i + 1, len(ag))])))
    Ps = np.array([(xs_[i] + .03, -5.5, -ag[i]) for i in e_]); Ps = np.r_[[Ps[0] + [-.55, 0, .16]], Ps, [Ps[-1] + [-.55, 0, -.12]]]; tg = np.gradient(Ps, axis=0); Ns = np.cross(np.tile([0, 1.0, 0], (len(Ps), 1)), tg); Ns *= np.sign(Ns[len(Ns) // 2, 0]); Ns /= np.linalg.norm(Ns, axis=1, keepdims=True)
    s += RB.ruban(Ps, Ns, "sangle_sombre", section=[(-.46, 0), (-.45, .045), (.45, .045), (.46, 0)])
    xb = float(np.interp(78.9, -Ps[::1, 2], Ps[:, 0])); xb2 = float(np.interp(79.3, -Ps[:, 2], Ps[:, 0])); Mb = repere((xb + .04, -5.5, -78.9), B.norme(np.array([.4, 0, xb2 - xb])), (xb2 - xb, 0, -.4)); z += somme([bloc([(x - .065, -.61), (x + .065, -.61), (x + .065, .61), (x - .065, .61)], 0, .13, .03, "noir_satin").T(Mb) for x in (-.42, 0, .42)]) + somme([bloc([(-.485, y - .065), (.485, y - .065), (.485, y + .065), (-.485, y + .065)], 0, .13, .03, "noir_satin").T(Mb) for y in (-.55, .55)])      # boucle a trois barres
    ap = np.linspace(77.95, 80.45, 22); xp = []
    for y in np.linspace(-3.85, -2.65, 7): z_ = devant(o, np.array([(.9, y, -a) for a in ap])); xp.append(np.interp(ap, -z_[:, 2], z_[:, 0]))
    xp = np.max(xp, 0); e_ = [0]
    while e_[-1] < len(ap) - 1: i = e_[-1]; e_.append(i + 1 + int(np.argmax([(xp[k] - xp[i]) / (ap[k] - ap[i]) for k in range(i + 1, len(ap))])))
    a8 = np.linspace(ap[0], ap[-1], 9); x8 = np.interp(a8, ap[e_], xp[e_]) + .07; x8[1:-1] = np.maximum(x8[1:-1], .25 * x8[:-2] + .5 * x8[1:-1] + .25 * x8[2:]); K_ = [np.stack([np.stack([x8 - d, np.full(9, y), -a8], 1) for y in (-3.82, -2.68)], 1) for d in (0, .05)]
    z += nappe(K_[0], K_[1], "rouge_vif"); m_ = K_[0][4].mean(0); w_ = np.cross([0, 1.0, 0], K_[0][5, 0] - K_[0][3, 0]); w_ = B.norme(w_ * np.sign(w_[0])); M_HOUSSE[:] = [(m_, w_, np.array([0, 0, -1.0]))]      # piece de toile lisse, cousue par-dessus les plis, qui porte le marquage
    t = np.linspace(0, 2 * PI, 15)[:-1]; co = np.stack([-6.35 - .10 * math.sin(.9 * yc) + .60 * np.sin(t), yc + .04 * np.sin(3 * t), ac + .18 * math.sin(.7 * yc + .6) + .66 * np.cos(t)], 1); s += RB.ruban(co, np.stack([np.sin(t), 0 * t, np.cos(t)], 1), "passepoil_clair", section=RB.demi_rond(.075, 4, 210), ferme=True)
    p0 = np.array([-5.76, yc - .02, ac + .25])
    for dy, da in ((-2.2, .55), (-2.7, -.25)): z += B.cable([p0, p0 + [.18, -.15, .08 * da], p0 + [.55, -.75, .55 * da], p0 + [.95, -1.45, .9 * da], p0 + [1.28, dy, da]], .055, 5, "couture_claire", .6) + revolution([(-.09, 0), (-.09, .07), (0, .095), (.09, .07), (.09, 0)], 7, "couture_claire").T(repere(p0 + [1.28, dy, da], (.3, -1, 0)))
    return [d_(o, "SOUTE_HOUSSES", FU, "Housse rouge des entrées d'air, pliée et rangée debout sur la bosse du plancher", "[M] LVY1 contour, coin pointu, grand pli ; [E] dos, profondeur", (0, 6, 0), densite=D_CUIR, detail="CUIR"), d_(o2, "SOUTE_HOUSSES_SAC", FU, "Sac rouge à coulisse des petites housses, derrière la grande", "[E]", (0, 7, 0), densite=D_CUIR, detail="CUIR"),
            d_(s, "SOUTE_HOUSSES_COUTURE", FU, "Jonc clair, fermeture à glissière et sangle de la housse rouge ; cordon du sac", "[E]", (0, 6, 0), atlas="R", ouvert=1), d_(oriente(z), "SOUTE_HOUSSES_FERRURES", FU, "Curseur de la fermeture, boucle à trois barres de la sangle, brins du cordon et pièce de toile marquée", "[E]", (0, 6.4, 0))]


M_HOUSSE = []
''' + s[j:]
s = change(s, "    pose(\"coffret_creme\", ", '''    if M_HOUSSE: pose("coffre_housse", "SOUTE_HOUSSES_FERRURES", M_HOUSSE[0][0], M_HOUSSE[0][1], M_HOUSSE[0][2], "Marquage blanc de la housse rouge", "[E]")
    pose("coffret_creme", ''')
s = change(s, "    DECORS[:] = etiquettes()\n    return cadre()", "    L = cadre()") if False else s
i = s.index("    DECORS[:] = etiquettes()\n    return "); s = s[:i] + s[i:].replace("    DECORS[:] = etiquettes()\n    return ", "    L = ", 1).rstrip("\n") + "; DECORS[:] = etiquettes(); return L\n"

# 7. levier de la trappe de parc
s = change(s, "trou = [(-.93 - j, -g + .10), (-.84, -g - j), (-.25 - j, -g - j), (-.25 - j, -w - j), (.92 + j, -w - j), (.92 + j, w + j),", "trou = [(-.93 - j, -g + .10), (-.84, -g - j), (-.25 - j, -g - j), (-.25 - j, -w - j), (.935 + j, -w - j), (.935 + j, w + j),")
s = change(s, "c.prisme(rect(1.17, .44, .05, .335), I, -.13, 0, .02)", "c.prisme(rect(1.14, .43, .05, .320), I, -.13, 0, .02)")
s = change(s, '30), -.50, -.055, .035, "garniture_claire", bas=.035)', '30), -.50, -.055, .035, "cadre_porte_gris", bas=.035)')
s = change(s, "(1.42, -.246), (1.49, -.28), (1.45, -.35), (.94, -.355)", "(1.17, -.243), (1.235, -.28), (1.20, -.35), (.94, -.355)"); s = change(s, "(-.30, -.26, -.40), (1.55, .26, .04)", "(-.30, -.26, -.40), (1.30, .26, .04)")      # bec raccourci : il ne depasse plus du bord de la trappe que de 4 mm, juste ce qu'il faut pour prendre sous la feuillure
s = change(s, 'pose("coffre_eps", "SOUTE_ELEC", (12.70, 9.82, -85.58)', 'pose("coffre_eps", "SOUTE_ELEC", (12.70, 11.35, -84.60)')
s = change(s, '"GPU_LOQUET_LEVIER", 900, "nickel"', '"GPU_LOQUET_LEVIER", 790, "nickel"')
# economies de triangles, sur des pieces du fond ou des ronds a trop de pans
i = s.index("def remorquage():"); j = s.index("def devant(", i); r = s[i:j]
for a, b in (('], 32, "rouge_peint", fins', '], 24, "rouge_peint", fins'), ('(X(10.3), 0)], 24, "rouge_peint")', '(X(10.3), 0)], 18, "rouge_peint")'), ('.40, 18, "rouge_peint", .06)', '.40, 14, "rouge_peint", .06)'), ('(X(20.78), .85)], 32, "plastique_blanc")', '(X(20.78), .85)], 24, "plastique_blanc")'), ('(X(10.38), .77)], 24, "inox_poli")', '(X(10.38), .77)], 18, "inox_poli")'), ('(1.88, .12)], 26, "caoutchouc_noir")', '(1.88, .12)], 18, "caoutchouc_noir")'), ('(.42, r - .02)], 20, "caoutchouc_noir")', '(.42, r - .02)], 14, "caoutchouc_noir")')): r = change(r, a, b)
s = s[:i] + r + s[j:]
s = change(s, 'an = G.tore(0, .47, .075, 18, 5, "inox")', 'an = G.tore(0, .47, .075, 14, 4, "inox")')
i = s.index("    p += somme([VIS6(.085, 2.62, 2.73)"); j = s.index("\n", i); s = s[:i] + s[j + 1:]
s = change(s, "p = balaye(P, .40, 8, ga)", "p = balaye(P, .40, 6, ga)"); s = change(s, "p += balaye(Q, .30, 8, ga)", "p += balaye(Q, .30, 6, ga)"); s = change(s, "r * .56, 7, ga, 1.6)", "r * .56, 5, ga, 2.0)")
s = change(s, 'p += B.cable(T4(dy, da), .085, 6, "cable_blanc", 1.1)', 'p += B.cable(T4(dy, da), .085, 5, "cable_blanc", 1.3)')
# --- allegement : le budget (45 000) compte aussi les etiquettes, dont 2 688 triangles pour les deux zones perforees
def allege(s):
    c = lambda a, b, n=1: change(s, a, b, n)
    s = c('p += balaye(P, .125, 7, "gaine_noire") + revolution([(-.30, 0), (-.30, .15), (.05, .23), (.05, 0)], 9,', 'p += balaye(P[::2] if len(P) % 2 else np.r_[P[:-1:2], P[-1:]], .125, 5, "gaine_noire") + revolution([(-.30, 0), (-.30, .15), (.05, .23), (.05, 0)], 7,')
    s = c('(.15, .146), (.15, .120)], 9, "cable_blanc")', '(.15, .146), (.15, .120)], 6, "cable_blanc")')
    s = c('+ Q, .115, 7, "gaine_noire", .55)', '+ Q, .115, 5, "gaine_noire", .95)'); s = c('(.30, .135), (.30, .10)], 10, "noir_satin")', '(.30, .135), (.30, .10)], 7, "noir_satin")')
    s = c('.050, 6, "cable_blanc", .6)', '.050, 4, "cable_blanc", 1.1)'); s = c('(.16, .06), (.16, 0)], 8, "noir_satin")', '(.16, .06), (.16, 0)], 6, "noir_satin")')
    s = c('(.14, .22)], 12, "nickel").T(M)', '(.14, .22)], 9, "nickel").T(M)'); s = c('(.86, .15), (.86, 0)], 16, "plastique_blanc"', '(.86, .15), (.86, 0)], 11, "plastique_blanc"')
    s = c('T4(dy, da), .085, 5, "cable_blanc", 1.3)', 'T4(dy, da), .085, 4, "cable_blanc", 1.6)'); s = c('(.09, .425), (.09, .375)], 10, "noir_satin", ferme=True)', '(.09, .425), (.09, .375)], 8, "noir_satin", ferme=True)')
    s = c('"SOUTE_HOUSSES", 1500,', '"SOUTE_HOUSSES", 1280,'); s = c('"SOUTE_HOUSSES_SAC", 760,', '"SOUTE_HOUSSES_SAC", 560,'); s = c('*sur(bord_, .5), "passepoil_clair", section=RB.demi_rond(.060, 4, 200)', '*sur(bord_, .8), "passepoil_clair", section=RB.demi_rond(.060, 3, 200)')
    s = c('Pz, Nz = sur(fz, .5)', 'Pz, Nz = sur(fz, .8)'); s = c('section=RB.demi_rond(.075, 4, 210)', 'section=RB.demi_rond(.075, 3, 210)'); s = c('.055, 5, "couture_claire", .6)', '.055, 4, "couture_claire", 1.0)')
    s = c('"SOUTE_LOQUET_%s_LEVIER" % k, 880,', '"SOUTE_LOQUET_%s_LEVIER" % k, 720,'); s = c('"SOUTE_BARRE_FOURCHE", 1430,', '"SOUTE_BARRE_FOURCHE", 1300,')
    s = c('.275, 11, "silicone_orange")', '.275, 9, "silicone_orange")', 2); s = c('for b in (-95, -48, 0, 48, 95)]', 'for b in (-95, 0, 95)]')
    s = c('CREUX_R, .52)), 2.8, 4.2)', 'CREUX_R, .70)), 2.8, 4.2)'); s = c('(.300, -.800)]' if '(.300, -.800)]' in s else '(-.150, -.868), (-.200, -.822), (-.300, -.800)]', '(-.165, -.850), (-.300, -.800)]')
    s = c('section=RB.bombe(.36, .060, 3), ferme=True)', 'section=RB.bombe(.36, .060, 2), ferme=True)'); s = c('tra(0, 0, -2.05); n = 28;', 'tra(0, 0, -2.05); n = 24;')
    s = c('(X(18.6), .69), (X(18.6), 0)], 24, "rouge_peint"', '(X(18.6), .69), (X(18.6), 0)], 20, "rouge_peint"'); s = c('(X(20.78), .92), (X(20.78), .85)], 24, "plastique_blanc")', '(X(20.78), .92), (X(20.78), .85)], 20, "plastique_blanc")')
    return s
s = allege(s)
ecrit("pieces_fus_coffre", s)

m = lis("mouv_fus_coffre"); m = change(m, 'D["GPU_LOQUET"] = Q @ F.matrice(*_axe(R_GPU, PIVOT_GPU), LEVIER * l)', 'D["GPU_LOQUET"] = Q @ F.matrice(*_axe(R_GPU, PIVOT_GPU), LEVIER * l * (1 - F.doux((k["porte"] - .03) / .20)))'); m = change(m, "    k = F.chrono(\"gpu\", e[\"gpu\"]); g, l = temps_loquet(k[\"loquet\"]);", "    # le levier se rabat dans la trappe des qu'on la bascule : il ne depasse plus dessous quand elle pend\n    k = F.chrono(\"gpu\", e[\"gpu\"]); g, l = temps_loquet(k[\"loquet\"]);"); ecrit("mouv_fus_coffre", m)

d = lis("dessins_fus_coffre"); d = change(d, "coffret_creme=(2.10, .48),", "coffret_creme=(2.10, .48), coffre_housse=(2.30, 1.02),")
d = change(d, "    # ---- plaques des deux boitiers sombres", '''    # ---- marquage au pochoir de la housse rouge [E] : lettres blanches, sans fond
    t = Toile("coffre_housse"); f = police(B, .150); t.texte(0, .36, "TBM 960", police(B, .200), blanc, "m", 1.28); t.barre(-1.08, 1.08, .175, .022, blanc); t.texte(0, .02, "ENGINE INLET", f, blanc, "m", 1.62); t.texte(0, -.21, "PITOT - STATIC", f, blanc, "m", 1.62); t.texte(0, -.42, "COVERS", police(B, .120), blanc, "m", .86); t.garde()

    # ---- plaques des deux boitiers sombres'''); ecrit("dessins_fus_coffre", d)
print("ecrit")
