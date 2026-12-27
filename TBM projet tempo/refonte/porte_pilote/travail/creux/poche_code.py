# ------------------------------------------------------------------ poche pour les doigts, au dos de la prise de main, sur la paroi tournee vers la glace [P] principe : deux photos du joueur (930) ; cotes de main [E] demandees le 25/12 ; sur le vrai (t980_pilote_z, hahf_pilote) on voit la, en biais, une ouverture sombre plus courte, 3 in environ, dont l interieur ne se lit pas
PO_Q, PO_L, PO_W = 1.92, 3.75, 1.20                                                   # milieu le long du montant, longueur, largeur, au depart du conge
PO_D = (-2.16, -1.30)                                                                 # profondeurs (sous la peau) des deux bords longs, cote siege et cote glace, au milieu de la prise
PO_H, PO_H2 = .70, .40                                                                # profondeur du fond principal, et de la marche du bout bas, sous le plan moyen du bord
PO_R, PO_RF = .09, .15                                                                # conge du bord, conge du fond
PO_PENTE = (6.0, 25.0, 13.0)                                                          # depouille des flancs, en degres : cote siege (celui que les doigts tirent), cote glace, bouts
PO_M, PO_RAMPE = .80, .42                                                            # longueur de la marche depuis le bout bas, longueur de la pente entre les deux niveaux
_PO = {}


def _paroi_nue(P): return paroi_m(P, REL(P))


def rep_poche():
    """repere de la poche : origine au milieu, colonnes = le long du montant (vers le bas), en travers (vers la glace), normale sortante ; plan moyen de la paroi sous le bord ; et son sens (1 : direct)"""
    if "M" in _PO: return _PO["M"]

    def pt(q0, d0):
        p = np.array([20.0, 22.2 - .588 * q0, -129.2 + .809 * q0]); g = lambda P: np.stack([_paroi_nue(P), qv(P)[0] - q0, REL(P)[2] - d0], 1)
        for _ in range(60): f = g(p[None])[0]; J = np.stack([(g((p + e)[None])[0] - f) / .02 for e in np.eye(3) * .02], 1); s = np.linalg.lstsq(J, -f, rcond=None)[0]; p = p + s * min(1, .5 / max(np.linalg.norm(s), 1e-9))
        return p
    h = PO_L / 2 - .4; A, B_ = [np.array([pt(PO_Q + k, d) for k in (-h, -h / 2, 0, h / 2, h)]) for d in PO_D]; Q = np.concatenate([A, B_]); o = (A.mean(0) + B_.mean(0)) / 2; n = np.linalg.svd(Q - o)[2][2]; n = n if n @ C.gradient(_paroi_nue, o[None], .03)[0] > 0 else -n
    s = A[-1] - A[0] + B_[-1] - B_[0]; s = _n(s - (s @ n) * n); t = np.cross(n, s); sg = np.sign(t @ (B_.mean(0) - A.mean(0))); _PO["M"] = (o, np.stack([s, t * sg, n], 1), sg); return _PO["M"]


def z_paroi(X_):
    """hauteur de la paroi au-dessus du plan de la poche, aux points (s, t)"""
    o, R, _ = rep_poche(); P = o + X_ @ R[:, :2].T; z = np.zeros(len(X_)); n = R[:, 2]
    for _ in range(25): f = _paroi_nue(P + z[:, None] * n); g = (_paroi_nue(P + (z + .02)[:, None] * n) - f) / .02; z = z - np.clip(f / np.where(np.abs(g) < .2, .2, g), -.15, .15)
    return z


def n_paroi(X_):
    """normale de la paroi, dans le repere de la poche, moyennee sur la taille d'une facette comme dans redresse"""
    o, R, _ = rep_poche(); G = 0
    for r, m in ((0, 1), (.15, 6)):
        for u in range(m): Y = X_ + r * np.array([math.cos(u * 60 * RAD), math.sin(u * 60 * RAD)]); G = G + _n2(C.gradient(_paroi_nue, o + Y @ R[:, :2].T + z_paroi(Y)[:, None] * R[:, 2], .02))
    return _n2(G) @ R


