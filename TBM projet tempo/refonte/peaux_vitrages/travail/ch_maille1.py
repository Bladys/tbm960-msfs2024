L = [("ab = bord_avant(B)\n", "ab = bord_avant(B) - BISEAU\n"),
("""    SP[:, 9:14] = SP[:, 9:14] | False; _G.update(""", """    _G.update("""),
("""        if abs(a[i[v], j[v]] - bord_avant(th[i[v], j[v]])[0]) < 1e-9: am[v] = bord_avant(tm[v])[0]
""", """        if abs(a[i[v], j[v]] - bord_avant(th[i[v], j[v]])[0] + BISEAU) < 1e-9: am[v] = bord_avant(tm[v])[0] - BISEAU
"""),
("""    bon = np.ones(tot, bool); PT, ED, cont = [], [], []; C2""", """    lim = np.zeros(tot, bool); lim[nid[0]] = lim[nid[-1]] = lim[nid[:, 0]] = lim[nid[:, -1]] = True; q = mil[:, [0, -1]].ravel(); lim[q[q >= 0]] = True      # bord du panneau : ses noeuds restent
    bon = np.ones(tot, bool); PT, ED, cont = [], [], []; C2"""),
("""bon &= (ins if dom else ~ins) & (d > e + .42); rmax""", """bon &= (ins if dom else ~ins) & (d > np.where(lim & (not dom), .15, e + .42)); rmax"""),
("""bon &= ~T.dedans(UA, poly) & (T.distance(UA, E, False) > .55); o""", """bon &= ~T.dedans(UA, poly) & (T.distance(UA, E, False) > np.where(lim, .30, .55)); o"""),
("""    n, m = th.shape; X = [""", """    n, m = th.shape; SP = SP.copy()
    if arriere is not None: SP[:, -1] = False; dr = None
    X = ["""),
("""    return TA, P2, Fs, cont


""", """    return TA, P2, Fs, cont, nid, mil


"""),
("""TA, UA, Fq, cont = _assemble(k, th, a, SP, ga, dr, HB, encoche=encoche, arriere=arriere)
""", """TA, UA, Fq, cont, nid, mil = _assemble(k, th, a, SP, ga, dr, HB, encoche=encoche, arriere=arriere)
"""),
("""    return _objet(nom, k, TA, UA, Fq, B, fin, fin_dos, dos, ep), len(Fq)
""", """    if tr == "AV":                                 # chant du bord avant, vu capot ouvert
        q = nid[:, 0].tolist(); L = []
        for i in range(len(q)):
            L.append(q[i])
            if i < len(q) - 1 and mil[i, 0] >= 0: L.append(int(mil[i, 0]))
        us = {x for f in Fq for x in f}; S_ = [[]]
        for x in L:
            if x in us: S_[-1].append(x)
            elif S_[-1]: S_.append([])
        for s in S_:
            if len(s) > 1: B.append((np.array(s), UA[s] + (0, BISEAU), 0, False))
    G = np.zeros((len(TA), 2)); r = .003 / 25.0     # recouvrement de .003 po avec les panneaux voisins : aucune fente a la jonction
    s = -1 if cote == "D" else 1; G[nid[0], 0] -= s * r; G[nid[-1], 0] += s * r
    if tr != "AV": G[nid[:, 0], 1] += .003; q = mil[:, 0]; G[q[q >= 0], 1] += .003
    if tr != "AR": G[nid[:, -1], 1] -= .003; q = mil[:, -1]; G[q[q >= 0], 1] -= .003
    return _objet(nom, k, TA, UA, Fq, B, fin, fin_dos, dos, ep, G)
"""),
("def _objet(nom, k, TA, UA, Fq, bords, fin, fin_dos, dos, ep, dedans_=None):", "def _objet(nom, k, TA, UA, Fq, bords, fin, fin_dos, dos, ep, G=None):"),
("V = [surface(th, a)]; N0", "V = [surface(th, a) if G is None else surface(th + G[us, 0], a + G[us, 1])]; N0")]
