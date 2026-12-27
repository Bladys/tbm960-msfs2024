# -*- coding: utf-8 -*-
# quatrieme lot : chant et joint du cadre allegees, garniture haute galbee, tablette a filet, levier courbe (C9), petites pieces du chant (C6), decalcomanies, bout de garniture du montant (R1)


def chant():
    """chant noir : fond du joint tubulaire, petite levre qui le retient, plage etroite, puis mur ou se logent les verins ; en bas la plage se prolonge par la bande des crochets."""
    c, w_ = ligne(SG); f = lambda v: _sur(v, SG); m = f(E_MUR); d = np.minimum(f(D_MUR), -.70); r = f(_recul()); w = np.minimum(m, -.40); o = f(E_DOS); n = len(SG)
    return lisse(moul(section((o, -.10), (-.30 + r, -.10), (-.30 + r, -.50), (-.185 + r, -.525), (-.165 + r, -.548), (-.165 + r, -.600), (-.205 + r, -.640), (w + .05, -.640), (w, -.690), (w, d + .05), (w - .05, d), (o, d), n=n), "peinture_noire", c, w_), 50)


def joint():
    """joint a quatre levres de l'encadrement."""
    c, w = ligne(SG); e = .15 * _sur(f_ha, SG); return lisse(moul(section((.36, -.065), (.03 + e, -.065), (-.055 + e, -.13), (.02 + e, -.22), (-.055 + e, -.33), (.02 + e, -.42), (-.055 + e, -.53), (.02 + e, -.62), (-.055 + e, -.73), (.02 + e, -.95), (.36, -.95), n=len(SG)), "joint_noir", c, w), 125)


def lisere():
    """filet clair de 2 mm au ras de la peau, tout le tour du chant [M] F-HAHF, N960DH, F-HTBM."""
    r = _recul(); return lisse(moul(section((-.34, -.046), (-.066 + r, -.046), (-.047 + r, -.062), (-.047 + r, -.120), (-.066 + r, -.136), (-.34, -.136)), "cadre_porte_gris"), 55)


def bande_noire():
    c, w, s = _trajet(S_BAS_AR, S_BAS_AV); e = _sur(.15 * f_ha, s); return lisse(moul(section((.34, -.90), (.0 + e, -.90), (-.03 + e, -.94), (-.03 + e, -1.40), (.34, -1.40), n=len(s)), "peinture_noire", c, w, False), 58)