def tour_poche():
    """stations du bord : points (s, t) et direction du dedans ; quatorze pas par demi-cercle, plus serrees au droit de la pente"""
    r = PO_W / 2; l = PO_L / 2 - r; e = PO_L / 2 - PO_M; S_ = np.unique(np.round(np.r_[np.linspace(-l, e - PO_RAMPE, 7), np.linspace(e - PO_RAMPE, l, 7)], 4)); a = np.arange(1, 14) / 14 * PI_; m = len(S_)
    X_ = [(s, -r) for s in S_] + [(l + r * math.sin(v), -r * math.cos(v)) for v in a] + [(s, r) for s in S_[::-1]] + [(-l - r * math.sin(v), r * math.cos(v)) for v in a]; return np.array(X_), np.array([(0, 1.0)] * m + [(-math.sin(v), math.cos(v)) for v in a] + [(0, -1.0)] * m + [(math.sin(v), -math.cos(v)) for v in a])


def fond_poche(X_):
    """hauteur du fond : plat au niveau principal, qui finit en demi-cercle ; au-dela, pente douce puis marche moins profonde"""
    X_ = np.asarray(X_, float); d = np.where(X_[:, 0] > PO_C, np.hypot(X_[:, 0] - PO_C, .80 * X_[:, 1]) - PO_RB, -PO_RB); return -PO_H + (PO_H - PO_H2) * lisse_(d, 0, PO_RAMPE)


PO_RB = PO_W / 2 - .12; PO_C = PO_L / 2 - PO_M - PO_RAMPE - PO_RB + .30                 # demi-cercle ou finit le fond principal : rayon, centre


def n_fond(X_): X_ = np.asarray(X_, float); f = lambda *d: (fond_poche(X_ + d) - fond_poche(X_ - np.array(d))) / .04; return _n2(np.stack([-f(.02, 0), -f(0, .02), np.ones(len(X_))], 1))


def anneaux_poche():
    """surface de la poche : anneaux du bord au fond (stations, anneaux, 3) et leurs normales exactes, dans le repere de la poche"""
    if "A" in _PO: return _PO["A"]
    X_, N_ = tour_poche(); nw = n_paroi(X_); n = len(X_); w = N_[:, 1]; al = np.where(w > 0, PO_PENTE[2] + (PO_PENTE[0] - PO_PENTE[2]) * lisse_(w, 0, 1), PO_PENTE[2] + (PO_PENTE[1] - PO_PENTE[2]) * lisse_(-w, 0, 1)) * RAD          # w = 1 cote siege, -1 cote glace
    m3 = np.c_[N_, np.zeros(n)]; k = np.array([0, 0, 1.0]); co, si = np.cos(al)[:, None], np.sin(al)[:, None]; fl = m3 * co + k * si; ba = m3 * si - k * co; tour = lambda a, b: (np.arccos(np.clip((a * b).sum(1), -1, 1)), _n2(b - (a * b).sum(1)[:, None] * a))          # normale du flanc, direction de descente

    def arc(P, n0, n1, r, m, s):
        """conge de rayon r tangent en P a la normale n0, jusqu'a la normale n1 ; s = 1 bombe, -1 creux"""
        an, b = tour(n0, n1); c = P - s * r * n0; g = [n0 * np.cos(an * i / m)[:, None] + b * np.sin(an * i / m)[:, None] for i in range(m + 1)]; return [c + s * r * v for v in g], g
    L, G = arc(np.c_[X_, z_paroi(X_)], nw, fl, PO_R, 4, 1); h = np.full(n, .3); tf = np.tan((PI_ / 2 - al) / 2) * PO_RF
    for _ in range(60): P2 = L[4] + h[:, None] * ba; e = P2 + tf[:, None] * (ba + m3); h = np.clip(h + .7 * (e[:, 2] - fond_poche(e[:, :2])) / co[:, 0], .02, 1.5)          # le conge du fond arrive pile a sa hauteur
    a, b = arc(L[4] + h[:, None] * ba, fl, np.tile(k, (n, 1)), PO_RF, 3, -1); L, G = L + a, G + b; nf = n_fond(L[-1][:, :2]); L[-1][:, 2] = fond_poche(L[-1][:, :2]); G[-1] = nf; G[-2] = _n2(G[-2] + .5 * (nf - k)); _PO["A"] = (np.stack(L, 1), np.stack(G, 1)); return _PO["A"]


