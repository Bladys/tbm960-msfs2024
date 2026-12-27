# -*- coding: utf-8 -*-
"""ou sont les pixels vus de dos : amas (pouces, x y a), matiere, et ce que le jeu montre derriere (ciel ou piece). jours_ou.py <model> niveau volet vue[,vue]"""
import sys, re, numpy as np
A = sys.argv[1:]; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; s = open(T + "refonte/ailes/outils/jours.py", encoding="utf-8").read(); sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
from rendu import Scene, regarde, FERME
from collections import defaultdict
V = eval(re.search(r"^V = (dict\(.*\))$", s, re.M).group(1)); f = {k: dict(v) for k, v in FERME.items()}; f.setdefault("AILE_GAUCHE", {})["VOLET_G"] = float(A[2]) * 11.33
S = Scene(["AILE_GAUCHE"], f, livree=None, niveau=int(A[1]), dossier=A[0]); g = S.C == 0
for n in A[3].split(","):
    o, v, c = V[n]; K = regarde(o, v, c); I = S.lance(g, K, 1100, 700, deux=True)[0]; J = S.lance(g, K, 1100, 700)[0]; m = I >= 0; i = I[m]; j = J[m]; dos = ((S.P[i].mean(1) - np.asarray(o)) * S.G[i]).sum(1) > 1e-4; B = defaultdict(lambda: [0, 0, set()])
    for a, b in zip(i[dos], j[dos]): c_ = S.P[a].mean(0) / .0254; k = (S.pieces[S.M[a]]["mat"], *(np.round(c_ / 4) * 4).astype(int)); B[k][0] += 1; B[k][1] += b < 0; B[k][2].add(int(a))
    print("==", n)
    for k, (x, ciel, t) in sorted(B.items(), key=lambda z: -z[1][0])[:9]: q = S.P[list(t)].mean(1).mean(0) / .0254; print("  %4d px dont %d sur le ciel, %d faces, %s, centre x %.1f y %.1f a %.1f" % (x, ciel, len(t), k[0], q[0], q[1], q[2]))
    # par ou passe le regard : point du rayon a l'aplomb du longeron arriere et un peu devant et derriere
    L = [(a, b) for a, b in zip(i[dos], j[dos]) if b < 0][::7][:14]
    for a, _ in L:
        P = S.P[a].mean(0); d = P - np.asarray(o); print("   face %s" % np.round(P / .0254, 1), " ".join("a%d:(%.1f;%.1f)" % (w, *((np.asarray(o) + d * ((w * .0254 - o[2]) / d[2])) / .0254)[:2]) for w in (-172, -168, -165, -162, -159)))