def habillage(haut):
    """encadrement moule : face inclinee vers la porte, caissons des verins, levre et collerette contre la garniture de cabine. Montant arriere : un canal ouvert vers la porte recoit le verin, borde d'une levre plate ; il s'efface peu a peu dans le pave clair, jusqu'a la limite clair / fonce [M] N330KT."""
    X_ = [lieu(v, "ar") for v in (-2.75, -2.05, -1.35, .25, .60, 7.1, 9.30, 9.62, 9.95, 10.28, 10.62, 10.95, 11.2, 11.52)] + [lieu(v, "ha") for v in (-237.55, -236.85, -236.2, -234.7)]; L_ = [_trajet(p, q, X_) for p, q in ((S_TAB_AR, S_JAR - .035), (S_JAR + .035, S_JAV - .035), (S_JAV + .035, S_TAB_AV))] if haut else [_trajet(S_BAS_AR, S_TAB_AR, X_), _trajet(S_TAB_AV, S_BAS_AV)]; R = Piece()
    for c, w, s in L_:
        fh, fv, fr, fb = (_sur(v, s) for v in (f_ha, f_av, f_ar, f_ba)); y = _sur(Y, s); a = _sur(A, s); ar = a < -230; cx = np.where(a > -205, np.interp(y, *_CAV) * fv, 0) * (y > 5); avb = np.where(a > -205, 1.0, 0.0) * (1 - rampe(y, 10.6, 11.3)); en = np.where(ar, rampe(y, Y_ENT[0] - .16, Y_ENT[0] + .16) * (1 - rampe(y, Y_ENT[1] - .14, Y_ENT[1] + .14)), 0.0)
        eL = -.60 * fh + (E_AV(y) + .07) * fv; ca = ecart(LEVRE_AV, c, w, _ZAV(a, y)); eL = np.where(np.isnan(ca), eL, ca); eL = eL * (1 - avb) + .13 * avb; eL = eL * (1 - fb) + .13 * fb; dL = -2.75 + cx - .10 * fh; h0 = .15 * fh; cq = rampe(s, 37.4, 39.0) * (s < 47)
        e6 = np.minimum(-.05, -.30 * fh - .08 * (1 - fh)) * (1 - avb) + .05 * avb; e7 = np.where(eL > 0, .26, np.minimum(e6 - .02, eL + .14)); e7, eL, bo = e7 * (1 - cq) + .055 * cq, eL * (1 - cq) + .052 * cq, .10 * (1 - cq) + .006 * cq
        k = .24 * en; dF = np.maximum(dL + .16, -2.68) + (-.01) * (dL > -2.80); eC, d5, d6, d7, d8, dR = eL + bo, np.full(len(s), -1.43), np.full(len(s), -2.42), dL + .16, dL + .16, dL + .08
        if haut:                                                # montant arriere : pave plein sous la rotule, puis canal du verin
            can = rampe(y, 9.30, 10.95); mi = lambda u, v: u * can + v * (1 - can); ecr = mi(EAX(s) - .455, -.66); elv = mi(EAX(s) - .875, -.84); s0 = np.minimum(-2.86, DAX(s) - .47) - np.maximum(.55 - abs(DAX(s) + 2.39), 0) ** 2 / 2.2; sol = mi(s0, -2.31); z = lambda n, v: np.where(ar, n * fr + v * (1 - fr), v)
            cl, cc = (ecart(q, c, w, _ZAR(a, y)) for q in (LEVRE_AR, ARETE_AR)); eL, eC, d8, dL = np.where(np.isnan(cl), z(elv, eL), cl), np.where(np.isnan(cc), z(ecr, eC), cc), z(sol, d8), z(np.minimum(sol - .16, -2.92), dL); d7 = np.where(ar, z(mi(s0, -2.29), d7), d7); dF = np.where(ar, np.minimum(-2.70, dF) * fr + dF * (1 - fr), dF); dF = np.where(ar, np.maximum(dF, d8 - .39 * (1 - can) - .01), dF); dR = np.where(ar, np.maximum(dL + .06, -2.86 - .10 * fh), dR)
            d5 = np.where(ar, -1.43 - .50 * en, d5); e7 = np.where(ar, mi(e6 - .03, -.34), e7); e6 = np.where(ar, mi(e6, -.02), e6); d6 = np.where(ar, mi(d6, -1.99), d6)
        else:                                                   # sous la limite : derriere le montant noir, avec une large levre jusqu'a la garniture basse [M] N330KT
            e6 = np.where(ar, .32 * en - .08, e6); lv = np.interp(y, [-16.2, -14.2, -2.75, -2.05, -1.35], [-.10, -.35, -.35, -.93, -1.12]) + RECUL(y) * rampe(y, -12.2, -9.0); eL = np.where(ar, lv, eL); eC = np.where(ar, eL + .10, eC); e7 = np.where(ar, e6 - .02, e7)          # dans le coin bas la levre reste au ras de la face : elle entre d'un trait net dans le bord roule de la moquette
        P = section((1.15, -2.61), (np.maximum(.40, .32 + k), -2.61), (.20 + k, -2.48), (.20 + k, -1.36), (.02 + h0 + k, -1.36), (-.03 + h0 * .6 + k, d5), (e6, d6), (e7, d7), (eC, d8), (eC, dF), (eL, dF), (eL, dR), (eC, dL), (np.maximum(.25, eL + .2), dL), (1.09, -2.75), (1.15, -2.69), n=len(s)); R = R + moul(P, "garniture_claire" if haut else "garniture_noire", c, w, False)
    return lisse(R if haut else R + coin_seuil(), 48) if haut else lisse(R + coin_seuil(), 48) + caisson_montant()


