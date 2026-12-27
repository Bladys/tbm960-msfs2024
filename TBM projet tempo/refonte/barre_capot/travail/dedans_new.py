# ------------------------------------------------------------------ interieur des portes et du capot avant
OLIVE = "olive_porte"                                                                                         # [V] dedans des portes : un seul brun olive (934, 846, 854)
NERVURES = ((lambda l, c: sl(l, c) + 3.66, 2.73, 5.15, 1.20, 1.30), (lambda l, c: sl(l, c) + 18.71, 2.53, 4.90, 1.10, 1.30), (lambda l, c: sarl(l) - 3.64, 2.42, 4.68, 1.05, 1.02))      # [V] pied avant (station selon la longueur curviligne), largeur, bout droit pres de la charniere, semelles devant et derriere ; pieds a s 36,0 / 51,1 / 66,6
H_NERVURE, H_RAIDISSEUR, K_RAIDISSEUR = .52, .56, (2.62, 3.70)                                                # hauteurs ; raidisseur du bas : ses deux pieds, comptes du bord libre ; sa crete a 2,7 in du bord [V]
FLANC = ((0, 0), (.085, .22), (.20, .76), (.29, .93), (.42, 1.0))                                             # flanc doux et arete arrondie d'une nervure : (chemin depuis le pied, part de la hauteur)


@lru_cache(None)
def _table_peau():
    S = np.arange(31.0, 71.6, .5); D = np.array([demi(float(s)) for s in S]); return S, D, np.array([longueur(d) for d in D])


def _sur_peau(s, l, c=1):
    """Comme pt et normale, pour des tableaux entiers : points de la peau et normales sortantes."""
    S, D, L = _table_peau(); s, l = np.broadcast_arrays(np.asarray(s, float), np.asarray(l, float)); f = s.shape; s, l = s.ravel(), l.ravel()

    def P(s, l):
        i = np.clip(((s - S[0]) / .5).astype(int), 0, len(S) - 2); t = ((s - S[i]) / .5)[:, None]; q = [np.array([[np.interp(b, L[a], D[a][:, k]) for k in (0, 1)] for a, b in zip(i + j, l)]) for j in (0, 1)]; return np.c_[q[0] * (1 - t) + q[1] * t, A_S - s]
    p = P(s, l); n = np.cross(P(s, l + .12) - P(s, l - .12), P(s + .25, l) - P(s - .25, l)); n /= np.linalg.norm(n, axis=1)[:, None]; n *= np.where((n * np.c_[p[:, 0], p[:, 1] + 5.0, np.zeros(len(p))]).sum(1) > 0, 1, -1)[:, None]; k = np.array([c, 1, 1.0]); return (p * k).reshape(*f, 3), (n * k).reshape(*f, 3)


def _bosse(w, w0, w1, h, e=.03):
    """Section d'une nervure en omega et de ses semelles d'epaisseur e : [(u, hauteur)], u compte du pied avant."""
    m = [(-.09, e)] + [(u, e + (h - e) * z) for u, z in FLANC]; return [(-w0 - .035, 0), (-w0, e)] + m + [(w - u, z) for u, z in m[::-1]] + [(w + w1, e), (w + w1 + .035, 0)]


