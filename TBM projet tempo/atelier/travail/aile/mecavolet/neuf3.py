def plaque(C, z0, z1, trous=(), poches=(), bandes=(), fin=CREME, ch=.7, fin_bande="rail_nu", conge=2.4, fin_chant=None, vifs=False):
    """C : contour direct (mm). trous : (contour, finition, liste de finitions par segment ou None) ; sous 7,2 mm, ou si vifs (tole mince), un trou a le bord vif. poches : (contour, cote +1/-1, z du fond, [trous qu'elle contient]). bandes : (contour, numero du trou) : anneau nu autour d'une glissiere, sur les deux faces."""
    p = Piece(); haut, bas = [_dec(C, -ch)], [_dec(C, -ch)]; dans = {i: q for q in poches for i in q[3]}; anneaux = {i: B for B, i in bandes}; bords = {}
    p = p + _lac(C, z0 + ch, C, z1 - ch, 1, fin_chant or fin) + _lac(C, z1 - ch, haut[0], z1, 1, fin) + _lac(bas[0], z0, C, z0 + ch, 1, fin)
    for i, (H, f) in enumerate(trous):
        f = f or fin; q = dans.get(i); a = q[2] if q and q[1] < 0 else z0; b = q[2] if q and q[1] > 0 else z1; c = min(ch, .5); vif = vifs or max(x for x, _ in H) - min(x for x, _ in H) < 7.2; E = bords[i] = list(H) if vif else _dec(H, c)
        p = p + (_lac(H, a, H, b, -1, f) if vif else _lac(H, a + c, H, b - c, -1, f) + _lac(H, b - c, E, b, -1, f) + _lac(E, a, H, a + c, -1, f))
        for z, L, s in ((b, haut, 1), (a, bas, -1)):
            if q and q[1] == s: continue
            if i in anneaux: L.append(anneaux[i]); p = p + _face([anneaux[i], E], z, s, fin_bande, 60.0)
            else: L.append(E)
    for P, s, zf, idx in poches:
        E = _dec(P, .7); D = _dec(P, -conge); L = haut if s > 0 else bas; L.append(E); ze = z1 if s > 0 else z0; N = [(zf, D), (zf + s * conge * .8, P), (ze - s * .7, P), (ze, E)]
        for (za, A), (zb, B) in zip(N[:-1], N[1:]): p = p + (_lac(A, za, B, zb, -1, fin) if s > 0 else _lac(B, zb, A, za, -1, fin))
        p = p + _face([D] + [bords[i] for i in idx], zf, s, fin, 90.0)
    return p + _face(haut, z1, 1, fin) + _face(bas, z0, -1, fin)


def conforme(k, p, ecart=.3):
    """pose sur la peau d'intrados une piece dessinee a plat, x = s, y = t, z = vers le bas (mm) ; ecart : jeu sous la peau"""
    s, t, z = (p.v / K).T; p.v = np.c_[s, h_peau(k, s, t) - ecart - z, t] * K; return p.T(MR[k])


def semelle_e(P):
    """semelle mince du carenage externe fixe (piece 2148637 vue des deux faces) : rectangle devant le bossage, courte cote bout d'aile car l'aileron commence derriere, longue cote fuselage ; cinq vis fraisees"""
    s = P[:, 0, 0]; tl, tr = (lambda x: np.interp(x, s, P[:, 0, 2])), (lambda x: np.interp(x, s, P[:, -1, 2])); long = lambda a, b, n: [tuple(np.array(a) + (np.array(b) - a) * i / n) for i in range(1, n)]
    C = [(-345, -63, 8), *long((-345, -63), (-345, 53), 3), (-345, 53, 8), *long((-345, 53), (-226, 53), 3), (-226, 53, 6), (-209, float(tr(-209)) + 1)] + [(x, float(tr(x)) - 5) for x in (-209, -245, -280, -300)] + [(-306, 12), (-306, 0)] + [(x, float(tl(x)) + 5) for x in (-300, -280, -245, -210, -175, -140, -108)] + [(-108, float(tl(-108)) - 1), (-140, -73, 12), *long((-140, -73), (-305, -73), 4), (-305, -73, 20)]
    p = conforme("E", plaque(coins(C, 30), 0, 1.4, fin="fuselage_ext", ch=.3)); o = np.array([1, 0, 0]); q = Piece()
    for i, (a, t) in enumerate(((-334, 39), (-237, 39), (-334, -50), (-246, -61), (-151, -61))):
        h = h_peau("E", np.array([a, a + 5, a, a]), np.array([t, t, t, t + 5])); q = q + croix(4.4, .2, 1.4, "vis_peinte", 25 * i, 12, 1.0).T(loc("E", a, float(h[0]) - 1.7, t, norme_(((h[1] - h[0]) / 5, -1, (h[3] - h[0]) / 5)), (1, 0, 0)))
    return p + q


