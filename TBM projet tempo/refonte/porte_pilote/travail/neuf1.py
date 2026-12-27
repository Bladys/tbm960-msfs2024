def caisson():
    """caisson noir et joint tubulaire, tendus sur les memes sections : l'un ne traverse jamais l'autre (constat P9)"""
    s = sections_(); h = ch(s); dc = d_tube(s); db = d_bride(s); y = K.point(au(s)[0])[:, 1]; bas = lisse_(tr_(s), 104.5, 108.5) * (1 - lisse_(tr_(s), 121.5, 126.0)); n = len(s); PR = np.zeros((n, 8, 2)); ea = -.60 + .40 * h; da = dc + .15 + .10 * h; fi = -2.15 - .55 * bas          # levre a .10 sous la peau, loin de la face vue meme dans les coins tres galbes
    for i, (e, d) in enumerate(((ea, -.10), (ea, da), (-.64, da), (-.64, db), (fi, db), (fi, db + .06), (-.86, db + .06), (-.86, -.10))): PR[:, i, 0] = e; PR[:, i, 1] = d
    q = file_(s, PR, "peinture_noire", True); _SOL["caisson"] = arbre_(q); L = [dict(p=q, nom="PP_CAISSON", os_=PP, atlas="P", densite=.8, eclate=(11, 0, 0), ref="[M] [P]", libelle="Caisson noir de la porte : chant et aile intérieure qui portent le joint et la garniture")]
    a = np.r_[np.linspace(-135, 80, 10), 152.5] * RAD; m = len(a); PR = np.stack([np.broadcast_to(-.37 + .315 * np.cos(a), (n, m)), dc[:, None] + .305 * np.sin(a)], 2)          # neuf pas de 24 degres du cote que l'on voit, deux grands contre le caisson
    L.append(dict(p=X.lisse(file_(s, PR, "cadre_porte_gris", True), 85), nom="PP_JOINT_TUBE", os_=PP, atlas="P", densite=1.0, eclate=(8, 0, 0), ref="[M] [P]", libelle="Joint tubulaire gris clair qui s'écrase contre l'encadrement quand la porte est fermée ; il plonge derrière les charnières"))
    return L


def fixations():
    """fixations dorees sur l'aile du caisson, visibles entre le joint et la garniture du chant avant : tete a six pans sur sa rondelle [M] n330kt_ml_pil ; forme de la tete [P] ref_gache"""
    vis = rond_([(-.01, .192), (.018, .184), (.022, .10)], 11, "cadmium_jaune") + X.bloc(cercle(0, 0, .142, 6), .018, .112, .020, "cadmium_jaune")
    if "caisson" not in _SOL: caisson()
    return T.seme(vis, [assied_(_SOL["caisson"], rep_peau(au([v], e)[0], float(d_bride(v)), dedans=True)[0], .10) @ rot("Z", 37.0 * i) for i, (v, e) in enumerate(VIS_DOREES)])


