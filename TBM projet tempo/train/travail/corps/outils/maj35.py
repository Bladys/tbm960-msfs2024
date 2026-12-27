# -*- coding: utf-8 -*-
"""Dechirures du maillage : conge exact au ras du fut pour les voiles des oreilles, passage continu d'un bras a l'autre devant la tete, et reparation des aiguilles apres la reduction. maj35.py <sortie> : part de pieces_v29.py (= maj34)."""
import io, sys
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/pieces_v29.py"; S = sys.argv[1]; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


def bloc(a, b, neuf):
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + neuf + s[j:]


bloc("def fonderie(f, lo, hi, nom, triangles", "def plates(o, angle):", '''def _reduit(f, V, F, n):
    """Reduction par fusion d'aretes, puis sommets ramenes sur le champ."""
    if not n or n >= len(F): return V, F
    me = bpy.data.meshes.new("reduit"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("reduit", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / len(F); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(m2); bpy.data.meshes.remove(m2); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    V, F = np.array([v.co for v in bm.verts], float), np.array([[v.index for v in q.verts] for q in bm.faces], np.int64); bm.free(); return fd._projette(f, V, 2, .02), F


def _repare(f, V, F, tours=16):
    """La reduction laisse des aiguilles en travers des aretes : bascule une arete, fond un sommet dans son voisin ou le recentre tant que les faces suivent mieux le champ ensuite."""
    def cout(T):
        G = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.linalg.norm(G, axis=1); L = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).max(1); C = T.mean(1); e = np.abs(fd._par_paquets(f, C))
        return L * (np.maximum(.93 - (G * fd.gradient(f, C, .003)).sum(1) / np.maximum(n, 1e-12), 0) + 8 * np.maximum(e - .012, 0) + .6 * np.maximum(1 - n / np.maximum(L, 1e-9) / .008, 0))
    F = [tuple(int(v) for v in t) for t in F]; c = list(cout(V[np.array(F)])); n0 = len(F)
    for _ in range(tours):
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) if t for k in range(3)}; tour = {}
        for i, t in enumerate(F):
            for v in t or (): tour.setdefault(v, []).append(i)
        voisins = lambda u: {v for i in tour[u] for v in F[i]} - {u}; L = {}; X = []; nv = len(V)
        for i in range(len(F)):
            if F[i] is None or c[i] < .012: continue
            for u in F[i]:
                if (u, -2) not in L: L[u, -2] = (tuple(tour[u]), tuple(tuple(nv + len(X) if q == u else q for q in F[m]) for m in tour[u]), (u, *voisins(u))); X.append(V[list(voisins(u))].mean(0))
            for k in range(3):
                a, b, o = F[i][k], F[i][(k + 1) % 3], F[i][(k + 2) % 3]; j = bord.get((b, a))
                if j is None: continue
                d = next(v for v in F[j] if v != a and v != b)
                if (o, d) not in bord and (d, o) not in bord: L[min(a, b), max(a, b), -1] = ((i, j), ((o, a, d), (d, b, o)), (a, b, o, d))
                if np.linalg.norm(V[a] - V[b]) < .20 and voisins(a) & voisins(b) == {o, d}:
                    for u, v in ((a, b), (b, a)): L[u, v, 0] = (tuple(tour[u]), tuple(tuple(v if q == u else q for q in F[m]) for m in tour[u] if v not in F[m]), (u, v, o, d))
                    if (min(a, b), max(a, b), 1) not in L: t = tuple(dict.fromkeys(tour[a] + tour[b])); L[min(a, b), max(a, b), 1] = (t, tuple(tuple(nv + len(X) if q in (a, b) else q for q in F[m]) for m in t if not (a in F[m] and b in F[m])), (a, b, o, d)); X.append((V[a] + V[b]) / 2)
        if not L: break
        V = np.vstack([V, fd._projette(f, np.array(X), 3, .03)]); L = list(L.values()); T = [t for q in L for t in q[1]]; e = cout(V[np.array(T)]); p = np.cumsum([0] + [len(q[1]) for q in L]); gain = np.array([sum(c[i] for i in q[0]) - e[p[k]:p[k + 1]].sum() for k, q in enumerate(L)]); pris = set(); fait = 0
        for k in np.argsort(-gain):
            if gain[k] < .002: break
            vieux, neuf, som = L[k]; autour = {i for v in som for i in tour[v]} | set(vieux)
            if autour & pris: continue
            pris |= autour; fait += 1; vieux = list(vieux)
            for m, i in enumerate(vieux): F[i], c[i] = (neuf[m], e[p[k] + m]) if m < len(neuf) else (None, 0)
        if not fait: break
    F = np.array([t for t in F if t], np.int64); print("   fonte reparee : %d faces ramenees a %d, ecart restant %.2f" % (n0, len(F), sum(c)), flush=True); u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)


def _arrondit(V, F, ronds):
    """La reduction laisse les bords des trous et des lamages a neuf ou dix cotes : recoupe leurs cordes trop longues sur le vrai cercle. ronds = [(a, b, rayon, cotes voulus)]."""
    V = [np.array(v, float) for v in V]; F = [tuple(int(v) for v in t) for t in F]; n0 = len(F); rate = 0
    for a, b, r, N in ronds:
        a, b = np.array(a, float), np.array(b, float); lg = np.linalg.norm(b - a); u = (b - a) / lg; P = np.array(V); h = (P - a) @ u; q = P - a - h[:, None] * u; d = np.linalg.norm(q, axis=1); sur = {int(i) for i in np.nonzero((abs(d - r) < .014) & (h > -.05) & (h < lg + .05))[0]}
        for i in sur: V[i] = P[i] + q[i] * (r / d[i] - 1)
        def norm(t): return np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
        def paroi(t): n = norm(t); return all(v in sur for v in t) and abs(n @ u) < .5 * np.linalg.norm(n)
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) for k in range(3)}; mur = {i for i, t in enumerate(F) if sur.issuperset(t) and paroi(t)}
        for i, j in [e for e in bord if bord[e] in mur and bord.get((e[1], e[0]), -1) not in mur and (e[1], e[0]) in bord]:
            p, s = V[i] - a, V[j] - a; hp, hs = p @ u, s @ u; p, s = p - hp * u, s - hs * u; w = math.atan2(np.cross(p, s) @ u, p @ s); k = math.ceil(abs(w) * N / (2 * math.pi) - .3)
            if k < 2: continue
            m, o = bord[i, j], bord[j, i]; c, e = (next(v for v in F[x] if v not in (i, j)) for x in (m, o)); X = [a + (hp + (hs - hp) * y / k) * u + p * math.cos(w * y / k) + np.cross(u, p) * math.sin(w * y / k) for y in range(1, k)]
            n = norm(F[o]); n = n / np.linalg.norm(n); S = [V[i], *X, V[j]]
            if min((np.cross(S[y] - S[y + 1], V[e] - S[y + 1]) @ n) / np.linalg.norm(S[y] - S[y + 1]) for y in range(k)) < .004: rate += 1; continue
            I = [i, *range(len(V), len(V) + k - 1), j]; V += X; sur |= set(I); F[m], F[o] = (I[0], I[1], c), (I[1], I[0], e)
            for y in range(1, k): mur.add(len(F)); F += [(I[y], I[y + 1], c), (I[y + 1], I[y], e)]
            for x in (m, o, *range(len(F) - 2 * k + 2, len(F))):
                for z in range(3): bord[F[x][z], F[x][(z + 1) % 3]] = x
    print("   bords ronds : %d faces de plus, %d cordes gardees" % (len(F) - n0, rate), flush=True); return np.array(V), np.array(F, np.int64)


def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", pas=.05, zones=(), vif=.035, ronds=()):
    """Comme fonte.coule, avec des aretes usinees nettes, une coque sans fente et une reduction sans aiguilles en travers."""
    m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05):
        V, F = _ferme(*m0(f_, lo_, hi_, pas_)); return _arrondit(*_repare(f_, *_reduit(f_, _aretes(f_, V, F, pas_), F, triangles)), ronds)
    fd.maille = m1
    try:
        return coule(f, lo, hi, nom, None, fin, K.T2H, pas, zones=zones, vif=vif)
    finally:
        fd.maille = m0


''')
r('''def _pres(f, lo, hi, m=.8):''', '''def _conge(a, b, r, c):
    """Reunion par un conge circulaire, c = cosinus entre les deux normales : il s'efface de lui-meme la ou les surfaces deviennent tangentes, quand fonte._u2 les gonflerait de .3 r."""
    p, q = r - a, r - b; return np.where((p > c * q) & (q > c * p), r - np.sqrt(np.maximum(p * p + q * q - 2 * c * p * q, 0) / np.maximum(1 - c * c, 1e-6)), np.minimum(a, b))


def _pres(f, lo, hi, m=.8):''')
# les voiles des oreilles deviennent de vrais conges entre la joue et le fut
bloc("def _voile(xj, sg, q):", "def _oreilles(f):", '''def _courbe(P, n=5):
    """Courbe lisse qui passe par tous les points donnes (Catmull-Rom centripete), n segments par intervalle : un angle rentrant de contour marquerait le conge."""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); L = [P[0]]
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]; t = np.cumsum([0] + [math.sqrt(max(np.linalg.norm(v - u), 1e-6)) for u, v in ((a, b), (b, c), (c, d))])
        for x in np.linspace(t[1], t[2], n + 1)[1:]:
            A = [((t[j + 1] - x) * p + (x - t[j]) * q) / (t[j + 1] - t[j]) for j, (p, q) in enumerate(((a, b), (b, c), (c, d)))]; B = [((t[j + 2] - x) * A[j] + (x - t[j]) * A[j + 1]) / (t[j + 2] - t[j]) for j in (0, 1)]; L.append(((t[2] - x) * B[0] + (x - t[1]) * B[1]) / (t[2] - t[1]))
    return [tuple(p) for p in L]


''')
r("c = [(YA + 1.16, ZA), (YA + 1.215, ZA - .42), (YA + 1.25, ZA - 1.11), (23.25, .89), (23.45, .56), (23.66, .33), (23.87, .17), (24.05, -.15), (24.1, -.8), (19.6, -.8), (19.5, .33), (19.7, .39), (20.0, .41), (20.18, .47), (20.33, .58), (20.45, .72), (20.53, .87), (20.57, 1.05), (YA - 1.23, ZA - 1.02), (YA - 1.17, ZA - .45), (YA - 1.12, ZA)]",
  "c = [(YA + 1.16, ZA), (YA + 1.215, ZA - .42)] + _courbe([(YA + 1.25, ZA - 1.11), (23.25, .89), (23.45, .56), (23.66, .33), (23.87, .17), (24.05, -.15)]) + [(24.1, -.8), (19.6, -.8), (19.5, .33)] + _courbe([(19.7, .39), (20.0, .41), (20.18, .47), (20.33, .58), (20.45, .72), (20.53, .87), (20.57, 1.05), (YA - 1.23, ZA - 1.02), (YA - 1.17, ZA - .45), (YA - 1.12, ZA)])")