def rivets_baguette():
    """rang de points bombes clairs, un tous les 20 mm, sur la baguette [M] : decalcomanie."""
    a = np.linspace(-194.4, -241.8, 15); q = _carte_axe(a, np.interp(a, _AB, _BRI)); return RB.ruban(K.point(q, .075), K.normale(q), "rivets", leve=.004)


def rivets_feuille():
    """sur la porte, un rivet tous les 40 mm [M] : decalcomanie."""
    a = np.arange(-201.4, -236.6, -1.574); q = _carte_axe(a, .66); return RB.pastille(list(zip(K.point(q, .055), K.normale(q))), "rivets", leve=.004)


def rivets_bande():
    """rangee de rivets noirs de la bande de l'encadrement : relief seul, la couleur reste celle de la bande."""
    s = np.arange(S_BAS_AR + 1.0, S_BAS_AV + LT - 1.0, 1.9) % LT; M_ = bord(s, _sur(.15 * f_ha, s) - .03, -1.17); return RB.pastille([(m[:3, 3], -m[:3, 2]) for m in M_], "rivets_peau_28", leve=.004)


def _vis(d=.11, fin="visserie", n=8):
    """petite tete de vis bombee a empreinte, fermee dessous."""
    return revolution([(-.012, 0), (-.012, d), (.026, .97 * d), (.056, .64 * d), (.040, .34 * d), (.036, 0)], n, fin, seuil=62)


def vis_chant():
    """vis plates du chant, en decalcomanie, une tous les 10 cm : murs avant et arriere, haut, bande noire du bas ; deux de plus pres du joint au coin avant bas [M] F-HAHF, N960DH."""
    P = np.array([p for p, _, _ in MV.PENES.values()] + [bord(q, -1.0, -1.7)[0][:3, 3] for q in (S_GA, S_GR, S_GR - .9, S_BAR, S_GR - 2.0)]); q = []
    for s, e, d in ((np.arange(lieu(-13.0, "ar"), lieu(-203.0, "ha"), 3.9), None, -1.02), (np.array([lieu(v, "av") for v in (-11.6, -8.2, -4.6, 5.2, 8.0, 12.6, 16.3)]), None, -.95)):
        for m in bord(s, _sur(E_MUR, s) if e is None else e, d):
            if np.linalg.norm(m[:3, 3] - P, axis=1).min() > .95: q.append((m[:3, 3], m[:3, 2]))
    a = np.array([v for v in np.arange(-200.1, -237.0, -3.9) if min(abs(v - k) for k in A_CR) > 1.2]); L_ = [(*(b0(v)[0] + .27 * T_B + .03 * N_B), v) for v in a]
    if "poutre" in _OBJ:
        X_, N_ = RB.sur_maillage(_OBJ["poutre"], np.array(L_ + [tuple(v) for v in pts(np.array([40.0, 41.1]), -.62, -.80)]), dehors=(-.5, -.86, .1)); q += list(zip(X_, N_))
    return RB.pastille(q, "vis_inox", leve=.004)


_OBJ = {}


def _dist_ligne(P, Q):
    """distance de points (n, 2) a une ligne brisee fermee."""
    d = np.full(len(P), 1e9)
    for a, b in zip(Q, np.roll(Q, -1, 0)): u = b - a; t = np.clip(((P - a) @ u) / max(u @ u, 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * u, axis=1))
    return d


def galbe_haut(P, bords):
    """doux renflement de la garniture claire : elle avance vers la cabine au-dessus d'un pli couche au ras du levier, et revient a plat au bord, au hublot et autour des voyants [M] N960TL, figure 7.2.4."""
    y = K.point(P)[:, 1]; h = .17 * rampe(y, 11.55, 12.75) + .15 * rampe(y, 12.4, 17.5); h = h * rampe(_dist_ligne(P, bords[0]), .10, 2.7)
    for q in bords[1:]: h = h * rampe(_dist_ligne(P, q), .10, 2.0 if len(q) and np.ptp(q[:, 1]) > 3 else .5)
    return h


