FI = np.linspace(90, -90, 29)                                                       # nez de la corne
FD = (lambda f: np.r_[f, 0, -f[::-1]])(np.r_[90, 83.5, 77, np.linspace(76.5, 0, 13)[:-1]])      # FD : nez de la direction, où la tôle du flanc recouvre celle du nez (marche de .035 à 77°) [M N14NX] ; 6,4° d'une facette à l'autre
# @apres anneau_dir
x_lisse = lambda y, a: np.hypot(KX * (lambda c, l: c * _E63N(np.clip((l - a) / c, 0, 1)))(ba_derive(y) - bf_derive(y), ba_derive(y)), .09 * np.clip((ba_derive(y) - a) / (ba_derive(y) - bf_derive(y)), 0, 1))      # flanc de la direction sans la marche de son bord de fuite : pour les normales
# @apres anneau_dir
def nor_nez_dir(P, FI=FD):
    """normales du nez rond de la direction, autour de son axe penché."""
    P = np.asarray(P, float); y = P[..., 1]; g = np.sign(FI) * np.radians(np.abs(FI) + np.abs(FI) / 90 * nez_dir(y)[1]); S_ = lambda y, g: (lambda r: np.stack([r * np.sin(g), y, axe_dir(y) + OBL * r * np.cos(g)], -1))(nez_dir(y)[0]); return nor_s(S_, y, g, .1, .01, np.stack([np.sin(g), 0 * g, np.cos(g)], -1))
