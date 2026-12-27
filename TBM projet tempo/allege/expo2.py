# Croise l'exposition d'une petite piece et ce qu'elle montre par triangle : ne retirer que ce qui est a la fois cache et cher.
import sys, numpy as np, elaguer as E, scene as S, os
from coupe import Piece
from gltf_np import Modele
mod, q = sys.argv[1], int(sys.argv[2]); m = Modele(os.path.join(S.MODELES, "%s_LOD%d.gltf" % (mod, q))); PX, TR, vu = E.pixels(mod, q); FAM = {}
for i, n in enumerate(m.N):
    if "mesh" not in n: continue
    for k in range(len(m.j["meshes"][n["mesh"]]["primitives"])):
        c = "%d_%d" % (i, k); X = [PX[l][c] for l in E.LOTS(mod, n["name"]) if l in PX and c in PX[l]]
        if X: FAM.setdefault(E.LOTS(mod, n["name"]), []).append(Piece(m, i, k, sum(X)))
for fam, L in FAM.items():
    G = [p.choisit(1, 3, 4) for p in L]; R = []; dens = np.concatenate([p.px / np.maximum(p.aire, 1e-6) for p in L]); ai = np.concatenate([p.aire for p in L]); o = np.argsort(dens); c = np.cumsum(ai[o] * (dens[o] > 0)); ref = np.interp(.90 * c[-1], c, dens[o]); tot = sum(p.px.sum() for p in L); N = sum(g.sum() for g in G)
    for p, g in zip(L, G):
        n, x, a = np.bincount(p.c, g, p.nc), np.bincount(p.c, p.px, p.nc), np.bincount(p.c, p.aire, p.nc); R += [(x[i] / max(a[i], 1e-6) / ref, n[i], x[i], p.taille[i], x[i] / n[i] * N / tot) for i in range(p.nc) if n[i]]
    R = np.array(R); print("%s niv %d : %d gardes sans sacrifice, %.0f px par triangle en moyenne" % (fam, q, N, tot / N))
    for t in (.01, .02, .03, .05, .1):
        for w in (.01, .02, .05, .1, 9): z = (R[:, 0] < t) & (R[:, 3] < 6) & (R[:, 4] < w); print("   vue < %3.0f %% et rendement < %4.2f : %5d pieces %6d tri %.3f %% px" % (100 * t, w, z.sum(), R[z, 1].sum(), 100 * R[z, 2].sum() / tot), end="\n" if w == 9 or w == .05 else " |")
