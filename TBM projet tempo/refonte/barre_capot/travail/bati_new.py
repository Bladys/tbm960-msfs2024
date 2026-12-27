# ================================================================== soudures, trous
def en_piece(o):
    """Piece reprise d'un objet Blender (apres un percement) ; l'objet est jete."""
    me = o.data; M = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER); X = np.array([v.co for v in me.vertices]); X = (np.c_[X, np.ones(len(X))] @ M.T)[:, :3]; uv = me.uv_layers["UVMap"].data
    p = Piece().ajoute(X, [tuple(f.vertices) for f in me.polygons], [[tuple(uv[l].uv) for l in f.loop_indices] for f in me.polygons], [me.materials[f.material_index].name for f in me.polygons]); jette(o); return p


def _loin_axe(X, b, e):
    """Vecteurs de l'axe (b, e) vers les points X."""
    X = np.asarray(X, float) - b; return X - np.outer(X @ e, e)


def cordon(a, d, r, b, e, R, w=.13, n=32, garde=None, fin=BLANC, sens=1):
    """Cordon de soudure peint, la ou le tube (axe a + t d, rayon r) rejoint le tube (axe b, e, rayon R) : bourrelet doux a cheval sur les deux parois. sens = 1 : premier contact en venant de a. garde : fonction du point, pour n'en garder qu'une partie."""
    d, e = norme(d), norme(e); x = norme(np.cross(d, e)); y = np.cross(d, x); C, U1, U2, F1, F2 = [], [], [], [], []
    for k in range(n):
        f = 2 * math.pi * k / n; m = math.cos(f) * x + math.sin(f) * y; q = np.asarray(a, float) + r * m - b; u0, u1 = q - (q @ e) * e, d - (d @ e) * e; A, B, D = u1 @ u1, 2 * u0 @ u1, u0 @ u0 - R * R; dis = B * B - 4 * A * D
        if A < 1e-9 or dis < 0: C.append(None); continue
        t = (-B - sens * math.sqrt(dis)) / (2 * A); P = np.asarray(a, float) + r * m + d * t; h = norme(_loin_axe([P], b, e)[0])
        if garde and not garde(P): C.append(None); continue
        v = norme(np.cross(m, h)); g1, g2 = np.cross(v, m), np.cross(h, v); g1 = g1 if g1 @ h > 0 else -g1; g2 = g2 if g2 @ m > 0 else -g2; C.append((P, g1, g2, m, h))      # g1 : le long du tube, vers l'exterieur du raccord ; g2 : sur l'autre paroi
    k0 = next((k for k in range(n) if C[k] is None and C[(k + 1) % n] is not None), None); suite = [C[k] for k in range(n)] + [C[0]] if k0 is None else [q for q in (C[(k0 + 1 + j) % n] for j in range(n)) if q is not None]
    if len(suite) < 3: return Piece()
    H = ((1.0, .0, -.012), (.80, .30, 0), (.52, .52, .012), (.30, .80, 0), (.0, 1.0, -.012)); V = np.array([[P + w * (i * g1 + j * g2) + z * norme(m + h) for i, j, z in H] for P, g1, g2, m, h in suite]); L = longueur([q[0] for q in suite]); F, UV = [], []; nh = len(H)
    for i in range(len(suite) - 1):
        for j in range(nh - 1): F.append((i * nh + j, i * nh + j + 1, (i + 1) * nh + j + 1, (i + 1) * nh + j)); UV.append([(L[i], j * w * .35), (L[i], (j + 1) * w * .35), (L[i + 1], (j + 1) * w * .35), (L[i + 1], j * w * .35)])
    f = F[0]; X = V.reshape(-1, 3); nf = np.cross(X[f[1]] - X[f[0]], X[f[3]] - X[f[0]]); P, g1, g2, m, h = suite[0]
    if nf @ (m + h) < 0: F = [q[::-1] for q in F]; UV = [q[::-1] for q in UV]
    return garde_sens(Piece().ajoute(X, F, UV, fin))


# ================================================================== le gros tube blanc ou s'accroche la barre du capot
RI_NOEUD, RE_NOEUD = .545, .605                    # paroi de 1,5 mm ; [V] diametre 1,21 in
R_TROU = .165                                      # trou de sortie du crochet, 0,33 in
CROCHET = ((-.163, -.35, .541), (.030, -.415, -.570), (-.010, -1.310, -.550))      # [V] tige verte, par rapport au centre de la bouche (x vers l'exterieur, y, z vers le nez) : bas de la barre, fond du tube au droit du trou, bout qui ressort (0,70 in dessous)


