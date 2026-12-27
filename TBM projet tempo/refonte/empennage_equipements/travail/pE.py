def profondeur():
    """gouverne de profondeur gauche : nez rond, faces, logement du tab, corne et bord marginal."""
    k1 = np.array([0, .19, .39, .59, .79, 1.0]); k2 = np.array([0, .25, .5, .73, .89, 1]); at_ = {c: levre_tab(np.r_[3.4, X_PROF], c, .035 if c > 0 else .06) for c in (1, -1)}; xe = lambda a, c: np.interp(-np.asarray(a, float), *(([381.5, 382.1, 383, 386, 392, 396, 398, 400.2], [3.46, 3.37, 3.25, 2.87, 2.38, 2.08, 2.01, 1.95]) if c > 0 else ([381.5, 382.1, 383, 386, 399.3], [3.53, 3.47, 3.42, 3.35, 1.97])))      # emplanture en biais : flanc plat, puis un pan retourné vers le bas [M N2PD de derrière, des deux côtés]
    A = arc_nez(np.r_[3.4, X_PROF]); note(A, nor_arc_nez(np.r_[3.4, X_PROF])); t = A[0]; h = (t[:, 1] - t[-1, 1]) / (t[0, 1] - t[-1, 1]); t[:, 0] = xe(t[:, 2], 1) + (xe(t[:, 2], -1) - xe(t[:, 2], 1)) * np.clip(1 - h / h[J26], 0, 1); HA, HR, BA, BR = [], [], [], []; note(t, nor_arc_nez([3.4])[0]); bas = len(FP) - 1
    for i, x in enumerate(np.r_[3.4, X_PROF]):
        for c, V, W, t in ((1, HA, HR, A[i, 0]), (-1, BA, BR, A[i, -1])):
            at = float(at_[c][i]); af = float(bf_plan(x)); a = t[2] + (at - t[2]) * k1; b = at + (af - at) * k2; bi = i in (K0 + 0, K1 + 0)
            if i == 0: af = float(bf_plan(2.0)); b = at + (af - at) * k2; xa, xb = xe(a, c), xe(b, c); xa[0] = t[0]
            else: xa, xb = np.full(len(a), x), np.full(len(b), x)
            if bi: xb = x + BIAIS_TAB * (at - b); b = at + (float(bf_plan(xb[-1])) - at) * k2; xb = x + BIAIS_TAB * (at - b)
            p = np.stack([xa, y_plan(xa, a, c), a], 1); p[0] = t; V.append(p); w = np.stack([xb, y_plan(xb, b, c), b], 1); w[0] = p[-1]; W.append(w)
    # corne : rangs du plan de la nervure au bord marginal
    w = HAUT_S; xw = lambda g, a: x_rond(a, g); xd = lambda g: X_CORNE + (x_rond(-363.2, g) - X_CORNE) * (98.1 - X_CORNE) / (98.15 - X_CORNE); dp = 1.6; CF, CH, CB, DH, DB, NF = [], [], [], [], [], []; k0 = np.linspace(0, 1, 6)

    def nez(g, f):
        """nez de la corne : g, rang (voir x_rond) ; f, angle en degrés."""
        g, f = np.broadcast_arrays(np.asarray(g, float), np.asarray(f, float)); xf = xd(g); a0 = -361.5 - (2.1 - np.sqrt(np.maximum(0, 2.1 ** 2 - np.maximum(0, xf - 96.0) ** 2))) - dp; x = xw(g, a0); pu, pb = face_prof(x, a0, 1), face_prof(x, a0, -1); a = a0 + dp * cs(f); return np.stack([xw(g, a), .5 * (pu + pb) + .5 * (pu - pb) * sn(f), a], -1)
    for i, g in enumerate(w):
        xf = float(xd(g)); af = -361.5 - (2.1 - math.sqrt(max(0, 2.1 ** 2 - max(0, xf - 96.0) ** 2))); a0 = af - dp; ah = float(axe_prof(xf)); ab = float(bf_plan(xw(g, float(bf_plan(97)))))
        L = {}
        for c in (1, -1):
            u = (xf - X_CORNE) / (98.1 - X_CORNE); at = float(ligne_tab_prof(xf)) + (1 - u) * (at_[c][-1] - float(ligne_tab_prof(X_CORNE))) + u * (.5 * (at_[1][-1] + at_[-1][-1]) - float(ligne_tab_prof(X_CORNE))); a = a0 + (ah - a0) * k0; x = xw(g, a); p = np.stack([x, face_prof(x, a, c), a], 1); b = ah + (at - ah) * k1; x = xw(g, b); r = np.stack([x, face_prof(x, b, c), b], 1); d = at + (ab - at) * k2; x = xw(g, d); s = np.stack([x, face_prof(x, d, c), d], 1)
            if i == 0: j = -1 if c < 0 else 0; p[-1] = A[-1, j]; r[0] = A[-1, j]; r = (HA if c > 0 else BA)[-1]; s = (HR if c > 0 else BR)[-1]
            L[c] = (p, r, s)
        CH.append(L[1][0]); CB.append(L[-1][0]); DH.append((L[1][1], L[1][2])); DB.append((L[-1][1], L[-1][2])); pu, pb = L[1][0][0], L[-1][0][0]; ym = .5 * (pu[1] + pb[1]); hy = .5 * (pu[1] - pb[1]); e = np.array([(xw(g, a0 + dp * cs(f)) if i else X_CORNE, ym + hy * sn(f), a0 + dp * cs(f)) for f in FI]); e[0], e[-1] = pu, pb; CF.append(e)
        NF.append(nor_s(nez, np.full(len(FI), min(g, 1.985)), FI, .008, 2.0, np.stack([0 * FI, sn(FI), cs(FI)], -1)))
    HA, HR, BA, BR, CF, CH, CB = (np.array(z) for z in (HA, HR, BA, BR, CF, CH, CB)); n = len(FP); q = somme([nappe(z, EXT, ref=J0, V=z[:, J0, 0]) for z in (A[:KE + 1], A[KE + 2:KF + 1], A[KF + 1:])]) + somme([nappe(A[i:j, m:p], EXT, V=A[i:j, J0, 0]) for i, j, m, p in ((KE, KE + 3, 0, J70 + 1), (KE, KE + 2, J13, n), (KE + 1, KE + 3, J68, n))]) + poches(A, BA)
    Dc = lambda x, a: demi_plan(x, a) * rond_bout(x, a); ex = lambda M, D=None: note(M, nor_y2(M, None, D))
    for V, W, D, C in ((HA, HR, DH, CH), (BA, BR, DB, CB)):
        D0, D1 = np.array([d[0] for d in D[1:]]), np.array([d[1] for d in D[1:]]); ex(V[1:]); ex(W); ex(D0, Dc); ex(D1, Dc); ex(C, Dc); M = np.concatenate([V, D0]); q = q + somme([nappe(z, EXT, ref=0, U0=-z[:, 0, 2], V=z[..., 0]) for z in ((M,) if V is HA else (M[:KF + 1], M[KF:KF + 2, 1:], M[KF + 1:]))]); Q = np.concatenate([W, D1])
        for s in (slice(0, K0 + 1), slice(K1, len(Q))): q = q + nappe(Q[s], EXT, ref=0, U0=-Q[s][:, 0, 2], V=Q[s][..., 0])
        q = q + nappe(C, EXT, ref=len(k0) - 1, U0=-C[:, -1, 2], V=C[..., 0])
    zh, zb = np.concatenate([HR[:, -1], np.array([d[1][-1] for d in DH[1:]])]), np.concatenate([BR[:, -1], np.array([d[1][-1] for d in DB[1:]])])
    for s in (slice(0, K0 + 1), slice(K1, len(zh))): q = q + echelle(zh[s], zb[s], EXT)      # bord de fuite
    mf = len(FI) // 2; q = q + nappe(note(CF, np.array(NF)), EXT, ref=mf, V=CF[:, mf, 0])
    s = slice(K0, K1 + 1); x = np.r_[3.4, X_PROF][s]; Y, Z = centre_tab(x); f = [np.degrees(np.arctan2(V[s, -1, 1] - Y, V[s, -1, 2] - Z)) for V in (HA, BA)]; r = [np.hypot(V[s, -1, 1] - Y, V[s, -1, 2] - Z) for V in (HA, BA)]; k = np.array([0, .133, .267, .4, .533, .667, .8, .9, 1])[None]; f = f[0][:, None] + (f[1] - f[0])[:, None] * k; r = r[0][:, None] + (r[1] - r[0])[:, None] * k
    A2 = np.stack([np.broadcast_to(x[:, None], f.shape), Y[:, None] + r * sn(f), Z[:, None] + r * cs(f)], -1); A2[:, 0] = HA[s, -1]; A2[:, -1] = BA[s, -1]; q = q + nappe(A2, NOIR, ref=4, V=x)      # logement du tab : creux concentrique, joues
    for i, j in ((K0, 0), (K1, -1)): q = q + bouche(np.vstack([HR[i], BR[i][::-1], A2[j][1:-1][::-1]]), EXT)
    q = q + bouche(np.vstack([CF[0], CB[0][1:-1], A[-1][::-1], CH[0][1:-1][::-1]]), EXT)      # nervure de la corne
    B = np.vstack([A[0][-1:], BA[0][1:], BR[0][1:]]); K = B.copy(); K[:, 0] = xe(B[:, 2], 1); K[:, 1] += .26 * (y_plan(K[:, 0], B[:, 2], 1) - B[:, 1]); K[-1] = B[-1]      # bout d'emplanture : le pli, au quart de la hauteur [M]
    q = q + bouche(np.vstack([A[0][:J26 + 1], K, HR[0][1:][::-1], HA[0][1:][::-1]]), EXT) + echelle(K, B, EXT) + nappe(np.stack([np.tile(K[0], (n - J26, 1)), A[0][J26:]]), EXT)
    return q
