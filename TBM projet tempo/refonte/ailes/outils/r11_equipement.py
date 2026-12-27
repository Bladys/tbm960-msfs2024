# -*- coding: utf-8 -*-
"""equipement : parafoudres en decalcomanie (points ronds nets, 1116 triangles -> 192), radome a 6 degres par rang, vis du radome sans creux, vis de la queue sur la planche que la livree repeint."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_equipement.py", neufs={
"bandes": '''def bandes():
    """quatre parafoudres : ruban noir à bords relevés ; ses points de métal sont l'étiquette eq_foudre, posée sur le fond (_foudre)"""
    p = Piece(); rang = np.unique(np.round(np.concatenate([q[3] for q in _foudre(1)]), 4)); rang = np.r_[rang[0], rang[1:][np.diff(rang) > .02]]; V = np.r_[V_BANDE[0], rang[rang < V_BANDE[1] - .25], V_BANDE[1] - np.array([.20, .10, .03, 0])]; W = np.r_[np.ones(len(V) - 3), .86, .55, .20]; n, m = len(V), len(_LAT)
    for k in (1, 3, 5, 7):
        C = carte_radome(k * PI / 4); P = np.stack([(_LAT[None] * W[:, None]).ravel(), np.repeat(V, m)], 1); X = C.point(P, np.tile(_HAUT, n)); FA, U = [], []
        for i in range(n - 1):
            for j in range(m - 1): q = (i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j); FA.append(q); U.append([(40 * k + _LAT[r % m], V[r // m]) for r in q])
        p.ajoute(X, FA, U, "antenne_noire")
    return garde_sens(p)
'''}, apres={"carte_radome": '''PAS_F, N_F, L_F = .1385, 23, 23 * .1385                                        # pas des points [M] F-HEGM : .14 in ; points et longueur d'une étiquette
def _foudre(k):
    """quatre étiquettes bout à bout sur le parafoudre k : (centre, normale, sens de la longueur, abscisses des rangs de sa grille) ; le ruban a ses rangs aux mêmes places, l'étiquette ne passe donc jamais sous une arête"""
    C = carte_radome(k * PI / 4); L = []; v0 = .30
    for _ in range(4):
        vv = np.linspace(v0, v0 + 1.1 * L_F, 400); X = C.point(np.stack([0 * vv, vv], 1), .004); i1 = int(np.searchsorted(np.linalg.norm(X - X[0], axis=1), L_F - .006)); c = (X[0] + X[i1]) / 2; t = norme(X[i1] - X[0]); m = C.normale(np.array([[0.0, vv[i1 // 2]]]))[0]; m = norme(m - (m @ t) * t); L.append((c, m, t, np.interp(np.linspace(-.5, .5, 4) * (L_F - .006), (X[:i1 + 1] - c) @ t, vv[:i1 + 1]))); v0 = float(vv[i1]) + .006
    return L
'''}, textes=[
 ("_b = np.r_[np.arctan(11.1 / RR * np.tan(np.linspace(0, PI / 2, 25)[:-1])), PI / 2]", "_b = np.r_[np.arctan(11.1 / RR * np.tan(np.linspace(0, PI / 2, 17)[:-1])), PI / 2]"),
 ("rub, pts = bandes(); L = []", "rub = bandes(); L = []"),
 ('''            dict(p=pts, nom="EQ_RADOME_POINTS", libelle="Parafoudres segmentés : pastilles de métal qui guident la foudre le long du radome", ref="[M] F-HEGM : pas .14 in", eclate=(0, 0, 25), atlas="X", densite=1.0, niv=1, ouvert=1, **k),\n''', ""),
 ("vis = garde_sens(T.seme(vis_ronde_croix(.44, 10), L)); vis.angle = 50.0", "vis = garde_sens(T.seme(vis_bombee(.44, 10), L)); vis.angle = 50.0"),
 ('''libelle="Vis fraisées de la queue de nacelle et du bord d'attaque", ref="[P] F-HEGM, N850BN", eclate=(0, -14, 0), atlas="X", densite=1.2''', '''libelle="Vis fraisées de la queue de nacelle et du bord d'attaque", ref="[P] F-HEGM, N850BN", eclate=(0, -14, 0), atlas="Y", densite=1.4'''),
 ('fi = ["soute_gris"] * len(FA) + ["fond_vis", "acier_aube"]', 'fi = ["fuselage_ext"] * len(FA) + ["fond_vis", "acier_aube"]'),
 ('''    # rien sous l'aile : le manuel (§ 2.9''', '''    for k in (1, 3, 5, 7):
        for j, (c_, m_, t_, _) in enumerate(_foudre(k)): L.append(dict(nom="eq_foudre_%d%d" % (k, j), image="eq_foudre", sur="EQ_RADOME_RUBANS", o=tuple(map(float, c_)), n=tuple(map(float, m_)), x=tuple(map(float, t_)), l=L_F, h=.15, pas=(L_F / 3, .15), leve=.006, rug=.30, met=1.0, libelle="Parafoudre segmenté du radome : points de métal", ref="[M] F-HEGM : pas .14 in"))
    # rien sous l'aile : le manuel (§ 2.9''')], essai=essai)
p = R + "/aile/pieces_aile_equipement.py"
change(p, apres={"vis_ronde_croix": '''def vis_bombee(d=.44, n=10, fin="visserie", fond="fond_vis"):
    """la même vis vue d'un pas : tête ronde, croix sombre posée à plat ; 40 triangles de moins qu'avec un creux"""
    r = d / 2; h = .30 * d; V = [(k * r * math.cos(q), k * r * math.sin(q), z) for k, z in ((.985, -.03), (.90, .60 * h), (.62, h)) for q in np.linspace(0, 2 * PI, n + 1)[:-1]]; FA = [(o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i) for o in (0, n) for i in range(n)] + [tuple(range(2 * n, 3 * n))]; fi = [fin] * len(FA)
    for k, (a, b) in enumerate(((.42 * r, .115 * r), (.115 * r, .42 * r))): o = len(V); z = h + .0015 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; FA.append((o, o + 1, o + 2, o + 3)); fi.append(fond)
    return garde_sens(Piece().ajoute(V, FA, [[(V[i][0] * (1.6 - V[i][2]) + (0 if f_ == fin else 2), V[i][1] * (1.6 - V[i][2])) for i in f] for f, f_ in zip(FA, fi)], fi))
'''}, essai=essai)
change(R + "/aile/dessins_aile_equipement.py", textes=[("    # rien sous l'aile : aucune photo ni le manuel n'y montre de marquage", '''    # parafoudres du radome : vingt-trois points ronds de .122 in au pas de .1385 in ; metal clair sur fond transparent
    i = toile(23 * .1385, .15); d = ImageDraw.Draw(i); g = (196, 198, 200)
    for k in range(23): x, y, r = (k + .5) * .1385 * U, i.height / 2, .061 * U; d.ellipse((x - r, y - r, x + r, y + r), fill=g + (255,))
    fini(i, dossier, "eq_foudre", g)
    # rien sous l'aile : aucune photo ni le manuel n'y montre de marquage''')], essai=essai)
