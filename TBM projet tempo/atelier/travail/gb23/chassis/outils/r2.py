def feuille(nom, point, normale, C, trous=(), ep=3.0, b=.7, fin=JAUNE, aretes=(), dos=None, creux=False):
    """tôle pliée d'épaisseur ep dessinée à plat (mm) et portée sur sa forme par point(P) et normale(P) ; C : contour ; aretes : lignes de pli à respecter.
    trous : (u, v, rayon, segments, profondeur du bord tombé, arrondi) ; le bord tombé vers l'intérieur est d'un seul tenant avec la tôle ; creux : l'envers des bords tombés, enfermé dans un caisson, n'est pas construit. Rend un objet aux normales exactes."""
    C = T.direct(np.asarray(C, float)) * m; lig = [np.asarray(l, float) * m for l in aretes]; C = T._accroche(C, lig, .06); Ci = T.decale(C, -b * m); lig = [T._bouts(l, [Ci], (b * 1.6 + .5) * m) for l in lig]; cer = []
    for u, v, r, n, prof, a in trous: g = 2 * math.pi * np.arange(n) / n; cer.append((np.array([u, v]), np.stack([np.cos(g), np.sin(g)], 1), r, prof, a))
    P, tr, bo, _ = T.triangule(Ci, [(c + (r + a) * e) * m for c, e, r, pr, a in cer], (90.0, 90.0), lig); P = P / m; X, N = point(P), normale(P); k = len(P); V = [X, X - ep * N]; F = [tuple(t) for t in tr] + [tuple(t[::-1] + k) for t in tr]; NN = [N[i] for t in tr for i in t] + [-N[i] for t in tr for i in t[::-1]]
    UV = [tuple(P[i] * m) for t in tr for i in t] + [(-P[i][0] * m + 60, P[i][1] * m) for t in tr for i in t[::-1]]; M = [fin] * len(tr) + [dos or fin] * len(tr); nv = 2 * k; ou = 200.0

    def bande(I0, N0, I1, N1, larg, L, y, fi=fin):
        q = len(I0)
        for i in range(q): j = (i + 1) % q; F.append((I0[i], I1[i], I1[j], I0[j])); NN.extend([N0[i], N1[i], N1[j], N0[j]]); UV.extend([(ou + L[i], -y), (ou + L[i], -y - larg), (ou + L[i + 1], -y - larg), (ou + L[i + 1], -y)]); M.append(fi)
    # chant du pourtour : biseau, champ, biseau
    Cm = C / m; de = T._dehors(C); Xc, Nc = point(Cm), normale(Cm); D = point(Cm + de * .4) - Xc; D -= (D * Nc).sum(1, keepdims=True) * Nc; D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); q = len(C); i0 = np.arange(q) + nv; V.append(Xc - b * Nc); i1 = i0 + q; V.append(Xc - (ep - b) * Nc); nv += 2 * q; L = T.longueur(C); av = np.array(bo[0]); y = 0.0
    for A, NA, B, NB, l in ((av, Nc, i0, D, b), (i0, D, i1, D, ep - 2 * b), (i1, D, av + k, -Nc, b)): bande(A, NA, B, NB, l * m, L, y * m); y += l
    for (c, e, r, prof, a), bi in zip(cer, bo[1:]):
        ou += 40.0; e = e[::-1]; bi = np.array(bi); q = len(e); O = point(np.repeat(c[None], q, 0)); Nf = normale(np.repeat(c[None], q, 0)); E = point(c + e) - O; E /= np.linalg.norm(E, axis=1, keepdims=True); P0 = c + e * r; X0 = point(P0); X1 = point(c + e * (r + ep * .82)); L = np.r_[0, np.cumsum(np.full(q, 2 * r * math.sin(math.pi / q)))] * m
        idx = [np.arange(q) + nv + z * q for z in range(2 if creux else 3)]; V += [X0 - a * .8 * Nf, X0 - prof * Nf] + ([] if creux else [X1 - prof * Nf]); nv += len(idx) * q; y = 0.0; S = [(bi, Nf, idx[0], -E, 1.4 * a), (idx[0], -E, idx[1], -E, prof - .8 * a)] + ([] if creux else [(idx[1], -Nf, idx[2], -Nf, ep), (idx[2], E, bi + k, E, prof - ep)])
        for A, NA, B, NB, l in S: bande(A, NA, B, NB, l * m, L, y * m); y += l
    return T._objet(nom, np.concatenate(V) * m, F, np.array(NN), np.array(UV, float), M)