def levier_int():
    """lame plate a bouts ronds, plus large vers l'axe : face miroir, chanfrein poli et tranche d'un seul tenant, qui descend sur les deux bouts ; corps noir en retrait derriere elle, qui s'evase en un socle rond pose sur la paroi"""
    L = []; M = rep_int(MV.INT); zm = MV.INT[0] - x_fond(MV.INT[2]); l, r, b = LI_L, LI_R, LI_B; ep = lambda x: .46 - .037 * x                    # zm : hauteur de la paroi, derriere le levier ; ep : epaisseur du corps noir
    n = 19; f = math.acos((r - b) / l); av, ar = np.abs(np.linspace(-f, f, n)) / RAD, np.abs(np.linspace(f, 2 * PI_ - f, n) - PI_) / RAD                    # directions des points des deux bouts, comptees depuis l'axe
    de = np.r_[.012 + .240 * np.clip((80 - av) / 42, 0, 1) ** .7, .012 + .228 * np.sqrt(np.clip(1 - (ar / 78) ** 2, 0, 1))]                                 # descente de la tranche polie : jusqu'a une limite courbe aux deux bouts
    an = lambda j, z: np.c_[olive(0, r - j, l, b - j, n), np.broadcast_to(z, 2 * n)]; p = X.lisse(coque(np.array([an(.085, .045), an(.085, -de), an(.014, -de), an(0, .014 - de), an(0, .126), an(.009, .148), an(.026, .162), an(.050, .168)]), "chrome"), 42)
    m = 13; an = lambda j, z: (lambda q: np.c_[q, z(q[:, 0])])(olive(0, r - j, l, b - j, m)); p = p + coque(np.array([an(.15, lambda x: -ep(x)), an(.085, lambda x: .008 - ep(x)), an(.048, lambda x: .034 - ep(x)), an(.036, lambda x: .080 - ep(x)), an(.036, lambda x: 0 * x + .02)]), "plastique_noir")
    S_ = [(-.36, .575, 1.95, 0), (-.475, .60, 1.62, 0), (-.55, .635, 1.34, 0), (-.63, .685, 1.12, 0), (-.72, .75, .98, 0), (zm + .085, .82, .90, 1), (zm + .03, .885, .90, 1), (zm + .008, .94, .94, 1), (zm + .008, .53, .53, 1), (zm - .22, .53, .53, 0)]; t = np.arange(32) * 2 * math.pi / 32; pn = (x_fond(MV.INT[2] - .5) - x_fond(MV.INT[2] + .5))          # socle : (z, rayon, avancee sous la lame, suit la pente de la paroi) ; il s'evase et se pose sur elle, son axe y entre
    p = p + coque(np.array([np.stack([np.where(np.cos(t) > 0, xf, R_) * np.cos(t), R_ * np.sin(t), z + sp * pn * np.where(np.cos(t) > 0, xf, R_) * np.cos(t)], 1) for z, R_, xf, sp in S_]), "plastique_noir")
    L.append(dict(p=p.T(M @ rot("Z", MV.INT_REPOS)), nom="PP_LEVIER_INT", os_="PP_LEVIER_INT", atlas="P", densite=2.2, eclate=(-16, 0, 0), ref="[P] poignee_porte_pilote [M] t980_pilote_z, hls_vyb", libelle="Levier intérieur : lame à face miroir sur un corps noir ; on le tire et on le monte pour ouvrir la porte"))
    b = revolution([(-.115, 0), (-.115, .55), (-.10, .565), (-.028, .565), (-.010, .556), (0, .535), (-.002, .505), (-.014, .43), (-.028, .30), (-.034, 0)], 30, "noir_brillant", seuil=50)
    L.append(dict(p=b.T(rep_int(MV.BOUTON)), nom="PP_BOUTON", os_="PP_BOUTON", atlas="P", densite=1.5, eclate=(-18, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil [P] poignee_porte_pilote", libelle="Bouton de déverrouillage : on le tient enfoncé pour pouvoir bouger le levier"))
    zb = MV.BOUTON[0] - x_fond(MV.BOUTON[2]); q = revolution([(zb - .10, .60), (zb - .10, .975), (zb + .012, .975), (zb + .090, .885), (zb + .148, .80), (zb + .164, .725), (zb + .135, .655), (zb + .05, .605)], 40, "garniture_noire", ferme=True, seuil=60)
    R_, Z_ = np.array([(.605, .05), (.655, .135), (.725, .164), (.80, .148), (.885, .090), (.975, .012), (1.2, .012)]).T; V = np.array([[x * w, y, zb + float(np.interp(math.hypot(x * w, y), R_, Z_)) + .007] for y in (1.030, .975, .885, .800, .725, .662) for w in (.300 * (y - .655) / .375,) for x in (-1, 0, 1)])          # pointe rouge de l'etiquette HOLD TO UNLOCK : elle suit l'arrondi
    q = garde_sens(q + Piece().ajoute(V, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(5) for j in range(2)], [[(3000 + V[k, 0], V[k, 1]) for k in (3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3)] for i in range(5) for j in range(2)], "rouge_vif"))
    L.append(dict(p=q.T(rep_int(MV.BOUTON)), nom="PP_BAGUE_BOUTON", os_=PP, atlas="P", densite=1.2, eclate=(-14, 0, 0), ref="[P] poignee_porte_pilote [M] hls_vyb, n330kt_ml_pil", libelle="Cuvette moulée autour du bouton de déverrouillage, avec la pointe rouge de l'étiquette HOLD TO UNLOCK"))
    return L


# RETIRE: ourlet


def trous_():
    """remplit une fois les listes d'evidements : fentes des penes, bouche d'air, tirette, anneau, voyants"""
    if _REP: return _REP
    n = _n([.77, .62, .16]); q = K.de_points(K.point(au([S_VOY[0]], S_VOY[1])[0], -3.0)); o = K.point(q, -5.2)[0]; _REP["voyants"] = [rep_sur(f_haut, o, K.normale(q)[0]), rep_sur(f_haut, (17.0, 16.2, -121.2), (1.0, 0, 0)), rep_sur(f_haut, np.array([18.47, 24.48, -131.72]) - 3 * n, n)]; _REP["voyant_levier"] = rep_sur(f_bas, (20.0, 5.0, -136.1), (1.0, 0, 0))

    def ras(M, f, r):
        z = np.arange(-1.0, .20, .01); h = [z[(f((M @ [r * math.cos(v), r * math.sin(v), 0, 1])[:3] + z[:, None] * M[:3, 2]) <= 0).nonzero()[0].max()] for v in np.arange(0, 2 * PI_, .4)]; print("   voyant en %s : garniture de %.3f a %.3f sous la bague" % (np.round(M[:3, 3], 2), min(h), max(h))); return M @ tra(0, 0, min(float(min(h)) - .008, 0))          # sous la bague, la garniture est bombee : le voyant se pose au ras de son point le plus bas
    _REP["voyants"] = [ras(m, f_haut, VO_P[1]) for m in _REP["voyants"]]; _REP["voyant_levier"] = ras(_REP["voyant_levier"], f_bas, VO_G[1])
    M = sur_porte(f_bas, 27.45, -3.40); M = X.repere(M[:3, 3], sur_porte(f_bas, 29.0, -3.40)[:3, 2], M[:3, 0])          # l'anneau est dans le plan du pan arriere, au-dessus du coin
    c = [(k * AN_R * math.cos(v * RAD), k * AN_R * math.sin(v * RAD)) for k in (.55, .95) for v in range(0, 360, 20)]; z = np.arange(-.8, 1.2, .02); h = [z[(f_bas((M @ [x, y, 0, 1])[:3] + z[:, None] * M[:3, 2]) > -.02).argmax()] for x, y in c]; M[:3, 3] += M[:3, 2] * (float(np.percentile(h, 88)) - ENF_AN); _REP["anneau"] = M
    BOSSE_BAS.append(lambda P: (lambda q: i2(np.hypot(q[:, 0], q[:, 1]) - AN_R - .07, q[:, 2], .06))((P - M[:3, 3]) @ M[:3, :3])); TROUS_BAS.append(fente_(M, 2 * AN_T + .46, 2 * AN_T + .46, .20)); TROUS_BAS.append(fente_(M, 2 * AN_R + .06, 2 * AN_R + .06, 0.0))
    for n, L in FENTES.items():
        _REP[n] = sur_porte(f_haut, *S_FENTE_AR) if n == "PP_PENE_AR" else rep_pene(n)          # la fente arriere se place sur trois photos calees ; le doigt garde sa place et son mouvement
        for l, h, p, r, y in L: (TROUS_BAS if n.endswith("BAS") else TROUS_HAUT).append(fente_(_REP[n] @ tra(0, y, 0), l, h, p, r))
    _REP["tirette"] = rep_sur(f_acc, (22.05, 6.0, -122.30), (0, -1.0, 0), (.115, 0, 1.0)); TROUS_ACC.append(fente_(M_NEZ, 1.60, 1.60, .46)); TROUS_ACC.append(fente_(M_NEZ, 2.16, 2.16, .025)); TROUS_ACC.append(fente_(_REP["tirette"], TIR_L - .40, TIR_H - .30, .42, .05)); TROUS_ACC.append(fente_(_REP["tirette"], TIR_L + .03, TIR_H + .03, .050, .075))          # la tirette et son cadre sont noyes dans le cuir
    TROUS_HAUT.extend(fente_(m, 2 * VO_P[1], 2 * VO_P[1], VO_P[2] + .08) for m in _REP["voyants"]); _REP["tige"] = rep_tige(); TROUS_BAS.append(fente_(_REP["tige"], *FENTE_TIGE)); TROUS_BAS.append(fente_(_REP["voyant_levier"], 2 * VO_G[1], 2 * VO_G[1], VO_G[2] + .08)); return _REP


# APRES: AN_R
S_VOY, S_FENTE_AR = (57.8, -1.72), (56.84, -2.58)                                    # voyant arriere (abscisse, ecart) sur la face, juste apres l'arete ; centre de la fente du pene arriere (abscisse, profondeur) [M] t980_pilote_z, hahf_pilote, n960dh_pilote calees ensemble
VO_P, VO_G = (.246, .283, .11), (.404, .456, .12)                                    # voyants : rayon de la vitre (12,5 et 20,5 mm), rayon du logement, profondeur du repere ; la bague fait 16 et 25 mm hors tout [O] figure du manuel, fait 79 [M] trous sombres de 10 a 13 mm et disque clair de 20 mm sur t980_pilote_z


def anneau_(M, h=.19):
    """anneau du raccord d'air : bague claire et epaisse, chanfreinee des deux cotes, autour d'un tamis noir en retrait [M] n960dh_pilote, hahf_pilote, t980_pilote_z"""
    r, t = AN_R, AN_T; return rond_([(-.06, r - .02), (h * .55, r - .005), (h * .90, r - .06), (h, r - .15), (h * .97, t + .17), (h * .62, t + .045), (-.10, t), (-.10, 0)], 44, "joint_blanc", ["joint_blanc"] * 6 + ["noir_mat"]).T(M)


def tamis(M, nom, sur):
    """toile noire d'un anneau d'air : dessin pose a plat sur le fond"""
    n = M[:3, 2]; o = M[:3, 3] - .10 * n; l, h = DE.TAILLES["pp_tamis"]; DECORS.append(dict(nom=nom, sur=sur, o=tuple(o), n=tuple(n), x=tuple(M[:3, 0]), l=l, h=h, forme="disque", rug=.45, met=.6, libelle="Tamis du raccord d'air", ref="[M] n960dh_pilote, hahf_pilote ; maille [E]"))


def voyant_(M, V, f, grand=False):
    """voyant de verrouillage, dans le repere M de la garniture de champ f : bague fine de la couleur de la garniture, qui l'epouse, puits noir, repere vert au fond ; rend aussi la glace, un peu en retrait"""
    r, R_, z = V; n = 26 if grand else 20; t = np.arange(n) * 2 * PI_ / n; h = np.arange(-.90, .50, .01); co, si = np.cos(t), np.sin(t); an = lambda q, w: np.c_[q * co, q * si, np.broadcast_to(w, n)]

    def zs(q):                                                                       # hauteur de la garniture sous la collerette
        P = (np.c_[np.repeat(q * co, len(h)), np.repeat(q * si, len(h)), np.tile(h, n), np.ones(n * len(h))] @ M.T)[:, :3]; g = f(P, 1).reshape(n, -1); k = np.minimum(len(h) - 1 - (g[:, ::-1] <= 0).argmax(1), len(h) - 2); a, b = g[np.arange(n), k], g[np.arange(n), k + 1]; return h[k] + .01 * a / np.minimum(a - b, -1e-9)
    e = R_ + .036; c = "plastique_noir" if grand else "garniture_claire"; p = coque(np.array([an(e + .003, zs(e) - .015), an(e, zs(e) + .012), an(e - .014, zs(e - .014) + .021), an(r + .024, zs(r + .024) + .015), an(r + .003, .006)]), c, bouts=False) + coque(np.array([an(r + .003, .006), an(r - .002, .012 - z)]), "noir_mat", bouts=False)
    p = p + rond_([(.012 - z, r - .002), (.012 - z, 0)], n, "plastique_blanc" if grand else "vert_vif")
    if grand: p = p + X.bloc(X.rect(.165, .46, .08, pas=30), .010 - z, .030 - z, .004, "vert_vif", bas=0)
    return garde_sens(p).T(M), rond_([(-.016, r), (-.016, 0)], n, "vitre").T(M)


def details_porte():
    L = []; R = trous_(); fe = fixations()
    noms = {"PP_PENE_AR": "Pêne arrière : doigt basculant qui entre dans le montant arrière", "PP_PENE_HAUT": "Pêne haut du pan oblique : doigt basculant qui entre dans la gâche dorée du haut", "PP_PENE_AV": "Pêne avant du pan oblique : doigt basculant qui entre dans la gâche dorée du bas", "PP_PENE_BAS": "Pêne bas : doigt basculant qui verrouille le bas de la porte"}
    for n, lib in noms.items():
        v = MV.PENES[n]; L.append(dict(p=doigt(v).T(rep_pene(n) @ tra(0, v["y"], 0)), nom=n, os_=n, atlas="P", densite=1.2, eclate=tuple(R[n][:3, 2] * 6), ref="[M] fentes vues sur t980_pilote_z, n330kt_ml_pil, n960dh_pilote ; forme et mouvement [E]", libelle=lib)); q = FENTES[n]
        pd = q[0][2] - (.10 if len(q) > 1 else 0); fe = fe + cuvette(q[0][0], q[0][1], pd, q[0][3], fond=(q[1][0] - .08, q[1][1] - .06, q[1][4]) if len(q) > 1 else None).T(R[n])
        for l, h, p, r, y in q[1:]: fe = fe + cuvette(l, h, p - .03 - pd, r).T(R[n] @ tra(0, y, -pd))          # deux fonds : la doublure du premier s'arrete .10 in avant le fond taille dans la garniture, qui la percait
    # cadre noir de la fente arriere, plaque en D du pene bas
    fe = fe + epouse_(X.bloc(X.rect(2.30, .92, .14, pas=30), -.04, .05, .02, "plastique_noir", trous=[X.rect(2.09, .73, .07, pas=45)]), R["PP_PENE_AR"], f_haut, 1.15, .46).T(R["PP_PENE_AR"]) + X.bloc(languette(2.30, .60, .10, -.75, 13), -.06, .055, .022, "plastique_noir", trous=[X.rect(1.67, .35, .17, pas=30)]).T(R["PP_PENE_BAS"])
    # ferrure a quatre vis ; plaque en D et son plot a bille ; anneau d'air
    M = sur_porte(f_haut, 44.3, -1.25); fe = fe + X.bloc([tuple(q) for q in chaikin(PAPILLON, 1)], -.07, .09, .025, "peinture_noire").T(M) + tetes(M, [(sx * .87, sy * .41, .085) for sx in (-1, 1) for sy in (-1, 1)], .150, "acier_phosphate", 14)
    M = sur_porte(f_bas, 39.5, -.94); fe = fe + X.bloc(languette(1.48, .32, .06, -.68, 11), -.06, .055, .022, "plastique_noir").T(M) + X.bloc(languette(1.12, .22, .06, -.50, 11), .04, .085, .02, "peinture_noire").T(M)
    fe = fe + revolution([(.07, .345), (.105, .335), (.112, .30), (.09, .255), (.09, .13), (.15, .12), (.19, .075), (.20, 0)], 20, "inox_poli", seuil=40, fins=["inox_poli"] * 3 + ["noir_mat"] + ["inox_poli"] * 3).T(M) + anneau_(R["anneau"], .12); tamis(R["anneau"], "pp_tamis", "PP_FERRURES_PORTE")
    fe = fe + T.seme(vis_(d=.40, fin="visserie", empreinte="croix", h=.012, prof=.06, n=10), [sur_porte(f_haut, 60.35, -.84), sur_porte(f_haut, 47.1, -.89), sur_porte(f_bas, 18.5, -1.02)]) + tetes(sur_porte(f_bas, 34.4, -.72), [(0, 0)], .18, "visserie", 14)
    pb = lambda s, e: rep_peau(au([s], e)[0], float(d_bride(s)), dedans=True)[0]; fe = fe + X.bloc(X.enveloppe([(-.17, 0, .20), (.17, 0, .20)], 16), -.02, .075, .025, "alu_brosse").T(pb(110.62, -1.66)) + tetes(pb(110.62, -1.66), [(0, 0, .07)], .085, "visserie", 10) + revolution([(-.02, .17), (.04, .17), (.07, .13), (.07, 0)], 12, "visserie", seuil=40).T(pb(110.42, -1.05)) + X.bloc(X.rect(.50, .42, .10, pas=45), -.02, .10, .03, "plastique_blanc").T(pb(4.87, -.61))
    l, h, p = FENTE_TIGE; fe = fe + cuvette(l, h, p, None).T(R["tige"]) + X.bloc(X.rect(l + .20, h + .20, h / 2 + .10, pas=30), -.03, .040, .018, "plastique_noir", trous=[X.rect(l - .05, h - .05, h / 2 - .025, pas=30)]).T(R["tige"])          # bague oblongue d'ou sort la tige de retenue basse [P] 930_3 pour la forme
    L.append(dict(p=garde_sens(X.lisse(fe, 50)), nom="PP_FERRURES_PORTE", os_=PP, atlas="P", densite=1.2, ouvert=1, eclate=(6, 0, 0), ref="[M] t980_pilote_z, hahf_pilote, n960dh_pilote, n330kt_ml_pil", libelle="Ferrures du chant de la porte : fentes des pênes, ferrure noire à quatre vis, plaque en D et son plot, anneau d'air et son tamis, vis, fixations dorées"))
    # voyants de verrouillage : bague noire affleurante, repere vert au fond d'un puits, glace a part ; vis de la garniture
    W = [voyant_(m, VO_P, f_haut) for m in R["voyants"]] + [voyant_(R["voyant_levier"], VO_G, f_bas, True)]; vo = somme([w[0] for w in W]); ve = somme([w[1] for w in W])
    n = _n([.53, .82, .20]); vo = vo + vis_(d=.36, fin="garniture_grise", h=.02, prof=.05, n=10).T(rep_sur(f_haut, np.array([19.58, 25.07, -135.35]) - 4 * n, n)) + vis_(d=.46, fin="visserie", h=.03, prof=.06, n=12).T(rep_sur(f_bas, (18.5, -1.68, -118.22), (1.0, 0, 0)))
    vo = vo + somme([tetes(rep_sur(f_bas, (18.5, y, a), (1.0, 0, 0)), [(0, 0)], .21, "plastique_noir", 14) for y, a in ((-8.40, -123.40), (-8.37, -119.70))])
    L.append(dict(p=garde_sens(X.lisse(vo, 50)), nom="PP_VOYANTS", os_=PP, atlas="P", densite=1.6, ouvert=1, eclate=(-13, 0, 0), ref="[O] figure du manuel, fait 79 [M] t980_pilote_z, n330kt_ml_pil", libelle="Voyants de verrouillage des pênes : trois fenêtres de 16 mm et une de 25 mm près du levier, repère vert ; vis des garnitures"))
    L.append(dict(p=garde_sens(ve), nom="PP_VOYANTS_VERRE", os_=PP, atlas="V", densite=1.0, niv=2, ouvert=1, eclate=(-14, 0, 0), ref="[O] figure du manuel", libelle="Vitres des quatre voyants de verrouillage"))
    L += [bouche_air(), tirette(R["tirette"]), plaque_pied()] + coutures() + [bords_embrasure(), joint_glace(), placard_limites()]; return L


# APRES: conge_paroi
def bord_voyant(P, L, r, f):
    """points de l'arete d'un logement de voyant : la reduction les garde, l'ouverture reste ronde"""
    m = np.zeros(len(P), bool)
    for M in L:
        q = (P - M[:3, 3]) @ M[:3, :3]; k = np.nonzero((np.abs(np.hypot(q[:, 0], q[:, 1]) - r) < .035) & (np.abs(q[:, 2]) < .5))[0]
        if len(k): m[k] = np.abs(f(P[k], 1)) < .035
    return m


# APRES: details_porte
def bouche_air():
    """bouche d'air orientable au bout de l'accoudoir : collerette noire dans le cuir, filet noir brillant, boule qui en sort de 14 mm avec sa buse, tournee un peu vers le bas ; toute noire sur t980_pilote_z et hahf_pilote, saillie [M] n330kt_ml_pil"""
    co = revolution([(-.012, 1.045), (.030, 1.035), (.054, .98), (.050, .885), (.028, .872)], 36, "plastique_noir", seuil=40) + revolution([(.020, .885), (.058, .872), (.066, .840), (.040, .806), (-.10, .790), (-.10, .66)], 36, "noir_brillant", seuil=60, fins=["noir_brillant"] * 4 + ["noir_mat"])
    R_ = .755; a = [106, 90, 75, 61, 47, 34]; bu = revolution([(R_ * math.cos(v * RAD), R_ * math.sin(v * RAD)) for v in a] + [(.655, .402), (.700, .392), (.716, .362), (.700, .318), (.40, .285), (.40, 0)], 28, "plastique_noir", seuil=50, fins=["plastique_noir"] * 9 + ["noir_mat"] * 2)
    ai = somme([X.bloc(X.rect(.58, .036, .0), .39, .625, .006, "plastique_noir", bas=0).T(rot("Z", v)) for v in (45, 135)]) + tige(.39, .645, .075, 12, "plastique_noir", .02)
    return dict(p=garde_sens(X.lisse((co + (bu + ai).T(tra(0, 0, -.14) @ rot("X", 20))).T(M_NEZ), 50)), nom="PP_BOUCHE_AIR", os_=PP, atlas="P", densite=1.5, eclate=(-16, 0, 0), ref="[M] hls_vyb, t980_pilote_z, dh_pilote, n330kt_ml_pil [P] n964bl_46_pilote", libelle="Bouche d'air orientable au bout de l'accoudoir : boule percée dans une bague noire brillante")


# APRES: bouche_air
def tirette(M):
    """tirette de l'accoudoir : cadre poli noye au ras du cuir, bords interieurs biseautes, logement noir et profond, barrette chromee en retrait"""
    A = lambda dl, dh, r, z: np.array([(x, y, z) for x, y in X.rect(TIR_L - dl, TIR_H - dh, r, pas=30)]); N_ = [A(0, 0, .065, -.046), A(0, 0, .065, .002), A(.022, .022, .056, .012), A(.150, .130, .050, .012), A(.176, .156, .048, .002), A(.44, .36, .040, -.15), A(.44, .36, .040, -.19), A(.41, .33, .045, -.19)]
    t = X.lisse(coque(np.stack(N_, 1), "alu_poli_ext", ferme=True), 35) + gobelet(X.rect(TIR_L - .44, TIR_H - .36, .04, pas=30), -.405, -.185, "noir_mat")
    t = t + X.bloc(X.rect(TIR_L - .50, .34, .06, cy=-.155, pas=30), -.150, -.022, .045, "chrome", bas=.035)
    return dict(p=garde_sens(X.lisse(t.T(M), 50)), nom="PP_TIRETTE", os_=PP, atlas="P", densite=1.6, eclate=(-17, 0, 0), ref="[M] hls_vyb, t980_pilote_z [P] poignee_porte_pilote", libelle="Tirette chromée encastrée dans l'accoudoir, devant la bouche d'air")


# APRES: tirette
def plaque_pied():
    """plaque argentee qui ferme le bas du renfoncement : tole polie, bourrelet en bas, bout arriere arrondi, deux pattes vers le fond [M] n330kt_ml_pil, bout avant croise avec t980_pilote_z [O] figure du manuel"""
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 1.0, 0), (-1.0, 0, 0), (0, 0, 1.0), (22.52, -2.69, -121.65); r, l = .225, 2.62          # X vers le haut, Y vers la cabine, Z vers le nez
    p = X.lisse(extrusion([(1.23, .01), (1.23, .06), (.28, .06)] + [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v in range(24, 361, 21)], -l, l, fin="alu_poli_ext"), 40) + somme([revolution([(-.03, 0), (-.03, r * .90)] + [(r * math.sin(v * RAD) * .95, r * math.cos(v * RAD) * .99) for v in range(0, 91, 18)], 16, "alu_poli_ext", seuil=80).T(tra(0, 0, e * (l - .01)) @ rot("X", 0 if e > 0 else 180)) for e in (-1, 1)])
    p = p + X.bloc(X.enveloppe([(.12, .04, .085), (1.145, .04, .085)], 10), -l - .06, -l + .10, .03, "alu_poli_ext") + somme([X.bloc([(.45, -1.98), (.75, -1.98), (.75, .02), (.45, .02)], e * 1.9 - .30, e * 1.9 + .30, .01, "noir_mat") for e in (-1, 1)])
    return dict(p=p.T(M), nom="PP_PLAQUE_PIED", os_=PP, atlas="P", densite=1.3, eclate=(-14, -2, 0), ref="[O] figure du manuel [M] n330kt_ml_pil, t980_pilote_z", libelle="Plaque argentée sous l'accoudoir, contre laquelle se range le marchepied : tôle polie à bourrelet")


def coutures():
    """surpiqure claire pres du bord de l'accoudoir (decalcomanie) ; fin passepoil noir dans le raccord des garnitures claire et foncee ; rainure du panneau avant"""
    P, N = np.array([pose_sur(f_acc, (17.5, float(pch(a, COUTURE)), a), (1.0, 0, 0)) for a in np.r_[np.arange(-140.2, -119.6, .55), -119.25, -118.95]]).transpose(1, 0, 2); P, N = suit_("PP_ACCOUDOIR", P, N); L = [RB.dict_ruban("PP_COUTURES", PP, RB.ruban(P, N, "couture_claire", leve=.006), "couture_claire", "Surpiqûre claire de l'accoudoir", "[M] t980_pilote_z, hls_vyb [P] poignee_porte_pilote", eclate=(-15, 0, 0))]
    A = np.arange(-139.2, -119.7, .55); P, N = np.array([pose_sur(f_acc, (float(pose_sur(f_acc, (17.5, float(np.interp(a, _AF, _YT)) - .30, a), (1.0, 0, 0))[0][0]) + .52, 11.5, a), (0, -1.0, 0)) for a in A]).transpose(1, 0, 2); P, N = suit_("PP_ACCOUDOIR", P, N); L.append(RB.dict_ruban("PP_COUTURE_ACC", PP, RB.ruban(P, N, PLI_CUIR, section=RB.plat(.045), leve=.009), PLI_CUIR, "Couture d'assemblage des deux cuirs de l'accoudoir, en haut de sa joue", "[P] poignee_porte_pilote, n964bl_46_pilote", eclate=(-15, 1, 0), niv=1))
    P, N = raccord_(); L.append(RB.dict_ruban("PP_LISERE", PP, RB.ruban(P, N, "passepoil_sombre", section=RB.demi_rond(.040, 3), leve=-.012) + rainure_av(), "passepoil_sombre", "Fin passepoil noir du raccord entre garniture claire et garniture foncée, et rainure du panneau avant", "[P] n964bl_46_pilote, poignee_porte_pilote [M] n330kt_ml_pil", eclate=(-12, 0, 0), niv=2))
    return L


# APRES: coutures
def rainure_av():
    """rainure horizontale du panneau avant [M] n330kt_ml_pil"""
    P, N = np.array([pose_sur(f_bas, (17.0, 1.95, a), (1.0, 0, 0)) for a in (-118.9, -118.5, -118.0, -117.4, -117.05, -116.88, -116.80)]).transpose(1, 0, 2); return RB.ruban(P, N, "passepoil_sombre", section=RB.plat(.060), leve=.008)


# APRES: rainure_av
def raccord_(pas=.22, tol=.010):
    """ligne exacte du raccord entre garniture claire et garniture foncee : intersection de la face commune et de la limite, suivie de proche en proche des deux cotes jusqu'au pied du chant ; rend (points, normales)"""
    f, g = lambda P: f_haut(P, 2), lambda P: vers_clair(P, REL(P)); gr = lambda h, p: (lambda q: np.array([q[2 * i] - q[2 * i + 1] for i in range(3)]) / .02)(h(np.array([p + s * v for v in np.eye(3) * .01 for s in (1, -1)])))

    def pose(p):
        for _ in range(6):
            a, b, A, B = f(p[None])[0], g(p[None])[0], gr(f, p), gr(g, p); G = np.stack([A, B]); p = p - np.clip(np.linalg.lstsq(G, np.array([a, b]), rcond=1e-3)[0], -.08, .08)
            if abs(a) + abs(b) < 2e-4: break
        return p, _n(A), _n(np.cross(A, B))
    p0 = pose(pose_sur(f, (17.0, float(lim_face(-130.0)), -130.0), (1.0, 0, 0))[0]); B_ = []
    for sg in (1, -1):
        L = []; p, n, t = p0; t = sg * t
        for _ in range(160):
            q, m, u = pose(p + pas * t); u = u if u @ t > 0 else -u; r = REL(q[None])
            if r[2, 0] > d_bride(abs_ex(q)) - .10 or np.linalg.norm(q - p) < .3 * pas: break
            p, n, t = q, m, u; L.append((p, n))
        B_.append(L)
    Q = B_[1][::-1] + [(p0[0], p0[1])] + B_[0]; P, N = np.array([q[0] for q in Q]), np.array([q[1] for q in Q])

    def rec(i, j):
        if j <= i + 1: return []
        d = _n(P[j] - P[i]); v = P[i + 1:j] - P[i]; r = np.linalg.norm(v - (v @ d)[:, None] * d, axis=1); k = int(r.argmax()); return rec(i, i + 1 + k) + [i + 1 + k] + rec(i + 1 + k, j) if r[k] > tol else []
    k = [0] + rec(0, len(P) - 1) + [len(P) - 1]; return P[k], N[k]


# APRES: pas_s
def sections_(angle=8.2, pas=7.0):
    """abscisses des sections du joint, du chant et du joint d'encadrement, sur tout le tour : un pas regulier en angle dans les coudes et dans les plongees derriere les charnieres, un pas large sur les droites ; aucune cassure visible dans le reflet"""
    s = np.arange(S0, S0 + TOUR, .05); P = K.point(au(s, -.37)[0], d_tube(s)); t = np.roll(P, -7, 0) - np.roll(P, 7, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); d = np.degrees(np.linalg.norm(np.cross(np.roll(t, 7, 0), np.roll(t, -7, 0)), axis=1)) / 14
    m = np.r_[0, np.cumsum(d / angle + .05 / pas)]; n = math.ceil(m[-1]); return np.interp(np.arange(n) * m[-1] / n, m, np.r_[s, S0 + TOUR])


# APRES: stade
def rond_(profil, n, fin, fins=None):
    """petite piece de revolution (rivet, vis, bague) dont les UV sont deroules en disque depuis le dernier point du profil : un seul ilot, sans couture"""
    P = np.asarray(profil, float); k = len(P); l = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.r_[np.cumsum(l[::-1])[::-1], 0] + P[-1, 1]; t = np.arange(n) * 2 * PI_ / n; c = np.stack([np.cos(t), np.sin(t)], 1); V, F_, U, m = [], [], [], []; pointe = P[-1, 1] < 1e-9
    for i, (z, r) in enumerate(P): V += [(0, 0, z)] if pointe and i == k - 1 else [(r * x, r * y, z) for x, y in c]
    for i in range(k - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n; u, v = tuple(s[i] * c[j]), tuple(s[i] * c[(j + 1) % n])
            if pointe and i == k - 2: F_.append((a, b, (k - 1) * n)); U.append([u, v, (0, 0)])
            else: F_.append((a, b, b + n, a + n)); U.append([u, v, tuple(s[i + 1] * c[(j + 1) % n]), tuple(s[i + 1] * c[j])])
            m.append(fins[i] if fins else fin)
    return Piece().ajoute(V, F_, U, m)


# APRES: normales_
def exactes_(f, suite=None, coupe=90.0):
    """donne a normales_ les normales exactes du champ f : gradient pris un peu a l'interieur de chaque face, moyenne sur les coins d'un meme groupe lisse, ponderee comme dans normales_ (les grandes faces restent calmes) ; un coin qui s'ecarte de plus de coupe degres de cette moyenne est de l'autre cote d'une arete : il forme son propre groupe"""
    def pose(o, N_):
        me = o.data; F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; N0 = N_ @ R; T_ = V[F_].reshape(-1, 3, 3)
        n = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); A = np.linalg.norm(n, axis=1); n /= np.maximum(A, 1e-20)[:, None]; e1, e2 = _n2((np.roll(T_, -1, 1) - T_).reshape(-1, 3)), _n2((np.roll(T_, 1, 1) - T_).reshape(-1, 3)); W_ = np.arccos(np.clip((e1 * e2).sum(1), -1, 1)) * np.repeat(A, 3)
        c = T_.mean(1)[:, None] - T_; l = np.linalg.norm(c, axis=2, keepdims=True); G = C.gradient(f, (T_ + c * np.minimum(.30, .05 / np.maximum(l, 1e-9))).reshape(-1, 3), .02); G *= np.sign((G * np.repeat(n, 3, 0)).sum(1))[:, None]; G = np.where(((G * np.repeat(n, 3, 0)).sum(1) > .60)[:, None], G, np.repeat(n, 3, 0))
        _, I = np.unique(np.c_[F_, np.round(N0 * 3000)].astype(np.int64), axis=0, return_inverse=True); I = I.reshape(-1); moy = lambda I: (lambda S_: (np.add.at(S_, I, G * W_[:, None]), _n2(S_[I]))[1])(np.zeros((I.max() + 1, 3)))
        N_ = moy(I); k = (G * N_).sum(1) < math.cos(coupe * RAD); N_ = moy(np.where(k, I + I.max() + 1, I)) if k.any() else N_; N_ = N_ @ R.T; return suite(o, N_) if suite else N_
    return pose


# APRES: exactes_
def recouvre_(u, res=420):
    """part de l'aire d'un ilot UV couverte plus d'une fois"""
    mi = u.reshape(-1, 2).min(0); et = u.reshape(-1, 2).max(0) - mi; k = res / max(et.max(), 1e-9); T_ = (u - mi) * k; B_ = np.zeros((int(et[1] * k) + 3, int(et[0] * k) + 3), np.int16)
    for t, a, b in zip(T_, np.floor(T_.min(1)).astype(int), np.ceil(T_.max(1)).astype(int)):
        x, y = np.meshgrid(np.arange(a[0], b[0] + 1) + .4142, np.arange(a[1], b[1] + 1) + .3217); e = [(t[q][0] - t[p][0]) * (y - t[p][1]) - (t[q][1] - t[p][1]) * (x - t[p][0]) for p, q in ((0, 1), (1, 2), (2, 0))]; B_[a[1]:b[1] + 1, a[0]:b[0] + 1] += ((e[0] > 0) & (e[1] > 0) & (e[2] > 0)) | ((e[0] < 0) & (e[1] < 0) & (e[2] < 0))
    return (B_ > 1).sum() / max((B_ > 0).sum(), 1)


# APRES: recouvre_
def echelles_(V, F_, u):
    """echelle du depliage de chaque triangle : la plus grande, la plus petite, et son aire sur la piece"""
    a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; e1, e2 = b - a, c - a; l = np.maximum(np.linalg.norm(e1, axis=1), 1e-9); x = (e1 * e2).sum(1) / l; y = np.sqrt(np.maximum((e2 * e2).sum(1) - x ** 2, 1e-12)); J1 = (u[:, 1] - u[:, 0]) / l[:, None]; J2 = (u[:, 2] - u[:, 0] - J1 * x[:, None]) / y[:, None]
    p, q, r = (J1 * J1).sum(1), (J2 * J2).sum(1), (J1 * J2).sum(1); g = np.sqrt(np.maximum((p - q) ** 2 + 4 * r * r, 0)); return np.sqrt((p + q + g) / 2), np.sqrt(np.maximum((p + q - g) / 2, 0)), l * y / 2


# APRES: echelles_
def deplie_(o, lo=.80, hi=1.24, mauvais=.02):
    """UV d'une garniture : regions par direction comme fonte._depliage, puis fusion des regions voisines a travers les zones lisses tant que le grain garde sa taille et que l'ilot ne se recouvre pas ; les coutures restent dans les plis. Rend le nombre d'ilots"""
    me = o.data; n = len(me.polygons); F_ = np.empty(n * 3, np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3).astype(np.int64); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / IN
    L, (i, j) = C._regions(V, F_, C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True) @ VERS_BLENDER[:3, :3].T, 60, 1.1); a, b, c = V[F_[:, 0]], V[F_[:, 1]], V[F_[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1) / 2; N /= np.maximum(2 * A, 1e-12)[:, None]
    l = np.array([np.linalg.norm(np.subtract(*V[list(set(F_[p]) & set(F_[q]))[:2]])) for p, q in zip(i, j)]); ls = l * np.exp(-(np.degrees(np.arccos(np.clip((N[i] * N[j]).sum(1), -1, 1))) / 25) ** 2)          # longueur de l'arete commune, et la meme comptee moins dans un pli
    for _ in range(12):                                                              # composantes connexes ; les petites sont rendues a la voisine qui leur est liee par la plus longue zone lisse
        lab = np.arange(n); m = L[i] == L[j]; p, q = i[m], j[m]
        while True:
            k = np.minimum(lab[p], lab[q]); l2 = lab.copy(); np.minimum.at(l2, p, k); np.minimum.at(l2, q, k); l2 = l2[l2]
            if (l2 == lab).all(): break
            lab = l2
        petit = np.bincount(lab, A, n)[lab] < .55; w = (petit[i] | petit[j]) & (lab[i] != lab[j]); vu = {}
        if not w.any(): break
        for u, v, x in zip(np.r_[i[w], j[w]], np.r_[j[w], i[w]], np.r_[ls[w], ls[w]] + 1e-4):
            if petit[u]: g = vu.setdefault(lab[u], {}); g[L[v]] = g.get(L[v], 0) + x
        for u, g in vu.items(): L[lab == u] = max(g, key=g.get)
    tmp = bpy.data.objects.new("tmp_uv", bpy.data.meshes.new("tmp_uv")); bpy.context.scene.collection.objects.link(tmp)

    def ilot(fs):
        s, inv = np.unique(F_[fs], return_inverse=True); m = bpy.data.meshes.new("tmp_uv"); m.from_pydata(V[s].tolist(), [], inv.reshape(-1, 3).tolist()); v = tmp.data; tmp.data = m; bpy.data.meshes.remove(v); m.uv_layers.new(name="UVMap"); bm = bmesh.new(); bm.from_mesh(m)
        for e in bm.edges: e.seam = len(e.link_faces) != 2
        bm.to_mesh(m); bm.free(); bpy.ops.object.select_all(action="DESELECT"); tmp.select_set(True); bpy.context.view_layer.objects.active = tmp; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=False, correct_aspect=False, margin=0.0); bpy.ops.object.mode_set(mode="OBJECT")
        u = np.empty(6 * len(fs)); m.uv_layers.active.data.foreach_get("uv", u); u = u.reshape(-1, 3, 2); s1, s0, w = echelles_(V, F_[fs], u); k = np.sqrt((s1 * s0 * w).sum() / w.sum()); return u / k, s1 / k, s0 / k, w

    def cent(s, w, q): t = np.argsort(s); return s[t][min(np.searchsorted(np.cumsum(w[t]) / w.sum(), q), len(t) - 1)]

    def bon(fs): u, s1, s0, w = ilot(fs); return cent(s0, w, .02) >= lo and cent(s1, w, .98) <= hi and w[(s0 < .7) | (s1 > 1.4)].sum() <= mauvais * w.sum() and recouvre_(u) < .004
    lab = np.unique(lab, return_inverse=True)[1]; refus = set()
    while True:
        P = {}
        for p, q, x, y in zip(lab[i], lab[j], ls, l):
            if p != q: g = P.setdefault((min(p, q), max(p, q)), [0, 0]); g[0] += x; g[1] += y
        P = [(v[0], k) for k, v in P.items() if (v[0] > .5 or v[0] > .35 * v[1]) and k not in refus]
        if not P: break
        p, q = max(P)[1]
        if bon(np.nonzero((lab == p) | (lab == q))[0]): lab[lab == q] = p; refus = {k for k in refus if p not in k and q not in k}
        else: refus.add((p, q))
    lab = np.unique(lab, return_inverse=True)[1]; U = np.zeros((n, 3, 2)); x0 = 0.0
    for k in range(lab.max() + 1): fs = np.nonzero(lab == k)[0]; u = ilot(fs)[0]; u -= u.reshape(-1, 2).min(0); u[:, :, 0] += x0; x0 = u[:, :, 0].max() + .5; U[fs] = u
    v = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(v)
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    me.uv_layers.active.data.foreach_set("uv", U.ravel()); me.update(); s1, s0, w = echelles_(V, F_, U); cp = lab[i] != lab[j]; print("      %d ilots ; echelle du grain de %.2f a %.2f sur 96 %% de la surface ; %.0f in de couture en zone lisse, %.0f in en tout" % (lab.max() + 1, cent(s0, w, .02), cent(s1, w, .98), ls[cp].sum(), l[cp].sum()), flush=True); return lab.max() + 1