def coussin(contour, trous, d_in, r, maille=(1.9, 3.9), fin="garniture_claire", petits=(), galbe=None):
    """panneau de garniture a bords roules : face vue a d_in, bords releves vers la peau sur un arrondi r ; galbe(points, bords) : hauteur ajoutee vers la cabine."""
    Cc = T.serre(T.propre(T.direct(contour)), 1.5, 3.0); H = [T.serre(T.propre(T.direct(q)), 1.5, 3.0) for q in trous] + [T.propre(T.direct(q)) for q in petits]; rh = [r] * len(trous) + [.045] * len(petits); u = np.radians([0, 30, 60, 90]); tz = [(v * (1 - np.cos(u)), d_in + v * (1 - np.sin(u))) for v in [r] + rh]; an = [(Cc, -1)] + [(h, 1) for h in H]
    Ci, Hi = T.decale(Cc, -r), [T.decale(h, v) for h, v in zip(H, rh)]; Pm, Tr, bo, _ = T.triangule(Ci, Hi, maille); Pb, Tb, bb, _ = T.triangule(Cc, H, (4.4, 9.0)); V = [K.point(Pm, d_in - (galbe(Pm, [Ci] + Hi) if galbe else 0)), K.point(Pb, d_in + r + .03)]; n = len(Pm); m = n + len(Pb); Fa = [tuple(f[::-1]) for f in Tr] + [tuple(int(v) + n for v in f) for f in Tb]; U = [[tuple(Pm[i]) for i in f[::-1]] for f in Tr] + [[(Pb[i][0] + 700, Pb[i][1]) for i in f] for f in Tb]
    for q, (c, sg) in enumerate(an):
        t, z = tz[q]; c = c if q == 0 else c[::-1]; k = len(c); ring = []; dq = T._dehors(c)                                      # parcours direct du domaine, matiere a gauche
        for ti, zi in zip(t[:-1], z[:-1]): V.append(K.point(c - ti * dq, zi)); ring.append(np.arange(k) + m); m += k
        ring = [np.array(bb[q])] + [None] * 0 + ring + [np.array(bo[q])]; ring[0] = ring[0] + n; s = T.longueur(c); hz = [0, .03, .03 + r * .52, .03 + r * 1.05, .03 + r * 1.57]
        for h in range(len(ring) - 1):
            A_, B_ = ring[h], ring[h + 1]
            for i in range(k):
                j = (i + 1) % k; b = math.floor(s[i] / 90) * 300; Fa.append((A_[i], B_[i], B_[j], A_[j])); U.append([(1500 + 60 * q + b + s[i], hz[h]), (1500 + 60 * q + b + s[i], hz[h + 1]), (1500 + 60 * q + b + s[i + 1], hz[h + 1]), (1500 + 60 * q + b + s[i + 1], hz[h])])
    return lisse(Piece().ajoute(np.concatenate(V), [tuple(int(v) for v in f) for f in Fa], U, fin), 60)


