B = "blocs/60_champs.py"; t = open(B, encoding="utf-8").read()
i0 = t.index("Q_HP = (-.30, .34, .40)"); i1 = t.index("FENTE_AIR = np.array(")
t = t[:i0] + '''Q_HP = (-.25, .27, .34)                                                               # poignee de maintien : debut de sa rampe du haut (q), pente de la rampe, relief sur la paroi [M] hahf_pilote : facette claire en triangle, t980_pilote_z
D_HP = 1.86                                                                          # son bord libre, sous la peau : croise entre t980_pilote_z, hahf_pilote et n960dh_pilote (d -1,8 a -1,95)
Q_FP = (-.12, 2.98)                                                                  # ouverture sous ce bord : ses deux bouts [M] trois photos


def d_fpo(q):
    """bord de l'ouverture du cote de la peau : une amande"""
    t = np.clip((q - Q_FP[0]) / (Q_FP[1] - Q_FP[0]), 0, 1); return -1.80 + .30 * np.interp(t, [0, .10, .25, .45, .70, .90, 1.0], [0, .62, .95, 1.0, .90, .66, .40])


def relief_hp(q, v, d):
    """relief de la poignee de maintien sur la paroi : rampe en haut, nul a l'arete de la face"""
    return np.minimum(Q_HP[2] * np.clip((d + 3.30) / 1.05, 0, 1), np.maximum(Q_HP[1] * (q - Q_HP[0] - np.clip(v + 1.1, 0, 1.2)), 0))


''' + t[i1:]
i0 = t.index("    d = r[2]; q, v = qv(P); k = Q_HP[2]"); i1 = t.index("def f_haut(P, nu=0):")
t = t[:i0] + '''    d = r[2]; q, v = qv(P); k = relief_hp(q, v, d); bas = (q - 4.55) * .79 - (v + .85) * .614
    g = np.maximum(i2(i2(p - k, d + D_HP, .07), bas, .03), np.maximum(-p - .15, (.004 - k) * 3)); o = np.maximum(np.maximum(d - d_fpo(q), -D_HP - .02 - d), np.maximum(np.maximum(Q_FP[0] - q, q - Q_FP[1]), -p - .30)); return g, o


''' + t[i1:]
a = "g, h = f_poignee(P, r, q); f = u2(f, g, .04);"; assert t.count(a) == 1; t = t.replace(a, "g, h = f_poignee(P, r, q); f = np.minimum(f, g);")
open(B, "w", encoding="utf-8", newline="\n").write(t)
# ---- bloc 70
B = "blocs/70_details.py"; t = open(B, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
i0 = t.index("    s = np.unique(np.round(np.r_[np.arange(0, 3.1, .62)"); i1 = t.index("    p = coque(np.stack(G, 1), \"garniture_claire\", True); A, N = ligne_air()")
t = t[:i0] + '''    G = []; C_ = [(j, g) for j, n in enumerate((6, 7, 10, 7, 8)) for g in list(np.linspace(0, 1, n)) + [None]]          # tour du bord libre : les cinq conges (coin, part de l'angle), et le milieu de chaque cote
    dl = np.full(len(C_), -1.0)
    for _ in range(3): dl = REL(K.point(bord5(C_, dl, dl, 0.0), dl - .1))[12]
    for u, c in ((-.17, -.03), (-.13, .012), (-.03, .016), (.025, .010), (.045, -.02), (.045, -.12), (-.10, -.12)): G.append(K.point(bord5(C_, dl + u, dl, c), dl + u))
''' + t[i1:]
i0 = t.index("    def bord_v(q, d):"); i1 = t.index("    return dict(p=X.lisse(p, 55), nom=\"PP_BORDS_EMBRASURE\"")
t = t[:i0] + '''    def hp(q, d, c, k=0.0):
        """point de la paroi du montant oblique, a l'abscisse q et a la profondeur d, decale de c vers la glace, plus k fois le relief de la poignee"""
        v = np.arange(-1.9, .9, .05); X_ = np.array([pt_qvd(q, x, d) for x in v]); g = paroi(REL(X_)) - c - k * relief_hp(q, v, d); i = max(int((g <= 0).argmax()), 1); return pt_qvd(q, float(v[i - 1] + .05 * g[i - 1] / (g[i - 1] - g[i])), d)
    D_, L_ = [], []                                                                      # poignee de maintien : fond noir de l'ouverture, devant l'encadrement de la glace, puis filet clair du bord [M] t980_pilote_z, hahf_pilote
    for q in np.linspace(Q_FP[0] - .03, Q_FP[1] + .03, 9): e = float(d_fpo(np.array([q]))[0]) + .05; D_.append([hp(q, d, c) for d, c in ((e, -.035), (-D_HP - .06, -.035), (-D_HP - .06, -.055), (e, -.055))])
    for q, m in ((.02, -.9), (.25, .2), (.7, .8), (1.2, 1.0), (1.8, 1.0), (2.4, 1.0), (3.0, 1.0), (3.6, .8), (4.1, .2), (4.36, -.9)): L_.append([hp(q, -D_HP + u, c * (m if c > 0 else 1.0), 1.0) for u, c in ((.012, -.06), (.010, .004), (-.012, .024), (-.075, .026), (-.15, .006), (-.17, -.06))])
    p = p + coque(np.array(D_), "noir_mat") + coque(np.array(L_), "garniture_claire")
''' + t[i1:]
rem("""def bords_embrasure():""", '''def bord5(L, d, dl, c):
    """points (u, a) de la paroi pres du bord libre, a la profondeur d, decales de c vers la glace ; L : (coin, part de l'angle) ou (coin, None) pour le milieu du cote qui le suit"""
    k = np.where(d > dl - FAC, 0, 1); O_ = np.zeros((len(L), 2)); n = len(L)
    for z in (0, 1):
        e, R = cotes5(d, dl, z); a, b = [np.stack([e(i, np.full(n, v))[0] for i in range(5)], 1) for v in (99.0, -99.0)]; s = [np.stack([e(i, np.full(n, v))[1] * np.ones(n) for i in range(5)], 1) for v in (99.0, -99.0)]

        def coin(m, j, g):
            o = S5[j] + MI5[j] @ [a[m, j - 1] - R[m, j], b[m, j] - R[m, j]]; f = SA5[j - 1] + g * DA5[j]; h = (1 - g) * s[0][m, j - 1] + g * s[1][m, j]; return o + (R[m, j] - c * math.sqrt(1 + h * h)) * np.array([math.cos(f), math.sin(f)])
        for m, (j, g) in enumerate(L):
            if k[m] == z: O_[m] = coin(m, j, g) if g is not None else (coin(m, j, 1.0) + coin(m, (j + 1) % 5, 0.0)) / 2
    return O_


def bords_embrasure():''')
# voyant arriere sur la face ; disques et axes des penes
rem("sur_porte(f_haut, 57.86, -3.10) @ rot(\"Z\", 90)", "rep_sur(f_haut, (17.0, 24.0, -144.9), (1.0, 0, 0))")
rem("X.bloc(cercle(*a, .175, 12), -.092, .092, .015, \"acier_poli\") + tige(-.135, .135, .07, 6, \"visserie\", .01)", "X.bloc(cercle(*a, .15, 12), -.092, .092, .015, \"acier_poli\") + tige(-v[\"axe\"], v[\"axe\"], .06, 6, \"visserie\", .01)")
# anneau de la porte plus mince
rem("[(-.08, r - .03), (.09, r - .01), (.17, r - .08), (.19, r - .18), (.18, t + .14), (.10, t + .015), (-.12, t), (-.12, 0)]", "[(-.08, r - .03), (h * .47, r - .01), (h * .9, r - .08), (h, r - .18), (h * .95, t + .14), (h * .53, t + .015), (-.12, t), (-.12, 0)]")
rem("def anneau_(M):", "def anneau_(M, h=.19):")
rem("anneau_(R[\"anneau\"])", "anneau_(R[\"anneau\"], .12)")
rem("anneau_(sur_cadre(26.74, -3.08))", "anneau_(sur_cadre(26.74, -3.08), .10)")
# bague du cordon : percee
rem("M = X.repere(MV.CORDON[0], sur_cadre(s_y(1.64, False), -2.62)[:3, 2], (0, 1.0, 0)); fe = fe + revolution([(-.05, 0), (-.05, .19), (.012, .19), (.022, .165), (.022, 0)], 14, \"noir_mat\", seuil=40).T(M)", "M = sur_cadre(s_y(1.64, False), -2.62); M = X.repere(MV.CORDON[0] - MV.CORDON_RET * M[:3, 2], M[:3, 2], (0, 1.0, 0)); fe = fe + revolution([(-.05, .145), (-.05, .20), (.012, .20), (.022, .175), (.022, .145)], 14, \"noir_mat\", ferme=True, seuil=40).T(M)")
open(B, "w", encoding="utf-8", newline="\n").write(t)
# ---- bloc 20, 30, 40
B = "blocs/20_porte.py"; t = open(B, encoding="utf-8").read(); rem("ea = -.60 + .54 * h", "ea = -.60 + .40 * h"); rem("def stade(l, h, cx=0.0, cy=0.0, n=14):", "def stade(l, h, cx=0.0, cy=0.0, n=20):"); open(B, "w", encoding="utf-8", newline="\n").write(t)
B = "blocs/30_cadre.py"; t = open(B, encoding="utf-8").read()
rem("t = (t * t * (3 - 2 * t))[:, None, None]; return A[i] * (1 - t) + A[i + 1] * t", "t = (t * t * (3 - 2 * t))[:, None, None]; P = A[i] * (1 - t) + A[i + 1] * t; an, jo = lisse_(s, 22.0, 24.2) * (1 - lisse_(s, 28.9, 31.0)), lisse_(s, 14.5, 16.5) * (1 - lisse_(s, 24.0, 26.0))\n    for k, a, b in ((3, .16, 0), (4, .21, .02), (5, .21, .12), (6, .16, .13), (7, .06, .08)): P[:, k, 0] += np.maximum(a * an, b * jo)          # joue creusee derriere l'anneau d'air, et en retrait en face du coin arriere bas de la garniture\n    return P")
rem("k = np.where((s > BAS[0] + TOUR - 1), .62, 1.0)", "k = np.interp(s, [102.0, 106.0, 114.0, 118.0, 121.0], [1.0, .8, .7, .5, .62])")
rem("TOUR + BAS[1] + .22, 22)", "TOUR + BAS[1] + .22, 12)")
open(B, "w", encoding="utf-8", newline="\n").write(t)
B = "blocs/40_poignee.py"; t = open(B, encoding="utf-8").read()
rem("LEV_L, LEV_H, LEV_R = 5.50, 1.04, .61 ", "LEV_L, LEV_H, LEV_R = 5.50, 1.04, .665")
rem("a = np.linspace(180 - a0, 180 + a0, 5); a = np.linspace(a0, 360 - a0, 17)", "a = np.linspace(a0, 360 - a0, 25)")
rem("def poignee():", '''def contour_trou(j=0.0):
    """ouverture de la cuvette autour du levier : elle le suit de pres, sauf devant le bout avant, ou un croissant noir laisse le bout s'enfoncer quand on appuie sur PUSH [M] hf_pilote, planche 087"""
    h, l = LEV_H / 2 + .055 + j, LEV_L + .055 + j; r = lambda v: .735 + j + .13 * (1 - lisse_(abs(v - 180), 22, 46)); a0 = math.degrees(math.asin(h / (.735 + j))); c = .07 + j
    return [(r(v) * math.cos(v * RAD), r(v) * math.sin(v * RAD)) for v in np.r_[np.linspace(a0, 130, 6), np.linspace(134, 226, 13), np.linspace(230, 360 - a0, 6)]] + [(l - c, -h), (l - .3 * c, -h + .3 * c), (l, -h + c), (l, h - c), (l - .3 * c, h - .3 * c), (l - c, h)]


def poignee():''')
rem("tr = contour_levier(.055)", "tr = contour_trou()")
rem("c2 = contour_levier(.075)[::2]; b = extrusion(stade(STADE[0] + .30, STADE[1] + .30, cx=CX_POI, n=9)", "c2 = contour_trou(.02); c2 = c2[:25:2] + c2[25:]; b = extrusion(stade(STADE[0] + .30, STADE[1] + .30, cx=CX_POI, n=9)")
rem("tige(-.69, -.42, .30, 14, \"acier_phosphate\", .03)", "tige(-.69, -.52, .30, 14, \"acier_phosphate\", .03)")
rem("o = (Z @ [-.06, 0, 0, 1])[:3]; DECORS.append(dict(nom=\"pp_push\"", "o = (Z @ [-.10, 0, 0, 1])[:3]; DECORS.append(dict(nom=\"pp_push\"")
open(B, "w", encoding="utf-8", newline="\n").write(t)
print("blocs 20 a 70 ecrits")
