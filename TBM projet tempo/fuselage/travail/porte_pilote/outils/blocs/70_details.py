# ================================================================== ferrures, voyants, commandes et garnitures rapportees
RX = np.diag([1.0, -1.0, -1.0, 1.0])                                                     # demi-tour autour de X


def sur_porte(f, s, d, e0=.5):
    """repere pose sur le chant de la porte (garniture de champ f), au point d'abscisse s et de profondeur d : Z vers l'encadrement, X le long du contour, Y vers l'exterieur"""
    q, w, _ = au([s]); e = np.arange(e0, -3.0, -.02); g = f(K.point(q + e[:, None] * w, d)); i = np.nonzero(g <= 0)[0]
    if not len(i): raise SystemExit("porte_pilote : chant introuvable s %.2f d %.2f" % (s, d))
    i = max(int(i[0]), 1); e = e[i - 1] - .02 * g[i - 1] / (g[i - 1] - g[i]); p = K.point(q + e * w, d)[0]; n = _n(np.array([f((p + v)[None])[0] - f((p - v)[None])[0] for v in np.eye(3) * .02])); return X.repere(p, n, rep_chant(s, d, e)[:3, 0])


def sur_cadre(s, d):
    """repere pose sur l'habillage de l'encadrement : Z vers la porte, X le long du contour, Y vers l'interieur"""
    def pt(s_, d_): h = habit(np.array([s_]))[0]; q, w, _ = au([s_]); return K.point(q + np.interp(-d_, -h[:7, 1], h[:7, 0]) * w, d_)[0]
    x, y = pt(s + .3, d) - pt(s - .3, d), pt(s, d - .25) - pt(s, d + .25); return X.repere(pt(s, d), np.cross(x, y), x)


def place(M, x, y, z=0.0): return M @ tra(x, y, z)


def tetes(M, P, r=.15, fin="visserie", n=10):
    """petites vis a tete bombee aux points (x, y) du plan de M"""
    v = revolution([(-.02, r), (.03, r), (.058, r * .72), (.058, 0)], n, fin, seuil=40); return somme([v.T(place(M, *p)) for p in P])


def anneau_(M, h=.19):
    """anneau d'air : joint blanc epais autour d'un trou ferme par un tamis [M] n960dh_pilote, hahf_pilote, t980_pilote_z"""
    r, t = AN_R, AN_T; return revolution([(-.08, r - .03), (h * .47, r - .01), (h * .9, r - .08), (h, r - .18), (h * .95, t + .14), (h * .53, t + .015), (-.12, t), (-.12, 0)], 28, "joint_blanc", seuil=42, fins=["joint_blanc"] * 6 + ["grille"]).T(M)


def cuvette(l, h, prof, r, fond=None):
    """doublure noire d'une fente de pene ; fond : ouverture (l, h, y) laissee dans son fond"""
    r = h / 2 - .036 if r is None else r - .02; return gobelet(X.rect(l - .07, h - .07, max(r, .02), pas=36), -prof + .03, -.012, "noir_mat", X.rect(fond[0], fond[1], .04, cy=fond[2], pas=90) if fond else None)


def doigt(v):
    """doigt basculant d'un pene, dans son repere : lame coudee autour de son axe"""
    a, c, b = v["pivot"], v["coude"], v["bout"]; k = lambda p, q, r, s, e, ch: X.bloc(X.enveloppe([(*p, r), (*q, s)], 10), -e, e, ch, "acier_poli")
    return (k(a, c, .125, .115, .066, .018) + k(c, (b[0], b[1] - .075), .112, .075, .082, .022) + X.bloc(cercle(*a, .15, 12), -.092, .092, .015, "acier_poli") + tige(-v["axe"], v["axe"], .06, 6, "visserie", .01).T(tra(*a, 0))).T(rot("X", 90))


def languette(l, y0, yc, y1, n=9):
    """plaque en D : bord droit en y0, contre le joint, bout rond en y1"""
    return [(l / 2, y0), (-l / 2, y0)] + [(-l / 2 * math.cos(t), yc - (yc - y1) * math.sin(t)) for t in np.linspace(0, math.pi, n)]


# ferrure a quatre vis, bord droit contre le joint, deux oreilles du cote de la cabine [M] t980_pilote_z, hahf_pilote, n960dh_pilote
PAPILLON = [(-.87, -.81), (-.55, -.76), (-.30, -.66), (.30, -.66), (.55, -.76), (.87, -.81), (1.10, -.74), (1.25, -.55), (1.27, -.35), (1.18, -.12), (1.12, .10), (1.15, .35), (1.22, .64), (-1.22, .64), (-1.15, .35), (-1.12, .10), (-1.18, -.12), (-1.27, -.35), (-1.25, -.55), (-1.10, -.74)]


