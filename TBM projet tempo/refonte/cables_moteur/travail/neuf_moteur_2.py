# @tete
def boulon(d=.17, h=None, tige_=.10, fin="visserie", rondelle=True, pans=6, n=8):
    """Comme ecrou() de la bibliotheque, en coques fermees : rondelle, six pans (a arete cassee au-dessus de 5 mm) et bout de goujon, base en z = 0."""
    h = h or .85 * d; e = .22 * d if rondelle else 0; rn, rw = .92 * d, 1.12 * d; p = plein([(0, rw), (e, rw)], n, fin) if rondelle else Piece()
    p = p + plein([(e - .005, rn), (e + h - .16 * d, rn), (e + h, rn * .80)] if d > .2 else [(e - .005, rn), (e + h, rn * .97)], pans, fin, seuil=20)
    return p + plein([(e + h - .01, .46 * d), (e + h + tige_ + .03 * d, .40 * d)], 5, fin) if tige_ else p


# @tete
def creuse(d=.17, h=None, fin="visserie", n=8):
    """Vis a tete cylindrique creuse, fermee : tete et empreinte en cone."""
    h = h or .95 * d; r = .80 * d; n = 7 if d < .15 else n; return revolution([(-.01, r), (h, r), (h, .50 * d), (h * .45, 0)], n, fin, seuil=25)


# @tete
def rev_f(profil, n=64, fin="acier", **k):
    """rev() toujours ferme sur l'axe du moteur."""
    P = [tuple(q) for q in profil]; return rev(([(P[0][0], 0)] if P[0][1] > 0 else []) + P + ([(P[-1][0], 0)] if P[-1][1] > 0 else []), n, fin, **k)


# @tete
def bouchon_hex(plat, h, r, l, fin="inox", n=16):
    """Raccord : six pans puis bague ronde, coques fermees, base en z = 0."""
    return six_pans(plat, h, fin=fin, deux_faces=True) + plein([(h - .01, r), (l - .05, r), (l, r - .05)], n, fin)


# ------------------------------------------------------------------ section avant : personne ne la voit, portes ouvertes ou non (faces_moteur.py) ; il en reste la silhouette
def arbre_helice():
    """Arbre et bride de l'helice, en silhouette : le cone d'helice et le capot les cachent sous tous les angles. La piece reste, car son noeud tourne avec l'helice."""
    return rev_f([(-.40, 1.28), (0, 1.34), (0, K.R_BRIDE), (.55, K.R_BRIDE), (.62, 1.72), (2.06, 1.53)], 20, "visserie", seuil=30)


def carter_reducteur():
    """Reducteur en silhouette : le cone d'helice, le capot avant et le conduit d'echappement le cachent, portes ouvertes ou non. Il garde sa forme generale pour le reglage facultatif qui montre le moteur sans capot, et le disque qui porte l'ecusson."""
    f = "fonte_reducteur"; p = rev_f([(1.90, 2.40), (2.76, 3.48), (5.6, 3.90), (9.90, 6.6), (9.90, 7.25), (10.92, 7.34)], 16, f, seuil=30)
    p = p + bloc(rect(3.75, 3.35, .22, 5.65, 0, pas=90), 2.4, 4.30, 0, f).T(repere((0, 0, A_E), (0, 1, 0), (0, 0, -1)))
    return p + plein([(-3.0, 1.10), (.12, 1.08)], 14, f).T(repere(pe(.06, -5.28, 3.97), (0, 0, 1)))


def regulateur_helice():
    """Regulateur d'helice (PCU) en silhouette, meme raison ; son dessus incline porte la plaque."""
    f = "noir_brillant"; p = disque([(-3.1, 4.3), (2.1, 4.3), (2.1, 6.4), (1.2, 7.7), (-3.1, 7.7)], 2.2, 7.4, (), f, c=.12)
    return p + bloc(rect(2.1, 1.5, .10, pas=45), -.75, -.005, .06, f).T(repere(pe(-1.05, 7.78, 2.80), (0, .476, .879), (1, 0, 0)))