def direction():
    """gouverne de direction : nez rond, flancs, corne devant l'axe, logement du tab, dessous creux."""
    fr = [rang_dir(*r) for r in RANGS_DIR] + [Y_CORNE]; N = [anneau_dir(f) for f in fr[:-1]] + [anneau_dir(fr[-1], FI)]; nr = len(fr); fond = lambda y: float(np.interp(y, [55, 92.9], [.08, .19])); k2 = np.array([.25, .5, .73, .89, 1]); mi, mf = len(FD) // 2, len(FI) // 2      # fond : distance du fond des encoches derrière le nez [M N14NX]
    def flanc_(fy, a0, a1, k, X=x_derive):
        a = a0 + (a1 - a0) * k; y = fy(a); return np.stack([X(y, a), y, a], -1)
    AV, AR = [], []
    for i, f in enumerate(fr):
        t = N[i][0]; at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); c = fond(t[1]); c += (N[0][0][2] + 343.3 - c) * max(0, 1 - i / 5); k1 = np.r_[c / (t[2] - float(at)), np.linspace(0, 1, 6)[1:]]      # tout en bas, un sommet au coin vif du bord, a -343.3 [M N14NX]
        AV.append(np.vstack([t, flanc_(f, t[2], float(at), k1)])); AR.append(np.vstack([AV[-1][-1:], flanc_(f, float(at), float(af), k2)]))
    # rangs de la corne, du dessous au sommet
    h = HAUT_S; hc = [(lambda g: (lambda a: y_rond(a, g)))(g) for g in h]; CA, CF, CH, CT, NF = [], [], [], [], []; k0 = np.linspace(0, 1, 6)

    def bout(g, f):
        """nez arrondi de la corne : g, rang (voir y_rond) ; f, angle en degrés."""
        g, f = np.broadcast_arrays(np.asarray(g, float), np.asarray(f, float)); fy = lambda a: y_rond(a, g); ac = np.full(g.shape, -374.0)
        for _ in range(14): ac = A_CORNE(fy(ac))
        d = .95 * x_haut(fy(ac - 1.2), ac - 1.2) + .05; a = ac - d + d * cs(f); return np.stack([x_haut(fy(ac - d), ac - d) * sn(f), fy(a), a], -1)
    for i, f in enumerate(hc):
        ac, _ = fixe(A_CORNE, f); ac = float(ac); d = .95 * float(x_haut(f(ac - 1.2), ac - 1.2)) + .05; th = N[-1][0][2] if i == 0 else None
        if i: r_, w_ = nez_dir(float(f(np.array(-386.0)))); th = float(axe_dir(f(np.array(-386.0))) - OBL * r_ * sn(w_))
        at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); s = flanc_(f, ac - d, th, k0, x_haut); CH.append(s); b = s[0]; e = np.array([(b[0] * sn(g), f(ac - d + d * cs(g)), ac - d + d * cs(g)) for g in FI]); e[0] = b; e[-1] = b * MIR; CF.append(e)
        k1 = np.r_[fond(95) / (th - float(at)), np.linspace(0, 1, 6)[1:]]; CA.append(np.vstack([s[-1:], flanc_(f, th, float(at), k1, x_haut)])); CT.append(np.vstack([CA[-1][-1:], flanc_(f, float(at), float(af), k2, x_haut)]))
        z = np.full(len(FI), min(h[i], 1.985)); NF.append(nor_s(bout, z, FI, .008, 2.0, np.stack([sn(FI), 0 * FI, cs(FI)], -1)))
    CA[0], CT[0] = AV[-1], AR[-1]; CH[0][-1] = AV[-1][0]
    AV, AR, CA, CF, CH, CT = (np.array(z) for z in (AV, AR, CA, CF, CH, CT)); e = K_ENC + 1; h = nr - 1; q = somme([nappe(note(z, nor_nez_dir(z)), EXT, ref=mi, V=z[:, 0, 1]) for z in (np.array(N[:e]), np.array(N[e:h]))])      # h : dessous de la corne ; le nez s'arrête avant, encoche du haut
    M = np.concatenate([AV, CA[1:]])
    for m in (M[:e], M[e:h], M[e - 1:e + 1, 1:], M[h - 1:h + 1, 1:]): q = q + flancs(m, x_lisse, ref=0, U0=-m[:, 0, 2], V=m[:, :, 1])
    q = q + flancs(M[h:], x_haut, ref=0, U0=-M[h:, 0, 2], V=M[h:, :, 1])
    for i in (e - 1, e, h - 1, h): q = q + bouche(np.vstack([AV[i][1:2], N[i], AV[i][1:2] * MIR]), NOIR)      # encoches de charnière : joues et fond
    for i in (e, h): q = q + echelle(AV[i - 1:i + 1, 1], AV[i - 1:i + 1, 1] * MIR, NOIR)
    c, z = AV[h, 1], AV[h - 1, 1]; y, a = np.array([Y_CORNE(-385.0) + .01, 94.86, 94.71, 94.55, 94.41, c[1] + .01]), np.array([-385.02, -385.24, -385.47, -385.72, 0, c[2] - .01]); a[4] = c[2] + (z[2] - c[2]) * (c[1] - 94.41) / (c[1] - z[1]) - .01      # coin du haut de l'encoche de la corne : coupé en biais, un peu rond [M N14NX]
    G = np.stack([x_haut(y, a) - [.003, 0, 0, 0, .003, .003], y, a], 1); q = q + echelle(G[:5], G[:5] * MIR, NOIR) + echelle(G[[4, 5, 0]], G[[4, 5, 0]] * MIR, NOIR) + bouche(G, EXT) + bouche(G * MIR, EXT)
    M2, C2 = AR[K_TAB:], CT; q = q + flancs(M2, x_lisse, ref=0, U0=-M2[:, 0, 2], V=M2[:, :, 1]) + flancs(C2, x_haut, ref=0, U0=-C2[:, 0, 2], V=C2[:, :, 1])      # flancs, avant et arrière de la ligne du tab
    q = q + flancs(CH, x_haut, ref=5, U0=-CH[:, -1, 2], V=CH[:, :, 1]) + nappe(note(CF, np.array(NF)), EXT, ref=mf, V=CF[:, mf, 1]); z = np.concatenate([M2[:, -1], C2[1:, -1]]); q = q + echelle(z, z * MIR, EXT)      # corne, bord de fuite
    q = q + bouche(np.vstack([CF[0], (CH[0] * MIR)[1:-1], N[-1][::-1], CH[0][1:-1][::-1]]), EXT)      # dessous de la corne
    w = AR[K_TAB]; q = q + echelle(w, w * MIR, EXT); v = AV[:K_TAB + 1, -1]; q = q + echelle(v, v * MIR, NOIR)      # logement du tab
    # dessous : bord de tôle, puis creux noir
    o = np.vstack([N[0], AV[0, 1:] * MIR, AV[0, 1:][::-1]]); i = o.copy(); i[:, 0] = np.sign(o[:, 0]) * np.maximum(np.abs(o[:, 0]) - .07, 0); i[:, 2] = np.clip(o[:, 2], AV[0, -1, 2] + .07, N[0][mi, 2] - .08); i[:, 1] = Y_BAS_DIR(i[:, 2]); u = i.copy(); u[:, 1] += .8; u[:, 0] *= .97; u[:, 2] -= .33 + .27 * (i[:, 2] - i[:, 2].min()) / np.ptp(i[:, 2])      # le creux suit le dévers du nez
    cl = lambda Z: np.vstack([Z, Z[:1]]); q = q + nappe(np.stack([cl(o), cl(i)]), EXT) + nappe(np.stack([cl(i), cl(u)]), NOIR) + bouche(u, NOIR); return q + ferrures_tab()