def poches(A, BA):
    """dans le nez de la profondeur : encoche noire de la charnière du milieu, du dessus au bas du nez, avec les deux pattes de la gouverne et leurs écrous ; à côté, fermé dessous, le passage du câble du tab ; fente étroite de la charnière extérieure, ouverte dessous jusque derrière l'axe."""
    q = Piece(); e = lambda i, w: np.array([(A[i][0, 0], (A[i][0, 1] if h else .5 * (A[i][0, 1] + A[i][-1, 1])) + v, A[i][0, 2] + u) for u, h, v in w]); o = lambda i, j: A[i][j:j + 1]      # profil : (devant l'axe, hauteur comptée du dessus ou du centre)
    I = (KE, KE + 1, KE + 2); W = [np.vstack([o(i, J70), e(i, [(.87, 1, -.17), (-.10, 1, -.30), (-.62, 1, -.70), (-.62, 0, -.50)])]) for i in I]; P = [np.vstack([w[-1:], o(i, J13) - [0, .10, .10], o(i, J13)]) for i, w in zip(I, W)]; L = [np.vstack([w[-1:], e(i, [(-.62, 0, -.75), (-.25, 0, -1.10)]), o(i, J68) + [0, .07, -.02], o(i, J68)]) for i, w in zip(I, W)]      # fond, plancher du passage, bas de l'encoche
    q = q + nappe(np.array(W), NOIR) + nappe(np.array(P[:2]), NOIR) + nappe(np.array(L[1:]), NOIR) + bouche(np.vstack([A[I[0]][J70:J13 + 1], P[0][1:2], W[0][1:][::-1]]), NOIR) + bouche(np.vstack([A[I[1]][J13:J68 + 1], L[1][:-1][::-1], P[1][1:2]]), NOIR) + bouche(np.vstack([A[I[2]][J70:J68 + 1], L[2][1:-1][::-1], W[2][1:][::-1]]), NOIR); L = []
    for i in (KF, KF + 1): a = A[i]; b = BA[i, 1]; p = np.vstack([a[:1], e(i, [(-.02, 1, -.07), (-.70, 1, -.30), (-1.20, 1, -.80), (-1.40, 0, -.45)]), [b + [0, .07, .02], b]]); L.append(p); q = q + bouche(np.vstack([a, p[1:][::-1]]), NOIR)
    q = q + nappe(np.array(L), NOIR)
    p = T.arrondi([(-.70, -.62), (.34, -.34), (.34, .34), (-.70, .62)], [0, .33, .33, 0], .14); return q + somme([plaque(p, s - .09, s + .09, lambda u, v, w: np.stack([u, v, w], -1), "acier_phosphate", r=.03, n=1) + tige(*sorted((s + .08 * np.sign(s), s + .21 * np.sign(s))), .16, 6, "visserie") for s in (-.57, .57)]).T(rep_axe(X_CHM))