def bride_c():
    """Bride C : elle serre la section de puissance contre le generateur de gaz. On n'en voit qu'un arc, par le haut des portes : boulons a ces seuls endroits."""
    p = garde_sens(rev([(24.39, 8.95), (24.39, K.R_BRIDE_C - .02), (24.00, K.R_BRIDE_C), (23.64, 9.34), (23.64, 8.95)], 28, "acier_sombre", seuil=30))
    return p + couronne(plein([(0, .15), (.12, .13)], 5, "acier_sombre"), 60, 24.38, 9.26, 2, "ar", saute=[i for i in range(60) if not (24 <= 6 * i + 2 <= 62 or 165 <= 6 * i + 2 <= 204)])


# ------------------------------------------------------------------ generateur de gaz
def carter_gaz():
    """Carter du generateur de gaz : il enferme la chambre de combustion et la turbine du compresseur ; une seule coque fermee, bossages d'allumeurs et de sonde, cordons de soudure."""
    f = "acier_sombre"; e1, e2 = K.E_ECRANS[:2]
    p = rev_f([(24.38, 8.95), (e1 - .82, 9.05), (e1 - .70, 9.12), (e1 - .18, 9.12), (e1 - .10, 9.05), (34.45, 9.0), (e2 - .15, 8.80)], 60, f)
    for e, th in ((K.E_INJECTEURS - .65, -2), (K.E_INJECTEURS - .80, 182), (K.E_INJECTEURS - .50, 219)): p = p + bosse(e, th, 8.8, 9.42, .52, f, 16)
    for t in (97, 277): p = p + boite((8.95, 9.10), (-.03, .03), (A_E - e1 + .85, A_E - 24.5), f).T(rot("Z", t))
    return p


def injecteurs():
    """Quatorze injecteurs, chacun sur sa bride a deux ecrous, et la double rampe qui les alimente : les deux tubes courts vont d'un injecteur au suivant, une bague a chaque bout. Ceux du dessus et du dessous, qu'on ne fait qu'entrevoir, sont plus simples."""
    p, t = Piece(), Piece(); f = "nickel"; c = enveloppe([(-.98, -.10, .22), (.98, -.10, .22), (-.18, .92, .20), (.18, .92, .20), (0, -.72, .30)], 7); d = enveloppe([(-.98, -.10, .20), (.98, -.10, .20), (0, .92, .36), (0, -.72, .30)], 4); G = []
    for fin_ in (1, 0):
        q = bloc(c if fin_ else d, .0, .16, 0, f) + aux(boulon(.17, tige_=.08 if fin_ else 0, rondelle=False), [(-.96, -.10), (.96, -.10)], .15) + (bloc(rect(1.02, .78, .12, 0, .10, pas=45), .10, .86, .07, f) if fin_ else boite((-.51, .51), (-.29, .49), (.10, .86), f)) + bloc(rect(.70, 1.05, .10, 0, -.45, pas=90), .10, .62, 0, f)
        for x in (-.22, .22): q = q + plein([(-1.02, .20), (-.34, .22), (.44, .26), (.90, .20)] if fin_ else [(-1.02, .20), (.90, .23)], 8 if fin_ else 6, f).T(repere((x, 0, .60), (0, 1, 0)))
        G.append(q)
    for th in K.TH_INJECTEURS:
        v = (th + 180) % 360 - 180; pres = -35 < v < 50 or abs(v) > 140; A_ = radial(K.E_INJECTEURS, th, 9.05); B_ = radial(K.E_INJECTEURS, th + 360 / 14, 9.05); p = p + G[0 if pres else 1].T(A_)
        for x in (-.22, .22):
            a = (A_ @ np.array([x, .82, .60, 1]))[:3]; b = (B_ @ np.array([x, -.95, .60, 1]))[:3]; t = t + balaye(np.array([a, b]), .105, 6, "acier_sombre")
            if pres:
                for u, v_ in ((a, b), (b, a)): t = t + plein([(-.10, .15), (.11, .14)], 6, "acier_sombre").T(repere(u + (v_ - u) * .1, v_ - u))
    return p, t


