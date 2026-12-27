# exporter.py : une face n'est « jamais vue » qu'apres un test serre, pour les pieces que la famille nomme (FA.VUES_FINES) ; aucun changement pour les autres pieces ni pour les autres familles
R = [
('''# ------------------------------------------------------------------ faces jamais vues : cherchees sur l'aile gauche (ou sur la famille entiere), reprises telles quelles a droite
''',
 '''# ------------------------------------------------------------------ faces jamais vues : cherchees sur l'aile gauche (ou sur la famille entiere), reprises telles quelles a droite
FINES = tuple(getattr(FA, "VUES_FINES", ()))                                     # debuts de nom : grands triangles testes tous les 4,5 mm


def points_fins(T, pas=.18, bord=.97):
    """points d'un grand triangle (pouces), jusqu'a 3 % de ses bords. Quatre points ne suffisent pas quand une autre piece le cache presque en entier : la face etait effacee et laissait un jour sur son bord (porte de jambe, 10 x 12 mm a cote du doubleur)."""
    m = T.mean(0); T = m + bord * (T - m); n = max(2, int(np.ceil(max(np.linalg.norm(T[k] - T[k - 1]) for k in range(3)) / pas))); return tuple(T[0] + (T[1] - T[0]) * i / n + (T[2] - T[0]) * j / n for i in range(n + 1) for j in range(n + 1 - i))


'''),
('''            T_, pol = TT[n]; Q = W[n][T_]; N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); L = np.linalg.norm(N, axis=1); g = V[n]; c = Q.mean(1)
''',
 '''            T_, pol = TT[n]; Q = W[n][T_]; N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); L = np.linalg.norm(N, axis=1); g = V[n]; c = Q.mean(1); fin_ = bool(FINES) and n.startswith(FINES)
'''),
('''c[i] + .8 * (Q[i, 1] - c[i]), c[i] + .8 * (Q[i, 2] - c[i])):
''',
 '''c[i] + .8 * (Q[i, 1] - c[i]), c[i] + .8 * (Q[i, 2] - c[i])) + (points_fins(Q[i]) if fin_ and L[i] > .5 else ()):
'''),
('''    sign = "a1_%d_%.3f" % (sum(len(o.data.polygons) for o in SRC.values()), sum(float(c.astype(float).sum()) for c in co.values())); fc =''',
 '''    sign = "a1_%d_%.3f" % (sum(len(o.data.polygons) for o in SRC.values()), sum(float(c.astype(float).sum()) for c in co.values())) + "".join("_" + f for f in FINES); fc ='''),
]
