# Combien coutent les petites pieces selon leur exposition : pixels par pouce carre, rapportes a ceux des surfaces bien visibles de la meme famille.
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
    G = [p.choisit(1, 3, 4) for p in L]; R = []; dens = np.concatenate([p.px / np.maximum(p.aire, 1e-6) for p in L]); ai = np.concatenate([p.aire for p in L]); o = np.argsort(dens); c = np.cumsum(ai[o] * (dens[o] > 0)); ref = np.interp(.90 * c[-1], c, dens[o]); tot = sum(p.px.sum() for p in L)
    for p, g in zip(L, G):
        n, x, a = np.bincount(p.c, g, p.nc), np.bincount(p.c, p.px, p.nc), np.bincount(p.c, p.aire, p.nc); R += [(x[i] / max(a[i], 1e-6) / ref, n[i], x[i], p.taille[i]) for i in range(p.nc) if n[i]]
    R = np.array(R); print("%s : %d gardes sans sacrifice, reference %.0f px/po2 (90 %% des surfaces vues)" % (fam, sum(g.sum() for g in G), ref))
    for t in (.002, .005, .01, .02, .03, .05, .1): z = (R[:, 0] < t) & (R[:, 3] < 6); print("   pieces de moins de 6 po vues a moins de %4.1f %% : %5d pieces, %6d triangles, %.3f %% des pixels" % (100 * t, z.sum(), R[z, 1].sum(), 100 * R[z, 2].sum() / tot))