# @avant allumeurs
def _allumeurs():
    """Sortie du manchon de chaque allumeur, d'ou part son cable : (point, sens), a gauche puis a droite."""
    out = []
    for th, s_ in ((-2, 1), (219, -1)):
        M = radial(K.E_INJECTEURS - (.65 if th < 0 else .50), th, 9.42); d = norme(np.array([-.5, -.58 * s_, .08])); out.append(((M @ np.array([-1.05, -1.07 * s_, 1.395, 1]))[:3], M[:3, :3] @ d))
    return out


def allumeurs():
    """Deux allumeurs haute energie : corps visse dans le carter, coude blinde, manchon noir d'ou part le cable du boitier d'allumage ; un bossage de sonde obture par son bouchon."""
    p = Piece()
    for (th, s_), (o, d) in zip(((-2, 1), (219, -1)), _allumeurs()):
        M = radial(K.E_INJECTEURS - (.65 if th < 0 else .50), th, 9.42); a = lambda *q: (M @ np.array([*q, 1.0]))[:3]
        p = p + (six_pans(.80, .34, fin="inox", deux_faces=True) + plein([(.33, .34), (.45, .42), (.80, .42), (.90, .24)], 14, "inox")).T(M) + balaye(coude([a(0, 0, .75), a(0, 0, 1.18), o - d * .45], .30, 30), .20, 12, "inox")
        P = np.array([o - d * x for x in (.93, .42, .30, 0)]); p = p + balaye(P, [.250, .255, .225, .185], 12, "gaine_noire") + anneau(-.06, .06, .25, .275, 12, "inox").T(repere(o - d * .62, d))
    M = radial(K.E_INJECTEURS - .80, 182, 9.42)
    return p + plein([(0, .62), (.12, .62), (.12, .50), (.22, .50)], 14, "acier_sombre").T(M) + (six_pans(.78, .42, fin="nickel", deux_faces=True) + plein([(.41, .22), (.50, .20)], 8, "nickel")).T(M @ tra(0, 0, .2))


def cloison(e, contour, r_int, nb, r_b, fin="noir_satin", ep=.07, t_ar=.10, attaches=True, dos=True, bagues=True):
    """Ecran de tole : contour, petits trous du bord, passages des tubes et cables avec leur bague, vis de la corniere. attaches, dos : sans eux, l'ecran perd ce qui ne se voit d'aucune porte ; ses vis ne sont qu'aux arcs que l'on voit, sur la face arriere."""
    C = [tuple(q) for q in contour]; tr = [cercle(0, 0, r_int, 48)]; T_ = []; B = []
    for H in traversees(e):
        d = [dedans(q, C) for q in H]
        if all(d) and min(math.hypot(*q) for q in H) > r_int:
            T_.append(H)
        elif any(d):
            C = entaille(C, H); B.append(H)
    if attaches:
        R_ = np.array(rentre(contour, .33)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([R_, R_[:1]]), axis=0), axis=1))]; n = round(L[-1] / 3.6)
        for k in range(n):                                                                                                   # trous d'attache des joints du capotage, tous les 3,6 in
            i = int(np.searchsorted(L, L[-1] * (k + .5) / n)) - 1; q = R_[i] + (R_[(i + 1) % len(R_)] - R_[i]) * (L[-1] * (k + .5) / n - L[i]) / (L[i + 1] - L[i])
            if math.hypot(*q) > r_b + .4 and min([math.dist(q, h) for H in T_ + B for h in H] or [9]) > .3:
                tr.append(cercle(*q, .085, 6))
    p = disque(C, e, e + ep, tr + T_, fin)
    for H in T_ if bagues else ():                                                                                           # bagues de caoutchouc
        p = p + disque(enveloppe([(*q, .08) for q in H], 2), e - .06, e + ep + .06, [rentre(H, .06)], "gaine_noire")
    v = plein([(0, .165), (.17, .15)], 6, "visserie")
    return p + (couronne(v, nb, e + ep, r_b, 3, "ar", saute=[i for i in range(nb) if not (-35 < (360 / nb * i + 3 + 90) % 360 - 90 < 55 or 118 < 360 / nb * i + 3 < 215)]) if dos else Piece())


