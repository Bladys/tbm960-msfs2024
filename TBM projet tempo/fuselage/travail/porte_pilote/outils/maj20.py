from rempl import rempl
t = open("blocs/60_champs.py", encoding="utf8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
r("def u2(a, b, r): return -i2(-a, -b, r)\n", '''def u2(a, b, r): return -i2(-a, -b, r)


def c2(a, b, c):
    """intersection a chanfrein : c, retrait du chanfrein sur chaque face"""
    return np.maximum(np.maximum(a, b), (a + b + c) * .70710678)
''')
r("if clair: a = np.where(", "if clair: a = np.where("); r("ch = np.maximum(ch, e - (a * (1 - r[13]) + np.maximum(-.93 * d - 1.49, -.2) * r[13]))", "ch = i2(ch, e - (a * (1 - r[13]) + np.maximum(-.93 * d - 1.49, -.2) * r[13]), R_LIN)")
r("def tronc(r, clair):", "R_LIN = .35                                                                          # arrondi du chant contre le passage du linteau\n\n\ndef tronc(r, clair):")
# creux, poche, renfoncement : aretes a chanfrein
r("lim_face(a) - .03; h = xf - xh", "lim_face(a) + .05; h = xf - xh")
i = t.index("def f_bas(P, nu=0):"); j = t.index("_NZ = C._polygone(")
t = t[:i] + '''CH_BAS = .07                                                                         # chanfrein des evidements de la partie foncee


def f_bas(P, nu=0):
    """garniture foncee ; nu = 1 : sans les fentes ; 2 : sans la coupe de la limite non plus ; 3, 4, 5, 6 : arretee avant le creux, la poche, le renfoncement, les logements"""
    r = REL(P); ch, fa, dos = tronc(r, False); f = i2(ch, fa, np.interp(P[:, 2], [-126.0, -120.0], [.38, .22]))
    for g in BOSSE_BAS: f = u2(f, g(P), .25)
    f = np.maximum(f, dos); f = f if nu == 2 else i2(f, .0175 + vers_clair(P, r), .05)
    for k, g in ((3, f_creux), (4, f_poche), (5, f_marche)):
        if nu == k: return f
        f = c2(f, -g(P), CH_BAS)
    if nu == 6: return f
    for g in LOGE_BAS: f = np.maximum(f, -g(P))
    for g in (() if nu else TROUS_BAS): f = i2(f, -g(P), .02)
    return f


def loge_(o, R_, x):
    """logement rond d'une commande : axe x, centre o, rayon R_, fond a x"""
    return lambda P: np.maximum(np.hypot(P[:, 1] - o[1], P[:, 2] - o[2]) - R_, P[:, 0] - x)


LOGE_BAS = [loge_(MV.BOUTON, .62, 24.05), loge_(MV.INT, .935, x_fond(MV.INT[2]) + .26)]                    # logements du bouton et du socle du levier


''' + t[j:]
r('''    f = u2((y - np.interp(a, _AF, _YT) - t * np.clip(x - 20.9, 0, 3.0)) * .97, nez, 1.15); f = i2(f, D - np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34]) - d, .24); f = i2(f, np.interp(a, _AF, _YB) - y, .18); f = i2(f, f_av(P), .10); f = np.maximum(f, x - x_fond(a) - .14)''',
  '''    f = u2((y - np.interp(a, _AF, _YT) - t * np.clip(x - 20.9, 0, 3.0)) * .97, nez, 1.15); f = i2(f, D - np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34]) - d, .24)
    if nu == 3: return f
    f = c2(f, np.interp(a, _AF, _YB) - y, .07)
    if nu == 4: return f
    f = c2(f, f_av(P), .06); f = np.maximum(f, x - x_fond(a) - .14)''')
r('''    r = REL(P); d, D = r[2], r[10]; x, y, a = P.T; q = (P - NEZ_P)''', '''    """accoudoir ; nu = 1 : sans les logements ; 3, 4 : arrete avant le dessous, le bout avant"""
    r = REL(P); d, D = r[2], r[10]; x, y, a = P.T; q = (P - NEZ_P)''')
i = t.index("def vives(f, clair=0):"); j = t.index("def coule_(f, lo, hi")
t = t[:i] + '''def vives(f, clair=0):
    """aretes vives d'une garniture : (surface, coupe, chanfrein), pour la limite clair / fonce, les creux et chaque evidement"""
    L = [(lambda P: f(P, 2), lambda P: .0175 - clair * vers_clair(P, REL(P)), 0)] if clair else []; nu = lambda P: f(P, 1)
    if f is f_haut: L += [(nu, lambda P: f_poignee(P, REL(P), np.full(len(P), -9.0))[1], 0), (nu, lambda P: fente_air(P, paroi(REL(P))), 0)]
    if f is f_bas: L += [(lambda P: f(P, 3), lambda P: -f_creux(P), CH_BAS), (lambda P: f(P, 4), lambda P: -f_poche(P), CH_BAS), (lambda P: f(P, 5), lambda P: -f_marche(P), CH_BAS)] + [(lambda P: f(P, 6), g, 0) for g in LOGE_BAS]
    if f is f_acc: L += [(lambda P: f(P, 3), lambda P: np.interp(P[:, 2], _AF, _YB) - P[:, 1], .07), (lambda P: f(P, 4), f_av, .06)]
    return L + [(nu, g, 0) for g in {f_haut: TROUS_HAUT, f_bas: TROUS_BAS, f_acc: TROUS_ACC}[f]]


def accroche(V, L, t):
    """amene sur l'arete exacte, ou sur le bord du chanfrein le plus proche, les sommets qui en sont a moins de t : le maillage de la grille y fait des dents ; rend les sommets et leur marque"""
    V = V.copy(); m = np.zeros(len(V), bool)
    for f, g, c in L:
        k = np.nonzero(np.abs(C._par_paquets(g, V)) < 1.3 * t + c)[0]; k = k[np.abs(C._par_paquets(f, V[k])) < 1.3 * t + c] if len(k) else k
        if not len(k): continue
        best, B_ = np.full(len(k), 9.0), V[k].copy()
        for f0, g0 in (((0, -c), (-c, 0)) if c else ((0, 0),)):
            Q = V[k].copy()
            for _ in range(6):
                a, b, A, B = f(Q) - f0, g(Q) - g0, C.gradient(f, Q), C.gradient(g, Q); aa, bb, ab = (A * A).sum(1), (B * B).sum(1), (A * B).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-2 * aa * bb + 1e-12)
                Q -= np.clip(((a * bb - b * ab) / D)[:, None] * A + ((b * aa - a * ab) / D)[:, None] * B, -.04, .04)
            e = np.where((np.abs(f(Q) - f0) < .006) & (np.abs(g(Q) - g0) < .006), np.linalg.norm(Q - V[k], axis=1), 9.0); w = e < best; best[w] = e[w]; B_[w] = Q[w]
        ok = best < t; V[k[ok]] = B_[ok]; m[k[ok]] = True
    return V, m


''' + t[j:]
r("def cache_bas(P):\n    r = REL(P); ch, fa, dos = tronc(r, False); x, y, a = P.T; b = np.zeros(len(P), bool)\n    for o, R_ in ((MV.BOUTON, .62), (MV.INT, .935)): b |= (np.hypot(y - o[1], a - o[2]) < R_ + .04) & (x > x_fond(a) + .05)\n", "def cache_bas(P):\n    r = REL(P); ch, fa, dos = tronc(r, False); x, y, a = P.T; b = np.zeros(len(P), bool)\n    for o, R_ in ((MV.BOUTON, .62), (MV.INT, .935)): b |= (np.hypot(y - o[1], a - o[2]) < R_ + .04) & (x > x_fond(a) + .05)\n")
r("cache_bas, vives(f_bas, -1)))", "cache_bas, vives(f_bas, -1)), 50.0)"); r("cache_acc, vives(f_acc), .07, .08))", "cache_acc, vives(f_acc), .07, .08), 50.0)")
compile(t, "60", "exec"); open("blocs/60_champs.py", "w", encoding="utf8", newline="\n").write(t); print("ok")
