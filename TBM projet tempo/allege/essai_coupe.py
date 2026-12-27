import sys, os, numpy as np, scene as S
from gltf_np import Modele
from coupe import Piece
MOD, Q, LOTS = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","); m = Modele(os.path.join(S.MODELES, "%s_LOD%d.gltf" % (MOD, Q))); z = {}
for l in LOTS:
    f = np.load(os.path.join(S.TRAVAIL, "px_%s_L%d_%s_g1.npz" % (MOD[7:], Q, l)))
    for k in f.files: z[k] = z.get(k, 0) + f[k]
L = [Piece(m, *map(int, k.split("_")), z[k]) for k in z]; tot = sum(p.px.sum() for p in L); print("%s : %d primitives, %d triangles, %d morceaux, %d pixels" % (MOD, len(L), sum(len(p.px) for p in L), sum(p.nc for p in L), tot))
for vu, an in ((1, 0), (1, 1), (1, 3), (2, 2), (2, 5), (3, 5), (5, 10)):
    G = [p.choisit(vu, 3, an) for p in L]; print("garde si >= %d px, voisins de >= %d px : %7d triangles, pixels perdus %.3f %%" % (vu, an, sum(g.sum() for g in G), 100 * sum(p.px[~g].sum() for p, g in zip(L, G)) / tot))
# morceaux entiers : rendement en pixels par triangle garde
G = [p.choisit(1, 3, 3) for p in L]; R = []
for a, (p, g) in enumerate(zip(L, G)):
    n = np.bincount(p.c, g, p.nc); x = np.bincount(p.c, p.px, p.nc); R += [(x[i] / max(n[i], 1), a, i, n[i], x[i], p.taille[i]) for i in range(p.nc) if n[i]]
R = np.array(R); o = np.argsort(R[:, 0]); C, D = np.cumsum(R[o, 3]), np.cumsum(R[o, 4]); print("morceaux entiers retires, du moins rentable au plus rentable (tous / moins de 4 pouces) :"); pt = o[R[o, 5] < 4]; Cp, Dp = np.cumsum(R[pt, 3]), np.cumsum(R[pt, 4])
for f in (.0005, .001, .002, .005, .01, .02, .03): i, j = np.searchsorted(D, f * tot), np.searchsorted(Dp, f * tot); print("   perte %.2f %% des pixels : %7d triangles en %5d morceaux   |   petits seulement : %7d en %5d" % (100 * f, C[min(i, len(C) - 1)], i, Cp[min(j, len(Cp) - 1)], j))
print("plus gros morceaux (triangles, gardes, pixels, taille en pouces) :"); 
for a, (p, g) in enumerate(zip(L, G)):
    n = np.bincount(p.c, minlength=p.nc)
    for i in np.argsort(-n)[:3]: print("   %-24s %-20s %6d %6d %8d  %5.1f po  x %.0f..%.0f y %.0f..%.0f a %.0f..%.0f" % (p.nom, p.mat, n[i], g[p.c == i].sum(), p.px[p.c == i].sum(), p.taille[i], p.lo[i, 0], p.hi[i, 0], p.lo[i, 1], p.hi[i, 1], p.lo[i, 2], p.hi[i, 2]))
