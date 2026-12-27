# compare la place des etiquettes du winglet aux mesures sur F-HAHF et N961PG (deux photos TBM 960), dans le plan (a, y) vu de cote
import sys; FD = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[1]; sys.path[:0] = [FD, FD + "/../commun"]
import types, numpy as np
import pieces_aile_saumon as S
# mesures : (a, y) = O + u U + v V
G_ = dict(O=(-171.11, 15.33), U=(-.327, .302), V=(.171, .456), a=(13.64, -2.75), b=(22.67, -.53))
D_ = dict(O=(-178.75, 21.74), U=(.334, -.3075), V=(.48, .16), a=(13.7, -2.67), b=(22.85, -.5))
def mes(M, u, v): O, U, V = (np.array(M[k]) for k in "OUV"); return O + u * U + v * V
P = lambda t: "(%.2f ; %.2f)" % tuple(t)
for n, M in (("gauche", G_), ("droite", D_)):
    print("mesure vu de", n, ": 960 bas gauche du 9", P(mes(M, *M["a"])), " haut droit du 0", P(mes(M, *M["b"])), " longueur de u", round(float(np.hypot(*M["U"])), 4), " pente du mot %.1f deg" % np.degrees(np.arctan2(M["U"][1], abs(M["U"][0]))), " hauteur de lettre (projection de (haut-bas) normale au mot) %.2f" % abs((M["b"][1] - M["a"][1]) * (M["V"][0] * M["U"][1] - M["V"][1] * M["U"][0]) / np.hypot(*M["U"])))
# etiquettes actuelles : repere (o, x, n), l, h ; le nombre dans la toile : 9 a 5.22, 0 finit a 8.17+1.13, pente .44, toile 10.74 de large, debut -.99 (en hauteurs de lettre), 1.04 de haut
def coin(d, X0, L, xl, yl):      # xl : abscisse dans le repere du mot (hauteurs), yl : hauteur 0..1
    k = d["l"] / L; x = (xl + .44 * yl - X0) * k - d["l"] / 2; y = (yl + .02) * k - d["h"] / 2; n = np.array(d["n"]); s = np.array(d["x"]); h = np.cross(n, s); return np.array(d["o"]) + x * s + y * h
for d in S.DECORS:
    t = "960" in d["nom"]; A, B = (coin(d, -.528, 10.28, 5.22, 0), coin(d, -.528, 10.28, 8.17 + 1.13, 1)) if t else (coin(d, -.02, 9.264, -.32, 0), coin(d, -.02, 9.264, 5.72 + 2.65, 1))
    c = np.array(d["o"]); print("%-24s l %.2f h %.2f centre (a, y) %s  bas gauche %s  haut droit %s  normale x %.2f  sens de lecture (a, y) %s" % (d["nom"], d["l"], d["h"], P(c[[2, 1]]), P(A[[2, 1]]), P(B[[2, 1]]), d["n"][0], P(np.array(d["x"])[[2, 1]])))
