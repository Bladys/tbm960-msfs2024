# -*- coding: utf-8 -*-
"""Ouvertures de l'avion assemble : pieces mobiles d'une animation contre tout le reste, de 0 a 100 %. venv : ouvre.py <projet> <animation> <sortie.npz> ; Blender : -- <sortie.npz>"""
import sys, os, numpy as np
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if len(A) > 1:
    P, AN, S = A[:3]; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src"); import gltf_np as G
    m = G.Modele(P + "/model/TBM960_PORTES_LOD0.gltf"); an = [a for a in m.j["animations"] if a["name"] == AN][0]; fin = max(float(m.lit(s["input"]).max()) for s in an["samplers"])
    W0 = m.mondes({AN: 0.}); mob = set()
    for t in np.linspace(0, 1, 9)[1:]:
        W = m.mondes({AN: t * fin}); mob |= {i for i in range(len(W)) if np.abs(W[i] - W0[i]).max() > 1e-4}
    D = {}; TT = np.r_[0, .02, .04, .06, .08, np.linspace(.1, 1, 28)]; box = []; loc = {i: np.linalg.inv(W0[i]) for i in mob}
    for n, (i, k), mat, X, I in m.morceaux({AN: 0.}):
        if i in mob: D["M|%s|%s|%d_%d" % (n, mat["name"].replace("TBM960_", ""), i, k)] = X[I].astype(np.float32)
    PO = np.stack([[m.mondes({AN: t * fin})[i] @ loc[i] for i in sorted(mob)] for t in TT]); num = {i: q for q, i in enumerate(sorted(mob))}
    for c, x in D.items():
        q = num[int(c.split("|")[3].split("_")[0])]; v = x.reshape(-1, 3)[::7]
        for M in PO[:, q]: y = v @ M[:3, :3].T + M[:3, 3]; box += [y.min(0), y.max(0)]
    lo, hi = np.min(box, 0) - .02, np.max(box, 0) + .02
    def fixe(mod, doc, saute=()):
        for n, (i, k), mat, X, I in doc.morceaux():
            if i in saute or n.startswith(("TBM960_COL", "COL_")) or "GAU_034" in n or "invisible" in str(mat.get("extensions", "")): continue
            T = X[I]; g = ((T.max(1) > lo) & (T.min(1) < hi)).all(1)
            if g.any(): D["F|%s:%s|%s|%d_%d" % (mod, n, mat["name"].replace("TBM960_", ""), i, k)] = T[g].astype(np.float32)
    fixe("POR", m, mob)
    for q in ("FUSELAGE", "CABINE", "COCKPIT", "AILE_GAUCHE", "AILE_DROITE"):
        f = P + "/model/TBM960_%s_LOD0.gltf" % q
        if os.path.exists(f): fixe(q[:3], G.Modele(f))
    D["PO"] = PO; D["TT"] = TT; D["num"] = np.array(sorted(mob)); np.savez(S, **D); print(AN, "duree %.2f s ; %d groupes mobiles, %d fixes ; boite" % (fin, sum(k[0] == "M" for k in D), sum(k[0] == "F" for k in D)), lo.round(2), hi.round(2))
else:
    from mathutils.bvhtree import BVHTree
    Z = np.load(A[0]); num = {int(i): q for q, i in enumerate(Z["num"])}; TT, PO = Z["TT"], Z["PO"]
    arbre = lambda T: BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist())
    F = [(k.split("|"), Z[k], arbre(Z[k])) for k in Z.files if k.startswith("F|")]; M = [(k.split("|"), Z[k]) for k in Z.files if k.startswith("M|")]; R = {}
    for it, t in enumerate(TT):
        for km, X in M:
            W = PO[it, num[int(km[3].split("_")[0])]]; Y = X.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; T = Y.reshape(-1, 3, 3); a = None; lo, hi = Y.min(0), Y.max(0)
            for kf, x, b in F:
                y = x.reshape(-1, 3)
                if (y.min(0) > hi).any() or (y.max(0) < lo).any(): continue
                a = a or arbre(T); o = a.overlap(b)
                if o: R.setdefault((km[1] + "/" + km[2], kf[1] + "/" + kf[2]), {})[round(float(t), 2)] = (len(o), T[[i for i, _ in o]].mean((0, 1)).round(3).tolist())
    for (a, b), r in sorted(R.items(), key=lambda q: -max(v[0] for v in q[1].values())):
        n0 = r.get(0., (0,))[0]; pire = max(r, key=lambda t: r[t][0]); print("%-46s x %-50s ferme %4d ; pire %4d a %.2f %s ; de %.2f a %.2f" % (a[:46], b[:50], n0, r[pire][0], pire, r[pire][1], min(r), max(r)))
