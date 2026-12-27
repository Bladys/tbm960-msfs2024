# -*- coding: utf-8 -*-
"""bilan des vues, triangle par triangle (meme ordre dans tous les etats) : pieces jamais vues, triangles jamais vus, trous (faces vues de dos). python bilan_vus.py avant sorti,rentre,"capot ouvert" """
import sys, numpy as np
MOI = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/trains_helice/"
quoi, etats = sys.argv[1], sys.argv[2].split(","); Z = [dict(np.load(MOI + "travail/vus_%s_%s.npz" % (quoi, e.replace(" ", "_")))) for e in etats]
M = [z["mo"] for z in Z]; print("triangles mesures par etat", [int(m.sum()) for m in M]); assert len(set(int(m.sum()) for m in M)) == 1
vu = sum(z["vu"][m] for z, m in zip(Z, M)); z0 = Z[0]; num = z0["num"][M[0]]; n = len(z0["nb"]); pv = np.bincount(num, vu, n); nb = np.bincount(num, minlength=n); jam = pv == 0; tj = np.bincount(num, vu == 0, n)
noeud, module = z0["noeud"], z0["module"]; lo, hi = z0["lo"], z0["hi"]
print("module / noeud : triangles, pieces ; pieces jamais vues (triangles) ; triangles jamais vus en tout")
for mod in sorted(set(module[nb > 0])):
    g0 = (module == mod) & (nb > 0); tot = np.array([nb[g0].sum(), nb[g0 & jam].sum(), tj[g0].sum()]); print("==", mod, "%d triangles, pieces jamais vues %d t, triangles jamais vus %d" % tuple(tot))
    for no in sorted(set(noeud[g0]), key=lambda k: -nb[g0 & (noeud == k)].sum())[:26]:
        g = g0 & (noeud == no); print("  %-28s %6d t %4d p | jamais vues %6d t (%3d p) | %6d" % (no, nb[g].sum(), g.sum(), nb[g & jam].sum(), (g & jam).sum(), tj[g].sum()))
print("plus grosses pieces jamais vues :")
for c in sorted(np.nonzero(jam & (nb > 0))[0], key=lambda c: -nb[c])[:16]: print("  %5d t %-26s centre %s taille %s mm" % (nb[c], noeud[c], ((lo[c] + hi[c]) / 2).round(3), (1e3 * (hi[c] - lo[c])).round(0)))
print("trous : faces vues de dos, pixels dans la pire vue")
for e, z, m in zip(etats, Z, M):
    d = np.bincount(z["num"], z["dos"], len(z["nb"])); i = np.full(len(z["nb"]), -1); q = np.nonzero(z["dos"] > 0)[0]; q = q[np.argsort(z["dos"][q])]; i[z["num"][q]] = z["ou"][q]; print(" --", e)
    for c in np.argsort(-d)[:12]:
        if d[c] > 40: print("   %6d px vue %2d  %5d t %s/%s centre %s taille %s" % (d[c], i[c], z["nb"][c], z["module"][c], z["noeud"][c], ((z["lo"][c] + z["hi"][c]) / 2).round(3), (1e3 * (z["hi"][c] - z["lo"][c])).round(0)))