def _dans(P, C_):
    """points P dans le polygone C_"""
    x, y = P[:, :1], P[:, 1:2]; a, b = C_, np.roll(C_, -1, 0); d = b[:, 1] - a[:, 1]; return (((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(d == 0, 1e-12, d) + a[:, 0])).sum(1) % 2 == 1


def _pave(bord, trou=None, semis=None):
    """triangles du plan, sens direct, entre le contour bord et le contour trou, par les points semis ; les indices suivent bord, trou, semis"""
    from mathutils.geometry import delaunay_2d_cdt
    X_ = np.concatenate([q for q in (bord, trou, semis) if q is not None and len(q)]); n, m = len(bord), 0 if trou is None else len(trou); E = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % m) for i in range(m)]
    v, _, f, ov, _, _ = delaunay_2d_cdt([tuple(map(float, x)) for x in X_], E, [], 0, 1e-7); assert len(v) == len(X_) and all(len(o) == 1 for o in ov), "poche : contours qui se croisent"
    f = np.array([[ov[i][0] for i in t] for t in f]); c = X_[f].mean(1); k = _dans(c, bord)
    if m: k &= ~_dans(c, trou)
    f = f[k]; u, w = X_[f[:, 1]] - X_[f[:, 0]], X_[f[:, 2]] - X_[f[:, 0]]; s = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0] < 0; f[s] = f[s][:, ::-1]; return f


def _stade(X_, m=0.0): r = PO_W / 2; return np.hypot(np.maximum(np.abs(X_[:, 0]) - PO_L / 2 + r, 0), X_[:, 1]) - r - m          # distance signee, dans le plan, au contour de la poche elargi de m


def _trou(F_, Q, choix, m):
    """retire les triangles choisis qui touchent la poche elargie de m ; rend les triangles gardes et le contour du trou, dans l'ordre"""
    k = np.nonzero(choix)[0]; g = np.array([(i, j, 24 - i - j) for i in range(25) for j in range(25 - i)]) / 24; d = np.array([_stade(g @ t, m).min() for t in Q[F_[k]][:, :, :2]]); ote = np.zeros(len(F_), bool); ote[k[d < 0]] = True; E = set()
    for t in F_[ote].tolist():
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.remove((b, a)) if (b, a) in E else E.add((a, b))
    S_ = dict(E); L = [next(iter(S_))]
    while S_[L[-1]] != L[0] and len(L) <= len(E): L.append(S_[L[-1]])
    assert len(L) == len(E), "poche : contour du trou pince ou double"; return F_[~ote], np.array(L), int(ote.sum())