# APRES: placard_limites
def colle_(nom, P, N, dehors=None):
    """ramene la ligne P, tracee sur la surface exacte, sur la piece reduite nom deja construite : une couture ne passe plus sous un triangle"""
    o = bpy.data.objects.get(nom)
    if o is None: return P, N
    Q, _ = RB.sur_maillage(o, P); return np.where((np.linalg.norm(Q - P, axis=1) < .12)[:, None], Q, P), N


# APRES: sur_porte
def epouse_(p, M, f, a, b):
    """creuse ou bombe la piece p, dessinee a plat dans le repere M, pour qu'elle suive la garniture de champ f : hauteurs relevees tout autour du rectangle de demi-cotes a et b"""
    Q = np.array([(x, y) for x in (-a, -a / 2, 0, a / 2, a) for y in (-b, b)] + [(-a, 0), (a, 0)]); Mi = np.linalg.inv(M); h = np.array([(Mi @ rep_sur(f, (M @ [x, y, 1.0, 1])[:3], -M[:3, 2])[:, 3])[2] for x, y in Q]); g = lambda x, y: np.stack([np.ones(len(x)), x, y, x * y, x * x], 1); c = np.linalg.lstsq(g(*Q.T), h, rcond=None)[0]; V = np.asarray(p.v, float); V[:, 2] += g(V[:, 0], V[:, 1]) @ c; p.v = [tuple(v) for v in V]; return p