def cloison_1():
    """Premier ecran : il tient l'air chaud de la turbine a l'ecart des accessoires."""
    e = K.E_ECRANS[0]; return cloison(e, courbe(ECRAN_1, 2), 9.0, 24, 9.22, t_ar=.02)


def cloison_2():
    """Deuxieme ecran, derriere l'anneau de fixation."""
    e = K.E_ECRANS[1]; A, R = zip(*ECRAN_2)
    c = [polaire(float(np.interp(a, A, R)), a) for a in sorted({*A, *np.arange(-32, 208, 5.0).tolist()})] + [polaire(9.10, a) for a in range(221, 320, 8)]            # en bas, il ne reste que la couronne boulonnee
    return cloison(e, c, 8.62, 24, 8.82, attaches=False, dos=False, bagues=False)


def cloison_3():
    """Troisieme ecran, contre la paroi du plenum."""
    c = [tuple(np.array(q) * min(1, K.R_ECRAN_3 / math.hypot(*q))) for q in courbe(ECRAN_3, 2)]                               # rogne dans la virole du plenum
    return cloison(K.E_ECRANS[2], c, 8.3, 20, 9.22, attaches=False, dos=False)


def anneau_fixation():
    """Anneau usine qui recoit le bati moteur : poches, percages et bossage quatre vis de chaque cote."""
    f = "anodise_noir"; KW = dict(souder=0); e0, e1 = K.E_ANNEAU; em = (e0 + e1) / 2; R = K.R_ANNEAU
    o = objet(rev([(e0, 8.98), (e0, R - .08), (e0 + .08, R), (e1 - .08, R), (e1, R - .08), (e1, 8.98)], 90, f, ferme=True), "ANNEAU", **KW); ret = []
    P = lambda piece, th, y: piece.T(radial(em, th + math.degrees(y / R), 0))
    for th in (-2, 178):
        for y in (4.95, 3.75, -4.95, -3.75):
            ret.append(objet(P(tige(9.15, 10.2, .50, 16, f, 0), th, y).T(tra(0, 0, .15 if abs(y) > 4 else -.15)), "rond", **KW))
        for y in (5.9, -5.9):
            ret.append(objet(P(tige(9.15, 10.2, .46, 16, f, 0), th, y).T(tra(0, 0, .22)), "rond", **KW))
        for y in (4.6, -4.6):
            ret.append(objet(P(extrusion(rect(.42, 1.35, .20, pas=30), 9.25, 10.2, fin=f), th, y).T(tra(0, 0, .98)), "lumiere", **KW))
        for y in (6.6, -6.6, 2.95, -2.95):
            for x in (-.95, .95):
                ret.append(objet(P(tige(9.3, 10.2, .15, 8, f, 0), th, y).T(tra(0, 0, x)), "vis", **KW))
        for y in (1.92, -1.92):                                                                                                                         # gorges cylindriques
            ret.append(objet(tige(-1.12, 1.12, .84, 20, f, 0).T(repere(pol(9.98, th + math.degrees(y / R), em), (0, 0, 1))), "gorge", **KW))
    for th in (58, 122):
        ret.append(objet(P(extrusion(rect(2.1, 2.6, .10, pas=45), 9.38, 10.2, fin=f), th, 0), "poche", **KW))
        ret += [objet(P(tige(9.2, 10.2, .20, 8, f, 0), th, y).T(tra(0, 0, x)), "vis", **KW) for x in (-.7, .7) for y in (-.9, .9)]
    for t in ret:
        t.data.materials.clear(); t.data.materials.append(matiere("alu_noir_fond"))
    booleen(o, ret); jette(*ret); nettoie(o, .4)
    return o