def tab_direction():
    """tab : face avant en biais, large rainure à gauche, charnière à piano au ras de la face droite."""
    R = [r for r in RANGS_DIR[:K_TAB] if len(r) == 2] + [(1, 55.68)]; Lg, Ld = [], []; k = np.linspace(0, 1, 7)
    for w, Y in R:
        f = rang_dir(w, Y); at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); L = []
        for j in (.33, .05): a = float(at) - j + (float(af) - float(at) + j) * k; y = f(a); L.append(np.stack([x_derive(y, a), y, a], 1))
        Lg.append(L[0]); Ld.append(L[1] * MIR)
    Lg, Ld = np.array(Lg), np.array(Ld); note(Lg, nor_x2(Lg, x_lisse)); note(Ld, nor_x2(Ld, x_lisse)); q = nappe(Lg, EXT, ref=0, U0=-Lg[:, 0, 2], V=Lg[..., 1]) + nappe(Ld, EXT, ref=0, U0=-Ld[:, 0, 2], V=Ld[..., 1]) + echelle(Lg[:, 0], Ld[:, 0], EXT) + echelle(Lg[:, -1], Ld[:, -1], EXT) + echelle(Lg[0], Ld[0], EXT) + echelle(Lg[-1], Ld[-1], EXT); return q
# ------------------------------------------------------------------ plan : colonnes serrées par l'angle
# @avant arc_nez
FP = np.r_[90, 83.33, 76.67, 70, np.linspace(64.29, -51.43, 19), -57, -62.5, -68, -73.5, -79, -84.5, -90]      # nez de la profondeur, du dessus au dessous
# @avant arc_nez
J70, J0, J13, J26, J68 = 3, 14, 16, 18, 25                                          # colonnes qui bornent ses encoches : 70°, 0°, -13°, -26°, -68°
# @ote FN
def arc_nez(x, f=None):
    """nez de la profondeur autour de son axe, demi-ellipse du dessus (f = 90) au dessous (-90) par l'avant, pour chaque x."""
    x = np.atleast_1d(np.asarray(x, float)); f = np.broadcast_to((FP if f is None else np.asarray(f, float)), (len(x), len(FP))) if np.ndim(f) < 2 else f; ru, rb, wu, wb = (q[:, None] for q in rayon_nez(x)); g = f + np.where(f > 0, wu * f / 90, wb * f / 90); r = rb + (ru - rb) * (f + 90) / 180
    return np.stack([np.broadcast_to(x[:, None], g.shape), milieu_plan(x, axe_prof(x))[:, None] + r * sn(g), axe_prof(x)[:, None] + r * cs(g) + AV_NEZ * .5 * (ru + rb) * cs(f)], -1)