# APRES: bord_voyant
def bout_fente(P, noms, f):
    """points de l'arete des deux bouts ronds des fentes etroites : la reduction en garde assez pour un demi-cercle"""
    m = np.zeros(len(P), bool)
    for n in noms:
        l, h = FENTES[n][0][:2]; M = _REP[n]; q = (P - M[:3, 3]) @ M[:3, :3]; k = np.nonzero((np.abs(np.hypot(np.abs(q[:, 0]) - (l - h) / 2, q[:, 1]) - h / 2) < .03) & (np.abs(q[:, 0]) > (l - h) / 2 - .02) & (np.abs(q[:, 2]) < .4))[0]
        if len(k): m[k] = np.abs(f(P[k], 1)) < .03
    return m


# APRES: abscisse
_SOL = {}                                                                            # surfaces deja construites, sur lesquelles on assied ce qu'elles portent


# APRES: rep_peau
def arbre_(p):
    """arbre de rayons d'une piece"""
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(float(c) for c in v) for v in p.v], [tuple(f) for f in p.f])


# APRES: arbre_
def hauteurs_(t, M, Q, z=1.5):
    """hauteurs de la surface t sous les points Q (x, y) du repere M ; nan la ou il n'y a rien"""
    from mathutils import Vector
    R = []
    for x, y in Q: q = t.ray_cast(Vector((M @ [x, y, z, 1])[:3]), Vector(-M[:3, 2]), 2 * z); R.append(z - q[3] if q[3] is not None else np.nan)
    return np.array(R)


