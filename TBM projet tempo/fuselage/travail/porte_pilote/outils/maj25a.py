B = "blocs/60_champs.py"; t = open(B, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
rem("f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.72, .38])); q = paroi(r)", "f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.55, .32])); q = paroi(r)")
rem("np.clip((-2.72 - D) * .8, .05, .22) * (1 - ap) + .11 * ap)", "np.clip((-2.72 - D) * .8, .05, np.interp(a, [-142.6, -141.0], [.36, .20])) * (1 - ap) + .11 * ap)")
rem("Q_HP = (-.25, .27, .34)", "Q_HP = (-.25, .40, .32)")
rem("return -1.80 + .30 * np.interp(t, [0, .10, .25, .45, .70, .90, 1.0], [0, .62, .95, 1.0, .90, .66, .40])", "return -1.80 + .40 * np.interp(t, [0, .08, .20, .45, .70, .90, 1.0], [0, .55, .85, 1.0, 1.0, .88, .66])")
# ---- normales : la paroi du haut et du pan oblique, brisee pour passer devant l'encadrement de la glace, est eclairee comme un seul plan
rem('''def normales_(o, angle=34.0):''', '''def normale_paroi(P, poignee=False):
    """normale d'une paroi droite, du bord libre a l'arete de la face, en haut et le long du pan oblique ; et part de ces deux cotes en chaque point"""
    r = REL(P); q, d = r[:2].T, r[2]; n = len(d); t = np.stack([(q - S5[i]) @ T5[i] for i in range(5)], 1); dl = r[12]; p, W_ = tranche5(q, *(lambda e, R: (np.stack([e(i, t[:, i])[0] for i in range(5)], 1), [np.stack([e(i, np.full(n, v))[0] for i in range(5)], 1) for v in (-99.0, 99.0)], R))(*cotes5(d, dl, 2)))
    s = sum(W_[:, i] * (np.interp(t[:, i], TP[i][:, 0], TP[i][:, 2]) - LP[i]) / (3.30 + dl - FAC) for i in range(5)); b = _REL[0].lit2(_REL[0].t2, q).astype(float); m = W_ @ N5; N_ = -m[:, :1] * b[:, 6:9] - m[:, 1:] * b[:, 9:12] - s[:, None] * b[:, 3:6]
    if poignee: N_ = _n2(N_) - C.gradient(lambda P: (lambda r: relief_hp(*qv(P), r[2]))(REL(P)), P)
    return _n2(N_), W_[:, 2] + W_[:, 3]


def redresse(o, N_):
    """remplace, sur la paroi du haut et du pan oblique, les normales N_ (une par coin de face) par celles d'une paroi droite"""
    me = o.data; m = len(me.loops); F_ = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; N_ = (N_ @ R).reshape(-1, 3, 3)
    k = lambda P: relief_hp(*qv(P), REL(P)[2]); G = V[F_].mean(1); pg, kg = paroi(REL(G)), k(G); pv, kv = paroi(REL(V)), k(V); bord = lambda P: REL(P)[2] < REL(P)[12] - .02
    for sur, po in ((np.abs(pv) < .02, False), ((np.abs(pv - kv) < .02) & (kv > .004), True)):
        if not sur.any(): continue
        I = np.full(len(V), -1); I[sur] = np.arange(sur.sum()); A, z = normale_paroi(V[sur], po); z = z * bord(V[sur]); f = np.abs(pg - (kg if po else 0)) < .06; f &= (kg > .004) == po
        for c in range(3): j = I[F_[:, c]]; u = np.nonzero(f & (j >= 0))[0]; j = j[u]; u, j = (lambda g: (u[g], j[g]))((N_[u, c] * A[j]).sum(1) > .70); N_[u, c] = _n2(N_[u, c] * (1 - z[j, None]) + A[j] * z[j, None])
    return N_.reshape(-1, 3) @ R.T


def normales_(o, angle=34.0, apres=None):''')
rem("N_ = S_[L]; me.normals_split_custom_set((N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-30)).tolist()); me.update(); return o", "N_ = S_[L]; N_ = N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-30); N_ = apres(o, N_) if apres else N_; me.normals_split_custom_set(N_.tolist()); me.update(); return o")
rem('cache_haut, vives(f_haut, 1))), nom="PP_GARNITURE_HAUT"', 'cache_haut, vives(f_haut, 1)), 34.0, redresse), nom="PP_GARNITURE_HAUT"')
# ---- bascule des diagonales
rem('''def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09):''', '''def bascule(f, V, F_, tours=10):
    """retourne les diagonales qui coupent une crete ou un creux : entre deux triangles voisins, garde celle dont le milieu est le plus pres de la surface f = 0"""
    F_ = F_.copy(); tot = 0
    for _ in range(tours):
        E = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]); O_ = np.concatenate([F_[:, 2], F_[:, 0], F_[:, 1]]); T_ = np.tile(np.arange(len(F_)), 3); k = E.min(1).astype(np.int64) * len(V) + E.max(1); i = np.argsort(k, kind="stable"); s = k[i]; j = np.nonzero(s[1:] == s[:-1])[0]; a, b = i[j], i[j + 1]          # a : premier triangle, arete dans son sens
        A, B_, C_, D_ = E[a, 0], E[a, 1], O_[a], O_[b]; exi = np.isin(np.minimum(C_, D_).astype(np.int64) * len(V) + np.maximum(C_, D_), k); g = np.nonzero(~exi & (C_ != D_) & (E[b, 0] == B_))[0]; A, B_, C_, D_, t0, t1 = A[g], B_[g], C_[g], D_[g], T_[a[g]], T_[b[g]]
        no = lambda p, q, r: np.cross(V[q] - V[p], V[r] - V[p]); n0, n1, m0, m1 = no(A, B_, C_), no(B_, A, D_), no(C_, A, D_), no(D_, B_, C_); l = lambda v: np.maximum(np.linalg.norm(v, axis=1), 1e-12); co = lambda p, q: (p * q).sum(1) / l(p) / l(q)
        e0, e1 = np.abs(f((V[A] + V[B_]) / 2)), np.abs(f((V[C_] + V[D_]) / 2)); mo = n0 / l(n0)[:, None] + n1 / l(n1)[:, None]; ha = lambda n, *p: l(n) / np.max([l(V[x] - V[y]) for x, y in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]))], 0)
        ok = (e0 - e1 > .003) & (co(m0, mo) > .25) & (co(m1, mo) > .25) & (ha(m0, C_, A, D_) > .006) & (ha(m1, D_, B_, C_) > .006); w = np.nonzero(ok)[0]; w = w[np.argsort(-(e0 - e1)[w])]; pris, neuf, n = set(), set(), 0
        for x in w:
            c = (min(C_[x], D_[x]), max(C_[x], D_[x]))
            if t0[x] in pris or t1[x] in pris or c in neuf: continue
            pris |= {t0[x], t1[x]}; neuf.add(c); F_[t0[x]] = (C_[x], A[x], D_[x]); F_[t1[x]] = (D_[x], B_[x], C_[x]); n += 1
        tot += n
        if not n: break
    return F_, tot


def coule_(f, lo, hi, nom, tri, fin, cachee, L, pas=.075, part=.09):''')
rem("    repare(me); V, F_ = lit(); V, m2 = cale(f, V, F_, L, .05); k = cachee(V)\n", '''    repare(me); V, F_ = lit(); V, m2 = cale(f, V, F_, L, .05); F_, nb = bascule(f, V, F_); V, m2 = cale(f, V, F_, L, .05); F_, nc = bascule(f, V, F_); v = bpy.data.meshes.new(nom); v.from_pydata(V.tolist(), [], F_.tolist()); a = o.data; o.data = v; bpy.data.meshes.remove(a); me = o.data; me.name = nom; k = cachee(V)
''')
rem("%d sommets cales sur les aretes puis %d, %d ilots", "%d sommets cales sur les aretes puis %d, %d diagonales retournees, %d ilots")
rem("k[F_].all(1).sum(), m.sum(), m2.sum(), ni,", "k[F_].all(1).sum(), m.sum(), m2.sum(), nb + nc, ni,")
open(B, "w", encoding="utf-8", newline="\n").write(t)
B = "blocs/50_relief.py"; t = open(B, encoding="utf-8").read()
i0 = t.index("(70.0, -1.13), (70.7, -.98)"); i1 = t.index("(94.5, .03), (96.0, .06)"); t = t[:i0] + "(70.0, -1.18), (70.7, -1.08), (71.7, -.86), (72.4, -.76), (73.0, -.67), (74.9, -.42), (76.0, -.33), (78.0, -.26), (80.0, -.22), (85.0, -.15), (91.0, -.08), " + t[i1:]
open(B, "w", encoding="utf-8", newline="\n").write(t); print("ok")
