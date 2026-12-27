# -*- coding: utf-8 -*-
"""derniere passe de la queue, apres assemble.sh pC..pJ : python retouche_k.py <pieces_fus_empennage.py>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outils")); from remplace import remplace

TRI = '''def tri(p):
    """coupe chaque quadrangle par la diagonale qui laisse les deux triangles les moins effilés, la même à gauche et à droite : les vis et les bandes posées ensuite s'appuient sur les triangles mêmes que le jeu montrera."""
    V = np.asarray(p.v, float); F, U, M = [], [], []

    def forme(q): e = [q[1] - q[0], q[2] - q[1], q[0] - q[2]]; return np.linalg.norm(np.cross(e[0], e[1])) / max(max(float(x @ x) for x in e), 1e-12)
    for f, u, m in zip(p.f, p.uv, p.m):
        if len(f) == 4:
            q = V[list(f)]; a, b = min(forme(q[[0, 1, 2]]), forme(q[[0, 2, 3]])), min(forme(q[[0, 1, 3]]), forme(q[[1, 2, 3]])); c = [tuple(np.round(x[1:], 4)) for x in q]; k = 0 if a > 1.01 * b else 1 if b > 1.01 * a else 0 if min(c[0], c[2]) <= min(c[1], c[3]) else 1
            for t in ((0, 1, 2), (0, 2, 3)) if k == 0 else ((0, 1, 3), (1, 2, 3)): F.append(tuple(f[i] for i in t)); U.append([u[i] for i in t]); M.append(m)
        else: F.append(tuple(f)); U.append(list(u)); M.append(m)
    p.f, p.uv, p.m = F, U, M; return p


'''
REG = '''def regulier(P, N, pas):
    """même ligne, points à intervalles égaux d'au plus `pas` pouces, avec leurs normales : un ruban sans tronçon trop court ni bord qui tremble."""
    s = RB.longueurs(P); t = np.linspace(0, s[-1], int(math.ceil(s[-1] / pas)) + 1); return tuple(np.stack([np.interp(t, s, q[:, i]) for i in range(3)], 1) for q in (P, unit(N)))


'''
remplace(sys.argv[1], [
    ("_CB = _tab((-363.6, 9.3), (-371.5, 10.7), (-383, 14.0),", "_CB = _tab((-363.6, 8.92), (-368, 10.10), (-373, 11.41), (-378, 12.71), (-383, 14.0),"),      # dessous sans creux ni bosse : la peau du fuselage y arrive avec la pente .286
    ("    for y0, l in ((48.45, 1.85), (93.3, 1.85)): o = np.array([y0, float(ba_derive(y0))]); s = 2.85 * serre(", "    for y0, l, e in ((48.45, 1.85, 2.85), (94.0, 1.85, 1.95)): o = np.array([y0, float(ba_derive(y0))]); s = e * serre("),
    ("(o + 2.85 * np.asarray(t)[:, None] * v), 6.5, 1.1)", "(o + e * np.asarray(t)[:, None] * v), 6.5, 1.1)"),
    ('def dome(d=.36, h=.10, fin="vis_peinte"):\n    """rivet à tête ronde, peint (base ouverte, noyée)."""', 'def dome(d=.36, h=.10, fin=EXT):\n    """rivet à tête ronde, de la couleur de la tôle (base ouverte, noyée)."""'),
    ("(-.03, r)], 9, fin, seuil=80)", "(-.03, r)], 12, fin, seuil=80)"),
    ('q = [filet((f(W_BRIDE(_UC) + .05, 0), unit(f(W_BRIDE(_UC) + .05, 1.0) - f(W_BRIDE(_UC) + .05, 0))), "mastic_peint")]',
     'u = np.interp(np.linspace(0, len(_UC) - 1, 10 * len(_UC)), np.arange(len(_UC)), _UC); f = coin(u, 0, 0, 0, 0, 0)[0]; g = W_BRIDE(u) + .05; q = [filet(regulier(f(g, 0), f(g, 1.0) - f(g, 0), 1.05), "mastic_peint", cols=2)]'),
    ("def toles(peau):", REG + "def toles(peau):"),
    ("def droit(o, amin=2.0, gain=.97):", TRI + "def droit(o, amin=2.0, gain=.97):"),
    ("_NOR.clear(); q = g(*a); reg[", "_NOR.clear(); q = g(*a); tri(q[0] if isinstance(q, tuple) else q); reg["),
    ('        if mi: L[-1]["p"]["miroir"] = mi ', '        if L[-1]["atlas"] == "Q": L[-1]["p"]["rangement"] = "image"                       # planche rangée d\'après la vraie forme des îlots (atlas.py)\n        if mi: L[-1]["p"]["miroir"] = mi '),
    ("tb = tablier(); d(tb,", "tb = tri(tablier()); d(tb,"),
    ('met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c)), ', 'met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c), cols=2), '),
    ('def filet(PN, bande="joint_tole", k=1.0, ferme=False, leve=.006):\n    """bande de tôlerie le long de la ligne PN = (points, normales) ; k agrandit ou affine le motif, en long comme en travers."""',
     'def filet(PN, bande="joint_tole", k=1.0, ferme=False, leve=.006, cols=1):\n    """bande de tôlerie le long de la ligne PN = (points, normales) ; k agrandit ou affine le motif, en long comme en travers ; cols = 2 : une arête suit la ligne, pour un joint entre deux pièces."""'),
    ("q = RB.ruban(P / k, N, bande, ferme=ferme, leve=leve / k)", 'q = RB.ruban(P / k, N, bande, section=RB.plat(RB.B[bande]["haut_mm"] * RB.MM, cols) if cols > 1 else None, ferme=ferme, leve=leve / k)'),
    ("s = np.r_[.3 * (1 - cs(np.array([0, 24, 47, 69, 90]))), .52, .76, 1]", "s = np.r_[.3 * (1 - cs(np.array([0, 16, 32, 47, 62, 76, 90]))), .44, .60, .78, 1]"),      # nez du mat du detecteur de givre : rond de pres
])