# APRES: hauteurs_
def assied_(t, M, r):
    """repere M rabattu a plat sur la surface t, d'apres un cercle de rayon r autour de son origine"""
    a = np.arange(8) * math.pi / 4; Q = np.r_[np.zeros((1, 2)), np.stack([r * np.cos(a), r * np.sin(a)], 1)]; h = hauteurs_(t, M, Q); k = ~np.isnan(h)
    if k.sum() < 7: raise SystemExit("porte_pilote : fixation en porte-a-faux en %s" % (np.round(M[:3, 3], 2),))
    c = np.linalg.lstsq(np.c_[np.ones(k.sum()), Q[k]], h[k], rcond=None)[0]; return X.repere((M @ [0, 0, c[0], 1])[:3], _n(M[:3, 2] - c[1] * M[:3, 0] - c[2] * M[:3, 1]), M[:3, 0])


# APRES: anneau_
def anneau_cadre(M):
    """le meme anneau sur l'encadrement, dont la joue est creuse : il en suit la courbe, son fond reste juste au-dessus d'elle"""
    if "gris" not in _SOL: habillage()
    r, t = AN_R, AN_T; p = rond_([(-.07, r - .004), (.040, r - .004), (.064, r - .05), (.070, r - .14), (.062, t + .17), (.040, t + .050), (.016, t + .012), (.016, 0)], 44, "joint_blanc", ["joint_blanc"] * 6 + ["noir_mat"])
    a = np.arange(24) * PI_ / 12; Q = np.concatenate([np.zeros((1, 2))] + [np.stack([k * np.cos(a), k * np.sin(a)], 1) for k in (.45, t, 1.15, r)]); h = hauteurs_(_SOL["gris"], M, Q); k = ~np.isnan(h); g = lambda q: np.stack([np.ones(len(q)), q[:, 0], q[:, 1], q[:, 0] * q[:, 1], q[:, 0] ** 2, q[:, 1] ** 2], 1)
    c = np.linalg.lstsq(g(Q[k]), h[k], rcond=None)[0]; e = h[k] - g(Q[k]) @ c; print("   anneau du cadre : ecart de la joue a sa forme moyenne %.3f a %.3f" % (e.min(), e.max())); V = np.asarray(p.v, float); V[:, 2] += g(V) @ c + max(float(e.max()), 0); p.v = V; return p.T(M)