def tab_profondeur():
    """tab de profondeur : nez rond autour de son axe, à mi-épaisseur."""
    x = lie(XT0 + .10, 26, 40, 53, XT1 - .10); y, a = centre_tab(x); r = demi_plan(x, a) * .985; f = np.linspace(98, -98, 27)[None]; N = np.stack([np.broadcast_to(x[:, None], (len(x), 27)), y[:, None] + r[:, None] * sn(f), a[:, None] + r[:, None] * cs(f)], -1); note(N, np.stack([0 * N[..., 0], np.broadcast_to(sn(f), N.shape[:2]), np.broadcast_to(cs(f), N.shape[:2])], -1)); q = nappe(N, EXT, ref=13, V=x); k = np.array([0, .22, .43, .62, .79, .91, 1]); C = []
    for c, t in ((1, N[:, 0]), (-1, N[:, -1])):
        g = lambda b: x[:, None] + BIAIS_TAB * (t[:, 2:3] - b); b = t[:, 2:3] + (bf_plan(x)[:, None] - t[:, 2:3]) * k; b = t[:, 2:3] + (bf_plan(g(b)[:, -1:]) - t[:, 2:3]) * k; P = np.stack([g(b), y_plan(g(b), b, c, True), b], -1); P[:, 0] = t; C.append(P); s = lambda dx, da: np.stack([g(b) + dx, y_plan(g(b) + dx, b + da, c, True), b + da], -1); m = c * np.cross(s(0, .02) - s(0, -.02), s(.05, 0) - s(-.05, 0)); note(P, m * np.sign(m[..., 1:2]) * c); q = q + nappe(P, EXT, ref=0, U0=-P[:, 0, 2], V=x)
    q = q + echelle(C[0][:, -1], C[1][:, -1], EXT)
    for i in (0, -1): q = q + bouche(np.vstack([N[i], C[1][i][1:], C[0][i][1:][::-1]]), EXT)
    return q