def affine_prise(V, F_, n=150, tol=.004):
    """coupe en deux, une fois la reduction faite, les aretes de la prise de main et du tour des reperes qui s'ecartent le plus de la surface exacte, et pose leur milieu dessus : sa silhouette reste une courbe ; n coupes au plus"""
    V, F_ = [tuple(v) for v in V], F_.tolist(); fait = 0
    for _ in range(12):
        E = {}
        for i, t in enumerate(F_):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.setdefault((min(a, b), max(a, b)), []).append(i)
        A = np.array(list(E)); X_ = np.array(V); M = (X_[A[:, 0]] + X_[A[:, 1]]) / 2; k = np.nonzero((bosse_pm(M, REL(M)) > .015) | (np.min([np.linalg.norm(M - m[:3, 3], axis=1) for m in _REP["voyants"]], 0) < .75))[0]; dos = cache_haut(X_[A[k, 0]]) & cache_haut(X_[A[k, 1]]); Q = M[k].copy()          # dos : peau interieure, a peine suivie, mais qui ne doit pas ressortir
        for _ in range(4): g = C.gradient(f_haut, Q, .02); Q -= np.clip(f_haut(Q) / np.maximum((g * g).sum(1), .2), -.05, .05)[:, None] * g
        e = np.linalg.norm(Q - M[k], axis=1); e = np.where(dos, np.where(e > .05, e, 0), e); e[np.abs(f_haut(Q)) > .004] = 0; l = np.linalg.norm(X_[A[k, 0]] - X_[A[k, 1]], axis=1); pris, n0 = set(), fait
        for j in np.argsort(-e):
            c = tuple(A[k[j]].tolist()); T_ = E[c]
            if fait >= n or e[j] < tol or e[j] > (.4 if dos[j] else .12) * l[j] or l[j] < .16: continue
            if len(T_) != 2 or pris & set(T_): continue
            pris |= set(T_); m = len(V); V.append(tuple(Q[j])); fait += 1
            for i in T_: t = F_[i]; r = next(r for r in range(3) if t[r] not in c); p, a, b = t[r], t[(r + 1) % 3], t[(r + 2) % 3]; F_[i] = [p, a, m]; F_.append([p, m, b])
        if fait == n0: break
    print("      prise de main : %d aretes coupees et posees sur la surface exacte" % fait, flush=True); V, F_ = np.array(V), np.array(F_); g = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8; T_ = F_[cache_haut(V)[F_].all(1)]; X_ = np.einsum("gk,tkc->tgc", g, V[T_]); X_ = X_[(np.abs(qv(X_.mean(1))[0] - 1.8) < 3.2) & (X_[:, :, 1].min(1) > 16)].reshape(-1, 3); r = REL(X_); d = np.maximum(paroi_m(X_, r), tronc(r, True)[1]); d[(r[2] > -.9) | (np.abs(r[4]) > 1.2)] = -9; print("      dos de la peau : au plus pres de la face vue %.3f in, en %s" % (-d.max(), np.round(X_[d.argmax()], 2)), flush=True); return V, F_


