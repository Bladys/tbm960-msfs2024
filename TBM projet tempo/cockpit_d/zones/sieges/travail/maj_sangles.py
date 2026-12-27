import os
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/"
def patch(nom, L):
    t = open(R + nom, encoding="utf8").read()
    for a, b in L: assert t.count(a) == 1, (nom, t.count(a), a[:80]); t = t.replace(a, b)
    open(R + nom + ".neuf", "w", encoding="utf8", newline="\n").write(t); os.replace(R + nom + ".neuf", R + nom); print(nom)
patch("sangles.py", [
('''def sol(X, Z):
    """Hauteur Y du dessus de l'assise."""
    return _ya(np.asarray(X, float), np.asarray(Z, float))
''', '''def _facettes():
    """Hauteur du dessus de la maille basse sur une grille de 1 mm : dans un creux, ses facettes passent au-dessus de la nappe lisse ; la sangle doit reposer sur les deux."""
    from scipy.ndimage import map_coordinates
    H, L = 320, 401; Y = np.full(H * L, -1e9)
    for p in SG.assise()[2]:
        if not p.nom.startswith(("assise_centre", "assise_bourrelet")): continue
        t, q, f = p.grille(); V = p.F(t, q); T = np.vstack([f[:, :3], f[:, [0, 2, 3]]]); T = T[(np.diff(np.sort(T, 1), axis=1) > 0).all(1)]
        for s in (1, -1): W = V * np.array([s, 1, 1]); px, k, b1, b2 = raster(np.stack([W[:, 0] + 200.5, W[:, 2] + .5], 1), T, H, L); np.maximum.at(Y, px, W[T[k, 0], 1] * (1 - b1 - b2) + W[T[k, 1], 1] * b1 + W[T[k, 2], 1] * b2)
    Y = Y.reshape(H, L); return lambda X, Z: map_coordinates(Y, [np.clip(Z, 0, H - 1).ravel(), np.clip(X + 200, 0, L - 1).ravel()], order=1, mode="nearest").reshape(np.shape(X))


_fa = _facettes()


def sol(X, Z):
    """Hauteur Y du dessus de l'assise : la plus haute de la nappe lisse et de la maille basse."""
    X, Z = np.broadcast_arrays(np.asarray(X, float), np.asarray(Z, float)); y = _ya(X, Z); g = _fa(X, Z); return np.where((Z > 15) & (g > y) & (g < y + 4), g, y)
'''),
("BOUCLE_N = u(sol_n(np.array(BOUCLE[0]), np.array(BOUCLE[2])) * 1.0 + np.array([0, .0, .10]))", '''BOUCLE_N = u(sol_n(np.array(BOUCLE[0]), np.array(BOUCLE[2])) * 1.0 + np.array([0, .0, .10]))
_r, _t = np.meshgrid(np.linspace(0, 26.5, 12), np.linspace(0, 2 * np.pi, 49)); _x, _z = BOUCLE[0] + _r * np.cos(_t), BOUCLE[2] + _r * np.sin(_t); BOUCLE[1] += max(0.0, float(((np.stack([_x, sol(_x, _z), _z], -1) - BOUCLE) @ BOUCLE_N).max()) + 8.6 + .25)      # le fond de la boucle repose sur le cuir sans y entrer'''),
("s.larg, s.ondule, s.bout, s.ilot = nom, sg, LARG, None, 4.4, nom; z0 = C.Z_ARR; o = EP / 2 + .45", "s.larg, s.ondule, s.bout, s.ilot = nom, sg, LARG, None, 4.4, nom; z0 = C.Z_ARR; o = EP / 2 + .75"),
("n = sol_n(X, np.maximum(z, C.Z_ARR + 1.6)); y = sol(X, z);", "n = sol_n(X, np.maximum(z, C.Z_ARR + 1.6)); w = np.linspace(-LARG / 2, LARG / 2, 25); y = np.where(z > 6, sol(X[:, None] + w, z[:, None]).max(1), sol(X, z));"),
])
patch("construire.py", [("Ml[:3, 3] = np.cross(t, n), t, n, p + n * dn; cible = har if (c == \"reglage\" and \"harnais\" in nom) else san; court = c == \"reglage\" and \"ventrale\" in nom;", "Ml[:3, 3] = np.cross(t, n), t, n, p + n * (dn + (1.7 if c == \"reglage\" and \"ventrale\" in nom else 0)); cible = har if (c == \"reglage\" and \"harnais\" in nom) else san; court = c == \"reglage\" and \"ventrale\" in nom;")])
patch("quincaillerie.py", [
 ("X = np.linspace(1, -1, 7); D = np.array", "X = np.linspace(1, -1, 3); D = np.array"),
 ("cols if cols is not None else [0, .4, .8, 1.0]", "cols if cols is not None else [0, .6, 1.0]"),
 ("(26.3, 13.8), (30.6, 14.4), (31.4, 15.6)", "(26.3, 13.8), (31.4, 15.2)"), ("(29.6, 21.4), (25.4, 22.6), (21.8, 22.6)", "(29.6, 21.2), (23.0, 22.6)"),
 ("(5.4, 5.6)], 20, \"chrome\"", "(5.4, 5.6)], 14, \"chrome\""), ("P.tour([(10, -7.6), (10, 0.2)], 12,", "P.tour([(10, -7.6), (10, 0.2)], 10,"),
])