def vis_anneau():
    """Huit vis de l'anneau de fixation, sur les plages gauche et droite."""
    em = sum(K.E_ANNEAU) / 2; v = boulon(.24, tige_=.05, n=9)
    return somme([v.T(radial(em, th + math.degrees(y / K.R_ANNEAU), K.R_ANNEAU) @ tra(x, 0, 0)) for th in (-2, 178) for y in (-.75, .75) for x in (-.75, .75)])


def carter_compresseur():
    """Carter du compresseur, entre l'ecran 2 et le joint bleu avant : bride boulonnee, bossages de la prise P3 et de la vanne de decharge."""
    f = "acier_sombre"; a = K.E_ECRANS[1] - .15; b = K.E_JOINT_AV[0]
    p = rev_f([(a, 8.80), (a + .75, 8.74), (a + 1.8, 8.48), (a + 3.1, 8.10), (b - .70, 7.58), (b - .65, 8.05), (b - .33, 8.05), (b - .33, 8.22), (b - .02, 8.22)], 52, f)
    return p + couronne(boulon(.17, tige_=0, rondelle=False), 24, b - .65, 7.80, 4, saute=[i for i in range(24) if 30 < 15 * i + 4 < 135 or 235 < 15 * i + 4 < 290]) + bosse(K.E_VANNE, 180, 7.0, 8.35, 2.28, f, 32, 0)


def vanne_decharge():
    """Vanne de decharge du compresseur, cote droit : elle lache l'air en trop au ralenti. Son tube de commande va d'un raccord coude, sur la vanne, a une bride du carter."""
    M = radial(K.E_VANNE, 180, 0); f = "alu_brut"; p = plein([(8.20, 2.34), (8.53, 2.34)], 26, "noir_satin").T(M)
    p = p + revolution([(8.48, 0), (8.48, 2.18), (8.72, 2.14), (8.72, 1.50), (8.44, 1.10), (8.42, .30), (8.62, 0)], 24, f, seuil=50).T(M)
    p = p + aux(tete_vis(.20, 8), [polaire(1.78, a) for a in (45, 135, 225, 315)], 8.72).T(M) + bloc(rect(.55, 1.75, .25, 0, .62, pas=45), 8.70, 8.84, 0, "inox").T(M) + boulon(.26).T(M @ tra(0, 0, 8.84))
    x = -8.95; e = K.E_VANNE + 1.05; i = K.E_INJECTEURS
    p = p + boite((-.25, .25), (-.25, .25), (-.30, .42), "inox", .04).T(repere(pe(x, 1.62, e), (0, 0, 1), (1, 0, 0))) + (six_pans(.46, .30, fin="inox", z0=.02) + plein([(.30, .20), (.66, .19)], 10, "inox")).T(repere(pe(x, 1.80, e), (0, 1, 0)))
    P = coude([pe(x, 1.95, e), pe(x, 3.6, e - .05), pol(9.6, 143, 41.2), pol(9.85, 138, 39.6), pol(9.9, 137, 37.4), pol(9.78, 137, 33.0), pol(9.95, 138, 31.2), pol(10.15, 141, i + 1.05), pol(10.18, 145, i - .15), pol(9.95, 150.5, i - 1.0), pol(9.12, 153, i - 1.3)], .6, 36); p = p + balaye(P, .15, 10, "inox_poli")
    a, t = au_long(P, longueur(P)[-1] - .42); p = p + (six_pans(.40, .24, fin="inox", z0=-.12)).T(repere(a, t))
    return p + (bloc(enveloppe([(0, 0, .34), (-.62, 0, .19), (.62, 0, .19)], 9), -.12, .16, 0, "inox") + aux(boulon(.17, rondelle=False), [(-.62, 0), (.62, 0)], .16)).T(radial(i - 1.3, 153, 9.05, 60))


