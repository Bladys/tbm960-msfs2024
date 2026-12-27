# -*- coding: utf-8 -*-
"""n22 : joue noire nette au bout du coin arriere bas (remplace la zone de couleur, dechiree), poutre qui ne perce plus le fond du renfoncement, teinte noire limitee au crochet 1, rivets assis sur les deux diagonales."""
import sys, os
def patch(f, L):
    t = open(f, encoding="utf-8", newline="").read()
    for a, b in L: assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
    compile(t, f, "exec"); open(f + ".neuf", "w", encoding="utf-8", newline="").write(t); os.replace(f + ".neuf", f); print("fait", os.path.basename(f))
S = sys.argv[1]; p = S + "/pieces_fus_porte_cabine.py"; t = open(p, encoding="utf-8", newline="").read(); i = t.index("def _bout_noir(P):"); j = t.index("def champ_bosse(P):")
patch(p, [(t[i:j], '''def joue_arriere():
    """joue noire qui ferme le bout du coin bas arriere, garniture et structure ensemble : la garniture s'arrete d'un trait net contre elle [M] N960DH (chant sombre au bout du pan beige), F-HAHF."""
    y = np.r_[np.linspace(-11.3, -13.6, 7), np.linspace(-13.9, -14.75, 6), np.linspace(-15.1, -16.4, 5)]; X = np.arange(14.5, 22.5, .01); R = []
    for v in y:
        a = max(float(np.interp(v, _FA[0], _FA[1])), -238.0); k = np.nonzero(champ_bosse(np.stack([X, np.full(len(X), v), np.full(len(X), a + .16)], 1)) < 0)[0]; x0 = X[k[0]] - .015
        a = max(float(np.interp(v, _FA[0], _FA[1])), float(_bout_bande(u_bande(x0, v, a))) - .05) - .03; x1 = max(X[k[-1]] - .06, float(np.interp(v, [-16.4, -14.6, -13.0, -11.3], [17.9, 19.5, 19.7, 20.6]))); R.append([(x1, v, a + .15), (x0, v, a + .15), (x0, v, a), (x1, v, a)])
    return loft([np.array(r) for r in R], "interieur_noir")


'''),
 (', zones=[(_bout_noir, "interieur_noir")]', ''),
 ('np.maximum(u_bande(*P.T) - 2.93, P[:, 2] + 204)', 'np.maximum(u_bande(*P.T) - 2.86, np.abs(P[:, 2] - A_CR[0]) - 1.0)'),
 ('corps = np.maximum(corps, d + .30)\n', 'corps = np.maximum(corps, d + .30); corps = np.maximum(corps, np.where(a > -206.6, u - 2.90 + .34 * rampe(-w, .12, .42), -9.0))      # au droit du renfoncement, le haut passe sous le fond moule\n'),
 ('loft(R, "interieur_noir") + plaque_flanc(), "PC_RETOUR")', 'loft(R, "interieur_noir") + plaque_flanc() + joue_arriere(), "PC_RETOUR")')])
patch(S + "/pieces_fus_karman.py", [('[tuple(g.vertices) for g in o.data.polygons]); geo.jette(o); S_ = []', '[(g.vertices[i], g.vertices[j], g.vertices[k]) for g in o.data.polygons for i, j, k in (((0, 1, 2), (0, 2, 3), (1, 2, 3), (1, 3, 0)) if len(g.vertices) == 4 else [(0, m, m + 1) for m in range(1, len(g.vertices) - 1)])]); geo.jette(o); S_ = []          # les deux diagonales des faces a quatre cotes gauches')])