def details_porte():
    L = []; R = trous_(); fe = fixations()
    noms = {"PP_PENE_AR": "Pêne arrière : doigt basculant qui entre dans le montant arrière", "PP_PENE_HAUT": "Pêne haut du pan oblique : doigt basculant qui entre dans la gâche dorée du haut", "PP_PENE_AV": "Pêne avant du pan oblique : doigt basculant qui entre dans la gâche dorée du bas", "PP_PENE_BAS": "Pêne bas : doigt basculant qui verrouille le bas de la porte"}
    for n, lib in noms.items():
        v = MV.PENES[n]; L.append(dict(p=doigt(v).T(R[n] @ tra(0, v["y"], 0)), nom=n, os_=n, atlas="D", densite=1.2, eclate=tuple(R[n][:3, 2] * 6), ref="[M] fentes vues sur t980_pilote_z, n330kt_ml_pil, n960dh_pilote ; forme et mouvement [E]", libelle=lib)); q = FENTES[n]
        fe = fe + cuvette(*q[0][:4], fond=(q[1][0] - .08, q[1][1] - .06, q[1][4]) if len(q) > 1 else None).T(R[n])
        for l, h, p, r, y in q[1:]: fe = fe + cuvette(l, h, p - q[0][2], r).T(R[n] @ tra(0, y, -q[0][2]))
    # cadre noir de la fente arriere, plaque en D du pene bas
    fe = fe + X.bloc(X.rect(2.42, 1.04, .16, pas=45), -.04, .05, .02, "plastique_noir", trous=[X.rect(2.09, .73, .07, pas=45)]).T(R["PP_PENE_AR"]) + X.bloc(languette(2.30, .60, .10, -.75, 11), -.06, .055, .022, "plastique_noir", trous=[X.rect(1.67, .35, .17, pas=45)]).T(R["PP_PENE_BAS"])
    # ferrure a quatre vis ; plaque en D et son plot a bille ; anneau d'air
    M = sur_porte(f_haut, 44.3, -1.25); fe = fe + X.bloc(PAPILLON, -.07, .09, .03, "peinture_noire").T(M) + tetes(M, [(sx * .87, sy * .41, .085) for sx in (-1, 1) for sy in (-1, 1)], .145)
    M = sur_porte(f_bas, 39.5, -.94); fe = fe + X.bloc(languette(1.48, .32, .06, -.68), -.06, .055, .022, "plastique_noir").T(M) + X.bloc(languette(1.12, .22, .06, -.50), .04, .085, .02, "peinture_noire").T(M)
    fe = fe + revolution([(.07, .345), (.105, .335), (.112, .30), (.09, .255), (.09, .13), (.15, .12), (.19, .075), (.20, 0)], 14, "inox_poli", seuil=40, fins=["inox_poli"] * 3 + ["noir_mat"] + ["inox_poli"] * 3).T(M) + anneau_(R["anneau"], .12)
    fe = fe + T.seme(T.vis_fraisee(d=.40, fin="visserie", empreinte="croix", h=.012, prof=.06, n=10), [sur_porte(f_haut, 60.35, -.84), sur_porte(f_haut, 47.1, -.89), sur_porte(f_bas, 18.5, -1.02)]) + tetes(sur_porte(f_bas, 34.4, -.72), [(0, 0)], .18, "visserie", 12)
    pb = lambda s, e: rep_peau(au([s], e)[0], float(d_bride(s)), dedans=True)[0]; fe = fe + X.bloc(X.enveloppe([(0, -.075, .15), (0, .075, .15)], 14), -.02, .12, .04, "visserie").T(pb(110.62, -1.66)) + revolution([(-.02, .17), (.04, .17), (.07, .13), (.07, 0)], 12, "visserie", seuil=40).T(pb(110.42, -1.05)) + X.bloc(X.rect(.50, .42, .10, pas=45), -.02, .10, .03, "plastique_blanc").T(pb(4.87, -.61))
    L.append(dict(p=fe, nom="PP_FERRURES_PORTE", os_=PP, atlas="D", densite=1.1, ouvert=1, eclate=(6, 0, 0), ref="[M] t980_pilote_z, hahf_pilote, n960dh_pilote, n330kt_ml_pil", libelle="Ferrures du chant de la porte : fentes des pênes, ferrure noire à quatre vis, plaque en D et son plot, anneau d'air et son tamis, vis, fixations dorées"))
    # voyants de verrouillage : godet noir, repere vert ; vis de la garniture
    vo = Piece(); g = revolution([(-.04, .22), (.022, .22), (.036, .20), (.030, .168), (.006, .152), (.006, 0)], 12, "plastique_noir", seuil=40) + X.bloc(X.rect(.08, .20, .035, pas=45), .003, .013, .003, "vert_vif")
    n = _n([.77, .62, .16])
    for M in (rep_sur(f_haut, (18.85, 22.75, -146.435), (.64, .34, .69)), rep_sur(f_haut, (17.0, 16.2, -121.2), (1.0, 0, 0)), rep_sur(f_haut, np.array([18.29, 24.49, -131.85]) - 3 * n, n)): vo = vo + g.T(M)
    M = rep_sur(f_bas, (20.0, 5.0, -136.1), (1.0, 0, 0)); vo = vo + (revolution([(-.04, .50), (.035, .50), (.065, .45), (.06, .42), (.012, .40), (.012, 0)], 20, "plastique_noir", seuil=40) + X.bloc(X.rect(.46, .72, .22, pas=30), .006, .035, .012, "plastique_blanc") + X.bloc(X.rect(.15, .46, .06, pas=45), .03, .042, .004, "vert_vif")).T(M)
    n = _n([.15, .97, .1]); vo = vo + T.vis_fraisee(d=.36, fin="garniture_grise", h=.02, prof=.05, n=10).T(rep_sur(f_haut, np.array([19.56, 25.0, -135.3]) - 4 * n, n)) + T.vis_fraisee(d=.46, fin="visserie", h=.03, prof=.06, n=10).T(rep_sur(f_bas, (18.5, -1.68, -118.22), (1.0, 0, 0)))
    vo = vo + somme([tetes(rep_sur(f_bas, (18.5, y, a), (1.0, 0, 0)), [(0, 0)], .21, "plastique_noir", 12) for y, a in ((-8.40, -123.40), (-8.37, -119.70))])
    L.append(dict(p=vo, nom="PP_VOYANTS", os_=PP, atlas="C", densite=1.6, ouvert=1, eclate=(-13, 0, 0), ref="[O] figure du manuel [M] t980_pilote_z, n330kt_ml_pil", libelle="Voyants de verrouillage des pênes, à repère vert, et vis des garnitures"))
    # bouche d'air orientable au bout de l'accoudoir
    bo = revolution([(-.44, 0), (-.44, .775), (-.012, .775), (-.012, 1.04), (.03, 1.04), (.05, .99), (.045, .84), (.01, .79), (-.10, .765), (-.40, .74), (-.40, 0)], 28, "plastique_noir", seuil=40)
    a = [22, 40, 58, 72, 84]; bu = revolution([(-.40, .30), (-.40, .60)] + [(-.42 + .60 * math.sin(v * RAD) * .72, .10 + .62 * math.cos(v * RAD) * .95) for v in a[:4]] + [(-.06, .30), (-.20, .27)], 20, "noir_mat", ferme=True, seuil=60)
    ai = somme([X.bloc(X.rect(.60, .03, .0), -.36, -.10, 0, "plastique_noir").T(rot("Z", v)) for v in (0, 90)]) + tige(-.36, -.05, .075, 10, "plastique_noir", .02)
    L.append(dict(p=(bo + bu.T(rot("X", 9)) + ai).T(M_NEZ), nom="PP_BOUCHE_AIR", os_=PP, atlas="C", densite=1.5, eclate=(-16, 0, 0), ref="[M] hls_vyb, t980_pilote_z, dh_pilote", libelle="Bouche d'air orientable au bout de l'accoudoir"))
    # tirette de l'accoudoir : cadre, logement noir, barrette
    M = R["tirette"]; c = X.rect(TIR_L, TIR_H, .03, pas=90); h = X.rect(TIR_L - .50, TIR_H - .36, .05, pas=45); t = X.bloc(c, -.06, .035, .018, "alu_brosse", trous=[h]) + extrusion(X.rect(TIR_L - .46, TIR_H - .32, .05, pas=45), -.405, -.37, fin="noir_mat") + extrusion(X.rect(TIR_L - .46, TIR_H - .32, .05, pas=45), -.39, -.02, trous=[h], fin="noir_mat")
    t = t + X.bloc(X.rect(TIR_L - .52, .36, .05, cy=-.17, pas=45), -.10, .015, .05, "chrome", bas=.04)
    L.append(dict(p=t.T(M), nom="PP_TIRETTE", os_=PP, atlas="C", densite=1.5, eclate=(-17, 0, 0), ref="[M] hls_vyb, t980_pilote_z", libelle="Tirette chromée dans l'accoudoir, devant la bouche d'air"))
    # plaque argentee qui ferme le bas du renfoncement : tole polie, bourrelet en bas, bout arriere arrondi, deux pattes vers le fond [M] n330kt_ml_pil, bout avant croise avec t980_pilote_z [O] figure du manuel
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 1.0, 0), (-1.0, 0, 0), (0, 0, 1.0), (22.52, -2.69, -121.65); r, l = .225, 2.62          # X vers le haut, Y vers la cabine, Z vers le nez
    p = extrusion([(1.23, .01), (1.23, .06), (.28, .06)] + [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v in range(24, 361, 21)], -l, l, fin="alu_poli_ext") + somme([revolution([(-.03, 0), (-.03, r * .90)] + [(r * math.sin(v * RAD) * .95, r * math.cos(v * RAD) * .99) for v in range(0, 91, 18)], 12, "alu_poli_ext", seuil=80).T(tra(0, 0, e * (l - .01)) @ rot("X", 0 if e > 0 else 180)) for e in (-1, 1)])
    p = p + X.bloc(X.enveloppe([(.12, .04, .085), (1.145, .04, .085)], 10), -l - .06, -l + .10, .03, "alu_poli_ext") + somme([X.bloc([(.45, -1.98), (.75, -1.98), (.75, .02), (.45, .02)], e * 1.9 - .30, e * 1.9 + .30, .01, "noir_mat") for e in (-1, 1)])
    L.append(dict(p=p.T(M), nom="PP_PLAQUE_PIED", os_=PP, atlas="C", densite=1.2, eclate=(-14, -2, 0), ref="[O] figure du manuel [M] n330kt_ml_pil, t980_pilote_z", libelle="Plaque argentée sous l'accoudoir, contre laquelle se range le marchepied : tôle polie à bourrelet"))
    L += [coutures(), bords_embrasure(), placard_limites()]; return L


