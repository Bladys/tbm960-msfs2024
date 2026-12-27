CUVETTE = ((.08, 8.5), (1.15, 7.0), (.95, 4.9))                                      # (z, r) mm : rondelle cuvette des vis de carenage, un peu bombee ; tete en retrait de .15 mm
def vis_carenage(ang): return croix(4.9, .8, 1.5, "acier_chaud", ang, 12, .9) + rev(CUVETTE, 16, "anodise_brun")      # [M] N101NX (vraie piece), N2PD, F-HAHF : cuvette de 17 mm gris-brun sombre, tete de 9 a 10 mm bronze fonce, a peine en retrait


def _evase(P, k, mobile):
    """petite levre evasee a la base : 3 mm de plus sur les 12 derniers mm du flanc, effacee vers le bout ferme ; ni du cote de l'aileron (E), ni du cote du fuselage (I)"""
    P = P.copy(); jq = P.shape[1] // 2; g = np.clip((np.abs(P[:, 0, 0] - P[-1 if mobile else 0, 0, 0]) - 20) / 70, 0, 1)[:, None]
    for cote, J, sgn in ((0, slice(0, jq), -1), (1, slice(jq + 1, None), 1)):
        if k == "E" and cote or k == "I" and not cote: continue
        P[:, J, 2] += sgn * 3.0 * g * np.clip(1 - (P[:, 0 if cote == 0 else -1, 1][:, None] - P[:, J, 1]) / 12.0, 0, 1) ** 2
    return P