def garniture_haute():
    """garniture claire d'une seule piece autour du hublot : bords roules, pli doux au-dessus du levier, renflement."""
    c = C + E_GARNI[:, None] * W; q = K.point(c); y1 = Y_TAB - .20; m = q[:, 1] > y1 + .25
    # le contour garde est d'un seul tenant : de l'arriere (y croissant) par le haut jusqu'a l'avant (y decroissant), en passant par l'origine
    k0 = int(np.nonzero(m & ~np.roll(m, 1))[0][0]); n = int(m.sum()); c = c[[(k0 + v) % len(C) for v in range(n)]]; k = np.nonzero((c[:, 1] > ARC_AV[0, 1] - .25) & (c[:, 0] > ARC_AV[-1, 0] - .25))[0]; c = np.concatenate([c[:k[0]], ARC_AV, c[k[-1] + 1:]]); k = np.nonzero((c[:, 1] < ARC_AR[0, 1] + .25) & (c[:, 0] > ARC_AR[-1, 0] - .25))[0]; c = np.concatenate([c[:k[0]], ARC_AR[::-1], c[k[-1] + 1:]]); av, ar = (float(pts(lieu(y1, k), float(e(y1)), 0)[0, 2]) for k, e in (("av", E_AV), ("ar", E_AR)))
    bas = K.flanc(np.array([(v, y1) for v in np.linspace(av, ar, 15)]), 1); return retour_clair() + coussin(np.concatenate([c, bas]), [], -F.GARNI, .30, maille=(1.05, 2.1), petits=[__import__("pieces_fus_vitrage").trou_garniture(K, "F3", .045)] + [rond2(np.array(p) + F.GARNI * np.array(n_), R_VI + .055, 16) for p, n_ in VOY_INT[:4]], galbe=galbe_haut)


def couture_haute():
    """couture claire au raccord de la garniture claire et de la tablette."""
    a = np.linspace(AF_TAB - .75, float(pts(lieu(Y_TAB, "ar"), -1.20, 0)[0, 2]) + .8, 24); q = K.flanc(np.array([(v, Y_TAB + .30) for v in a]), 1); return RB.ruban(K.point(q, -F.GARNI), -K.normale(q), "couture_claire", leve=.004)


def tablette():
    """tablette plaquee, vernie : large au droit de l'escalier, avec un S a chaque bout, etroite au droit de la bosse ; filet metallique clair sur son arete [M] F-HAHF, N960TL."""
    ar = float(pts(lieu(Y_TAB, "ar"), -1.20, 0)[0, 2]); a = np.concatenate([[AF_TAB, -199.6, -201.6, -204.0], np.linspace(-207.5, -217.5, 4), [-218.6, -219.1, -219.6, -220.3, -221.0, -221.8, -222.6, -223.2, -223.8, -224.6], np.linspace(-227.5, -235.8, 3), [ar]]); x = x_tab(a); x = np.where((a < -199.5) & (a > -224.5), (x_tab(a - .3) + x + x_tab(a + .3)) / 3, x); w = x_peau(Y_TAB, a) - 2.5 / n_x(Y_TAB, a); b, m = "bois_vernis", "inox_poli"
    return lisse(loft([np.array([(x[i] + .20, Y_TAB, a[i]), (x[i] + .19, Y_TAB + .022, a[i]), (x[i] + .08, Y_TAB + .018, a[i]), (x[i] - .015, Y_TAB - .055, a[i]), (x[i] - .015, Y_TAB - .125, a[i]), (x[i] + .005, Y_TAB - .135, a[i]), (x[i], Y_TAB - EP_TAB + .10, a[i]), (x[i] + .05, Y_TAB - EP_TAB + .02, a[i]), (x[i] + .12, Y_TAB - EP_TAB, a[i]), (w[i], Y_TAB - EP_TAB, a[i]), (w[i], Y_TAB, a[i])]) for i in range(len(a))], [m, m, m, m, m, b, b, b, "garniture_noire", b, b]), 42)


def pene(n):
    """pene a tete bombee, sorti (porte verrouillee) ; a l'avant il s'arrete contre la platine de la main courante [E] 11 mm, d'apres la bague de 17 mm du TBM 910."""
    p, d, _ = MV.PENES[n]; l = .82 if n.endswith("AV") else .95; return revolution([(-.50, 0), (-.50, R_PENE), (l - .24, R_PENE), (l - .13, .87 * R_PENE), (l - .05, .56 * R_PENE), (l, 0)], 16, "inox_poli", seuil=60).T(repere(p, d, (0, 1.0, 0)))


R_PENE, R_BAGUE = .215, .335                                     # pene de 11 mm dans une bague doree de 17 mm [M] TBM 910, pastille de 18 mm pour regle