COUTURE = [(-140.2, 2.62), (-139.6, 2.77), (-138.5, 2.95), (-137.15, 3.27), (-135.8, 3.60), (-134.4, 3.88), (-133.0, 4.10), (-131.4, 4.38), (-129.7, 4.58), (-128.6, 4.62), (-127.4, 4.38), (-126.1, 3.96), (-124.85, 3.52), (-123.66, 3.22), (-122.3, 3.03), (-120.9, 3.02), (-119.7, 3.05)]          # (a, y) sur la joue de l'accoudoir [M] t980_pilote_z


def coutures():
    """couture contrastee pres du bord de l'accoudoir ; rainure du panneau avant ; fond sombre de la poignee de maintien"""
    P, N = [], []
    for a in np.arange(-140.2, -119.6, .6): p, n = pose_sur(f_acc, (17.5, float(pch(a, COUTURE)), a), (1.0, 0, 0)); P.append(p); N.append(n)
    P, N = np.array(P), np.array(N); LL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = Piece(); V, F_, U = [], [], []; g = lambda A, v: np.array([np.interp(v, LL, A[:, i]) for i in range(3)])
    for k, v in enumerate(np.arange(.12, LL[-1] - .15, .27)):
        a, b = g(P, v), g(P, v + .20); n = _n(g(N, v + .10)); c = _n(np.cross(n, b - a)) * .022; h = n * .018; i = len(V); V += [a - c + n * .003, b - c + n * .003, b + c + n * .003, a + c + n * .003, a + (b - a) * .12 + h, a + (b - a) * .88 + h]; F_ += [(i, i + 1, i + 5, i + 4), (i + 2, i + 3, i + 4, i + 5)]; U += [[(k * .3, 0), (k * .3 + .2, 0), (k * .3 + .18, .03), (k * .3 + .02, .03)], [(k * .3 + .2, .08), (k * .3, .08), (k * .3 + .02, .05), (k * .3 + .18, .05)]]
    m.ajoute(np.array(V), F_, U, ["couture_claire"] * len(F_)); ru = lambda A, B_, fin: Piece().ajoute(np.r_[A, B_], [(i, i + 1, len(A) + i + 1, len(A) + i) for i in range(len(A) - 1)], [[(i, 0), (i + 1, 0), (i + 1, .1), (i, .1)] for i in range(len(A) - 1)], [fin] * (len(A) - 1))
    Q = [];                                                                          # rainure horizontale du panneau avant [M] n330kt_ml_pil
    for a in (-118.9, -118.5, -118.0, -117.4, -117.05, -116.88, -116.80): p, n = pose_sur(f_bas, (17.0, 1.95, a), (1.0, 0, 0)); Q.append(p + n * .008)
    Q = np.array(Q); m = m + ru(Q - (0, .03, 0), Q + (0, .03, 0), "joint_noir")
    return dict(p=m, nom="PP_COUTURES", os_=PP, atlas="C", densite=1.6, niv=1, ouvert=1, eclate=(-15, 0, 0), ref="[M] t980_pilote_z, hls_vyb", libelle="Couture contrastée de l'accoudoir et rainure du panneau avant")