def greffe_poche(V, F_):
    """remplace, dans la garniture deja reduite, le morceau de paroi de la poche par son bord et ses anneaux exacts, et le dos de la peau par une coque ; tout le reste garde ses sommets"""

    V, F_ = affine_prise(V, F_); o, R, sg = rep_poche(); A, G = anneaux_poche(); n, m = A.shape[:2]; Q = (V - o) @ R; H_ = lambda q: o + q @ R.T; n0 = len(F_); rev = lambda f, s=1: f if s * sg > 0 else f[:, ::-1]

    def faces(F_, s, z0, z1):
        """faces de la paroi (s = 1) ou du dos de sa peau (s = -1), entre les hauteurs z0 et z1 au-dessus d'elle"""
        T_ = V[F_]; c = Q[F_].mean(1); k = np.nonzero((s * (_n2(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])) @ R[:, 2]) > .3) & (np.abs(c[:, 0]) < PO_L) & (np.abs(c[:, 1]) < 1.8) & (np.abs(c[:, 2]) < 1))[0]; z = c[k, 2] - z_paroi(c[k, :2]); r = np.zeros(len(F_), bool); r[k[(z > z0) & (z < z1)]] = True; return r
    F_, C1, a1 = _trou(F_, Q, faces(F_, 1, -.06, .06), .07); F_, C2, a2 = _trou(F_, Q, faces(F_, -1, -.36, -.08), .015); Vn, Fn, b = [V], [F_], [len(V)]

    def pose(X_, f): Vn.append(H_(X_)) if len(X_) else None; b.append(b[-1] + len(X_)); Fn.append(f)
    X0, N_ = tour_poche(); loin = lambda P, C_: np.min([np.linalg.norm(P[:, None] - (C_ * (1 - s) + np.roll(C_, -1, 0) * s)[None], axis=2).min(1) for s in np.arange(8) / 8], 0); trie = lambda g, C_, e: (lambda g: g[loin(g, C_) > e])(g[_dans(g, C_)])
    bo = Q[C1, :2]; g = np.stack(np.meshgrid(np.arange(-PO_L / 2 - .6, PO_L / 2 + .7, .32), np.arange(-1.2, 1.3, .20), indexing="ij"), -1).reshape(-1, 2); g = trie(np.concatenate([(X0 - .15 * N_)[::2], g[_stade(g) > .28]]), bo, .08)          # raccord a la paroi
    i, j = np.arange(n), (np.arange(n) + 1) % n; u, w = X0[1] - X0[0], N_[0]; se = 1 if u[0] * w[1] - u[1] * w[0] > 0 else -1; bandes_ = lambda i, j, m: np.concatenate([np.stack(t, 1) for k in range(m - 1) for t in ((i * m + k, j * m + k, j * m + k + 1), (i * m + k, j * m + k + 1, i * m + k + 1))])
    B0 = b[-1]; pose(A.reshape(-1, 3), B0 + rev(bandes_(i, j, m), se)); f = _pave(bo, X0, g); fr = len(f); I = np.r_[C1, B0 + i * m, b[-1] + np.arange(len(g))]; pose(np.c_[g, z_paroi(g)], rev(I[f]))
    Xf = A[:, -1, :2]; s = trie(np.array([(PO_C + (PO_RB + PO_RAMPE * u) * math.cos(v * RAD), (PO_RB + PO_RAMPE * u) / .80 * math.sin(v * RAD)) for u in (0, .2, .4, .6, .8, 1.0) for v in range(-60, 61, 15)] + [(x, 0.0) for x in np.arange(-PO_L / 2 + .7, PO_C + .3, .8)]), Xf, .07); I = np.r_[B0 + i * m + m - 1, b[-1] + np.arange(len(s))]; pose(np.c_[s, fond_poche(s)], rev(I[_pave(Xf, None, s)]))          # fond
    B_ = (A - .05 * G)[::2]; z = z_paroi(X0[::2]) - .20; K_ = np.stack([np.c_[B_[:, 4, :2], z], np.c_[B_[:, 5, :2], np.minimum(B_[:, 5, 2], z - .02)], B_[:, 7], B_[:, 8]], 1); K_[:, 2:, 2] = np.minimum(K_[:, 2:, 2], K_[:, 1:2, 2] - .01); i = np.arange(len(K_)); j = np.roll(i, -1); B1 = b[-1]; pose(K_.reshape(-1, 3), B1 + rev(bandes_(i, j, 4), -se))          # dos : coque a .05 in derriere, une station sur deux
    pose([], rev(np.r_[C2, B1 + i * 4][_pave(Q[C2, :2], K_[:, 0, :2])], -1)); pose([], rev(B1 + i[_pave(K_[:, 3, :2])] * 4 + 3, -1))
    _PO["V"], _PO["N"] = H_(np.concatenate([A.reshape(-1, 3), np.c_[s, fond_poche(s)]])), np.concatenate([G.reshape(-1, 3), n_fond(s)]) @ R.T; V, F_ = np.concatenate(Vn), np.concatenate(Fn); u = np.unique(F_); q = np.full(len(V), -1); q[u] = np.arange(len(u))
    print("      poche : %d triangles otes devant, %d derriere, %d ajoutes dont %d de raccord, bilan %+d ; %.2f in au plus profond sous le bord" % (a1, a2, sum(len(x) for x in Fn[1:]), fr, len(F_) - n0, (A[:, 0, 2] - A[:, -1, 2]).max()), flush=True); return V[u], q[F_]


def normales_poche(suite):
    """pose apres toutes les autres les normales exactes de la poche, sur ses propres sommets"""
    def pose(o, N_):
        N_ = np.array(suite(o, N_)); me = o.data; F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; k = np.full(len(V), -1)
        for i, p in enumerate(_PO["V"]): d = np.abs(V - p).max(1); j = int(d.argmin()); k[j] = i if d[j] < 2e-3 else k[j]
        j = k[F_]; u = j >= 0; N_[u] = _PO["N"][j[u]] @ R.T; return N_
    return pose