def fourche():
    """une seule tôle de 5 mm pliée : deux joues, âme avant percée ; l'arrière des joues reste hors du cercle balayé par le nez du capot quand il s'ouvre"""
    U = lambda a: F_U1 + F_A - F_R - a; lug = [(AV_A + 20 * math.cos(math.radians(g)), AV_H + 20 * math.sin(math.radians(g))) for g in np.arange(-30, -135, -25.0)]; bo = [(BOULON[0] + 16 * math.cos(math.radians(g)), BOULON[1] + 16 * math.sin(math.radians(g))) for g in np.arange(-132, -276, -36.0)]
    ar = [(500, 172), (533, 214), (540, 232), (540, 268), (546, 277), (555.5, 291), (564.5, 305), (571, 316)]; o = [(590 + 13 * math.cos(math.radians(g)), 306 + 13 * math.sin(math.radians(g))) for g in np.arange(104, -30, -26.0)]
    c = [(589.5, 202.0), (589.5, 168.0), (587.0, 157.5)] + lug + bo + ar + o + [(601.0, 297.6), (588.6, 296.4)]; D = [(U(a), h) for a, h in c] + [(F_U1 - .2, F_H[1])]; G_ = [(-u, h) for u, h in D[::-1]]; plis = [[(s * u, F_H[0]), (s * u, F_H[1])] for s in (1, -1) for u in (F_U0, (F_U0 + F_U1) / 2)]
    return feuille("x", lambda P: _fourche(P)[0], lambda P: _fourche(P)[1], D + G_, [(0, 256.5, 34.0, 24, 10.0, 1.6)], 5.0, .7, JAUNE, plis)


TROUS_T = ((365.0, 35.0, 24), (437.6, 31.0, 22), (500.0, 26.5, 20), (559.5, 21.5, 18), (609.0, 15.0, 16))


def timon():
    """caisson de tôle pliée de 3 mm : face avant à cinq trous, flancs, retours arrière ; les flancs descendent autour du pivot"""
    aP, hP = 590.0, 306.0; U = lambda a, h: t_u(h)[1] + t_av(h) - T_R - a; o = [(aP + 10 * math.cos(math.radians(g)), hP + 10 * math.sin(math.radians(g))) for g in np.arange(62, -108, -28.0)]
    D = [(t_u(T_BAS)[1], t_v(T_BAS))] + [(U(a, h), t_v(h)) for a, h in o] + [(t_u(318.6)[2], t_v(318.6)), (t_u(324)[3], t_v(324)), (t_u(331)[4], t_v(331)), (t_u(T_HAUT)[4], t_v(T_HAUT))]; D = [(float(u), float(v)) for u, v in D]; E = D + [(-u, v) for u, v in D[::-1]]
    l = lambda k, h0, z=0.0: [[(s * float(t_u(h)[k] + z), float(t_v(h))) for h in (h0, T_HAUT)] for s in (1, -1)]; plis = l(0, T_BAS) + l(0, T_BAS, T_R * math.pi / 4) + l(1, T_BAS) + l(2, 318.6) + l(2, 321.4, T_R2 * math.pi / 4) + l(3, 324) + [[(s * float(t_u(T_BAS)[1]), float(t_v(T_BAS))), (s * float(t_u(T_BAS)[2]), float(t_v(T_BAS)))] for s in (1, -1)]
    return feuille("x", lambda P: _timon(P)[0], lambda P: _timon(P)[1], E, [(0, float(t_v(h)), r, n, 9.0, 2.4) for h, r, n in TROUS_T], T_EP, .5, JAUNE, plis, "gb_jaune_int", True)


def fond_timon():
    """tôle qui ferme le dos du caisson, entre les retours (sa face intérieure est sombre, comme le fond des trous sur la photo), et bouchon du haut"""
    h0, h1 = 323.0, 812.0; w = lambda h: float(t_w(h)) - 4.2; o = V3(0, h0, t_ar(h0)); v = unit(V3(0, h1 - h0, t_ar(h1) - t_ar(h0))); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (-1, 0, 0), v, np.cross((-1.0, 0, 0), v), o * m; L = (h1 - h0) / v[1]
    p = bl([(-w(h0), 0), (w(h0), 0), (w(h1), L), (-w(h1), L)], -5.6, -3.1, .4, "gb_sombre", M, bas=0, haut=JAUNE); a0, a1, x = t_ar(T_HAUT) + .6, t_av(T_HAUT) - .6, float(t_w(T_HAUT)) - .6; return p + bl(carre(-x, x, a0, a1, 3.5, 90.0), T_HAUT - 4.0, T_HAUT + .9, .8, JAUNE, R_H, bas=0)


