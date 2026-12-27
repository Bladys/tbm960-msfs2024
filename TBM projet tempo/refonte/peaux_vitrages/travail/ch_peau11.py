L = [("""            for R in _morceaux(Q, ~cache(Q)) if len(Q) > 2 else []:
""", """            for R in _hors_cadre(_morceaux(Q, ~cache(Q)) if len(Q) > 2 else [], l["genre"]):
"""),
("""def _morceaux(P, g):
""", """_CADRE = []


def _hors_cadre(M, genre, d=.20):
    \"\"\"un rang de rivets ne passe pas sur les cordons du cadre de pare-brise (pieces_fus_vitrage) : il s'arrete a d pouces. Le long du bord arriere du panneau de la glace droite, les deux bandes se superposaient et clignotaient.\"\"\"
    if genre == "joint" or not M: return M
    from scipy.spatial import cKDTree
    if not _CADRE:
        import pieces_fus_vitrage as PV
        _CADRE.append(cKDTree(np.concatenate([PV.K0.point(MP._dense(np.asarray(c, float), .05, False)) for c, _, _ in PV.joints_cadre()])))
    R = []
    for P in M:
        if _CADRE[0].query(P)[0].min() > 2: R.append(P); continue
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.unique(np.r_[s, np.arange(0, s[-1], .05)]); D = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1); g = _CADRE[0].query(D)[0] > d; noeud = np.isin(u, s)
        for i in np.split(np.arange(len(u)), np.nonzero(np.diff(g.astype(int)))[0] + 1):
            if not g[i[0]] or u[i[-1]] - u[i[0]] < .5: continue
            k = noeud[i]; k[0] = k[-1] = True
            if k.sum() < 3: k[len(k) // 2] = True
            R.append(D[i[k]])
    return R


def _morceaux(P, g):
""")]