def dedans_porte(c=1):
    """Face interieure d'une porte, d'une seule nappe : fond, trois nervures en omega a semelles minces, raidisseur le long du bord libre, bourrelet du tour et retour sur le chant. Rien ne se croise : ni bande, ni dent. Releve sur la video (865, 906, 874, 934, 846), camera recalee."""
    J = JEU + .010; S = _table_peau()[0]; yb = lambda s: yd(np.clip(s, 32, 69.4)) + J; tab = lambda f: (lambda T: (lambda s: np.interp(s, S, T)))(np.array([f(float(s)) for s in S])); haut_ = tab(lambda s: abscisse(s, x=X_BANDE + J))
    AV, AR_ = (lambda l: sl(l, c) + J), (lambda l: sarl(l) - J); N = NERVURES; B = [_bosse(w, w0, w1, H_NERVURE) for _, w, _, w0, w1 in N]; k0, k1 = K_RAIDISSEUR
    # colonnes : stations selon la longueur curviligne
    entre = lambda f, g, n: [(lambda l, t=t: f(l) * (1 - t) + g(l) * t) for t in np.linspace(0, 1, n + 2)[1:-1]]; pied = lambda j, u: (lambda l: N[j][0](l, c) + u)
    col = [lambda l, d=d: AV(l) + d for d in (0, .035, .40, .47, .72, .98)] + [pied(0, u) for u, _ in B[0]] + entre(pied(0, B[0][-1][0]), pied(1, B[1][0][0]), 3) + [pied(1, u) for u, _ in B[1]] + entre(pied(1, B[1][-1][0]), pied(2, B[2][0][0]), 3) + [pied(2, u) for u, _ in B[2] if u < N[2][1] + .6] + [lambda l, d=d: AR_(l) - d for d in (.47, .40, .035, 0)]
    # lignes : du bord de la charniere au bord libre ; au milieu, resserrees ou la peau tourne
    l0 = lambda s: np.interp(s, (37.4, 52.4, 67.0), [n[2] for n in N]); K_ = [3.95, k1 + .03] + [k1 - u for u, _ in FLANC] + [k0 + u for u, _ in FLANC[::-1]] + [k0 - .03, 1.55, .54, .47, .40, .035, 0]; bas_ = [tab(lambda s, k=k: abscisse(s, y=float(yb(s)) + k)) for k in K_]
    X = np.linspace(5.2, float(bas_[0](50.0)), 120); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_sur_peau(50.0, X)[1], axis=0), axis=1) ** .55 + .012)]; T = np.interp(np.linspace(0, 1, 19), a / a[-1], (X - X[0]) / (X[-1] - X[0]))[1:-1]
    lig = [lambda s, d=d: haut_(s) + d for d in (0, .55)] + [lambda s, d=d: l0(s) + d for d in (-.335, -.30, -.07, .02, .10, .19, .32)] + [lambda s, t=t: (l0(s) + .32) * (1 - t) + bas_[0](s) * t for t in T] + bas_; m, n = len(lig), len(col); s, l = np.full((m, n), 50.0), np.full((m, n), 14.0)
    for _ in range(7):
        s = np.stack([np.asarray(f(l[:, j]), float) for j, f in enumerate(col)], 1); l = np.stack([np.asarray(g(s[i]), float) for i, g in enumerate(lig)])
    P, no = _sur_peau(s, l, c); k = P[..., 1] - yb(s); av, ar = s - np.stack([AV(q) for q in l]), np.stack([AR_(q) for q in l]) - s; H = []
    for j, (n_, b) in enumerate(zip(N, B)):
        u = s - np.stack([n_[0](q, c) for q in l]); z = np.interp(u, [q[0] for q in b], [q[1] for q in b]); f = np.minimum(z, .03); plat = 1 - .64 * np.interp(l, (21.3, 22.4, 24.9, 26.0), (0, 1, 1, 0)) if j == 2 else 1.0      # la troisieme s'aplatit devant le noeud du bati, a 0,40 in de la peau [E]
        H.append((f * np.interp(l - n_[2], (-.335, -.30), (0, 1)) + (z - f) * np.interp(l - n_[2], (-.07, .02, .10, .19, .32), (0, .16, .72, .93, 1.0)) * plat) * np.interp(k, (k0 + .29, k0 + .42), (0, 1)))
    H.append(H_RAIDISSEUR * np.interp(k, [k0 + u for u, _ in FLANC] + [k1 - u for u, _ in FLANC[::-1]], [z for _, z in FLANC] + [z for _, z in FLANC[::-1]]) * np.interp(av, (.47, .72, .98), (0, .8, 1)) * np.interp(ar, (1.10, 1.24, 1.40), (0, .8, 1)))
    for d, h in ((k, .15), (av, .11), (ar, .11)): H.append(np.interp(d, (0, .035, .40, .47), (h - .03, h, h, 0)))                                  # bourrelet du tour : le stratifie s'epaissit au bord
    H = sum(np.maximum(h, 0) ** 5 for h in H) ** .2; Q, R0 = P - no * (EP + H)[..., None], P - no * .05                                          # R0 : pied du retour, derriere le chant de la peau
    G = np.concatenate([R0[:1], Q, R0[-1:]]); bord = lambda j: np.concatenate([R0[:1, j], R0[:, j], R0[-1:, j]])[:, None]; G = np.concatenate([bord(0), G, bord(-1)], 1); m, n = G.shape[:2]
    U = np.c_[np.zeros(m), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)]; U = U - U[:, n // 2][:, None]; W = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1) if not (i in (0, m - 2) and j in (0, n - 2))]; X = G.reshape(-1, 3); q = (m // 2 * n + n // 2, m // 2 * n + n // 2 + 1, (m // 2 + 1) * n + n // 2)      # aux coins du retour, rien a fermer
    if np.cross(X[q[1]] - X[q[0]], X[q[2]] - X[q[0]]) @ no[m // 2 - 1, n // 2 - 1] > 0: F = [f[::-1] for f in F]
    return garde_sens(Piece().ajoute(X, F, [[(U[a // n, a % n], W[a // n]) for a in f] for f in F], OLIVE))


def raidisseurs(c=1):
    """Tout le dedans d'une porte : la face interieure et ses nervures, la feuille de charniere a noeuds, le crochet du bas, la coupelle au dos de la prise d'air."""
    p = dedans_porte(c) + feuille_charniere(c) + crochet_bas(c); return p + coupelle_event(c) if c > 0 else p


def coupelle_event(c=1):
    """Coupelle gris vert au dos de la prise d'air en demi-dome [V] (934) : calotte emboutie, bord plat rivete a la peau ; a gauche seulement, comme la prise."""
    s, y, r, h, f = 59.42, -.30, .80, .46, "primaire_vert"; M = _ici(s, y, c, EP); n = 24; pr = [(h, 0), (h - .02, r * .36), (h - .09, r * .64), (h - .22, r * .86), (.075, r * .975), (.035, r + .035), (.035, r + .20), (.0, r + .20)][::-1]
    return garde_sens(revolution(pr, n, f, seuil=60).T(M)) + aux(_rivet(.055, .035, 7, "visserie"), [polaire(r + .12, a) for a in (45, 135, 225, 315)], .034).T(M)