def pt_qvd(q, v, d):
    """point du montant oblique : q le long du montant, v en travers (repere de la poignee de maintien), d sous la peau"""
    a, y = -129.2 + .809 * q + .588 * v, 22.2 - .588 * q + .809 * v; x = np.linspace(17.0, 26.0, 451); r = REL(np.stack([x, np.full(451, y), np.full(451, a)], 1))[2] - d; i = max(int((r > 0).argmax()), 1); return np.array([x[i - 1] + (x[i] - x[i - 1]) * r[i - 1] / (r[i - 1] - r[i]), y, a])


def bord5(L, d, dl, c):
    """points (u, a) de la paroi pres du bord libre, a la profondeur d, decales de c vers la glace ; L : (coin, part de l'angle), ou (coin, 1 + part du cote qui le suit)"""
    k = np.where(d > dl - FAC, 0, 1); O_ = np.zeros((len(L), 2)); n = len(L)
    for z in (0, 1):
        e, R = cotes5(d, dl, z); a, b = [np.stack([e(i, np.full(n, v))[0] for i in range(5)], 1) for v in (99.0, -99.0)]; s = [np.stack([e(i, np.full(n, v))[1] * np.ones(n) for i in range(5)], 1) for v in (99.0, -99.0)]

        def coin(m, j, g):
            o = S5[j] + MI5[j] @ [a[m, j - 1] - R[m, j], b[m, j] - R[m, j]]; f = SA5[j - 1] + g * DA5[j]; h = (1 - g) * s[0][m, j - 1] + g * s[1][m, j]; return o + (R[m, j] - c * math.sqrt(1 + h * h)) * np.array([math.cos(f), math.sin(f)])
        for m, (j, g) in enumerate(L):
            if k[m] == z: O_[m] = coin(m, j, g) if g <= 1 else coin(m, j, 1.0) * (2 - g) + coin(m, (j + 1) % 5, 0.0) * (g - 1)
    return O_


