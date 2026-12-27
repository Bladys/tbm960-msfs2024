L = [
('"""rondelles cuvettes inox des vis apparentes : un seul rang de faces, le creux vient des normales (planche des bandes, metal brosse) ; la tete est une pastille posee dessus (tetes)."""\n    import rubans as RB\n    b = RB.B["metal_brosse"];',
 '"""rondelles cuvettes des vis apparentes, en acier terni comme sur N330KT : un seul rang de faces, le creux vient des normales (planche des bandes, aile de la charniere, plus sombre et plus rugueuse que le metal brosse) ; la tete est posee dessus (tetes)."""\n    import rubans as RB\n    b = RB.B["charniere"];'),
('uv = np.stack([(X[:, 0] * 25.4 + 17.0 * q) / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.5 + X[:, 1] * 25.4 / b["haut_mm"])], 1)',
 'uv = np.stack([(X[:, 0] * 5 + 17.0 * q) / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.30 + X[:, 1] * 2 / b["haut_mm"])], 1)'),
('def tetes(Ms, d=.30, z=.003):', '''def tetes_acier(nom, Ms, d=.30, z=.003, n=8):
    """tetes de vis en acier terni, a empreinte cruciforme fine et sombre : un disque et deux traits, normales bombees. La pastille inox de la planche des coutures etait trop claire et sa croix trop noire sur la peinture sombre."""
    import rubans as RB
    A, E = RB.B["charniere"], RB.B["passepoil_sombre"]; V, F_, N, UV = [], [], [], []; g = lambda b, f, X, q: np.stack([(X[:, 0] * 5 + 23.0 * q) / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (f + X[:, 1] * 2 / b["haut_mm"])], 1)
    for q, M in enumerate(Ms):
        M = np.asarray(M, float); R_, p = M[:3, :3], M[:3, 3]; t = q * 2.4; c = np.linspace(0, 2 * PI, n, endpoint=False); C = np.stack([np.cos(c), np.sin(c), 0 * c], 1); u, v = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0]); l, w = .30 * d, .042 * d
        G = [(np.r_[C * d / 2 + [0, 0, z]], .22 * C + [0, 0, 1], A, .30)] + [(np.array([-a * l - k * w, a * l - k * w, a * l + k * w, -a * l + k * w]) + [0, 0, z + .0015], np.tile([0, 0, 1.0], (4, 1)), E, .5) for a, k in ((u, v), (v, -u))]
        for X, W, b, f in G:
            o = len(V); i = list(range(len(X))); W = W / np.linalg.norm(W, axis=1, keepdims=True) @ R_.T; x = g(b, f, X, q); i = i if np.linalg.det(R_) > 0 else i[::-1]; V += list(X @ R_.T + p); F_.append(tuple(o + k for k in i)); N += [W[k] for k in i]; UV += [x[k] for k in i]
    return T._objet(nom, np.array(V), F_, np.array(N), np.array(UV), ["bande"] * len(F_))


def tetes(Ms, d=.30, z=.003):'''),
('met(lambda: tetes(places_bande(sg), z=.019), "KARMAN_VIS_TETES_" + c, "FUSELAGE", "Têtes inox des vis', 'met(lambda: tetes_acier("KARMAN_VIS_TETES_" + c, places_bande(sg), z=.019), "KARMAN_VIS_TETES_" + c, "FUSELAGE", "Têtes en acier terni des vis'),
('(18 * sg, 3, 4), atlas="U", niv=1, ouvert=1)', '(18 * sg, 3, 4), atlas="R", niv=1, ouvert=1)'),
('    return tetes(assoit(reperes(np.r_[t, t2, tj], np.r_[s_, s2, sj], sg), ["KARMAN_CARENAGE_%s_%s"', '    return tetes_acier("KARMAN_VIS_DESSOUS_" + "GD"[sg < 0], assoit(reperes(np.r_[t, t2, tj], np.r_[s_, s2, sj], sg), ["KARMAN_CARENAGE_%s_%s"'),
('(10 * sg, -18, 0), atlas="U", niv=1, ouvert=1)', '(10 * sg, -18, 0), atlas="R", niv=1, ouvert=1)'),
]