def chant_perce():
    """chant noir avec les deux trous des penes."""
    o = objet(chant(), "PC_CHANT"); ou = [objet(tige(-1.6, .6, R_BAGUE + .02, 20, "peinture_noire", .02).T(repere(p, d, (0, 1.0, 0))), "outil") for p, d, _ in MV.PENES.values()]; o = booleen(o, ou); jette(*ou); return o


def goujon(q):
    """goujon d'un cable : disque brun-rouge de 22 mm, rondelle argentee de 17 mm et sa vis cruciforme, patte argentee repliee du cote de la peau, cosse du cable, plaque noire a deux vis dorees ; q : bout du cable dans le repere du goujon [M] TBM 910, N960DH."""
    r = .433; a = np.array(q[:2], float); l = np.linalg.norm(a); a /= l; b = math.degrees(math.atan2(a[1], a[0]))
    p = bloc(rect(1.62, .86, .17, 0, .06, 30), -.02, .045, .016, "peinture_noire") + revolution([(.04, .10), (.04, r - .02), (.06, r), (.155, r), (.175, r - .02), (.175, .10)], 24, FIN_POULIE, ferme=True, seuil=60)
    p = p + bloc(adouci([(-.215, -.05), (.215, -.05), (.215, r + .085), (-.215, r + .085)], [.05, .05, .05, .05], 45), .175, .215, .010, "nickel") + bloc(rect(.43, .05, .012, 0, r + .062), -.02, .21, .008, "nickel")
    p = p + bloc(G.enveloppe([(0, 0, .17), (l, 0, .085)], 8), q[2] - .035, q[2] + .035, .012, "nickel", bas=.012).T(rot("Z", b)) + revolution([(.21, .10), (.21, .335), (.292, .335), (.318, .312), (.318, .10)], 24, "nickel", ferme=True, seuil=60) + revolution([(.30, 0), (.30, .205), (.345, .20), (.392, .135), (.365, .075), (.360, 0)], 14, "visserie", seuil=62)
    for x in (-.65, .65): p = p + _vis(.082, "cadmium_jaune").T(tra(x, -.20, .044))
    return p


