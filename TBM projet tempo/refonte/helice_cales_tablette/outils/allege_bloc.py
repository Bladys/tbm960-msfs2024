# ------------------------------------------------------------------ allegement : debut
def allege(X, T, A, M, tol, bord=1.2, ang=15.0, tuv=.5, P=None, tp=.03):
    """Fusion d'aretes qui ne cree aucun sommet : chaque sommet garde place, UV et normale d'origine. Millimetres.
    X sommets, T triangles, A (n, 3, 5) UV et normale de chaque coin, M matiere, tol ecart permis de chaque triangle, bord ecart permis le long d'un bord ouvert (limite des faces cachees), P poids d'un os par sommet (piece souple).
    Un sommet ne quitte jamais une couture, une arete vive ou une limite de matiere. Chaque point retire reste a moins de tol de la nouvelle surface, avec moins de tuv mm de glissement de la planche et moins de ang degres d'ecart de normale. Rend (sommets gardes, triangles, coins, matieres)."""
    import heapq
    ca, X = math.cos(math.radians(ang)), [tuple(map(float, p)) for p in X]; T = [list(map(int, t)) for t in T]; A = [[tuple(map(float, c)) for c in t] for t in A]; tol = [float(x) for x in tol]; M = list(M); P = [0.0] * len(X) if P is None else [float(x) for x in P]
    inc = [set() for _ in X]
    for i, t in enumerate(T):
        for v in t: inc[v].add(i)
    # echelle de la planche, par triangle (unite d'UV par mm) ; numero de coin : meme sommet, meme matiere, meme UV, meme normale
    x, a = np.array(X)[np.array(T)], np.array(A); s3 = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1); d1, d2 = a[:, 1, :2] - a[:, 0, :2], a[:, 2, :2] - a[:, 0, :2]; s2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); ok = (s3 > 1e-6) & (s2 > 0); ech = float(np.sqrt(np.median(s2[ok] / s3[ok]))) if ok.any() else 1.0; W = [[0, 0, 0] for _ in T]; nw = 0
    for v, L in enumerate(inc):
        G = []
        for i in L:
            k = T[i].index(v); c = A[i][k]
            for g, d, m in G:
                if m == M[i] and abs(c[0] - d[0]) + abs(c[1] - d[1]) < .02 * ech and c[2] * d[2] + c[3] * d[3] + c[4] * d[4] > .9976: W[i][k] = g; break
            else: nw += 1; G.append((nw, c, M[i])); W[i][k] = nw
    pts = [[] for _ in T]; ligne = {}; ver = [0] * len(X); tas = []

    def seg(p, a, b):
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; l = dx * dx + dy * dy + dz * dz; t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy + (p[2] - a[2]) * dz) / l if l > 0 else 0; t = 0 if t < 0 else 1 if t > 1 else t; return math.sqrt((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2 + (p[2] - a[2] - t * dz) ** 2)

    def proche(p, a, b, c):
        """point le plus proche sur un triangle : distance carree, coordonnees barycentriques (Ericson)"""
        ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2]); ap = (p[0] - a[0], p[1] - a[1], p[2] - a[2]); d1 = ab[0] * ap[0] + ab[1] * ap[1] + ab[2] * ap[2]; d2 = ac[0] * ap[0] + ac[1] * ap[1] + ac[2] * ap[2]
        if d1 <= 0 and d2 <= 0: r = (1., 0., 0.)
        else:
            bp = (p[0] - b[0], p[1] - b[1], p[2] - b[2]); d3 = ab[0] * bp[0] + ab[1] * bp[1] + ab[2] * bp[2]; d4 = ac[0] * bp[0] + ac[1] * bp[1] + ac[2] * bp[2]
            if d3 >= 0 and d4 <= d3: r = (0., 1., 0.)
            else:
                vc = d1 * d4 - d3 * d2
                if vc <= 0 and d1 >= 0 and d3 <= 0: v = d1 / (d1 - d3) if d1 != d3 else 0.; r = (1 - v, v, 0.)
                else:
                    cp = (p[0] - c[0], p[1] - c[1], p[2] - c[2]); d5 = ab[0] * cp[0] + ab[1] * cp[1] + ab[2] * cp[2]; d6 = ac[0] * cp[0] + ac[1] * cp[1] + ac[2] * cp[2]
                    if d6 >= 0 and d5 <= d6: r = (0., 0., 1.)
                    else:
                        vb = d5 * d2 - d1 * d6
                        if vb <= 0 and d2 >= 0 and d6 <= 0: w = d2 / (d2 - d6) if d2 != d6 else 0.; r = (1 - w, 0., w)
                        else:
                            va = d3 * d6 - d5 * d4
                            if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0: w = (d4 - d3) / ((d4 - d3) + (d5 - d6)) if (d4 - d3) + (d5 - d6) else 0.; r = (0., 1 - w, w)
                            else: s = va + vb + vc; r = (va / s, vb / s, vc / s) if s else (1., 0., 0.)
        q = [r[0] * a[k] + r[1] * b[k] + r[2] * c[k] - p[k] for k in (0, 1, 2)]; return q[0] * q[0] + q[1] * q[1] + q[2] * q[2], r

    def voisins(v):
        d = {}
        for i in inc[v]:
            for w in T[i]:
                if w != v: d.setdefault(w, []).append(i)
        return d

    def lisse_(v, w, L):
        i, j = L; a, b, c, d = T[i].index(v), T[i].index(w), T[j].index(v), T[j].index(w); return W[i][a] == W[j][c] and W[i][b] == W[j][d]

    def essai(v, u, nv, feats, lots, fait=False):
        """cout de la fusion v -> u (1 : a la limite permise), ou None ; fait : liste de ce qui change"""
        com = {w for i in inc[u] for w in T[i]} & set(nv) - {u}
        if len(com) != len(nv[u]): return None
        pire = 0.0; ch = []; pv = X[v]
        if feats:
            w2 = feats[0] if feats[1] == u else feats[1]; k1, k2 = (min(v, u), max(v, u)), (min(v, w2), max(v, w2)); lim = bord if len(nv[u]) == 1 else min(tol[i] for i in nv[u]); L = ligne.get(k1, []) + ligne.get(k2, []) + [pv]; e = max(seg(p, X[u], X[w2]) for p in L) / lim
            if e > 1 or w2 in com and len(nv[u]) == 1 and len(inc[v]) == 1: return None
            pire = e
        else: w2, L = None, None
        for lot in lots:
            pa = [i for i in lot if u in T[i]]
            if not pa: return None
            k = T[pa[0]].index(u); au, wu = A[pa[0]][k], W[pa[0]][k]; neufs = []
            for i in lot:
                if u in T[i]: continue
                t = T[i]; k = t.index(v); n = [u if w == v else w for w in t]; c = [au if q == k else A[i][q] for q in (0, 1, 2)]; p0, p1, p2 = X[n[0]], X[n[1]], X[n[2]]; e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]); e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]); nx, ny, nz = e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]; l = math.sqrt(nx * nx + ny * ny + nz * nz)
                m2 = max(e1[0] ** 2 + e1[1] ** 2 + e1[2] ** 2, e2[0] ** 2 + e2[1] ** 2 + e2[2] ** 2, (e2[0] - e1[0]) ** 2 + (e2[1] - e1[1]) ** 2 + (e2[2] - e1[2]) ** 2)
                if l < 1e-7 or l < .012 * m2: return None                       # triangle ecrase
                for q in c:
                    if nx * q[2] + ny * q[3] + nz * q[4] < .5 * l: return None        # retourne, ou trop loin de ses normales
                g = c[1], c[2], c[0]; du1, dv1, du2, dv2 = c[1][0] - c[0][0], c[1][1] - c[0][1], c[2][0] - c[0][0], c[2][1] - c[0][1]; o = [A[i][q] for q in (0, 1, 2)]
                if (du1 * dv2 - dv1 * du2) * ((o[1][0] - o[0][0]) * (o[2][1] - o[0][1]) - (o[1][1] - o[0][1]) * (o[2][0] - o[0][0])) < 0: return None      # planche retournee
                neufs.append((i, n, c, [wu if q == k else W[i][q] for q in (0, 1, 2)], []))
            if not neufs: return None
            j = lot[0]; k = T[j].index(v); L_ = [(pv, A[j][k], P[v])] + [q for i in lot for q in pts[i]]
            for q in L_:
                b = None
                for nf in neufs:
                    d, r = proche(q[0], X[nf[1][0]], X[nf[1][1]], X[nf[1][2]])
                    if b is None or d < b[0]: b = (d, r, nf)
                d, r, nf = b; e = math.sqrt(d) / tol[nf[0]]; c = nf[2]
                if feats and len(nv[u]) == 1: e *= tol[nf[0]] / bord if e > 1 else 1.0                     # le bord des faces cachees peut reculer
                if e > 1: return None
                if e > pire: pire = e
                f = [r[0] * c[0][k_] + r[1] * c[1][k_] + r[2] * c[2][k_] for k_ in range(5)]; g = q[1]; lib = d > .04 and feats and len(nv[u]) == 1
                if not lib:
                    if math.hypot(f[0] - g[0], f[1] - g[1]) > tuv * ech: return None
                    l = math.sqrt(f[2] ** 2 + f[3] ** 2 + f[4] ** 2) or 1.0; co = (f[2] * g[2] + f[3] * g[3] + f[4] * g[4]) / l
                    if co < ca: return None
                    pire = max(pire, .6 * (1 - co) / (1 - ca))
                if abs(r[0] * P[nf[1][0]] + r[1] * P[nf[1][1]] + r[2] * P[nf[1][2]] - q[2]) > tp: return None
                if fait: nf[4].append(q)
            ch.append((lot, neufs))
        pu = X[u]; pire += .0006 * math.sqrt((pu[0] - pv[0]) ** 2 + (pu[1] - pv[1]) ** 2 + (pu[2] - pv[2]) ** 2); return (pire, ch, w2, L) if fait else pire

    def etat(v):
        """voisins, aretes a garder autour de v, secteurs"""
        nv = voisins(v)
        if not nv or any(len(L) > 2 for L in nv.values()): return None
        feats = [w for w, L in nv.items() if len(L) == 1 or not lisse_(v, w, L)]
        if len(feats) not in (0, 2): return None
        reste, lots = set(inc[v]), []
        while reste:
            q = [reste.pop()]; lot = []
            while q:
                i = q.pop(); lot.append(i)
                for w in T[i]:
                    if w != v and w not in feats:
                        for j in nv[w]:
                            if j in reste: reste.discard(j); q.append(j)
            lots.append(lot)
        if len(lots) != (1 if not feats or len(nv[feats[0]]) == 1 else 2): return None
        return nv, feats, lots

    def pousse(v):
        e = etat(v)
        if e is None: return
        nv, feats, lots = e; b = None
        for u in (feats or nv):
            c = essai(v, u, nv, feats, lots)
            if c is not None and (b is None or c < b[0]): b = (c, u)
        if b: heapq.heappush(tas, (b[0], v, b[1], ver[v]))

    for v in range(len(X)): pousse(v)
    while tas:
        c, v, u, n = heapq.heappop(tas)
        if ver[v] != n or not inc[v]: continue
        e = etat(v)
        if e is None or u not in e[0]: continue
        r = essai(v, u, *e, fait=True)
        if r is None: continue
        _, ch, w2, L = r
        if w2 is not None:
            for w in (u, w2): ligne.pop((min(v, w), max(v, w)), None)
            ligne[(min(u, w2), max(u, w2))] = L
        autour = set()
        for lot, neufs in ch:
            for i in lot:
                if u in T[i]:
                    for w in T[i]: inc[w].discard(i); autour.add(w)
                    T[i] = None; pts[i] = []
            for i, n_, c_, w_, p_ in neufs:
                T[i], A[i], W[i], pts[i] = n_, c_, w_, p_; inc[u].add(i); autour.update(n_)
        inc[v] = set(); autour.discard(v)
        for w in autour: ver[w] += 1
        for w in autour: pousse(w)
    I = [i for i, t in enumerate(T) if t is not None]; g = sorted({v for i in I for v in T[i]}); r = {v: k for k, v in enumerate(g)}
    return np.array(g, np.int64), np.array([[r[v] for v in T[i]] for i in I], np.int64), np.array([A[i] for i in I]), [M[i] for i in I]
# ------------------------------------------------------------------ allegement : fin