# @apres arc_nez
def nor_arc_nez(x):
    """normales du nez de la profondeur."""
    x = np.atleast_1d(np.asarray(x, float)); f = np.broadcast_to(FP, (len(x), len(FP))); d = lambda dx, df: arc_nez(x + dx, f + df); n = np.cross(d(.1, 0) - d(-.1, 0), d(0, .5) - d(0, -.5)); n /= np.linalg.norm(n, axis=-1)[..., None]; v = np.stack([0 * f, sn(f), cs(f)], -1); return np.where((n * v).sum(-1)[..., None] < 0, -n, n)
def nez_plan(x, fb=None, fh=None):
    """nez du plan à l'abscisse x, du dessous au dessus, par le bord d'attaque ; fb, fh : fractions de corde du dessous et du dessus ; au-delà du boudin, l'ogive s'arrondit mais garde un bout plat."""
    fb, fh = (F_BAS if fb is None else fb), (F_HAUT if fh is None else fh); s = min(x, 95.9); a = ba_plan(s) - C_BOUD * np.r_[fb[::-1], fh[1:]]; n = len(a); c = np.r_[-np.ones(len(fb)), np.ones(len(fh) - 1)]; y = np.where(c > 0, y_plan(s, a, 1), y_plan(s, a, -1)); y[len(fb) - 1] = yba_plan(s); P = np.stack([np.full(n, x), y, a], 1)
    if x > 95.9: u = min(1, (x - 95.9) / (X_SAU - 95.9)); e = max(0, 1 - u ** 2.4) ** (1 / 2.4); t = max(0, 1 - u ** 2.9) ** (1 / 2.9); ar = float(ba_plan(95.9)) - C_BOUD; m0 = float(milieu_plan(95.9, ar)); P[:, 1] = m0 + .1 * (x - 95.9) + (y - m0) * t; P[:, 2] = ar + (a - ar) * e
    return P