def ferrures_porte():
    """ce que porte le chant de la porte : bagues des penes et leurs plaques noires en losange, goujons des cables, barillet et sa gaine, platines des verins, vis."""
    R = Piece()
    for n, (p, d, _) in MV.PENES.items():
        M_ = repere(p, d, (0, 1.0, 0)); g = .45 if n.endswith("AV") else .50; R = R + (revolution([(-.40, R_PENE + .03), (-.40, R_BAGUE), (.105, R_BAGUE), (.135, R_BAGUE - .022), (.135, R_PENE + .052), (.10, R_PENE + .03)], 24, "cadmium_jaune", ferme=True, seuil=60) + bloc(G.enveloppe([(0, 0, g), (.76, 0, .19), (-.76, 0, .19)], 12), -.02, .05, .018, "peinture_noire", trous=[cercle(0, 0, R_BAGUE - .01, 24)])).T(M_)
        for x in (-.74, .74): R = R + _vis(.088, "cadmium_jaune").T(M_ @ tra(x, 0, .049))
    for s, n, d in ((S_GA, "AV", -1.72), (S_GR, "AR", -1.70)): M_, q = _vers(s, -1.0, d, MV.CABLES["CABLE_CAB_" + n][1]); R = R + goujon(q).T(M_)
    # sous le goujon arriere : petite vis a rondelle rouge et son long doigt noir, vis fraisee argentee
    M_ = bord(S_GR - .98, -1.0, -1.16)[0]; R = R + (tige(-.02, .055, .165, 14, FIN_POULIE, .015) + _vis(.095).T(tra(0, 0, .054))).T(M_) + bloc(G.enveloppe([(0, 0, .13), (-2.05, -.06, .085)], 10), -.02, .035, .012, "noir_satin").T(M_) + _vis(.105, "nickel", 10).T(bord(S_GR - 1.72, -1.0, -1.98)[0])
    # barillet argente a bout conique, incline de 45 degres, sur sa semelle ; sa gaine noire plonge derriere la garniture
    M_ = bord(S_BAR, -1.0, -1.62)[0] @ rot("Z", 135); R = R + (bloc(rect(.90, .40, .10, -.05, 0, 45), -.02, .10, .025, "peinture_noire") + (revolution([(-.52, 0), (-.52, .17), (-.485, .205), (-.33, .205), (-.31, .185), (-.25, .185), (-.23, .205), (.16, .205), (.20, .195), (.42, .10), (.44, .068), (.62, .050), (.64, 0)], 14, "nickel", seuil=50) + tige(.60, .86, .022, 6, "acier_nu", .004)).T(tra(0, 0, .27) @ rot("Y", 90))).T(M_)
    g = (M_ @ np.array([[-.46, 0, .27, 1], [-.80, 0, .26, 1], [-1.15, .03, .16, 1], [-1.50, .10, -.05, 1], [-1.80, .20, -.35, 1]]).T).T[:, :3]; R = R + balaye(G.souple(g, .30), .082, 8, "gaine_noire")
    # platine noire du verin avant : trois vis, et la rotule au quatrieme coin, du cote de la peau et de la charniere [M]
    M_, q = _vers(6.7, -1.0, -1.70, MV.VERINS["VERIN_CAB_AV"][1]); z = q[2]; v = [(np.linalg.inv(M_) @ bord(a, -1.0, b)[0][:, 3])[:2] for a, b in ((8.85, -1.28), (8.95, -2.10), (6.75, -2.10))]; rotule = lambda z: revolution([(.05, .20), (.10, .20), (.13, .13), (z - .33, .11), (z - .30, 0)], 12, "acier_nu", seuil=50)
    R = R + (bloc(G.enveloppe([(x, y, .20) for x, y in v] + [(q[0], q[1], .26)], 8), -.02, .08, .025, "peinture_noire") + rotule(z).T(tra(q[0], q[1], 0)) + tige(z - .32, z, .10, 10, "acier_nu", .02).T(tra(q[0], q[1], 0)) + somme([_vis(.125, "cadmium_jaune", 10).T(tra(x, y, .079)) for x, y in v])).T(M_)
    # platine du verin arriere, au fond du renfoncement du chant
    M_, q = _vers(S_VR, float(_sur(E_MUR, S_VR)), -1.75, MV.VERINS["VERIN_CAB_AR"][1]); R = R + (bloc(adouci([(q[0] - .78, q[1] - .44), (q[0] + .78, q[1] - .44), (q[0] + .50, q[1] + .44), (q[0] - .50, q[1] + .44)], .14), -.02, .09, .025, "peinture_noire") + rotule(q[2]).T(tra(q[0], q[1], .01)) + tige(q[2] - .32, q[2], .10, 10, "acier_nu", .02).T(tra(q[0], q[1], 0)) + somme([_vis(.10, "cadmium_jaune").T(tra(q[0] + x, q[1] - .24, .089)) for x in (-.54, .54)])).T(M_)
    # vis en relief du mur du chant avant, puis de la plaque noire du flanc [M]
    for y in (19.0, 22.95, 26.35): R = R + _vis(.12, "visserie", 10).T(bord(lieu(y + .75, "av"), -1.0, -1.70)[0])
    for y, d in ((-5.7, -1.35), (-12.0, -.98), (-12.9, -.98)): R = R + _vis(.10).T(bord(lieu(y, "av"), E_MUR_AV, d)[0])
    for y, d in ((1.55, 2.45), (-1.8, 2.50)): R = R + _vis(.095).T(_flanc(y, d))
    return lisse(R, 50)