# APRES: tetes
def vis_(*a, **k):
    """T.vis_fraisee dont les parois de l'empreinte regardent l'oeil : garde_sens garde le sens de creation, et elles y etaient a l'envers"""
    p = T.vis_fraisee(*a, **k); V = np.asarray(p.v, float); p.f, p.uv = list(p.f), list(p.uv)
    for i, f in enumerate(p.f):
        if p.m[i] == "fond_vis" and np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[2] < 0: p.f[i], p.uv[i] = tuple(f[::-1]), list(p.uv[i])[::-1]
    return p


# APRES: bout_fente
def bord_vif(P, f, g, c):
    """points des deux aretes d'un chanfrein c entre la surface f et l'evidement g : bords que l'oeil suit de pres, a garder plus fins"""
    m = np.zeros(len(P), bool); k = np.nonzero(np.abs(C._par_paquets(g, P)) < c + .045)[0]
    if len(k): m[k] = np.abs(C._par_paquets(f, P[k])) < c + .045
    return m


# APRES: colle_
def suit_(nom, P, N, tol=.003):
    """ligne P ramenee sur la piece reduite nom, avec des points ajoutes partout ou la piece depasse la corde : le fil ne passe plus sous le cuir"""
    o = bpy.data.objects.get(nom)
    if o is None: return P, N
    P, N = colle_(nom, P, N); u = np.linspace(0, 1, 9)[1:-1]
    for _ in range(4):
        A = P[:-1, None] + u[None, :, None] * (P[1:] - P[:-1])[:, None]; Q, _m = RB.sur_maillage(o, A.reshape(-1, 3)); Q = Q.reshape(A.shape); B_ = N[:-1, None] + u[None, :, None] * (N[1:] - N[:-1])[:, None]; B_ = B_ / np.linalg.norm(B_, axis=2, keepdims=True); h = ((Q - A) * B_).sum(2); w = np.nonzero(h.max(1) > tol)[0]
        if not len(w): break
        q = h[w].argmax(1); P, N = np.insert(P, w + 1, Q[w, q], axis=0), np.insert(N, w + 1, B_[w, q], axis=0)
    return P, N