# @avant joints_bleus
def joint_bleu():
    """Joint de silicone bleu contre lequel s'appuie l'avant du plenum : tout l'air de la prise passe par le compresseur. Celui de l'arriere, que personne ne voit, n'est plus dessine."""
    e, g = K.E_JOINT_AV; return garde_sens(rev([(g, 8.55), (e + .56, 8.94), (e + .24, 9.09), (e + .08, 9.00), (e, 8.84), (e, 8.15)], 48, "silicone_bleu", seuil=60, repet=4))


# ------------------------------------------------------------------ reservoir d'huile et boitier d'accessoires
def reservoir():
    """Reservoir d'huile annulaire, coule avec l'avant du boitier d'accessoires : bride boulonnee, plage plane du voyant avec ses bourrelets de fonderie, platines du cote droit, nervures, anneau de levage."""
    f = "alu_sable"; R = K.R_RESERVOIR; e0, e1 = K.E_RESERVOIR; ev = K.E_VOYANT                                             # gris clair autour du voyant sur la video
    p = rev_f([(e0, R - .12), (e0 + .12, R), (e1, R), (e1 + .08, R + .27), (e1 + .42, R + .28), (e1 + .48, R + .22)], 60, f)
    p = p + couronne(boulon(.17, tige_=.16, rondelle=False), 28, e1 + .48, R + .06, 5, "ar", saute=[i for i in range(28) if 100 < 360 / 28 * i + 5 < 325]) + couronne(boulon(.17, tige_=0, rondelle=False), 28, e1 + .48, R + .06, 5, "ar", saute=[i for i in range(28) if not 100 < 360 / 28 * i + 5 < 325 or 232 < 360 / 28 * i + 5 < 300])
    p = p + disque([(-1.3, 8.4)] + adouci([(-1.0, 8.9), (-.35, 10.25), (.35, 10.25), (1.0, 8.9)], .26)[1:-1] + [(1.3, 8.4)], e1 + .13, e1 + .37, [cercle(0, 9.85, .18, 12), cercle(0, 9.25, .12, 8)], f)              # anneau de levage arriere
    M = radial(ev, K.TH_VOYANT); z = 8.86; b = np.array([(1.18, 1.9, z), (1.18, -2.43, z)] + [(*polaire(1.18, -a) + np.array([0, -2.43]), z) for a in range(30, 151, 30)] + [(-1.18, -2.43, z), (-1.18, -1.7, z)])
    p = p + bloc(rect(3.16, 7.3, 1.10, .40, -.20, pas=22.5), 7.5, z, .06, f).T(M) + balaye(b, .10, 7, f).T(M) + balaye(coude([(1.48, 1.9, z), (1.48, -3.05, z), (1.84, -3.05, z), (1.84, 1.9, z)], .17, 45), .10, 7, f).T(M)
    M = radial(ev - .10, -13, 0); p = p + revolution([(8.0, 0), (8.0, .42), (8.76, .40), (8.78, .27), (8.55, 0)], 16, f, seuil=40).T(M)                                                               # bossage perce sous le voyant [P]
    p = p + bloc(rect(3.15, 4.15, .30, pas=45), 8.35, 8.80, .04, f).T(radial(ev + .10, 171)) + bloc(rect(3.05, 3.05, .35, pas=45), 8.3, 9.0, .04, f).T(radial(ev + .30, 196))
    return p + somme([boite((-(e1 - e0 - .3) / 2, (e1 - e0 - .3) / 2), (-.10, .10), (8.45, 8.80), f).T(radial((e0 + e1) / 2, a, 0)) for a in (60, 72, 84, 104, 116, 236, 250, 290, 304)])