def boudin(P, fin="degivreur", h=.06, b=.03, e=.05, retour=0, N=None):
    """boudin collé en U autour d'un bord d'attaque : grille (rangs le long du bord, colonnes d'une lèvre à l'autre) -> solide à bords arrondis, base noyée ; retour : la bande qui le ferme rentre d'autant dans le nez ; N : normales exactes."""
    N = normales(P) if N is None else N; I = P.copy(); u = lambda v: v / np.linalg.norm(v, axis=-1)[..., None]; n, m = P.shape[:2]
    for d, s in ((0, 1), (-1, -2)): I[d] += e * u(P[s] - P[d]); I[:, d] += e * u(P[:, s] - P[:, d])
    H = [P - b * N, P + .5 * h * N, I + h * N]; note(H[2], N); i, j = np.meshgrid(np.arange(n + 4), np.arange(m + 4), indexing="ij"); k = np.minimum(np.minimum(np.minimum(i, n + 3 - i), np.minimum(j, m + 3 - j)), 2); G = np.array(H)[k, np.clip(i - 2, 0, n - 1), np.clip(j - 2, 0, m - 1)]
    if retour: f = lambda i, j: (G[:, i] + retour * u(P[:, j] - P[:, i])[np.clip(np.arange(n + 4) - 2, 0, n - 1)] - .06 * N[np.clip(np.arange(n + 4) - 2, 0, n - 1), i])[:, None]; G = np.concatenate([f(0, 1), G, f(-1, -2)], 1)
    return nappe(G, fin, ref=G.shape[1] // 2) + echelle(G[:, 0], G[:, -1], fin) + bouche(G[0], fin) + bouche(G[-1], fin)
# @apres boudin
def tour_nez(L):
    """rangs du nez de la dérive, points (y, a) du bord d'attaque vers l'arrière -> grille de droite à gauche, et ses normales."""
    G = []
    for s in L: x = x_derive(s[:, 0], s[:, 1]); x[0] = 0; h = np.c_[x, s]; G.append(np.vstack([(h * MIR)[::-1], h[1:]]))
    G = np.array(G); return G, nor_x2(G, x_derive)
def boudin_derive():
    """boudin de la dérive : noir et uni ; à ses deux bouts, une pièce de collage plus brillante enroulée autour du nez, jusqu'à la couture des chambres, et à gauche le bossage du raccord d'air [M N14NX]."""
    p, q = (lambda r: np.array([BOUD_BAS[0] + r * (BOUD_HAUT[0] - BOUD_BAS[0]), 0])), (lambda r: np.array([BOUD_BAS[1] + r * (BOUD_HAUT[1] - BOUD_BAS[1]), 0]))
    def rang(r, t): yl, yk = p(r)[0], q(r)[0]; a = np.array([yl, float(ba_derive(yl))]); return a + np.asarray(t)[:, None] * (np.array([yk, float(BOUDIN_AR(yk))]) - a)
    t = serre(lambda t: (lambda s: np.c_[x_derive(s[:, 0], s[:, 1]) * (t > 0), s])(rang(.5, t)), 5.7, 1.0); L = [rang(r, t) for r in (0, .035, .12, .23, .34, .45, .56, .67, .78, .89, .96, 1.0)]; b = BOUT_BAS[::-1]; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]; g /= g[-1]; L[0] = np.stack([np.interp(t, g, b[:, 0]), np.interp(t, g, b[:, 1])], 1); G, N = tour_nez(L); z = boudin(G, N=N)
    u, v = np.array([1, -1.0626]) / math.hypot(1, 1.0626), np.array([-1.0626, -1]) / math.hypot(1, 1.0626)      # le long du bord d'attaque ; d'équerre, vers l'arrière
    for y0, l in ((48.45, 1.85), (93.3, 1.85)): o = np.array([y0, float(ba_derive(y0))]); s = 2.85 * serre(lambda t: (lambda s: np.c_[x_derive(s[:, 0], s[:, 1]) * (t > 0), s])(o + 2.85 * np.asarray(t)[:, None] * v), 6.5, 1.1); G, N = tour_nez([o + w * u + s[:, None] * v for w in (0, l)]); z = z + boudin(G + .06 * N, "noir_brillant", h=.012, b=.015, e=.02, N=N)
    y, a = 51.8, -315.65; return z + revolution([(-.03, .47), (.02, .46), (.075, .33), (.10, .23), (.095, .16), (.06, .13), (.06, 0)], 18, "degivreur", seuil=60, fins=["degivreur"] * 4 + ["caoutchouc_noir", "gris_boitier"]).T(repere(sur_derive(y, a, .06), nor_derive(y, a), (0, 0, 1)))
