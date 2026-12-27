L = [("""    """ + '''"""points de deux rangs paralleles au contour, du cote de la tole : le premier a le nombre de points du contour, le second un point sur deux environ."""
    t = min(np.ptp(C[:, 0]), np.ptp(C[:, 1])); e1 = float(np.clip(.14 * t, .13, .36)); e2 = e1 + float(np.clip(.30 * t, .28, .74)); R = []
    for e, pas in ((e1, 0.0), (e2, .72 * (e2 - e1) + .25)):
''', """    """ + '''"""points de deux rangs paralleles au contour, du cote de la tole : le premier a le nombre de points du contour, le second un point sur deux environ ; un troisieme, plus large, autour des petits trous."""
    t = min(np.ptp(C[:, 0]), np.ptp(C[:, 1])); e1 = float(np.clip(.14 * t, .13, .36)); e2 = e1 + float(np.clip(.30 * t, .28, .74)); R = []; rg = [(e1, 0.0), (e2, .72 * (e2 - e1) + .25)]
    if t < 1.5 and dehors > 0: rg.append((e2 + .75, .95))
    for e, pas in rg:
'''),
('''        R.append(q[T.distance(q, C) > .93 * e])
    return np.concatenate(R), e2
''', '''        q = q[T.distance(q, C) > .93 * e]; g = []
        for p in q:                                # jamais deux points colles
            if all(np.hypot(*(p - z)) > .30 * e1 for z in g[-8:] + g[:2]): g.append(p)
        R.append(np.array(g).reshape(-1, 2))
    return np.concatenate(R), rg[-1][0]


def _soude(C, e=.03):
    """retire les points d'un contour serres a moins de e pouces : ils ne changent pas sa forme et donnaient des triangles en aiguille."""
    g = [C[0]]
    for p in C[1:]:
        if np.hypot(*(p - g[-1])) > e: g.append(p)
    if len(g) > 3 and np.hypot(*(g[-1] - g[0])) < e: g.pop()
    return np.array(g)
'''),
('''H = [T.direct(_dense(k.de_theta(c), 1.2)) for _, c in trous]''', '''H = [T.direct(_dense(_soude(k.de_theta(c)), 1.2)) for _, c in trous]'''),
('''    TH[0], TH[-1] = 0.0, PI; q = np.arange(5)''', '''    TH[0], TH[-1] = 0.0, PI; ia = ix["AR"]; assert (ix["MI"] - ia) % 2 == 0 and (len(B) - 1 - ia) % 2 == 0; f_ = _lis((np.arange(AA.shape[1]) - (ja - 10)) / 10.0)
    for i in range(ia + 1, len(B) - 1, 2): TH[i] = (1 - f_) * TH[i] + f_ * (TH[i - 1] + TH[i + 1]) / 2      # le ventre du troncon arriere ne garde qu'une ligne sur deux : au joint, les autres tombent au milieu
    q = np.arange(5)'''),
('''    _G.update(TH=TH, A=AA, SP=SP,''', '''    for i in range(ia, len(B) - 1, 2): SP[i:i + 2, ja - 6:ja] = SP[i:i + 2, ja - 6:ja].max(0)
    w2, l2 = np.concatenate([w[:, ia::2], w[:, ia + 1::2]]), np.concatenate([l[:, ia::2], l[:, ia + 1::2]]); an = [pire(w2.sum(0)), pire(np.maximum(w2[:4].sum(0), w2[4:].sum(0)))]; la = [pire(l2.sum(0)), pire(np.maximum(l2[:4].sum(0), l2[4:].sum(0))), pire(np.max([l2[j] + l2[j + 1] for j in (0, 2, 4, 6)], axis=0))]; SV = np.zeros(la[0].shape, int)
    for k in (0, 1): SV += (SV == k) & ((an[k] > 4.5) | (la[k] > 1.45)) & (la[k + 1] > .70)
    SV = glisse(glisse(SV, np.max), np.min)[:, ja:]
    _G.update(SPV=SV, TH=TH, A=AA, SP=SP,'''),
('''ga, dr = g["SP"][:, j0 - 1] if j0 else None, g["SP"][:, j1] if j1 < g["SP"].shape[1] else None; assert (np.diff(TH, axis=0) > 0).all()
''', '''ga, dr = g["SP"][:, j0 - 1] if j0 else None, g["SP"][:, j1].copy() if j1 < g["SP"].shape[1] else None; assert (np.diff(TH, axis=0) > 0).all()
    if tr == "MI": dr[g["i_AR"]:] = np.repeat(np.maximum(g["SPV"][:, 0] - 1, 0), 2)
    if tr == "AR" and cote == "V":                 # une ligne sur deux : le cone est etroit
        TH, A, SP, ga = TH[i::2], A[i::2], g["SPV"], ga[i::2] + 1; c = lambda M: np.concatenate([M, M[::-1]]); return np.concatenate([TH, 2 * PI - TH[:-1][::-1]]), np.concatenate([A, A[:-1][::-1]]), c(SP), c(ga), None
'''),
]