def crochet_noeud(c):
    """Points du crochet de la barre dans le repere du modele : (bas de la barre, fond du tube, bout)."""
    m = np.array(_struts(c)["noeud"][0], float); return [m + np.array([c * x, y, z]) for x, y, z in CROCHET]


def _noeud(c):
    """Gros tube ouvert vers l'avant : levre ronde, paroi visible, fond sombre, trou net perce dessous pour le crochet de la barre."""
    a, b = _struts(c)["noeud"]; L = float(np.linalg.norm(b - a)); i, e = RI_NOEUD, RE_NOEUD; k = "noir_satin"
    p = revolution([(3.1, 0), (3.1, i), (.55, i), (.05, i), (.012, i + .010), (0, i + .024), (0, e - .024), (.012, e - .008), (.05, e), (L, e), (L, 0)], 32, BLANC, seuil=60, fins=[k, k, BLANC] + [BLANC] * 7).T(repere(a, b - a, (0, -1, 0)))
    _, q, f = crochet_noeud(c); u = norme(f - q); o = objet(p, "noeud", souder=0); t = objet(revolution([(-.25, 0), (-.25, R_TROU), (1.0, R_TROU), (1.0, 0)], 24, BLANC).T(repere(q + u * .13, u)), "trou", souder=0); booleen(o, [t]); jette(t); nettoie(o, .3, lisse=50); return en_piece(o)


def _gousset(c):
    """[V] plaque blanche soudee entre le gros tube et le bras a rubans, des s 65,9 ; bord avant creuse, un conge de soudure de chaque cote."""
    from pieces_alentour import loft
    T = _struts(c); A, B = T["haut"], T["noeud"]; e, s1 = .062, 67.35

    def pt(u, s, k=0.0):
        """point a la fraction u de l'espace entre les deux parois (0 : bras, 1 : tube), k : ecart au plan"""
        (a, ta), (b, tb) = _au(A, s), _au(B, s); w = b - a; w = w - (w @ tb) * tb; l = float(np.linalg.norm(w)); w = w / l; n = norme(np.cross(w, tb)); return a + w * (R_BRAS + (l - R_BRAS - RE_NOEUD) * u) + n * k
    av = lambda u: 65.92 + .20 * (1 - (2 * u - 1) ** 2); U = (-.35, 0, .16, .34, .5, .66, .84, 1.0, 1.35); p = loft([[pt(u, av(min(max(u, 0), 1)), -e), pt(u, av(min(max(u, 0), 1)), e), pt(u, s1, e), pt(u, s1, -e)] for u in U], BLANC, bouts=(True, True))
    for u0, v in ((0.0, 1), (1.0, -1)):
        for k in (1, -1):                                                                                                     # conges : jambes de 0,11 in
            S = [65.90, 65.96, 66.35, 66.75, 67.15]; g = [((av(u0) if i == 0 else s) + (.02 if i == 0 else 0), .2 if i == 0 else 1.0) for i, s in enumerate(S)]
            p = p + (loft([[pt(u0, s, k * (e - .015)) + v * h * .15 * (pt(1, s) - pt(0, s)) / max(np.linalg.norm(pt(1, s) - pt(0, s)), .05), pt(u0, s, k * (e + .035 * h)) + v * h * .05 * norme(pt(1, s) - pt(0, s)), pt(u0, s, k * (e + .12 * h)) - v * .03 * norme(pt(1, s) - pt(0, s)) * h] for s, h in g], BLANC, bouts=(True, True)))
    return p


