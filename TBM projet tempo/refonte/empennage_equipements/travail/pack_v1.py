def _masques(T, G, m):
    """ilot (triangles en cases de la grille) -> par rotation : largeur, hauteur, rangs nus et rangs elargis de m cases, en entiers de Python dont chaque bit est une case."""
    R = []
    for r in range(4):
        U = T if r == 0 else np.stack([-T[..., 1], T[..., 0]], -1) if r == 1 else -T if r == 2 else np.stack([T[..., 1], -T[..., 0]], -1); U = U - U.reshape(-1, 2).min(0) + .02; w, h = (int(math.ceil(v)) for v in U.reshape(-1, 2).max(0))
        if w + 2 * m > G or h + 2 * m > G: continue
        L = [0] * h; y0 = np.floor(U[..., 1].min(1)).astype(int); y1 = np.ceil(U[..., 1].max(1)).astype(int); A, B = U, np.roll(U, -1, 1)
        for y in range(h):                                                      # part de chaque triangle dans la bande [y, y + 1]
            i = np.nonzero((y0 <= y) & (y1 > y))[0]
            if not len(i): continue
            a, b = A[i], B[i]; d = b[..., 1] - a[..., 1]; q = np.where(np.abs(d) < 1e-9, 1e-9, d); lo, hi = np.full(len(i), 1e9), np.full(len(i), -1e9)
            for z in (y, y + 1):
                t = (z - a[..., 1]) / q; x = a[..., 0] + t * (b[..., 0] - a[..., 0]); ok = (t >= 0) & (t <= 1); lo = np.minimum(lo, np.where(ok, x, 1e9).min(1)); hi = np.maximum(hi, np.where(ok, x, -1e9).max(1))
            ok = (a[..., 1] >= y) & (a[..., 1] <= y + 1); lo = np.minimum(lo, np.where(ok, a[..., 0], 1e9).min(1)); hi = np.maximum(hi, np.where(ok, a[..., 0], -1e9).max(1)); k = hi >= lo; o = np.argsort(lo[k]); g = -1; dr = -1
            for p, q_ in zip(np.floor(lo[k][o]).astype(int).tolist(), np.ceil(hi[k][o]).astype(int).tolist()):
                q_ = max(q_, p + 1)
                if p > dr:
                    if g >= 0: L[y] |= ((1 << (dr - g)) - 1) << g
                    g, dr = p, q_
                else: dr = max(dr, q_)
            if g >= 0: L[y] |= ((1 << (dr - g)) - 1) << g
        H = []                                                                   # elargi : m cases de chaque cote, rang par rang
        for v in L:
            x = v; n = 1; f = 2 * m + 1
            while n < f: s = min(n, f - n); x |= x << s; n += s
            H.append(x)
        E = [0] * (h + 2 * m)
        for y in range(h + 2 * m):
            for z in range(max(0, y - 2 * m), min(h, y + 1)): E[y] |= H[z]
        S = []                                                                   # suites de cases pleines de chaque rang : (rang, depart, longueur)
        for y, v in enumerate(L):
            p = 0
            while v: z = (v & -v).bit_length() - 1; v >>= z; p += z; n = (~v & (v + 1)).bit_length() - 1; S.append((y, p, n)); v >>= n; p += n
        S.sort(key=lambda s: -s[2]); R.append((r, w, h, S, E))
    return R


def _essai(M, G, m):
    """pose les ilots un a un, au plus bas puis au plus a gauche ; None si l'un ne rentre pas."""
    plein = (1 << G) - 1; O = [0] * G; b = m // 2; bord = ((1 << b) - 1) | (((1 << b) - 1) << (G - b)) if b else 0; O = [plein if y < b or y >= G - b else bord for y in range(G)]; P = []; bas = {}; memo = [{} for _ in range(G)]

    def barre(y, n):
        """abscisses ou une suite de n cases, posee sur le rang y, toucherait un ilot deja place."""
        e = memo[y].get(n)
        if e is None:
            x = O[y]; k = 1
            while k < n: s = min(k, n - k); x |= x >> s; k += s
            e = memo[y][n] = x
        return e
    for i, R in M:
        best = None
        for r, w, h, S, E in R:
            c = (w, h, len(S)); libre0 = (1 << max(0, G - w + 1)) - 1
            for y in range(bas.get(c, 0), G - h + 1):
                if best and (y + h, y) >= best[0]: break
                f = 0
                for d, p, n in S:
                    f |= barre(y + d, n) >> p
                    if f & libre0 == libre0: break
                else:
                    z = ~f & libre0
                    if z: x = (z & -z).bit_length() - 1; best = ((y + h, y), r, x, y, E, h, c); break
        if best is None: return None
        _, r, x, y, E, h, c = best; P.append((i, r, x, y)); bas[c] = y
        for d, v in enumerate(E):
            t = y + d - m
            if 0 <= t < G: O[t] |= ((v << x) >> m) & plein; memo[t] = {}
    return P


def range_image(I, marge, G=2048, tours=7, dit=True):
    """rangement serre des ilots I (triangles n x 3 x 2, en pouces) dans un carre de cote 1, d'apres leur vraie forme : chacun est pose au plus bas ou il tient, dans l'un de ses quatre sens, les plus grands d'abord ; l'echelle est cherchee par moities. marge : distance entre deux ilots, en part du cote. Rend l'echelle et, par ilot, (quart de tour, x, y du coin bas gauche)."""
    t0 = time.time(); A = [float(np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])).sum() / 2) for t in I]; m = max(1, int(math.ceil(marge * G - 1e-6))); D = [np.ptp(t.reshape(-1, 2), axis=0) for t in I]; o = sorted(range(len(I)), key=lambda i: -(max(D[i]) * (min(D[i]) + .3) + A[i])); per = sum(2 * float(d.sum()) for d in D); a = sum(A); lo, hi = 0.0, G / math.sqrt(a); s = .84 * hi; best = None
    for k in range(tours):
        P = _essai([(i, _masques(I[i] * s, G, m)) for i in o], G, m)
        if P is None: hi = s
        else: lo, best = s, P
        if dit: print("     essai %d : %.2f %s, aires %.1f %%  %.0f s" % (k, s, "rentre" if P else "non", 100 * a * s * s / G ** 2, time.time() - t0), flush=True)
        s = .5 * (lo + hi) if lo else .94 * s
        if lo and hi / lo < 1.006: break
    return lo / G, {i: (r, x / G, y / G) for i, r, x, y in best}
