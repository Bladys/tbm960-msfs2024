"""python ilots_npz.py sortie.npz : ilots d'UV des pieces de la planche Q, sans Blender (densites comprises)"""
import sys, os, math, time, traceback; sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sortie = sys.argv[1]; C = os.path.join(ICI, "..", "src", "fuselage"); sys.path[:0] = [os.path.join(ICI, "factice"), C]
import numpy as np, geo, importlib, atlas; import mathutils, tolerie as TO; TO.Vector = mathutils.Vector; atlas.normales_ponderees = lambda *a, **k: None
src = open(os.path.join(ICI, "sans_blender.py"), encoding="utf-8").read(); exec(src[src.index("import numpy as np, bpy"):src.index("geo.objet = objet")]); geo.objet = objet
T, K, n, tot, vu = [], [], 0, 0, {}
for m in ("empennage", "equipements"):
    M = importlib.import_module("pieces_fus_" + m); M.objet = objet
    for d in M.pieces():
        if d.get("atlas", "D") not in ("D", "Q"): continue
        p = d["p"]
        if d.get("jumeau"): continue
        if hasattr(p, "data"): me = p.data; F, V = me.f, None; uv = np.array(me.uv_layers["UVMap"].data.c["uv"], float).reshape(-1, 2); UV = []; k = 0
        else: F, uv = p.f, None
        if uv is not None:
            for f in F: UV.append(uv[k:k + len(f)]); k += len(f)
        else: UV = [np.array(u, float) for u in p.uv]
        q = {}; pere = list(range(len(F)))
        def r(i):
            while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
            return i
        for i, (f, u) in enumerate(zip(F, UV)):
            for a, c in zip(f, u): j = q.setdefault((a, round(c[0] * 250), round(c[1] * 250)), i); pere[r(i)] = r(j)
        de = d.get("densite", 1.0); G = {}
        for i, u in enumerate(UV): G.setdefault(r(i), []).append(u)
        cle = vu.setdefault(d["miroir"], set()) if d.get("miroir") else set()
        for g in G.values():
            t = np.array([[u[0], u[j], u[j + 1]] for u in g for j in range(1, len(u) - 1)]); mn = t.reshape(-1, 2).min(0); c = (len(t), *np.round(np.ptp(t.reshape(-1, 2), axis=0), 2), *np.round(mn, 0))
            if c in cle: continue
            cle.add(c); T.append((t - mn) * de); K += [n] * len(t); n += 1
T = np.concatenate(T); np.savez(sortie, T=T.astype(np.float32), K=np.array(K)); print(n, "ilots", round(float(np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).sum() / 2)), "po2")