def bords_embrasure():
    """bord net de l'embrasure tout autour de la glace, bague et fond noir de la fente d'air courbe, doublure noire de la fente de la poignee de maintien"""
    def tour(C_):
        dl = np.full(len(C_), -1.0)
        for _ in range(3): dl = REL(K.point(bord5(C_, dl, dl, 0.0), dl - .1))[12]
        return K.point(bord5(C_, dl, dl, 0.0), dl), dl
    fi = [(j, g) for j in range(5) for g in np.linspace(0, 2, 61)[:-1]]; A = tour(fi)[0]; m = len(fi); A = np.r_[A, A[:1]]; I = [30 * i for i in range(11)]          # tour du bord libre : conges et cotes, en prenant des points jusqu'a suivre la ligne exacte a .014 in pres
    while True:
        t = np.interp(np.arange(m + 1), I, np.arange(len(I))); i = np.minimum(t.astype(int), len(I) - 2); a, b = A[np.array(I)[i]], A[np.array(I)[i + 1]]; e = b - a; g = np.clip(((A - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1); r = np.linalg.norm(A - a - g[:, None] * e, axis=1); k = int(r.argmax())
        if r[k] < .014: break
        I = sorted(I + [k])
    G = []; C_ = [fi[i] for i in I[:-1]]; dl = tour(C_)[1]
    for u, c in ((-.42, -.07), (-.17, .007), (-.03, .017), (.025, .011), (.045, -.02), (.045, -.12), (-.10, -.16)): G.append(K.point(bord5(C_, dl + u, dl, c), dl + u))
    p = coque(np.stack(G, 1), "garniture_claire", True); A, N = ligne_air(); t = np.gradient(A, axis=0); t -= (t * N).sum(1, keepdims=True) * N; t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(N, t); f = np.arange(36, 145, 36) * RAD
    P, U_, Z_ = [list(x) for x in (A, b, N)]; e = lambda i, sg: [(A[i], sg * (math.cos(v) * b[i] + math.sin(v) * t[i]), N[i]) for v in f]; R = list(zip(A, b, N)) + e(-1, 1) + list(zip(A[::-1], -b[::-1], N[::-1])) + e(0, -1)          # tour de la fente : (ligne, direction, normale)
    p = p + coque(np.array([[c + x * u + z * v for x, z in ((.092, -.125), (.092, .008), (.101, .024), (.118, .030), (.150, .024), (.180, -.016), (.125, -.125))] for c, u, v in R]), "garniture_claire", ferme=True)
    B_ = A.copy(); B_[0] -= .07 * t[0]; B_[-1] += .07 * t[-1]; p = p + coque(np.stack([B_ + x * b + z * N for x, z in ((-.105, -.105), (.105, -.105), (.105, -.085), (-.105, -.085))], 1), "noir_mat")

    p = p + poignee_maintien()
    return dict(p=X.lisse(p, 55), nom="PP_BORDS_EMBRASURE", os_=PP, atlas="C", densite=1.2, eclate=(-9, 1, 0), ref="[M] t980_pilote_z, hahf_pilote, n960dh_pilote [P] poignee_porte_pilote, n964bl_46_pilote", libelle="Bord de l'embrasure de la glace, fente d'air courbe du montant avant, poignée de maintien du montant oblique et son ouverture")


def poignee_maintien():
    """poignee de maintien : le montant oblique s'epaissit devant la paroi, avec une rampe en haut, un bord libre rond et un bout franc en bas ; sous le bord, bague et fond noir de l'ouverture en amande"""
    def hp(q, d, c):
        """point a la profondeur d, decale de c de la paroi vers la glace ; q : abscisse, ou fonction de v"""
        f = q if callable(q) else lambda v: q + 0 * v; v = np.arange(-1.9, 1.5, .05); X_ = np.array([pt_qvd(float(a), b, d) for a, b in zip(f(v), v)]); g = paroi(REL(X_)) - c; i = max(int((g <= 0).argmax()), 1); s = float(v[i - 1] + .05 * g[i - 1] / (g[i - 1] - g[i])); return pt_qvd(float(f(s)), s, d)
    G = []; rr = np.array(R_HP)[::-1]; dl = -D_HP
    for q0, c in ((-.432, None), (-.42, 0), (.0, 0), (.45, 0), (.78, -.004), (.95, 0), (1.5, 0), (2.1, 0), (2.7, 0), (3.3, 0), (3.9, 0), (4.40, 0), (4.50, -.014), (4.54, -.05), (4.55, None)):          # stations : les lignes du haut et du bas sont penchees en travers du montant
        w = float(lisse_(q0, 1.2, 3.8)); f = lambda v: q0 + np.clip(v + 1.1, 0, 1.2) * (1 - w) + .777 * (v + .85) * w; m = float(np.clip(.15 + .654 * (q0 + .42), .15, 1.0)); da = float(REL(hp(f, -3.05, 0.0)[None])[10, 0]) + .12; S_ = [(da - .02, -.06)]
        for d, e in [(da + (dl - .08 - da) * u, 0.0) for u in (0, .20, .41, .62, .82, 1.0)] + [(dl - .040, -.0107), (dl - .011, -.04), (dl, -.08)]: k = float(np.interp(d, rr[:, 0], rr[:, 1])); S_.append((d, -.06 if c is None else max(m * k, min(.045, k)) + e + c))
        G.append([hp(f, d, e) for d, e in S_ + [(dl, -.066), (-2.3, -.075)]])
    p = coque(np.array(G), "garniture_claire"); k = np.interp(np.arange(len(OUV_HP)), [0, 1, 3, 5], [.0, .3, .8, 1.0]); G = []
    for (q, d), n, a in zip(OUV_HP, OUV_N, k): G.append([hp(q + x * n[0], d + x * n[1], z) for x, z in ((0, -.066), (0, .030 * a - .022), (.014 * a, .042 * a - .022), (.05 * a, .040 * a - .022), (.10 * a + .004, -.022), (.05, -.066))])
    p = p + coque(np.array(G)[::-1], "garniture_claire"); i = OUV_HP[:, 0]; h = [(q, float(np.interp(q, i[:11], OUV_HP[:11, 1])) + .06) for q in np.linspace(-.12, 3.02, 8)]; return p + coque(np.array([[hp(q, d, c) for d, c in ((e, -.050), (-1.99, -.050), (-1.99, -.070), (e, -.070))] for q, e in h]), "noir_mat")


PLAC = (-129.76, -120.34)                                                             # placard 1 : ses deux bouts (a) [M] trois cameras


def placard_limites():
    """plaque des limites d'emploi : feuille mince a coins ronds, collee sur l'appui sous la glace et pliee sur l'arete du chanfrein, jusqu'a la crete [O] manuel, placard 1 : sous la glace avant gauche [M] t980_pilote_z, n330kt_ml_pil, hls_vyb [P] poignee_porte_pilote, n964bl_46_pilote"""
    A0, A1 = PLAC; k = np.nonzero((LV0[:-1] > 4) & (LV0[:-1] < 19))[0]; g, u0 = np.polyfit(CV0[k, 1], CV0[k, 0], 1); H0, H1, _ = DE.PLI; R_ = .20; lg = (A1 - A0) * math.sqrt(1 + g * g); w = _n([-1.0, g])                         # la plaque suit le bord bas de la glace, droit
    ts = np.r_[0, .05, R_ * .55, R_, np.linspace(R_, lg - R_, 9)[1:-1], lg - R_, lg - R_ * .55, lg - .05, lg]; k = np.minimum(ts, lg - ts); re = np.where(k < R_, R_ - np.sqrt(np.maximum(R_ ** 2 - (R_ - np.minimum(k, R_)) ** 2, 0)), 0.0); S_, B_ = [], []
    for t, c in zip(ts, re):
        a_ = A0 + (A1 - A0) * t / lg; q = np.array([g * a_ + u0, a_]); s = max(float(LV0[((CV0 - q) ** 2).sum(1).argmin()]), 2.8); wi, pv, pw = (float(x) for x in paroi_v(s)); n0, n1 = np.array([-1, -pv]) / math.hypot(1, pv), np.array([-1, -pw]) / math.hypot(1, pw); nm = _n(n0 + n1); nm = nm / (nm @ n0)
        e0, e1 = np.array([-pv, 1]) / math.hypot(1, pv), np.array([pw, -1]) / math.hypot(1, pw); O_ = np.array([wi, -2.6]); L_ = [(O_ + e0 * (H0 - c), n0), (O_, nm), (O_ + e1 * (H1 - c), n1)]; f = lambda p: K.point(np.array([q + p[0] * w]), np.array([p[1]]))[0]
        S_.append([f(p + .004 * n) for p, n in L_] + [f(p + .024 * n) for p, n in L_[::-1]]); B_.append([f(p + .024 * n) for p, n in L_])
    p = coque(np.array(S_), "plaque_alu"); B_ = np.array(B_); x = _n(B_[-4, 1] - B_[3, 1])
    for nom, k0, k1 in (("pp_limites_h", 0, 1), ("pp_limites_b", 1, 2)):
        l, h = DE.TAILLES[nom]; y = _n(B_[6:9, k0].mean(0) - B_[6:9, k1].mean(0)); m = (B_[3, 1] + B_[-4, 1]) / 2 + y * (.005 + h / 2) * (1 if k0 == 0 else -1); n = _n(np.cross(x, y)); n = n if n[0] < 0 else -n
        DECORS.append(dict(nom=nom, sur="PP_PLACARD", o=tuple(m + .4 * n), n=tuple(n), x=tuple(_n(x - (x @ n) * n)), l=l, h=h, forme="rect", libelle="Placard des limites d'emploi : vitesses, masses, centrage, facteurs de charge", ref="[O] manuel, section 2.9, placard 1"))
    return dict(p=p, nom="PP_PLACARD", os_=PP, atlas="C", densite=1.0, eclate=(-10, 3, 0), ref="[O] manuel, placard 1 [M] t980_pilote_z, n330kt_ml_pil, hls_vyb [P] poignee_porte_pilote", libelle="Plaque des limites d'emploi, sur l'appui sous la glace du pilote")


def details_cadre():
    L = []; fe = Piece(); go = Piece()
    for n, s in zip(("PP_PENE_HAUT", "PP_PENE_AV"), S_RECEPT):                       # gaches dorees : platine, bossage fendu, axe ou se pose le pene [M] n330kt_XF
        v = MV.PENES[n]; M = rep_chant(s, -1.92, .10) @ RX; t = np.linalg.inv(M) @ rep_pene(n) @ [v["bout"][0], v["y"], v["bout"][1], 1]; x, y = float(t[0]) + .07, float(np.clip(t[1], .0, .7))
        c = X.enveloppe([(-.68, -.66, .34), (.66, -.58, .34), (-.66, .50, .34), (.60, .60, .34)], 10); go = go + X.bloc(c, -.03, .11, .025, "or_anodise").T(M); bo = X.bloc(X.enveloppe([(x, y - .40, .42), (x, y + .78, .37)], 14), .09, .46, .05, "or_anodise", trous=[X.enveloppe([(x, y - .02, .25), (x, y + .62, .22)], 10)])
        ha = n == "PP_PENE_HAUT"; k = bo.v[:, 2] > .2; bo.v[k, 2] -= (.26 * np.clip((bo.v[k, 1] - .2) / .7, 0, 1) if ha else .14 * np.clip((bo.v[k, 1] - y) / .9, 0, 1)); go = go + bo.T(M) + (tige(.02, .755, .105, 10, "acier_poli", .02) + tige(.40, .49, .155, 10, "acier_poli", .02)).T(M @ tra(x - .07, y + .86, .125 if ha else .235) @ rot("X", 90))          # gache du haut plus basse : la crete de la garniture passe a .3 de sa platine
        go = go + somme([six_pans(.34, .15, fin="visserie", z0=.10).T(M @ tra(a, b, 0)) for a, b in ((-.72, -.70), (.72, -.62), (-.72, .52), (.68, .62))])
    L.append(dict(p=X.propre(go), nom="PP_GACHES", os_=FU, atlas="D", densite=1.2, eclate=(4, 2, 0), ref="[M] n330kt_XF, ho_pilote, dh_pilote", libelle="Gâches dorées des deux pênes du pan oblique, à quatre boulons, avec leur bossage fendu"))
    for n, (l, h, z) in (("PP_PENE_AR", (1.75, .92, .28)), ("PP_PENE_BAS", (1.35, .90, .24))):    # fentes des penes arriere et bas : boitier noir en saillie sur l'habillage, ou entre le bout du pene
        v = MV.PENES[n]; t = (rep_pene(n) @ [.06, v["y"], v["bout"][1], 1])[:3]; M = sur_cadre(abs_ex(t), float(REL(t[None])[2][0])); fe = fe + X.bloc(X.rect(l, h, .15, pas=30), -.05, z, .03, "plastique_noir", trous=[X.rect(l - .32, h - .30, .08, pas=45)]).T(M) + X.bloc(X.rect(l - .24, h - .22, .08, pas=45), -.05, .012, 0, "noir_mat").T(M)
    M = sur_cadre(44.65, -1.62); fe = fe + X.bloc(X.rect(1.72, 1.02, .30, pas=30), -.05, .09, .03, "peinture_noire").T(M) + tetes(M, [(sx * .62, sy * .30, .085) for sx in (-1, 1) for sy in (-1, 1)], .11) + revolution([(.07, 0), (.07, .21), (.17, .15), (.20, .08), (.20, 0)], 12, "acier_phosphate", seuil=40).T(M)          # ferrure noire a quatre vis
    M = sur_cadre(s_y(14.7, True), -2.12); fe = fe + revolution([(-.03, 0), (-.03, .19), (.035, .19), (.05, .165), (.03, .135), (.03, 0)], 14, "chrome", seuil=40).T(M) + revolution([(.02, 0), (.02, .13), (.055, .11), (.085, .06), (.09, 0)], 12, "vert_vif", seuil=60).T(M)          # petit voyant vert
    fe = fe + anneau_(sur_cadre(26.74, -3.08), .10)
    M = sur_cadre(s_y(1.45, False), -2.18); fe = fe + X.bloc(X.rect(1.65, .62, .17, pas=30), -.07, .025, .012, "anodise_gris").T(M) + tetes(M, [(-.60, -.10, .02), (.60, -.10, .02)], .11)           # equerre du cordon
    M = sur_cadre(s_y(1.64, False), -2.62); M = X.repere(MV.CORDON[0] - MV.CORDON_RET * M[:3, 2], M[:3, 2], (0, 1.0, 0)); fe = fe + revolution([(-.05, .185), (-.05, .245), (.012, .245), (.022, .22), (.022, .185)], 14, "noir_mat", ferme=True, seuil=40).T(M); nb = M[:3, 2]
    M = sur_cadre(s_y(2.35, False), -2.90); fe = fe + revolution([(-.02, .41), (-.02, .845), (.41, .845), (.46, .79), (.46, .47), (.40, .41)], 20, "caoutchouc_noir", ferme=True, seuil=40).T(M) + revolution([(-.02, .345), (-.02, .42), (.52, .42), (.535, .36)], 16, "alu_brosse", ferme=True, seuil=40).T(M)          # bague de mousse et son tube
    M = sur_cadre(s_y(-2.05, False), -2.42); fe = fe + X.bloc(X.rect(.95, .56, .16, pas=30), -.04, .30, .07, "plastique_noir").T(M) + tetes(M, [(.22, 0, .29)], .10)
    L.append(dict(p=fe, nom="PP_FERRURES_CADRE", os_=FU, atlas="D", densite=1.0, ouvert=1, eclate=(-3, 0, 0), ref="[M] n330kt_XF, ho_pilote, dh_pilote", libelle="Ferrures de l'encadrement : fentes des pênes, ferrure noire à quatre vis, voyant vert, anneau et sa grille, équerre du cordon, bague de mousse"))
    # cordon : trace porte ouverte (abscisse vers la porte, hauteur du cote de la baie), il sort de sa bague et passe par-dessus l'arete de l'encadrement ; ramene porte fermee par l'inverse de l'etirement
    A, B_ = MV.CORDON; Mo = F.etire(A, B_, A, F.applique(F.matrice(*F.AXES["PORTE_PILOTE"]), B_[None])[0]); b = F.applique(Mo, B_[None])[0]; u = _n(b - A); h = _n(nb - (nb @ u) * u); lg = float(np.linalg.norm(b - A))
    p = X.balaye(np.array([A + x * u + y * h for x, y in ((-.03, -.17), (.06, .0), (.22, .125), (1.6, .29), (2.45, .405), (2.66, .42), (2.9, .405), (4.0, .235), (lg, 0))]), .11, 10, "gaine_verte"); p.v = F.applique(np.linalg.inv(Mo), p.v)
    L.append(dict(p=X.lisse(p, 150), nom="PP_CORDON", os_="PP_CORDON", atlas="D", densite=1.2, eclate=(2, 0, 3), ref="[M] n330kt_XF, n330kt_ml_pil", libelle="Cordon vert tressé qui retient la porte ouverte")); return L


# ================================================================== etiquettes rouges et blanches de l'interieur [O] planche 088 [M] position croisee sur trois photos
def etiquettes():
    for A, lib in ((DE.ARC_PULL, "Étiquette PULL & TURN : sens du levier intérieur"), (DE.ARC_HOLD, "Étiquette HOLD TO UNLOCK, autour du bouton")):
        t = A["haut"] * RAD; x0, x1, y0, y1 = A["boite"]; Y_ = np.array([math.cos(t), math.sin(t)]); X_ = np.array([math.sin(t), -math.cos(t)]); o = np.array(A["c"]) + X_ * (x0 + x1) / 2 + Y_ * (y0 + y1) / 2          # plan (a, y)
        DECORS.append(dict(nom=A["nom"], sur="PP_GARNITURE_BAS", o=(float(x_fond(o[0])) - .25, float(o[1]), float(o[0])), n=(-1.0, 0, 0), x=(0, float(X_[1]), float(X_[0])), l=x1 - x0, h=y1 - y0, forme="rect", libelle=lib, ref="[O] planche 088 [M]"))
    for n, c in (("pp_hold_pointe_g", -.5), ("pp_hold_pointe_d", .5)):                  # en deux moities, pour suivre l'arrondi de la bague
        l, h = DE.TAILLES[n]; DECORS.append(dict(nom=n, sur="PP_BAGUE_BOUTON", o=(MV.BOUTON[0] - .6, MV.BOUTON[1] + 1.015 - h / 2, MV.BOUTON[2] + c * (l - .012)), n=(-1.0, 0, 0), x=(0, 0, 1.0), l=l, h=h, forme="rect", libelle="Pointe rouge de l'étiquette HOLD TO UNLOCK, vers le bouton", ref="[O] planche 088 [P] poignee_porte_pilote"))
    return []
