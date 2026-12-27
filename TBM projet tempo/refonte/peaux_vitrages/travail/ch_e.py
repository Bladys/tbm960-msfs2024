L = [("    from scipy.spatial import cKDTree\n", ""),
("_CADRE.append(cKDTree(np.concatenate([PV.K0.point(MP._dense(np.asarray(c, float), .05, False)) for c, _, _ in PV.joints_cadre()])))", "_CADRE.append(np.concatenate([PV.K0.point(MP._dense(np.asarray(c, float), .1, False)) for c, _, _ in PV.joints_cadre()]))"),
("    R = []\n    for P in M:\n        if _CADRE[0].query(P)[0].min() > 2:", "    C = _CADRE[0]; loin = lambda P: np.concatenate([np.sqrt(((p[:, None] - C[None]) ** 2).sum(2).min(1)) for p in np.array_split(P, len(P) // 200 + 1)]); R = []\n    for P in M:\n        if loin(P).min() > 2:"),
("g = _CADRE[0].query(D)[0] > d;", "g = loin(D) > d;")]