def bati_moteur():
    """Berceau en tubes d'acier peints en blanc brillant : arceau, six bras, deux gros tubes ouverts vers l'avant ou s'accrochent les barres du capot, goussets et cordons de soudure, silentblocs et leurs vis."""
    C = _contour_arceau(); Z = A_S - S_ARCEAU; ib = [k for k in range(len(C)) if C[k][1] < -4.0]; k0, k1 = max(k for k in ib if C[k][0] > 0), min(k for k in ib if C[k][0] < 0 and k > len(C) // 2); X = lambda D: np.array([(x, y, Z) for x, y in D])      # le bas de l'arceau, sous les bras inferieurs, ne se voit pas : 16 cotes ; le reste 32
    p = garde_sens(balaye(X(C[k0:k1 + 1]), R_TUBE, 32, BLANC, bouts=False)) + garde_sens(balaye(X(np.vstack([C[k1:], C[1:k0 + 1]])), R_TUBE, 16, BLANC, bouts=False)); s_ = Piece()
    for c in (1, -1):
        T = _struts(c); N = T["noeud"]; dn = norme(N[1] - N[0])
        p = p + garde_sens(balaye(np.array([T["haut"][0], _au(T["haut"], 50.0)[0], T["haut"][1], V(c * 20.72, 10.46, 70.9)]), R_BRAS, 32, BLANC, bouts=False)) + garde_sens(balaye(droite(*T["bas"], 13), R_BRAS, 32, BLANC, bouts=False)) + garde_sens(balaye(droite(*T["sol"], 13), .55, 24, BLANC, bouts=False))
        p = p + _noeud(c) + _gousset(c)
        q, u = _au(T["bas"], 39.7); p = p + revolution([(-.06, .60), (0, .80), (.16, .80), (.22, .74), (1.35, .66), (1.42, .60)], 32, BLANC, seuil=35).T(repere(q, u))      # manchon a collerette du bras inferieur
        for n_, r0, nc in (("bas", R_BRAS, 32), ("sol", .55, 24)):                                                                         # manchons coniques soudes sur l'arceau
            q, u = _au(T[n_], S_ARCEAU); p = p + garde_sens(revolution([(.20, r0 + .20), (.55, r0 + .19), (1.9, r0 + .03), (2.0, r0 - .02)], nc, BLANC, seuil=50).T(repere(q, u))) + cordon(q + u * 3, -u, r0 + .195, q, _arc(math.degrees(math.atan2(q[1], q[0])))[1], R_TUBE, .11, 24)
        q, u = _au(T["haut"], S_ARCEAU); p = p + garde_sens(revolution([(.45, .90), (.74, .80), (.96, .71), (1.30, .656), (1.6, .63)], 32, BLANC, seuil=60).T(repere(q, u)))           # conge soude du bras superieur sur le te
        q, t, _ = _arc(math.degrees(math.atan2(T["bas"][0][1], T["bas"][0][0]))); p = p + revolution([(-1.05, .67), (-.95, .80), (.95, .80), (1.05, .67)], 32, BLANC).T(repere(q, t))
        D = C[(C[:, 0] > 5) & (C[:, 1] > -3)]; D = D[np.argsort(D[:, 1])]; Y = np.array([6.50, 6.56, 7.1, 7.7, 8.17, 8.25])                    # [V] te : fourreau de rayon 0,75, cordon de soudure a y 6,5 sous le bras
        p = p + balaye(np.array([V(c * float(np.interp(y, D[:, 1], D[:, 0])), y, S_ARCEAU) for y in Y]), [.70, .755, .75, .75, .75, .69], 32, BLANC)
        for s in (49.80, 50.33):                                                                                              # double collerette blanche du bras superieur ; [V] fente a s 50,07 (865, 872, 877, 906 : 50,0 a 50,4)
            q, t = _au(T["haut"], avance(s)); p = p + revolution([(-.24, .62), (-.24, .70), (-.17, .78), (.17, .78), (.24, .70), (.24, .62)], 32, BLANC, seuil=40).T(repere(q, t))
        q, t = _au(T["haut"], avance(50.065)); p = p + garde_sens(revolution([(-.20, .69), (.20, .69)], 32, BLANC).T(repere(q, t)))
        q, t = _au(T["bas"], 60.6); p = p + bombee(.13, "visserie").T(repere(q + norme((c * .92, -.38, .085)) * .62, (c * .92, -.38, .085)))      # [V] vis (18,76 ; 6,38 ; s 60,6)
        # cordons des deux bras sur le gros tube, devant la cloison
        for X_ in (T["bas"], T["haut"]):
            q, u = _au(X_, 60.0); p = p + cordon(q, u, R_BRAS, N[0], dn, RE_NOEUD, .15, 40, lambda P: 60 < A_S - P[2] < 69.8)
        # ferrures arriere boulonnees sur la cloison
        for q, r in ((N[1], .78), (T["sol"][1], .9)):
            M = repere((q[0], q[1], A_S - 70.95), (0, 0, 1)); s_ = s_ + revolution([(0, r * 1.56), (.32, r * 1.56), (.38, r * 1.48), (.38, r * 1.12), (.9, r * 1.04), (1.5, r * .98)], 32, "acier_usine", seuil=30).T(M)
            s_ = s_ + aux(ecrou(.26, tige_=.18, n=14), [polaire(r * 1.32, a) for a in (40, 130, 220, 310)], .38).T(M)
    for th in (-2, 182):                                                                                                      # silentblocs : du plat de fixation du moteur a l'arceau, par l'echancrure du cone du plenum ; aucun au-dessus (l'arceau y est lisse sur la video)
        M = radial(E_FIXATION, th); R_ = _arc(th)[2]; k = (R_ - R_TUBE + .16 - 10.08) / 1.72; z = lambda u: 10.08 + (u - 10.08) * k; a = "acier_usine"
        s_ = s_ + bloc(rect(2.35, 2.35, .35), 9.63, 9.78, .03, a).T(M) + revolution([(9.74, 1.02), (10.02, 1.02), (10.08, .96), (10.08, .7)], 32, a).T(M) + aux(vis12(.17, "visserie", 12), [(x, y) for x in (-.90, .90) for y in (-.90, .90)], 9.78).T(M)
        s_ = s_ + revolution([(10.06, .92), (10.06 + .05 * k, 1.12), (10.06 + .14 * k, 1.20), (z(10.32), 1.20), (z(10.41), 1.13), (z(10.50), 1.20), (z(10.68), 1.20), (z(10.77), 1.12), (z(10.81), .92)], 32, "gaine_noire", seuil=70).T(M) + revolution([(z(10.79), .7), (z(10.79), .98), (z(10.82), 1.02), (z(11.02), 1.02), (z(11.12), .9), (z(11.80), .84)], 32, a, seuil=30).T(M)
        s_ = s_ + (ecrou(.38, tige_=.15, n=18) + revolution([(-.16, .62), (0, .62)], 24, a)).T(radial(S_ARCEAU + .19, th, R_ + R_TUBE + .02))
    return p, s_


# ================================================================== rubans, liens, colliers
def avance(s):
    """Station d'un ruban ou d'un lien du bras superieur : lue sur la video avec l'ancien axe du bras ; le vrai bras passe 0,94 in plus pres du moteur a l'arriere, la meme ligne de visee le coupe donc plus en avant (0,75 in au dernier ruban) [V]."""
    return s - .75 * (s - S_ARCEAU) / 30.2


def lien(p, d, r, tete=(0, 1, 0), avec=None, l=.19, ep=.045, fin="nylon_bleu", queue=.30):
    """Lien de serrage en nylon : boucle plate autour d'un tube (et d'une tresse, avec = (centre, rayon)), tete carree ou passe la bande, queue coupee qui depasse."""
    n = 26; M = repere(p, d, tete if avec is None else np.asarray(avec[0]) - p); cc = [(0, 0, r)]
    if avec is not None: w = np.asarray(avec[0]) - p; w = w - (w @ M[:3, 2]) * M[:3, 2]; cc.append((float(np.linalg.norm(w)), 0, avec[1]))
    a, b = (enveloppe([(x, y, k + e) for x, y, k in cc], n) for e in (ep, .004)); P = np.array(a); k = len(P); h = l / 2; t = norme(np.asarray(tete, float) - (np.asarray(tete, float) @ M[:3, 2]) * M[:3, 2]); t2 = np.array([t @ M[:3, 0], t @ M[:3, 1]]); i = int(np.argmax(P @ t2)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]
    B = np.array([b[int(np.argmin([math.hypot(x - u, y - v) for u, v in b]))] for x, y in a]); X = np.concatenate([np.c_[B, np.full(k, -h)], np.c_[P, np.full(k, -h + .012)], np.c_[P, np.full(k, h - .012)], np.c_[B, np.full(k, h)]]); F, UV = [], []
    for c_ in range(3):
        for j in range(k): j2 = (j + 1) % k; F.append((c_ * k + j, c_ * k + j2, (c_ + 1) * k + j2, (c_ + 1) * k + j)); v0, v1 = ((0, ep), (ep, ep + l), (ep + l, 2 * ep + l))[c_]; UV.append([(L[j], v0), (L[j + 1], v0), (L[j + 1], v1), (L[j], v1)])
    q = garde_sens(Piece().ajoute(X, F, UV, fin)); m = P[i]; T2 = norme(np.array([-t2[1], t2[0], 0]))[:2]; Mt = np.eye(4); Mt[:3, 0], Mt[:3, 1], Mt[:3, 2], Mt[:3, 3] = (*T2, 0), (0, 0, 1), (*t2, 0), (*(m - t2 * (ep + .012)), 0)      # repere de la tete : x le long de la bande, y en travers, z vers l'exterieur
    q = q + (bloc(rect(.27, l + .10, .035, pas=45), 0, .185, .03, fin) + bloc(rect(.17, l * .62, 0), .183, .187, 0, "gaine_noire")).T(Mt)
    if queue: q = q + bloc([(-.02, -l * .44), (queue, -l * .44), (queue + .05, -l * .20), (queue + .05, l * .20), (queue, l * .44), (-.02, l * .44)], .075, .075 + ep, 0, fin).T(Mt @ tra(.12, 0, 0) @ rot("Y", -9))
    return q.T(M)


def _ruban(X, s, l, r=R_BRAS, n=32, e=.014, fin="ruban_brun", ang=None):
    """Ruban brun enroule sur un bras : bords nets et minces, dernier tour qui finit sur une ligne en travers (ang : angle de cette ligne)."""
    (q, t), (p_, _) = _au(X, s - l / 2), _au(X, s + l / 2); l = float(np.linalg.norm(p_ - q)); M = repere(q, t); p = garde_sens(revolution([(0, r - .004), (0, r + e * .6), (.010, r + e), (l - .010, r + e), (l, r + e * .6), (l, r - .004)], n, fin, seuil=80)).T(M)
    if ang is not None:                                                                                                       # derniere epaisseur : un quart de tour, a peine plus haut
        A = [math.radians(ang + k) for k in np.linspace(0, 101.25, 10)]; h = lambda k: r + e + (.011 if k < len(A) - 1 else -.004); b = [(h(i) * math.cos(a), h(i) * math.sin(a)) for i, a in enumerate(A)]; d = [((r + e - .006) * math.cos(a), (r + e - .006) * math.sin(a)) for a in A][::-1]
        p = p + extrusion(b + d, .022, l - .022, [], fin).T(M)
    return p


def rubans_bati():
    """Rubans PTFE bruns, liens bleus et colliers coussines noirs poses sur les bras ; la ligne inox que porte le bras inferieur gauche (a droite, rien : aucune ligne n'y est connue)."""
    p = Piece(); TV = souple(_tresse_bras(), .5); rb = R_BRAS + .016
    for c in (1, -1):
        T = _struts(c); H, B = T["haut"], T["bas"]
        # [V] stations lues avec des anneaux en trois dimensions sur 865, 872, 877 et 906 (0,2 in), corrigees pour le nouvel axe du bras
        for s, l, a in ((45.36, .42, None), (48.70, .72, 200), (50.92, .74, None), (53.93, .66, 150), (57.62, .72, None), (61.62, .66, 215), (65.45, 1.1, 150)):
            p = p + _ruban(H, avance(s), l, ang=a)
        for s, tete, b in ((40.7, (c * .3, 1, .2), 1), (45.05, (c * .4, 1, 0), 1), (47.85, (c * .8, .6, 0), 1), (50.95, (c * .2, .95, 0), 1), (53.35, (c * .7, .7, 0), 1), (57.5, (c * .5, .85, 0), 1), (61.15, (c * .75, .65, 0), 1), (64.55, (c * .95, .10, 0), 1)):
            q, t = _au(H, avance(s)); a = (_coupe_axe(TV, q, t), R_TRESSE + .012) if c > 0 and b else None; p = p + lien(q, t, rb, tete, a, queue=0 if s > 64 else .30)      # a gauche, le meme lien serre le bras et la grosse tresse [V]
        if c > 0:                                                                                                             # [V] collier a patte et manchon de caoutchouc noir, entre les deux premiers liens (872, 880)
            q, t = _au(H, avance(43.02)); p = p + collier(q, t, R_BRAS, (-.15, -1, .1), "gaine_noire", l=.62, lp=.46, ep=.11)
            q, t = _au(H, avance(43.76)); p = p + garde_sens(revolution([(0, .62), (0, .79), (.05, .84), (.30, .86), (.44, .85), (.48, .80), (.56, .80), (.60, .85), (.80, .86), (1.03, .84), (1.09, .78), (1.09, .62)], 28, "gaine_noire", seuil=40).T(repere(q, t)))
        for s, l in ((51.35, .55), (52.35, .95)):
            p = p + _ruban(B, s, l, ang=160 if l > .6 else None)
        q, t = _au(B, 43.4); p = p + lien(q, t, rb, (c * .7, .5, 0)) + _ruban(B, 43.5, .7)
        q, t = _au(B, 45.9); p = p + collier(q, t, R_BRAS, (-c * .5, .8, 0), "gaine_noire", l=.80, lp=.5, ep=.15)
        for th in ((68.0, 88.0, 38.9) if c > 0 else (112.0, 141.1)):                                                          # liens de l'arceau
            q, t, _ = _arc(th); p = p + garde_sens(revolution([(-.42, R_TUBE - .004), (-.42, R_TUBE + .014), (.42, R_TUBE + .014), (.42, R_TUBE - .004)], 32, "ruban_brun").T(repere(q, t))) + lien(q, t, R_TUBE + .016, (.2 if th == 38.9 else 0, .2, 1), (_coupe_axe(TV, q, t), R_TRESSE + .012))
        if c < 0: continue
        L = [(16.15, 4.75, 55.2), (16.50, 5.42, 56.7), (17.30, 6.42, 58.4), (17.85, 7.10, 59.95), (18.16, 7.90, 61.26), (18.46, 8.42, 62.4), (18.32, 8.62, 63.4), (17.90, 8.70, 64.7), (17.36, 9.0, 66.3), (17.2, 9.3, 68.3), (17.2, 9.3, 70.9)]
        LI = souple([V(*q) for q in L], .5)                                                                                    # [V] ligne inox : 865, 873, 877 (2 pixels) ; son depart, cache derriere le premier collier, est deduit
        for s, b in ((56.6, (17.01, 5.77, 56.53)), (61.4, (18.56, 7.72, 60.94))):                                              # colliers noirs, feuillard inox au milieu ; [V] boulons de leurs oreilles, qui tiennent la ligne inox
            q, t = _au(B, s); r = R_BRAS; b = V(c * b[0], b[1], b[2]); w = b - q; w = w - (w @ t) * t; k = float(np.linalg.norm(w)); M = repere(q, t, w); f_ = repere(b, M[:3, 1] * c, w)
            p = p + garde_sens(revolution([(-.44, r * .98), (-.44, r + .13), (-.38, r + .19), (-.10, r + .19), (-.08, r + .11), (.08, r + .11), (.10, r + .19), (.38, r + .19), (.44, r + .13), (.44, r * .98)], 32, "gaine_noire", seuil=30).T(M)) + garde_sens(revolution([(-.075, r + .10), (-.075, r + .14), (.075, r + .14), (.075, r + .10)], 32, "inox").T(M))
            p = p + (boite((r + .10, k + .19), (-.10, -.03), (-.17, .17), "inox", .02) + boite((r + .10, k + .19), (.03, .10), (-.17, .17), "inox", .02)).T(M) + (revolution([(.10, .27), (.15, .27), (.16, .24)], 20, "bronze") + ecrou(.25, .22, tige_=.26).T(tra(0, 0, .15)) + six_pans(.36, .15, fin="visserie", z0=-.27, deux_faces=True) + tige(-.2, .2, .11, 8, "visserie")).T(f_)
            g = _coupe_axe(LI, b, norme(LI[int(np.argmin(np.linalg.norm(LI - b, axis=1))) + 1] - LI[int(np.argmin(np.linalg.norm(LI - b, axis=1)))])); u = au_long(LI, max(.05, float(longueur(LI)[int(np.argmin(np.linalg.norm(LI - g, axis=1)))])))[1]
            p = p + tube(-.24, .24, .13, .27, 16, "gaine_noire", ch=.03).T(repere(g, u)) + bloc(enveloppe([(0, 0, .16), (float(np.linalg.norm(g - b)) * .62, 0, .20)], 12), -.215, -.155, .01, "inox").T(repere(b, M[:3, 1] * c, g - b))
        p = p + balaye(allege(LI, 6), .14, 12, "inox_tube") + (six_pans(.40, .5, fin="nickel", deux_faces=True) + revolution([(.45, .2), (.9, .2), (.95, .14)], 12, "nickel")).T(repere(V(*L[0]), V(*L[1]) - V(*L[0])))
    # le bout du crochet qui ressort sous le gros tube, son epingle et son cable sont des pieces de la barre (pieces_capot, tirant_porte)
    return p