# APRES: bords_embrasure
def joint_glace():
    """bourrelet de caoutchouc noir entre le bord libre de la garniture et la glace, vu du siege sur tout le tour [P] n964bl_46_pilote [M] hahf_pilote, t980_pilote_z ; galbe [E]"""
    if "tour" not in _SOL: bords_embrasure()
    C_, dl = _SOL["tour"]; G = []
    for t, c in ((0, -.035), (.10, .034), (.30, .066), (.60, .064), (.88, .030), (1.0, -.004)): d = dl + .015 + (-.345 - dl - .015) * t; G.append(K.point(bord5(C_, d, dl, c), d))
    return dict(p=garde_sens(X.lisse(vers_centre(coque(np.stack(G, 1), "joint_caoutchouc", True)), 60)), nom="PP_JOINT_GLACE", os_=PP, atlas="P", densite=.8, eclate=(-8, 1, 0), ref="[P] n964bl_46_pilote [M] hahf_pilote, t980_pilote_z ; galbe [E]", libelle="Joint de caoutchouc noir entre la garniture et la glace, tout autour")


# APRES: joint_glace
def vers_centre(p):
    """tourne vers le milieu de la glace les faces d'une bande ouverte qui en fait le tour"""
    V = np.asarray(p.v, float); c = V.mean(0) - [1.5, 0, 0]; F_ = np.array([f[:3] for f in p.f]); n = np.cross(V[F_[:, 1]] - V[F_[:, 0]], V[F_[:, 2]] - V[F_[:, 0]]); s = (n * (c - V[F_].mean(1))).sum(1)
    if (s > 0).mean() < .5: p.f = [tuple(f[::-1]) for f in p.f]; p.uv = [list(u)[::-1] for u in p.uv]; s = -s
    if (s > 0).mean() < .97: print("   bande du tour de glace : %.0f %% des faces regardent le milieu" % (100 * (s > 0).mean()))
    return p


