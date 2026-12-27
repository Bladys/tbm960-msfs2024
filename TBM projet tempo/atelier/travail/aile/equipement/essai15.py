from lignes import *
c = CA["hegm"]; r = rayon(c, [(3150 + 1780 / 1.5, 1650 + 530 / 1.5)])[0]; o = c["pos"]
for s in (-1, 0, 1, 2, 3): t = (178 + s - o[0]) / r[0]; P = o + t * r; print("bout de queue hegm, plan s", s, P.round(2), "peau basse", G.y_bas(np.array([178. + s]), np.array([P[2]])).round(2))
for n, q in {"vis queue": (1424, 600), "fente haut": (1420, 510), "fente bas": (1312, 750)}.items():
    r = rayon(c, [(3150 + q[0] / 1.5, 1650 + q[1] / 1.5)])[0]
    for s in (5, 4.5, 4, 3): t = (178 + s - o[0]) / r[0]; P = o + t * r; print(n, "plan s", s, P.round(2))
# n694 : pas de vue du dessous. D-FBNV : rien de cale.