def voyant():
    """Voyant de niveau d'huile, cote gauche : lisere clair, filet noir, plaque rouge, verte puis rouge, fente noire au milieu et huit vis. [V] haut, milieu et pointe du bas ; [P] limite basse du vert."""
    M = radial(K.E_VOYANT, K.TH_VOYANT, 8.87); r = .675; h0, h1 = -2.43, 2.43; g, d = .115, (-2.30, 2.20); v0, v1 = -1.95, 1.50          # x vers l'arriere, y vers le haut du moteur
    stade = lambda q, n=18: enveloppe([(0, h0, q), (0, h1, q)], n)
    p = bloc(stade(.94), 0, .07, .03, "primaire_vert") + bloc(stade(.80), .06, .115, .02, "noir_satin") + extrusion(rect(2 * g + .06, d[1] - d[0], .02, 0, (d[0] + d[1]) / 2, pas=45), .10, .125, fin="noir_brillant")
    arc = [polaire(r, a) for a in range(12, 180, 12)]
    haut = [(r, v1), (r, h1)] + [(x, h1 + y) for x, y in arc] + [(-r, h1), (-r, v1), (-g, v1), (-g, d[1]), (g, d[1]), (g, v1)]
    bas = [(-r, v0), (-r, h0)] + [(-x, h0 - y) for x, y in arc] + [(r, h0), (r, v0), (g, v0), (g, d[0]), (-g, d[0]), (-g, v0)]
    p = p + bloc(haut, .11, .16, .015, "rouge_vif") + bloc(bas, .11, .16, .015, "rouge_vif") + somme([bloc([(a, v0), (b, v0), (b, v1), (a, v1)], .11, .16, .015, "vert_voyant") for a, b in ((-r, -g), (g, r))])
    p = p + aux(plein([(0, .235), (.045, .225)], 9, "visserie") + creuse(.20, .17, n=7).T(tra(0, 0, .04)), [(-.45, 1.40), (.45, 1.40), (-.47, -.10), (.47, -.10), (-.45, -1.55), (.45, -1.55), (0, 2.80), (0, -2.80)], .155)
    return p.T(M)


def platines_droites():
    """Deux platines du flanc droit du reservoir : plaque grise a six vis (acces a la crepine), couvercle noir a quatre vis sur une prise libre."""
    N = radial(K.E_VOYANT + .10, 171); v = tete_vis(.17, 8); p = bloc(rect(2.85, 3.85, .28, pas=30), 8.78, 8.95, .03, "anodise_gris").T(N) + aux(v, [(x, y) for x in (-1.2, 1.2) for y in (-1.65, -.35, 1.65)], 8.95).T(N) + boite((-1.42, 1.42), (-1.02, -1.005), (8.94, 8.956), "gris_boitier").T(N)
    M = radial(K.E_VOYANT + .30, 196); g = "noir_satin"; q = 1.42; c = adouci([(q, -q), (q, q), (-q, q), (-q, -q)], .34)
    p = p + bloc(c, 8.98, 9.20, .05, g).T(M) + plein([(9.18, 1.36), (9.36, 1.34), (9.44, 1.22)], 28, g, seuil=50).T(M) + aux(plein([(0, .27), (.035, .26)], 9, "visserie") + tete_vis(.23, 8).T(tra(0, 0, .035)), [(x, y) for x in (-1.10, 1.10) for y in (-1.10, 1.10)], 9.20).T(M)
    return p + aux(plein([(-.02, .15), (.03, .13)], 8, g), [(0, .75), (-.65, -.4), (.65, -.4)], 9.44).T(M)