# @avant nez_plan
_profil = lambda x, c, k: (lambda t: np.stack([0 * t, np.where(t > 0, y_plan(x, ba_plan(x) - k * t, c), yba_plan(x)), -k * t], 1))
# @avant nez_plan
F_BAS, F_HAUT = serre(_profil(60.0, -1, C_BOUD), 5.6, .8), serre(_profil(60.0, 1, C_BOUD), 5.6, .8)      # fractions de C_BOUD, du bord d'attaque à l'arrière du nez : 5,6° au plus d'une facette à l'autre
X_PLAN = lie(2.0, 11.0, 24, 38, 52, 66, 78, X_CLOI)                               # peu de rangs : toutes les lois sont droites en envergure
def plan_fixe():
    """partie fixe : caisson aux deux tôles tendues, du boudin à la fente de la gouverne ; nez de tôle à l'emplanture et au bout, là où le boudin ne le couvre pas."""
    x = X_PLAN; m = len(x); lh, lb = levre_haut(x), levre_bas(x); r = .40; ah, ab = ba_plan(x) - corde_haut(x) + r, ba_plan(x) - corde_boudin(x) + r; kh, kb = (serre(lambda t: np.stack([0 * t, y_plan(45.0, a0 + (a1 - a0) * t, c), a0 + (a1 - a0) * t], 1), 3.6, 3.4, q=1.0) for a0, a1, c in ((float(np.interp(45, x, ah)), float(np.interp(45, x, lh)), 1), (float(np.interp(45, x, ab)), float(np.interp(45, x, lb)), -1)))
    def tole(a0, a1, k, c): xs = np.repeat(x[:, None], len(k), 1); xs[0] = 5.2 + (x[0] - 5.2) * k; a = a0[:, None] + (a1 - a0)[:, None] * k; a[0] = (ba_plan(xs[0]) - (corde_haut if c > 0 else corde_boudin)(xs[0]) + r) * (1 - k) + (levre_haut if c > 0 else levre_bas)(xs[0]) * k; P = np.stack([xs, y_plan(xs, a, c), a], -1); return note(P, nor_y2(P))      # le premier rang suit le flanc du fuselage, sous le congé
    H, B = tole(ah, lh, kh, 1), tole(ab, lb, kb, -1); q = nappe(H, EXT, ref=0, U0=-H[:, 0, 2], V=H[..., 0]) + nappe(B, EXT, ref=0, U0=-B[:, 0, 2], V=B[..., 0]) + echelle(H[:, 0], B[:, 0], NOIR)
    # fermeture arrière : les deux tôles débordent l'âme du longeron, celle du dessus jusque sur le nez de la gouverne [M N2PD]
    z = longeron(x); g = lambda a, c, d: np.stack([x, y_plan(x, a, c) - c * d, a], 1); C = np.stack([H[:, -1], g(lh + .01, 1, .06), g(z, 1, .09), g(z, -1, .09), B[:, -1] + [0, .06, .01], B[:, -1]], 1); q = q + nappe(C[:, :2], EXT) + nappe(C[:, 1:-1], "peinture_blanche", ref=2, V=x) + nappe(C[:, -2:], EXT)
    for i in (0, m - 1): q = q + bouche(np.vstack([H[i], C[i, 1:-1], B[i][::-1]]), EXT if i else NOIR)      # nervures : au pied, noyée dans le cône ; au bout
    # nez à l'emplanture, entre la lèvre du congé et le bout du boudin
    N = np.array([nez_plan(v, F_BAS * (corde_boudin(v) - r) / C_BOUD, F_HAUT * (corde_haut(v) - r) / C_BOUD) for v in (6.2, 11.003)]); note(N, nor_y2(N)); q = q + nappe(N, EXT, ref=len(F_BAS) - 1, V=np.array([6.2, 11.003])) + echelle(N[:, 0], N[:, -1], NOIR) + bouche(N[0], NOIR) + bouche(N[1], NOIR)
    # nez au bout, devant la corne : face arrière avec l'encoche d'où sort le tuyau de la corne [M N2PD de profil]
    xs = lie(X_CLOI, 93, 95.9, 95.9 + (X_SAU - 95.9) * sn(np.linspace(0, 90, 10)[1:-1]), X_SAU); t = np.array([nez_plan(v) for v in xs]); note(t[:3], nor_y2(t[:3])); q = q + nappe(t, EXT, ref=len(F_BAS) - 1, V=xs)
    x0, x1, y1, y2 = X_CLOI, 90.32, 29.36, 30.44; af = lambda x: float(ba_plan(x)) - C_BOUD; e = np.array([(x0, y1, af(x0)), (x0, y2, af(x0)), (x1, y2, af(x1)), (x1, y1, af(x1))]); f = e + [0, 0, .5]
    q = q + bouche(np.vstack([t[0], e[[1, 0]]]), EXT) + echelle(t[1:, 0], t[1:, -1], EXT) + bouche(np.vstack([t[0, 0], t[1, 0], t[1, -1], t[0, -1], e[[1, 2, 3, 0]]]), EXT) + echelle(np.vstack([e, e[:1]]), np.vstack([f, f[:1]]), NOIR) + bouche(f, NOIR)
    for x_, y in ((92.85, 30.32), (96.25, 31.74)): q = q + revolution([(-.05, 0), (-.05, .10), (.02, .09), (.02, 0)], 8, "noir_satin").T(repere((x_, y, af(min(x_, 95.9))), (0, 0, -1), (0, 1, 0)))
    return q + tube([(90.02, 29.90, -360.2), (89.97, 29.97, -360.8), (89.75, 30.12, -361.25), (89.55, 30.25, -361.9), (89.55, 30.34, -363.2), (89.55, 30.34, -364.6), (89.55, 30.26, -366.0), (89.55, 30.05, -367.4), (89.38, 29.85, -368.6)], .21, 8, "peinture_blanche", 1.38) + boite((89.60, 89.775), (29.99, 30.67), (-364.58, -364.25), "noir_satin", .03) + boite((89.65, 89.78), (29.0, 30.1), (-364.55, -364.28), "peinture_blanche", .02)      # à demi noyé dans la nervure : la corne balaie jusqu'à x 89,77
