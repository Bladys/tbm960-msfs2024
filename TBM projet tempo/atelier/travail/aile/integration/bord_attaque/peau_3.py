# plaques : 44 pans dehors, 22 dedans (meme nombre de triangles que 36 / 36)
rempl('''    n = 36; t = lin(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); vis = tete_plate(.165, 9, .005, "vis_peinte", "gris_radiateur", .50, .13); an = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; r = dict(''',
'''    n = 44; t = lin(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); vis = tete_plate(.165, 9, .005, "vis_peinte", "gris_radiateur", .50, .13); an = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; r = dict(''')
rempl('''R = d / 50.8 + .075; o = uv(x, a, "b"); P = np.concatenate([o + c * R, o + c * R * .55]); w = P - o + [0, 20.0 * PLAQUE_RADAR]
    return L + [dict(p=ouverte(Piece().ajoute(PEAU.point(P, .004), an + [tuple(n + i for i in range(n))], [[tuple(w[i]) for i in f] for f in an + [tuple(n + i for i in range(n))]], PEINT)),''',
'''R = d / 50.8 + .075; o = uv(x, a, "b"); P, F = _disque(o, R, c, .55); w = P - o + [0, 20.0 * PLAQUE_RADAR]
    return L + [dict(p=ouverte(Piece().ajoute(PEAU.point(P, .004), F, [[tuple(w[i]) for i in f] for f in F], PEINT)),''')
rempl('''def _plaques(K, n, c, an, vis):''',
'''def _disque(o, R, c, k):
    """disque pose sur la peau : n points au bord (n pair), n / 2 a k R, pour suivre la courbure sans depenser"""
    n, m = len(c), len(c) // 2; return np.concatenate([o + c * R, o + c[::2] * R * k]), [(2 * j, 2 * j + 1, (2 * j + 2) % n, n + (j + 1) % m, n + j) for j in range(m)] + [tuple(range(n, n + m))]


def _plaques(K, n, c, an, vis):''')
rempl('''o = uv(x, a, "b"); P = np.concatenate([o + c * R, o + c * R * .62]); F = an + [tuple(n + i for i in range(n))]; w = P - o + [0, 20.0 * k];''', '''o = uv(x, a, "b"); P, F = _disque(o, R, c, .62); w = P - o + [0, 20.0 * k];''')
# cloison : pied qui s'abaisse au nez et se referme derriere
rempl('''def cloison():''',
'''def pied_cloison(A, s):
    """pied epaissi et cordon de mastic : bande ouverte qui fait le tour de la cloison (contour A, distance s derriere le nez) ; le dessus rentre dans la tole, la hauteur tombe a .07 in au nez, la ou la cloison sort de l'aile"""
    if T.aire(A) < 0: A, s = A[::-1], s[::-1]
    k = np.interp(s, [0, .10, .35, .8, 1.6], [.20, .22, .42, .75, 1.0]); W = T._dehors(A, True); q = .5 + .5 * k; V = np.stack([PEAU.point(A + ((e * q) if e > .01 else np.full(len(A), e))[:, None] * W, h * (k if h > .01 else 1.0) * np.ones(len(A))) for e, h in ((.17, -.03), (.165, .006), (.10, .025), (.05, .07), (.028, .20), (.004, .33), (-.088, .318))], 1)
    V = np.concatenate([V, V[:1]]); i = (len(V) - 1) // 2; ext = PEAU.point(A[i:i + 1] + W[i:i + 1], 1.0)[0] - PEAU.point(A[i:i + 1])[0]; p = nappe(V, PEINT, vers=ext); p.angle = 45.0; return p


def cloison():''')
rempl('''bord=(90., 90.)); a0 = av[1][0]; q = np.radians(lin(-90, 90, 7)); f = lambda x_, a_: uv(x_, a_, "h"); A = np.concatenate([f(X_(a0) + e * np.sin(q), a0 - e + e * np.cos(q)), f(X_(lin(a0 - 2, ar, 9)) + e, lin(a0 - 2, ar, 9)), f(X_(lin(ar, a0 - 2, 9)) - e, lin(ar, a0 - 2, 9))])      # pied epaissi et cordon de mastic tout autour
    pi = T.moulure(PEAU, A, [(-.05, -.03), (.17, -.03), (.165, .006), (.10, .025), (.05, .07), (.028, .20), (.004, .33), (-.05, .33)], PEINT); return [''',
'''bord=(90., 90.)); a0 = av[1][0]; q = np.radians(lin(-90, 90, 7)); f = lambda x_, a_: uv(x_, a_, "h"); a_ = np.r_[a0 - np.array([.35, .8, 1.6, 3.0]), lin(a0 - 7, ar + .05, 7), ar + .015, ar]; g = np.r_[np.full(11, e), e - .015, e - .05]      # le tour du pied : nez rond, flancs, coins rabattus comme ceux de la tole
    aa = np.r_[a0 - e + e * np.cos(q), a_, a_[::-1]]; pi = pied_cloison(f(np.r_[X_(a0) + e * np.sin(q), X_(a_) + g, X_(a_[::-1]) - g[::-1]], aa), a0 - aa); return [''')
rempl('''dict(p=pi, nom="AILE_CLOISON_PIED", libelle="Pied épaissi de la cloison et cordon de mastic", ref="[M] F-HEGM", eclate=(0, 6, 0), atlas="W")]''', '''dict(p=pi, nom="AILE_CLOISON_PIED", libelle="Pied épaissi de la cloison et cordon de mastic", ref="[M] F-HEGM ; [E] nez et bout arrière", eclate=(0, 6, 0), atlas="W", ouvert=1)]''')