RANGS = dict(fixe=(0, 1, 2, 4, 6), I=(0, 2, 4, 6, 8, 9), C=(0, 2, 4, 6, 7), E=(0, 2, 4, 6, 7))      # stations gardees pour la face interieure, comptees depuis la bouche ; derriere la derniere, le bout est plein
def carenage(k, moitie, ep=2.4):
    """coque fermee : face exterieure peinte, face interieure stratifiee claire a bord blanc, tranche de 2,4 mm partout. La bouche (cote du joint) est ouverte ; le bout ferme, nez de la moitie fixe ou poupe de la moitie mobile, est plein, et son dessus est ferme derriere le bord de fuite du volet"""
    mob = moitie == "mobile"; base = coque(k, moitie); P = _evase(base, k, mob); n, m = P.shape[:2]; jq = m // 2; N = _normales(P); N[0 if not mob else -1] = N[1 if not mob else -2]; E, NE = (P, N) if mob else (P[::-1], N[::-1]); EXT, INT = "fuselage_ext", "stratifie_vert"
    ii = RANGS[k if mob else "fixe"]; iw = ii[-1]; jc = list(range(0, m, 2)); J = E - NE * ep; J[:, 0, 1], J[:, -1, 1] = E[:, 0, 1], E[:, -1, 1]; J[..., 1] = np.minimum(J[..., 1], np.maximum(E[:, :1, 1], E[:, -1:, 1]) - .02); J[0, :, 0] = E[0, :, 0]
    V_ = [tuple(q * K) for q in E.reshape(-1, 3)]; e = lambda i, j: i * m + (j if i < n - 1 else (min(j, m - 1 - j) if mob else 0)); rang = []      # la poupe se soude sur son arete, le nez sur un point
    for r, i in enumerate(ii): c = range(m) if r == 0 else jc; rang.append({j: len(V_) + q for q, j in enumerate(c)}); V_ += [tuple(J[i, j] * K) for j in c]
    lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E[0], axis=0), axis=1))] * K; F, U, X = [], [], []; s_ = lambda i, j: E[i, j, 0] * K
    def face(f, u, fin, dedans=False):
        if dedans != (not mob): f, u = f[::-1], u[::-1]
        g = [q for q in range(len(f)) if f[q] != f[q - 1]]
        if len(g) > 2: F.append([f[q] for q in g]); U.append([u[q] for q in g]); X.append(fin)
    for i in range(n - 1):
        for j in range(m - 1): face([e(i, j), e(i, j + 1), e(i + 1, j + 1), e(i + 1, j)], [(s_(a, b), lv[b]) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))], EXT)
    for r, (a, b) in enumerate(zip(ii[:-1], ii[1:])):      # face interieure : fine au bord de la bouche, puis une maille sur deux
        A, B = rang[r], rang[r + 1]
        for j0, j2 in zip(jc[:-1], jc[1:]):
            fin = EXT if j0 == 0 or j2 == m - 1 or r == 0 and mob else INT; w = lambda i, j: (s_(i, j) + 60, lv[j])
            if r: face([A[j0], A[j2], B[j2], B[j0]], [w(a, j0), w(a, j2), w(b, j2), w(b, j0)], fin, True)
            else:
                j1 = j0 + 1
                for t, u in (((A[j0], A[j1], B[j0]), (w(a, j0), w(a, j1), w(b, j0))), ((A[j1], B[j2], B[j0]), (w(a, j1), w(b, j2), w(b, j0))), ((A[j1], A[j2], B[j2]), (w(a, j1), w(a, j2), w(b, j2)))): face(list(t), list(u), fin, True)
    W = rang[-1]; pl = lambda v, o: (o + V_[v][2], V_[v][1])
    for j0, j2 in zip(jc[:len(jc) // 2], jc[1:]): f = [W[j0], W[j2], W[m - 1 - j2], W[m - 1 - j0]]; face(f, [pl(v, 120) for v in f], INT, True)      # fond du creux
    L = 0.0
    for j in range(m - 1): l = lv[j + 1] - lv[j]; face([e(0, j), rang[0][j], rang[0][j + 1], e(0, j + 1)], [(290 + L, 0), (290 + L, ep * K), (290 + L + l, ep * K), (290 + L + l, 0)], EXT); L += l      # tranche de la bouche
    for j, o in ((0, 200), (m - 1, 230)):      # tranches de la base
        for r, (a, b) in enumerate(zip(ii[:-1], ii[1:])):
            f = [e(i, j) for i in range(a, b + 1)] + [rang[r + 1][j], rang[r][j]]; u = [(o + s_(i, j), 0) for i in range(a, b + 1)] + [(o + s_(b, j), ep * K), (o + s_(a, j), ep * K)]
            for q in range(1, len(f) - 1): z = [len(f) - 1, q - 1, q]; face([f[v] for v in z], [u[v] for v in z], EXT, j != 0)
    te = s_bf(k) if mob else 1e9; bas = [e(iw, 0), W[0], W[m - 1], e(iw, m - 1)]      # dessus du bout plein : sous la peau, puis a l'air libre derriere le bord de fuite, a bords adoucis
    for i in range(iw + 1, n):
        if i == n - 1: haut = [e(i, 0)] * 4
        else:
            l, d = E[i, 0], E[i, m - 1]; q = (d - l) * min(1.6 / max(np.linalg.norm(d - l), 1e-6), .3); z = min(1.1, .35 * max(0.0, min(l[0], d[0]) - te + 4)); haut = [e(i, 0), len(V_), len(V_) + 1, e(i, m - 1)]; V_ += [tuple((l + q + [0, z, 0]) * K), tuple((d - q + [0, z, 0]) * K)]
        for a in range(3): f = [bas[a], haut[a], haut[a + 1], bas[a + 1]]; face(f, [(V_[v][0], 330 + V_[v][2]) for v in f], EXT)
        bas = haut
    q = Piece(); T3 = []      # carres gauches coupes ici par leur petite diagonale : la pose des vis se fait sur la surface qui sera vraiment dessinee
    for f, u, x in zip(F, U, X):
        if len(f) == 3: T3.append((tuple(f), u, x)); continue
        a, b, c, d = (np.array(V_[i]) for i in f); T3 += [(tuple(f[i] for i in t), [u[i] for i in t], x) for t in (((0, 1, 2), (0, 2, 3)) if np.linalg.norm(a - c) <= np.linalg.norm(b - d) else ((0, 1, 3), (1, 2, 3)))]
    F, U, X = (list(z) for z in zip(*T3))
    for fin in (EXT, INT):
        z = [i for i, x in enumerate(X) if x == fin]; q = q + Piece().ajoute(V_, [F[i] for i in z], [U[i] for i in z], fin)
    p = q.T(MR[k])
    if not mob:      # [M] F-HAHF : trait noir plein de 8,3 a 9,4 mm entre les deux moities : levre de caoutchouc plate, a fleur (.35 mm en retrait), qui s'arrete a 1,3 mm de la moitie mobile
        p = p + _levre_joint(P[-1], N[-1], JOINT["mobile"] - 1.3).T(MR[k])
        if k == "E":      # fente sombre en haut du flanc cote aileron : renfoncement rectangulaire devant le roulement (piece 2148637), vu comme un trait noir sur F-HAHF et N883CA
            y = lambda s: float(np.interp(s, base[:, -1, 0], base[:, -1, 1])); p = p + semelle_e(base) + plaque([(-114, y(-114) - 4.8), (-56, y(-56) - 4.8), (-56, y(-56) - .5), (-114, y(-114) - .5)], 21.9, 22.3, fin="fond_vis", ch=0).T(MR["E"])
    if k == "C" or k == "I" and not mob: p = p + somme([_cordon(P[:list(stations(k)[0][::-1]).index(stations(k)[1]) + 2] if mob else P, j, sgn) for j, sgn in ((0, -1), (m - 1, 1))]).T(MR[k])      # [M] F-HAHF : trait noir de 4 mm au pied des carenages central (les deux moities) et interieur (moitie fixe) ; moitie mobile : jusqu'au bord de fuite
    VIS = dict(fixe=dict(I=(-171.1, -174.55), C=(-167.1, -171.2), E=()), mobile=dict(I=(-183.0, -189.2), C=(-176.8, -180.4, -186.9), E=(-174.9, -177.6)))[moitie][k]
    for a in VIS:
        for cote in (0, 1) if k != "E" else (0,):      # flanc exterieur du carenage E : aucune vis, la plaque de bout du volet le recouvre
            sv = 0.0
            for _ in range(8): sv += (float(G.RAILS[k].pt(sv, 300 if k != "E" else 230, 0)[2]) - a) * 25.4
            X_, Y_ = _pose_vis(V_, F, *_surface(P, N, sv, 11.5, cote)); p = p + vis_carenage(30 * a % 90).T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))
    if not mob: X_, Y_ = _surface(P, N, -51.0, None, 0); p = p + rev([(-.6, 0), (-.6, 2.5), (.06, 2.5), (.06, 0)], 10, "fond_vis").T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))      # drain
    p.sens = True; return p      # cuvettes et cordons sont des nappes ouvertes : elles gardent leur sens (celles du flanc cote fuselage etaient retournees, donc retirees comme cachees)