r("Joues de l'axe chrome : profil vu de cote x contour vu de dessus ; entre elles, chaque joue rejoint le fut par un grand voile tangent, que les alesages entament [P] [C].", "Joues de l'axe chrome : profil vu de cote x contour vu de dessus ; entre elles, chaque joue rejoint le fut par un grand conge, que les alesages entament [P] [C].")
r("ct = [(3.9, x0), (3.9, x1)] + _voile(x1, 1, 1.0) + [(1.2, -.30), (-.8, -.30), (-.8, x0)]; pl = prisme(ct, PXZ, 18.5, 24.6, 0)", "pl = prisme([(3.9, x0), (3.9, x1), (-.8, x1), (-.8, x0)], PXZ, 18.5, 24.6, 0)")
r("biais, rampe, sd = plan((x0, 0, 1.50), (-1, 0, -.53)), plan((-2.165, 20.22, .34), (-1, -.33, -.45)), _saillie(ct)", "biais, rampe = plan((x0, 0, 1.50), (-1, 0, -.53)), plan((-2.165, 20.22, .34), (-1, -.33, -.45))")
r("a = .06 + .36 * np.clip((x + 1.58) / .8, 0, 1)", "a = .06 + _s((x - x0) / .6)[0] * (.02 + .22 * _s((2.7 - z) / 1.2)[0])")
r("[(.25, 1.2), (1.0, -.15)] + _voile(x0_, -1, .75)[::-1]", "[(.25, 1.2), (.25, x0_)]")
r("ql = prisme(cu, PXZ, 20.0, 24.0, 0); sg = _saillie(cu)", "ql = prisme(cu, PXZ, 20.0, 24.0, 0)")
r("for t in np.linspace(0, .596, 7)]", "for t in np.linspace(0, .596, 18)]")
r("def petite(P): return _i2v(qf(P), ql(P), .07 + .28 * np.clip((.52 - P[:, 0]) / .5, 0, 1))", "def petite(P): return _i2v(qf(P), ql(P), .07 + .20 * _s((1.1 - P[:, 0]) / .5)[0] * _s((2.5 - P[:, 2]) / 1.0)[0])")
bloc("        x, y, z = P.T; t = np.degrees(np.arctan2(x, z)); v = np.clip((x + 1.75) / .3, 0, 1); dedans", "    return h\n\n\ndef _nervure(f):", '''        x, y, z = P.T; d = g(P); rho = np.maximum(np.hypot(x, z), 1e-6)
        for o, s, xj, q in ((gd, 1, x1, 1.0), (pg, -1, x0_, .75)):      # bille qui roule entre l'oreille et le fut : rayon q contre la joue interieure, .45 dessous, .30 dessus, plus petit hors de la grande joue
            e = o(P); t = np.minimum(d, e); m = np.nonzero((d < 1.65 * q) & (e < 1.3 * q) & (t > -.3))[0]
            if len(m):
                G = fd.gradient(o, P[m], .003); k = G[:, 0] ** 2; u = np.where(G[:, 0] * s > 0, k, 0); hors = .06 + .28 * np.clip((z[m] - .25) / .6, 0, 1) if s > 0 else .40; v = np.clip((x[m] + 1.75) / .3, 0, 1); r = u * q + (k - u) * hors + (1 - k) * (hors + (np.where(y[m] < YA, .45, .30) - hors) * v)
                cx = (xj + s * q) / (K.R_CORPS + q); nx, nz = u * cx + (1 - u) * x[m] / rho[m], u * math.sqrt(1 - cx * cx) + (1 - u) * z[m] / rho[m]; l = np.hypot(nx, nz); nx, nz = nx / l, nz / l      # normale du fut au point que touche la bille : connue le long de la joue
                c = u * s * cx + np.where((s < 0) & (G[:, 0] > 0), (1 - G[:, 1] ** 2) * (G[:, 0] * x[m] + G[:, 2] * z[m]) / rho[m], 0)      # flanc de la petite : presque tangent au fut
                c = np.clip(c, -.95, 1); t[m] = _conge(d[m] + np.minimum(nx * x[m] + nz * z[m] - rho[m], 0) * _s(4 * (1 - e[m] / (r * (1 - c))))[0], e[m], r, c)      # l'ecart s'efface avant le point de contact, au-dela duquel le fut reste le fut
            d = t
        return d
''')
# d'un bras a l'autre, devant la tete : les cotes passent doucement de l'un a l'autre sur .8 pouce
r("for s, T in TABLETTE.items()}; return np.where(P[:, 0] > 0, d[1], d[-1])", "for s, T in TABLETTE.items()}; return d[-1] + (d[1] - d[-1]) * _s(P[:, 0] / .8 + .5)[0]")
r("ze, pe, ni, pl, kp = (np.where(g, a, b) for a, b in zip(PLATEAU[1], PLATEAU[-1])); n = np.sqrt(1 + pe * pe)", "m = _s(P[:, 0] / .8 + .5)[0]; ze, pe, ni, pl, kp = (b + (a - b) * m for a, b in zip(PLATEAU[1], PLATEAU[-1])); n = np.sqrt(1 + pe * pe)")
# les bords ronds que l'on voit : lamages, trous de la nervure et de la bride, alesages des oreilles
r("def fut():\n", """def ronds():
    N, V = K.NERVURE_PHARE, K.Y_SOMMET
    return [(P_ARRET, _le_long(P_ARRET, U_ARRET, .5), .35, 24), ((-3.5, YA, ZA), (2.0, YA, ZA), K.AXE_CHROME["r"] + .012, 26), ((2.15, V - .12, 1.95), (2.15, V + .1, 1.95), .50, 26)] + [(P_VIS[s], _le_long(P_VIS[s], N_VIS[s], .6), .205, 20) for s in (1, -1)] \\
        + [((-1, y, N["trous_z"]), (.4, y, N["trous_z"]), .135, 16) for y in N["trous_y"]] + [((x, 28.2, z), (x, V + .1, z), .10, 14) for x, z in TROUS_BRIDE]


def fut():
""")
r("for x, z in ((2.38, 1.16), (1.36, 2.16), (2.80, 2.56))]", "for x, z in TROUS_BRIDE]")
r("def percages():\n", "TROUS_BRIDE = ((2.38, 1.16), (1.36, 2.16), (2.80, 2.56))\n\n\ndef percages():\n")
r('"CORPS_FUT", 10950, zones=[(nu, "alu_brut")])', '"CORPS_FUT", 10700, zones=[(nu, "alu_brut")], ronds=ronds())')
io.open(S, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