# APRES: _n2
def nez_(P):
    """nez de l'accoudoir : disque de la bouche d'air prolonge vers l'avant en montant, comme la langue claire de n330kt_ml_pil"""
    q = (P - NEZ_P) @ M_NEZ[:3, :3]; d = M_NEZ[:3, :3].T @ _n([.45, .30, .86]); t = np.minimum(q[:, 2], 0) / d[2]; return i2(_NZ(q[:, :2] - t[:, None] * d[:2]), q[:, 2], .16)


# APRES: raccord_
FENTE_TIGE = (.86, .36, .42)                                                         # fente du chant avant d'ou sort la tige de retenue basse : longueur (dans l'epaisseur de la porte), hauteur, profondeur [E]


def rep_tige():
    """repere de la fente de la tige basse, sur le chant avant de la garniture foncee : X dans l'epaisseur de la porte, Z vers l'encadrement"""
    M = sur_porte(f_bas, *S_TIGE); return M @ rot("Z", 90)


# APRES: gache
def support_tige():
    """tige de retenue basse de la porte [M] n330kt_ml_pil, et sa ferrure sur l'encadrement : semelle noire, bloc a vis, chape et boulon dore [M] n330kt_XF (haut du bloc), n330kt_ml_pil ; chape [P] 930_3 pour la forme"""
    A, B = MV.TIGE; M = sur_cadre(s_y(float(A[1]) + .60, False), D_SUP); a = np.linalg.inv(M) @ [*A, 1]; xa, ya, za = a[:3]; fi = "plastique_noir"
    p = X.bloc(X.rect(2.30, 1.04, .15, pas=30), -.16, .060, .020, fi).T(M) + X.bloc(X.rect(1.02, .84, .13, cx=-.56, pas=30), .04, .34, .05, fi).T(M) + tetes(M, [(-.66, .0, .33)], .105, "visserie", 12)
    j = X.enveloppe([(-.02, ya, .30), (-za, ya, .20)], 16)
    for e in (-1, 1): p = p + X.bloc(j, -.036, .036, .014, fi, bas=.014).T(M @ tra(xa + e * .195, 0, 0) @ rot("Y", 90))
    p = p + (tige(-.155, .155, .175, 18, "alu_brosse", .02) + tige(-.29, .30, .062, 10, "cadmium_jaune", .012) + X.bloc(cercle(0, 0, .125, 6), -.330, -.225, .018, "cadmium_jaune", bas=.004) + X.bloc(cercle(0, 0, .115, 6), .233, .320, .018, "cadmium_jaune")).T(M @ tra(xa, ya, za) @ rot("Y", 90))
    P1 = F.matrice(*F.AXES["PORTE_PILOTE"]); B1 = F.applique(P1, B[None])[0]; Mo = MV.pose_tige(P1); l = float(np.linalg.norm(B1 - A)); T_ = X.repere(A, B1 - A)          # tracee porte ouverte, ramenee porte fermee comme le cordon
    t = tige(.16, l, .105, 12, "alu_brosse", .02).T(T_); t.v = F.applique(np.linalg.inv(Mo), np.asarray(t.v, float))
    return p, dict(p=X.lisse(t, 50), nom="PP_CORDON_BAS", os_="PP_CORDON_BAS", atlas="P", densite=1.2, eclate=(2, 0, 3), ref="[M] n330kt_ml_pil", libelle="Tige de retenue basse de la porte, entre une chape de l'encadrement et une fente du chant")
