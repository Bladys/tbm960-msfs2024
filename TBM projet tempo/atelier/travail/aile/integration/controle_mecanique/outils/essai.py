# essai chiffre des remedes, en memoire seulement : rien n'est ecrit
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g", etiquettes=False); pose(P); N_ = {p["nom"]: p for p in P}
print("=== patte du col arriere avancee de .38 : face, reste jusqu'a la peau exterieure de la porte")
r = []
for y in np.linspace(-22.0, -20.25, 12):
    for a in np.linspace(-162.0, -161.15, 6):
        c = arbre(N_["PORTE_JAMBE_CAISSON"]).ray_cast(Vector((81.2, y, a)), Vector((1, 0, 0)), 5)[0]; q = arbre(N_["PORTE_JAMBE_PANNEAU"]).ray_cast(Vector((81.2, y, a)), Vector((1, 0, 0)), 5)[0]
        if c and q: r.append((c[0], q[0]))
r = np.array(r); print("  face interieure de la porte x %.3f a %.3f ; face interieure du panneau x %.3f a %.3f" % (r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()))
for d in (.38, .45, .55): x = 81.797 + d; print("  patte a x %.3f : jeu restant au plus %.3f, enfoncement au plus %.3f, reste avant le panneau %.3f" % (x, (r[:, 0] - x).max(), (x - r[:, 0]).max(), (r[:, 1] - x).min()))
print("=== collisions de la patte avancee pendant la course du train")
f = N_["PORTE_COL_AR"]; dev = f["c"].copy()
print("=== patte de la ferrure reculee de .167 en x : voisins")
g = N_["PORTE_FERRURE"]; c = g["c"]; k = (c[:, 0] < 79.72) & (c[:, 1] > -39.95); q = c[k] - (.167, 0, 0)
for nom in ("JAMBE_BLOC_COMPAS_BAS", "JAMBE_COLLIER_FLEXIBLE", "JAMBE_FLEXIBLE_FREIN", "JAMBE_FOURCHE"): d = [arbre(N_[nom]).find_nearest(Vector(v))[3] for v in q]; print("  %s : jeu %.3f" % (nom, min(d)))
print("=== fente entre la doublure et la nervure du bout d'aile : largeur du dessous, selon a, aileron leve de 15")
pose(P, aileron=15); T, I, L_, V, F = reunit(P); NN, _ = normales(V, F); tot = 0
for a in np.arange(-160.6, -165.4, -.4):
    w = 0; ciel = 0
    for x in np.arange(237.9, 239.0, .005):
        o = Vector((x, -6, a)); d = Vector((0, 1, 0)); s = 0; vu = None
        for _ in range(12):
            h, nn, i, t = T.ray_cast(o, d, 40)
            if h is None: vu = "CIEL"; break
            if nn.dot(d) < 0: vu = P[I[i]]["nom"]; break
            o = h + d * 1e-4; w += .005 / 1 if s == 0 else 0; s = 1
        if vu == "CIEL": ciel += .005
    print("  a %.1f : dos vus %.3f in, ciel %.3f in" % (a, w, ciel)); tot += ciel * .4
print("  aire de ciel vue de dessous %.3f in2" % tot)
print("=== portes : la tache au bout arriere du joint, train rentre"); pose(P, train=1); T, I, L_, V, F = reunit(P); n = 0; m = []
for x in np.arange(49.7, 50.8, .01):
    for a in np.arange(-164.8, -163.8, .01):
        h, nn, i, t = T.ray_cast(Vector((x, -40, a)), Vector((0, 1, 0)), 60); q = "CIEL" if h is None else P[I[i]]["nom"]
        if q == "CIEL" or (h is not None and h[1] > -22.4): n += 1; m.append((x, a, q))
import collections; m_ = np.array([(x, a) for x, a, _ in m]); print("  aire sombre %.3f in2, dont ciel %d points, boite x %.2f..%.2f a %.2f..%.2f, pieces %s" % (n * 1e-4, sum(1 for z in m if z[2] == "CIEL"), m_[:, 0].min(), m_[:, 0].max(), m_[:, 1].min(), m_[:, 1].max(), collections.Counter(z[2] for z in m).most_common(6)))