def poignee_int():
    """poignee interieure : (embase fixe, levier). Racine ronde sur l'axe, d'ou la barre se releve en S puis file vers l'avant en s'amincissant ; cadre poli bombe, insert fonce en retrait ; derriere la racine un disque noir, sous la barre une butee ronde [M] N960TL, N964BL, [O] photo de la cabine."""
    M_ = rep_levier(MV.LEV_INT, True); lb, r1 = 11.2, .35; yc = lambda x: .80 * rampe(x, -.15, 3.9); hw = lambda x: np.interp(x, [0, 1.2, 2.6, 4.2, 7.0, lb], [.80, .775, .69, .595, .525, .455]); xs = np.array([.15, .7, 1.25, 1.8, 2.35, 2.9, 3.5, 4.3, 5.8, 8.2, lb - r1]); th = np.arctan2(yc(xs + .05) - yc(xs - .05), .10); nb = np.stack([np.sin(th), -np.cos(th)], 1); p0 = np.stack([xs, yc(xs)], 1)
    bas_, haut_ = p0 + hw(xs)[:, None] * nb, p0 - hw(xs)[:, None] * nb; u = lambda t: np.stack([np.cos(np.radians(t)), np.sin(np.radians(t))], 1); g = u(np.linspace(98, 262, 10)); y1 = float(hw(lb)) - r1; t0, t1 = u(np.array([-67.5, -45, -22.5, 0])), u(np.array([0, 22.5, 45, 67.5]))
    P = np.concatenate([.80 * g, bas_, np.array([lb - r1, .80 - y1]) + r1 * t0, np.array([lb - r1, .80 + y1]) + r1 * t1, haut_[::-1]]); N_ = np.concatenate([g, nb, t0, t1, -nb[::-1]]); n = len(P)
    prof = [(.13, .36), (.03, .40), (0, .47), (0, .655), (.030, .745), (.095, .805), (.165, .822), (.215, .812), (.236, .778)]; V = np.concatenate([np.c_[P - e * N_, np.full(n, z)] for e, z in prof]); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; h = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; Fa, U, Mt = [], [], []
    for q in range(len(prof) - 1):
        for i in range(n): j = (i + 1) % n; Fa.append((q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i)); U.append([(s[i], h[q]), (s[i + 1], h[q]), (s[i + 1], h[q + 1]), (s[i], h[q + 1])]); Mt.append("inox_poli")
    m = (len(prof) - 1) * n; Fa += [tuple(range(n - 1, -1, -1)), tuple(range(m, m + n))]; U += [[(6000 + x, y) for x, y in P[::-1]], [(7000 + x, y) for x, y in P]]; Mt += ["inox_poli", "noir_satin"]
    em = revolution([(-.03, 0), (-.03, 1.04), (.030, 1.04), (.052, 1.01), (.052, .66)], 28, "noir_satin", seuil=50) + revolution([(.045, .60), (.30, .56), (.37, .56), (.37, 0)], 20, "inox_poli", seuil=50) + revolution([(-.03, .27), (.10, .27), (.16, .235), (.195, .13), (.205, 0)], 16, "garniture_grise", seuil=60).T(tra(4.9, -.34, 0))
    return lisse(em, 40).T(M_), lisse(Piece().ajoute(V, Fa, U, Mt), 38).T(M_)


def retour_arriere():
    """retour noir du bord arriere : il relie le mur du chant au flanc de la bosse, qui s'en ecarte vers le bas [M] TBM 910, F-HAHF."""
    y = np.array([-14.9, -13.6, -12.0, -10.0, -7.5, -5.0, -2.5, 0, 2.5, 5.0, 7.0, 8.4]); S_ = []
    for v in y:
        s = lieu(v, "ar"); d = float(_sur(D_MUR, s)); p = pts(s, -1.10, d + .05)[0]; a1 = float(_a_ar(v)) + .10; k = float(n_x(v, a1)); q = lambda a, h: np.array([float(x_peau(v, a)) - h / k, v, a]); h0 = -d - .05; h1 = min(h0, 2.0) - .18
        S_.append(np.array([p, q((p[2] + a1) / 2, (h0 + h1) / 2 - .05), q(a1, h1), q(a1, h1 - .10), q((p[2] + a1) / 2, (h0 + h1) / 2 - .15), p + .10 * np.array([1.0, 0, 0])]))
    return lisse(loft(S_, "peinture_noire"), 50)