def grille_boudin(xi, xe, k):
    """grille du boudin du plan : xi(t dessous, t dessus) abscisse du bout intérieur par colonne, xe du bout extérieur, k place des rangs entre les deux."""
    tb, th = T_BAS[::-1], T_HAUT[1:]; c = np.r_[-np.ones(len(tb)), np.ones(len(th))]; t = np.r_[tb, th]; k = np.asarray(k, float)[:, None]; x = xi(tb, th)[None] * (1 - k) + xe * k; a = ba_plan(x) - np.where(c > 0, corde_haut(x), corde_boudin(x)) * t; y = np.where(c > 0, y_plan(x, a, 1), y_plan(x, a, -1)); j = len(tb) - 1; y[:, j] = yba_plan(x[:, j]); return np.stack([x, y, a], -1)
# @avant grille_boudin
T_BAS, T_HAUT = serre(_profil(60.0, -1, float(corde_boudin(60.0))), 5.5, .55), serre(_profil(60.0, 1, float(corde_haut(60.0))), 5.5, .55)      # colonnes du boudin du plan, du bord d'attaque à son bord arrière
def bout_boudin(tb, th):
    """abscisse du bout intérieur du boudin, par colonne : dessous, il longe la lèvre du congé, tout près du fuselage [M N14NX, F-HAHF, N961PG, N960DH]."""
    d = corde_boudin(8.5) * tb; return np.r_[crete(d, -1)[0] + W_LEVRE(d) - .05, X_IN(th)]
def boudin_plan(): G = grille_boudin(bout_boudin, X_BAG, [0, .06, .15, .26, .38, .50, .62, .73, .84, .9236, .9407, 1]); return boudin(G, retour=.35, N=nor_y2(G))
def boudin_corne():
    """petit boudin de la corne de profondeur : 4,5 in de corde dessus [M 960 vu de dessus, des deux côtés, guide Daher p. 6], 5,8 dessous [M N14NX, N961PG, F-HAHF, N960DH]."""
    x = lie(X_CORNE + .03, 92, 94, 95.93)[:, None]; a0 = -361.5 - 1.6; pu, pb = face_prof(x, a0, 1), face_prof(x, a0, -1); f = FI; au, ab = a0 - np.array([2.9, 1.9, .95]), a0 - np.array([1.4, 2.8, 4.2]); y = np.concatenate([face_prof(x, au, 1), .5 * (pu + pb) + .5 * (pu - pb) * sn(f), face_prof(x, ab, -1)], 1); a = np.broadcast_to(np.r_[au, a0 + 1.6 * cs(f), ab], y.shape); G = np.stack([np.broadcast_to(x, y.shape), y, a], -1)
    h = .5 * (pu - pb); n = np.stack([0 * a, np.concatenate([np.ones((4, 3)), 1.6 * np.broadcast_to(sn(f), (4, len(f))), -np.ones((4, 3))], 1), np.concatenate([np.zeros((4, 3)), h * cs(f), np.zeros((4, 3))], 1)], -1); m = nor_y2(G, None, lambda x, a: demi_plan(x, a) * rond_bout(x, a)); n[:, :3], n[:, -3:] = m[:, :3], m[:, -3:]; n[..., 0] = -.108 * n[..., 1]; return boudin(G, N=unit(n))