def bouchon_huile():
    """Goulotte de remplissage d'huile (fonte sombre) et son bouchon a jauge [P] : col et gros bouchon d'aluminium tourne, oreille dentelee pour le tourner, goupille de securite."""
    a = np.array(pe(3.55, 5.55, 57.8)); d = norme((.42, .80, -.42)); M = repere(a, d)
    p = plein([(-.6, .95), (.35, .76), (1.00, .72), (1.05, .78), (1.20, .78), (1.22, .74)], 24, "fonte_sombre").T(M)
    p = p + plein([(1.215, .66), (1.24, .70), (1.42, .70), (1.46, .74), (1.48, .92), (1.52, .96), (2.02, .96), (2.08, .945), (2.13, .89), (2.13, .80), (2.10, .77)], 36, "alu_brut", seuil=25).T(M)
    # couronne crenelee pour la cle, comme sur la vue officielle ; trou de la goupille de securite
    s = [polaire(.80, a) for a in range(-19, 20, 19)] + [polaire(.52, a) for a in (19, -19)]; p = p + somme([bloc(s, 2.08, 2.40, .03, "alu_brut").T(M @ rot("Z", 60 * k)) for k in range(6)])
    return p + tige(-.86, .86, .045, 8, "inox").T(M @ tra(0, 0, 2.27) @ rot("X", 90)) + plein([(2.08, .30), (2.18, .28), (2.20, .22)], 12, "alu_brut").T(M)


def boitier_accessoires():
    """Boitier d'accessoires (AGB) : il entraine pompes, alternateurs et demarreur. Cone de fonderie sombre [P] : grosse semelle ronde a gauche, a l'epaule arrondie, semelle carburant, semelle basse des pompes, bossages, raccord du retour d'huile qui revient du radiateur."""
    f = "fonte_sombre"; b = K.E_RESERVOIR[1] + .45; Q = np.diag([1, 1, -1, 1.0]); B_ = tra(0, 0, A_E)                          # contre la bride arriere du reservoir
    p = rev_f([(b + .10, 8.62), (b + .25, 8.55), (b + .42, 8.12), (56.0, 7.82), (57.4, 7.35), (58.1, 6.90), (59.40, 5.42), (59.50, 5.2)], 48, f)
    G = repere((4.4, 2.1, A_E), (0, 0, -1)); p = p + plein([(b + .50, 3.70), (56.6, 3.80), (58.6, 3.62), (59.40, 3.40), (59.60, 3.22)], 36, f, seuil=45).T(G)
    p = p + bloc(adouci([(-5.0, -2.2), (-.4, -2.2), (-.4, 4.6), (-5.0, 4.6)], .7, 30), 57.8, 60.75, .14, f).T(Q).T(B_) + bloc(adouci([(-4.75, -1.95), (-.65, -1.95), (-.65, 4.35), (-4.75, 4.35)], .6, 30), 60.70, 60.86, 0, "acier_usine").T(Q).T(B_)
    p = p + bloc(adouci([(-3.4, -8.1), (3.9, -8.1), (4.4, -4.0), (-3.9, -4.0)], .8, 30), b + .30, 60.2, .14, f, bas=.14).T(Q).T(B_)
    # bossages a bouchon, bague de roulement, vis de la grosse semelle et du couvercle arriere
    for e_, th, r in ((57.0, -14, .36), (56.3, 152, .34), (56.6, 236, .40)): p = p + (plein([(-.9, r + .08), (.47, r)], 13, f) + six_pans(r * 1.25, .20, fin="acier_usine", z0=.46)).T(repere(pol(float(np.interp(e_, [54.85, 56.0, 57.4, 58.1], [8.05, 7.82, 7.35, 6.90])), th, e_), norme(np.array([math.cos(math.radians(th)), math.sin(math.radians(th)), -.30]))))
    p = p + couronne(boulon(.17, tige_=0, rondelle=False), 9, 59.50, 4.9, 30, "ar", th1=150) + aux(creuse(.17), [polaire(2.92, 60 * i + 10) for i in range(6)], 59.58).T(G)
    # retour d'huile du radiateur : bossage venu de fonderie ; l'embase, la gaine et son collier sont a gaines_fluides (zone tuyaux)
    return p + plein([(-1.20, .86), (-.02, .70), (.02, .66)], 18, f, seuil=50).T(repere(*RETOUR_HUILE))


# @avant boitier_accessoires
RETOUR_HUILE = (np.array([-.60, -8.12, A_S - 59.6]), (0, -1, 0))      # dessous du boitier d'accessoires ou se visse l'embase de la gaine n210 (gaines_fluides), et son sens