def normales_reperes(suite, f, noms, R0=.8):
    """autour des reperes ronds, la normale de la face sans leurs logements : la nappe reste lisse jusqu'a la bague"""
    def pose(o, N_):
        N_ = np.array(suite(o, N_)).reshape(-1, 3, 3) if suite else np.array(N_).reshape(-1, 3, 3); me = o.data; F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; c = V[F_].mean(1); L = [m for n in noms for m in (_REP[n] if isinstance(_REP[n], list) else [_REP[n]])]
        k = np.nonzero(np.min([np.linalg.norm(c - m[:3, 3], axis=1) for m in L], 0) < R0 + .5)[0]; k = k[(np.abs(f(V[F_[k]].reshape(-1, 3), 1)).reshape(-1, 3) < .02).all(1)]; Q = V[F_[k]].reshape(-1, 3); g = _n2(np.mean([_n2(np.stack([f(Q + e, 1) - f(Q - e, 1) for e in np.eye(3) * h], 1)) for h in (.03, .08)], 0)); w = 1 - lisse_(np.min([np.linalg.norm(Q - m[:3, 3], axis=1) for m in L], 0), R0, R0 + .5); n = N_[k].reshape(-1, 3) @ R; T_ = V[F_[k]]; t = np.repeat(_n2(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])), 3, 0); w = w * ((g * t).sum(1) > .5); N_[k] = (_n2(n * (1 - w[:, None]) + g * w[:, None]) @ R.T).reshape(-1, 3, 3); return N_.reshape(-1, 3)
    return pose


def normales_dessus(suite):
    """dessus de l'accoudoir : normales du coussin seul, sans la coupe de la paroi, pour qu'aucune facette ne s'assombrisse le long d'elle"""
    def pose(o, N_):
        N_ = np.array(suite(o, N_)).reshape(-1, 3, 3); me = o.data; F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; T_ = V[F_]; t = _n2(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); f = lambda P: f_acc(P, 2)
        k = np.nonzero((t[:, 1] > .75) & (np.abs(f(T_.reshape(-1, 3))).reshape(-1, 3) < .03).all(1))[0]; Q = T_[k].reshape(-1, 3); N_[k] = (_n2(np.mean([_n2(np.stack([f(Q + e) - f(Q - e) for e in np.eye(3) * h], 1)) for h in (.05, .15)], 0)) @ R.T).reshape(-1, 3, 3); return N_.reshape(-1, 3)
    return pose


def normales_nappe(suite, clair):
    """les facettes couchees sur la face prennent a leurs coins la normale de la face seule, sans le tournant du chant : la nappe reste calme jusqu'a lui, et le tournant se raccorde a elle"""
    def pose(o, N_):
        N_ = np.array(suite(o, N_)).reshape(-1, 3, 3); me = o.data; F_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F_); F_ = F_.reshape(-1, 3); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); R = VERS_BLENDER[:3, :3]; V = (V.reshape(-1, 3) / IN) @ R; T_ = V[F_]; t = _n2(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); r = REL(V); fa = tronc(r, clair)[1]; f = lambda P: tronc(REL(P), clair)[1]
        k = np.nonzero((np.abs(fa) < .10) & (tronc(r, clair)[0] > -1.6))[0]
        if clair: k = k[(paroi_m(V[k], r[:, k]) < -.7) & (np.abs(bosse_pm(V[k], r[:, k])) < .01) & (r[17, k] < .01) & ((V[k, 2] < -139.0) | (V[k, 1] > 22.0))]
        G = np.zeros((len(V), 3)); G[k] = _n2(np.mean([_n2(np.stack([f(V[k] + e) - f(V[k] - e) for e in np.eye(3) * h], 1)) for h in (.06, .18)], 0)); touche = np.zeros(len(V), bool); a = (G[F_] * t[:, None]).sum(2) > .97; touche[F_[a]] = True; touche &= np.abs(fa) < .03          # sommets d'au moins une facette couchee sur la face
        u = touche[F_] & ((N_ @ R * G[F_]).sum(2) > .75) | a; N_[u] = G[F_][u] @ R.T; print("      nappe : %d coins a la normale de la face" % u.sum(), flush=True); return N_.reshape(-1, 3)
    return pose