def carenage(k, moitie, ep=2.5):
    """coque fermee : face exterieure peinte, face interieure stratifiee claire a bord blanc, tranches ; petite levre evasee a la base"""
    P = coque(k, moitie); n, m = P.shape[:2]; du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = N * (1 if N[n // 2, m // 2, 1] < 0 else -1)      # vers l'exterieur (vers le bas a la quille)
    if moitie == "fixe": N[0] = N[1]
    J = P - N * ep; J[:, 0, 1] = P[:, 0, 1]; J[:, -1, 1] = P[:, -1, 1]
    if moitie == "fixe": J[0] = P[0]; J[0, :, 0] += 3.0; P[0, :, 1] -= 1.2; J[1:, :, 0] = np.maximum(J[1:, :, 0], P[0, 0, 0] + 4.0)
    J[..., 1] = np.minimum(J[..., 1], np.maximum(P[:, :1, 1], P[:, -1:, 1]) - .02); base = P.copy()
    for j, sgn in ((0, -1), (m - 1, 1)):      # levre
        if k == "E" and j: continue
        P[:, j, 2] += sgn * 3.0
    V_ = [tuple(q * K) for q in np.concatenate([P.reshape(-1, 3), J.reshape(-1, 3)])]; F, U, X = [], [], []; I = lambda i, j, c: c * n * m + i * m + j; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[-1 if moitie == "fixe" else 0], axis=0), axis=1))] * K; EXT, INT = "fuselage_ext", "composite_blanc"; ib = n - 2 if moitie == "fixe" else 0
    for i in range(n - 1):
        for j in range(m - 1):
            for c in (0, 1): q = [I(i, j, c), I(i, j + 1, c), I(i + 1, j + 1, c), I(i + 1, j, c)]; uv = [(P[a, b, 0] * K + 60 * c, lv[b]) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; F.append(q if c == 0 else q[::-1]); U.append(uv if c == 0 else uv[::-1]); X.append(EXT if c == 0 or j in (0, m - 2) or i == ib and moitie == "mobile" else INT)
    def bord(L, fin, dec):
        a = 0.0
        for p, q in zip(L[:-1], L[1:]): l = float(np.linalg.norm(P[p] - P[q])) * K; F.append([I(*p, 0), I(*p, 1), I(*q, 1), I(*q, 0)]); U.append([(dec + a, 0), (dec + a, .1), (dec + a + l, .1), (dec + a + l, 0)]); X.append(fin); a += l
    bord([(i, 0) for i in range(n)], EXT, 200); bord([(i, m - 1) for i in range(n)][::-1], EXT, 230); bord([(n - 1, j) for j in range(m)], EXT, 260); bord([(0, j) for j in range(m)][::-1], EXT, 290); q = Piece()
    for fin in (EXT, INT):
        z = [i for i, x in enumerate(X) if x == fin]; q = q + Piece().ajoute(V_, [F[i] for i in z], [U[i] for i in z], fin)
    p = q.T(MR[k])
    if moitie == "fixe":      # bourrelet noir colle sur la tranche du joint
        L = J[-1] * .35 + P[-1] * .65; L[:, 0] += 2.6; p = p + FO.balaye([tuple(v * K) for v in L], 2.7 * K, 6, "joint_noir", True).T(MR[k])
        if k == "E": p = p + semelle_e(base)
    VIS = dict(fixe=dict(I=(-171.1, -174.9), C=(-167.0, -171.2), E=()), mobile=dict(I=(-183.0, -189.2), C=(-176.9, -180.6, -187.3), E=(-174.9, -177.6)))[moitie][k]
    for a in VIS:
        for cote in (0, 1):
            sv = 0.0
            for _ in range(8): sv += (float(G.RAILS[k].pt(sv, 300 if k != "E" else 230, 0)[2]) - a) * 25.4
            X_, Y_ = _surface(P, N, sv, 10.5, cote); plat = k == "E" and cote; p = p + croix(4.4, .25, 2.2, "vis_peinte" if not plat else "vis_noire", 30 * a % 90, 12, 1.2).T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))
    if moitie == "fixe": X_, Y_ = _surface(P, N, -51.0, None, 0); p = p + rev([(-.6, 0), (-.6, 2.5), (.06, 2.5), (.06, 0)], 10, "fond_vis").T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))      # drain
    return p