def anneaux():
    """deux anneaux d'arrimage soudés sous le pare-chocs arrière"""
    p = Piece(); C = rond([(-9, 0), (9, 0), (9, 15), (-9, 15)], [8, 8, 0, 0], 90.0)
    for x in (150.0, -150.0): o = V3(x, H_U - RT - 11.5, G.LONGERON["a_ar"]); p = p + bl(C, -3, 3, 0, JAUNE).T(repere(o * m, (1, 0, 0), (0, 0, -1))) + revolution([(3.0 * math.sin(2 * math.pi * i / 5) * m, (17 + 3.0 * math.cos(2 * math.pi * i / 5)) * m) for i in range(5)], 14, ZINC, ferme=True, seuil=80).T(repere((o + V3(0, -9.0, 0)) * m, unit((0, .18, 1.0)), (1, 0, 0)))
    return p


def pieces():
    L = []

    def a(nom, p, libelle, ref, ecl=(0, 0, 0), os_="CHARIOT", **k):
        if k.get("ouvert") and not hasattr(p, "data"): p.sens = True                # coques ouvertes : le sens des faces est celui de la construction
        L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="N", **k))
    O = dict(ouvert=1)
    a("CHA_CADRE", cadre(), "Cadre en tube d'acier de 28 mm : pare-chocs arrière, longerons, remontée avant", "[P] plan, [V] photo ; tracé caché par les roues [E]", (0, -4, 0))
    a("CHA_TRAVERSES", traverses(), "Trois traverses en plat, sous la platine du moteur", "[M] G.PLATINE ; section et places [E]", (0, -7, 0)); a("CHA_EQUERRES", equerres(), "Protège-roue en plat soudé, devant chaque roue arrière", "[P] plan, [V] photo", (0, -5, 0)); a("CHA_SEMELLES", semelles(), "Platines soudées : grenouillères et charnières du capot", "[E]", (0, -3, 0))
    a("CHA_ARCEAU_AV", arceau(G.ARCEAU_AV["a"], G.ARCEAU_AV["d"] / 2, H_AV, H_L, 16), "Arceau avant, au contour du capot", "[P] plan, [V] photo", (0, 6, 4)); a("CHA_ARCEAU_AR", arceau(G.ARCEAU_AR["a"], G.ARCEAU_AR["d"] / 2, H_AR, H_L - 8, 14), "Arceau arrière : il porte le pupitre et le bac gauche", "[P] plan (dessus à 591) ; pans [E]", (0, 6, -2))
    a("CHA_SUPPORTS_BAC", supports_bac(), "Tubes cintrés qui portent le grand bac, avec leurs poignées de levage", "[P] plan, [V] photo", (0, 5, -7)); a("CHA_BRIDES", brides(), "Brides boulonnées entre les deux moitiés du chariot", "[P] plan ; détail [E]", (0, 3, -5)); a("CHA_BRIDES_BOULONS", boulons_brides(), "Boulons des brides et des semelles", "[P] plan ; [E]", (0, 3, -8), niv=1, **O)
    a("CHA_SOUDURES", lisse(soudures(), 115), "Cordons de soudure en écailles", "[V] nœuds visibles ; [E]", (0, -4, 0)); a("CHA_PLATEAU", plateau(), "Plateau arrière en tôle grise et ses deux nervures", "[P] G.PLATEAU, [M] ; nervures [E]", (0, -6, -6)); a("CHA_PLATEAU_VISSERIE", visserie_plateau(), "Boulons du plateau et de la cornière de batterie", "[M] places déplacées hors de la batterie [E]", (0, 1, -6), niv=1, **O)
    a("CHA_BUTEE_BATTERIE", butees(), "Butée et cornières qui calent la batterie", "[P] plan, [V] liseré clair de la photo", (0, -2, -7)); a("CHA_BATTERIE", batterie(), "Caisse de la batterie de démarrage, polyéthylène bleu", "[P] plan, [V] photo ; nervures [E]", (0, 4, -14)); a("CHA_BATTERIE_COUVERCLE", couvercle(), "Couvercle de la batterie", "[P] plan, [V] photo", (0, 9, -14))
    a("CHA_BATTERIE_GRENOUILLERES", grenouilleres(), "Grenouillères inox du couvercle", "[V] photo, [M] modèle fourni ; mécanisme [E]", (0, 7, -18)); a("CHA_BATTERIE_SANGLE", sangle(), "Sangle jaune qui tient la batterie", "[V] photo, [M] modèle fourni", (0, 12, -14)); a("CHA_BATTERIE_FERRURES", ferrures_sangle(), "Boucle, protège-arête et ancrages de la sangle", "[V] barre claire de la photo ; [E]", (0, 13, -16)); a("CHA_BATTERIE_PRESSE_ETOUPES", presse_etoupes(), "Presse-étoupes des câbles de démarrage", "[E]", (0, 6, -10), **O)
    a("CHA_ESSIEU", essieu(), "Essieu arrière : tube et deux fusées de 20 mm", "[P] plan, [V] photo ; détail [E]", (0, -9, 0), **O); a("CHA_GOUPILLES", goupilles(), "Goupilles à anneau des fusées", "[V] photo", (0, -9, 3))
    for n, s in (("G", 1), ("D", -1)):
        c = "gauche" if s > 0 else "droite"; w = dict(os_="ROUE_AR_" + n, ouvert=1); a("ROUE_AR_%s_PNEU" % n, pneu_ar(s), "Pneu arrière %s, 300 mm" % c.replace("droite", "droit"), "[P] plan, [V] photo", (7 * s, -6, 0), **w); a("ROUE_AR_%s_JANTE" % n, jante_ar(s), "Roue arrière %s moulée, huit bras" % c, "[P] plan, [V] photo", (11 * s, -6, 0), **w); a("ROUE_AR_%s_MOYEU" % n, moyeu_ar(s), "Graisseur et valve de la roue arrière %s" % c, "[E]", (14 * s, -6, 0), **w)
    w = dict(os_="ROUE_AV", ouvert=1); a("ROUE_AV_PNEU", pneu_av(), "Pneu avant, 200 mm", "[P] plan, [V] photo", (0, -9, 10), **w); a("ROUE_AV_JANTE", jante_av(), "Roue avant moulée", "[P] plan ; creux [E]", (0, -9, 10), **w); a("ROUE_AV_VALVE", valve_av(), "Valve de la roue avant", "[E]", (3, -9, 10), **w)
    a("CHA_CHAPE", chape(), "Chape au bout du cadre, qui porte la fourche", "[P] plan, [V] photo", (0, -1, 7)); a("CHA_FOURCHE", fourche(), "Fourche de la roue avant, tôle de 5 mm pliée", "[P] plan, [V] photo ; dégagement du capot [E]", (0, -4, 12)); a("CHA_FOURCHE_VISSERIE", visserie_fourche(), "Axe de la roue avant, entretoises et boulon de chape", "[P] plan, [V] photo", (0, -6, 14), **O)
    w = dict(os_="TIMON"); a("CHA_TIMON", timon(), "Timon : caisson de tôle pliée, cinq trous à bord tombé", "[P] plan, [V] photo", (0, 3, 16), **w, **O); a("CHA_TIMON_FOND", fond_timon(), "Dos du timon et bouchon du haut", "[V] trous sombres sur la photo ; [E]", (0, 3, 12), **w); a("CHA_TIMON_POIGNEE", poignee(), "Poignée en D gainée de caoutchouc", "[P] plan, [V] photo", (0, 5, 21), **w); a("CHA_TIMON_POIGNEE_VIS", vis_poignee(), "Vis de la poignée", "[E]", (0, 5, 10), niv=1, **w, **O)
    a("CHA_TIMON_PIVOT", pivot(), "Broche du pivot du timon et son anneau", "[E]", (0, 0, 17), **O); a("CHA_BOUCHONS", bouchons(), "Bouchons des tubes du bac", "[V] bouts de tube de la photo ; [E]", (0, 5, -11), **O); a("CHA_MASSE", masse(), "Borne et tresse de masse entre le cadre et la platine du moteur", "[E]", (0, 0, 0), **O); a("CHA_ANNEAUX", anneaux(), "Anneaux d'arrimage", "[E]", (0, -7, -4))
    return L
