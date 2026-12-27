# -*- coding: utf-8 -*-
"""dosfin.py ens.blend cote=g : chaque petite piece de peau et equipement est regardee de pres dans plusieurs directions ; compte les rayons dont la premiere face touchee est vue de dos"""
import sys, os; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); C_ = Q.get("cote", "g"); N = int(Q.get("n", "110")); IN = .0254
et = {**FA.CLES, **dict((k, float(v)) for k, v in (z.split(":") for z in Q.get("etat", "").split(",") if z))}; M = K.etat(**et); V, T, I, NOM, MOD, BOX = [], [], [], [], [], []; nv = 0
bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or (o.name.startswith("ETIQUETTE_") and "etiq" not in Q) or o.get("cote", "") not in ("", C_): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; s = o["os"]
    if s in K.CHAINES: c = K.deforme(s, et[K.CHAINES[s]["cle"]], c, M)
    elif s in M: m = np.asarray(M[s]); c = c @ m[:3, :3].T + m[:3, 3]
    if C_ == "d" and "miroir" in Q: c = c * (-1, 1, 1)
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if np.linalg.det(B[:3, :3]) < 0: t = t[:, ::-1]
    V.append(c); T.append(t + nv); I.append(np.full(len(t), len(NOM))); nv += len(c); NOM.append(o.name); MOD.append(o.get("module", "")); BOX.append((c.min(0), c.max(0)))
V, T, I = np.concatenate(V), np.concatenate(T), np.concatenate(I); b = BVHTree.FromPolygons(V.tolist(), T.tolist()); print("objets", len(NOM), "triangles", len(T), "modules", sorted(set(MOD)))
def ilots(k):
    """decoupe un objet fait de morceaux separes (vis, plaques) en boites, au plus 14"""
    t = T[I == k]; u, r = np.unique(np.round(V[t].reshape(-1, 3), 3), axis=0, return_inverse=True); r = np.asarray(r).reshape(-1, 3); p = np.arange(len(u))
    while True:
        q = p.copy(); m = np.minimum(np.minimum(p[r[:, 0]], p[r[:, 1]]), p[r[:, 2]]); [np.minimum.at(q, r[:, j], m) for j in range(3)]; q = q[q]
        if (q == p).all(): break
        p = q
    G = [u[p == g] for g in np.unique(p)]; G = [(g.min(0), g.max(0)) for g in G]
    # reunit les boites qui se touchent
    H = []
    for g in sorted(G, key=lambda g: -np.prod(g[1] - g[0] + .01)):
        for h in H:
            if (g[0] <= h[1] + .05).all() and (g[1] >= h[0] - .05).all(): h[0], h[1] = np.minimum(h[0], g[0]), np.maximum(h[1], g[1]); break
        else: H.append([g[0], g[1]])
    return H
petits = [k for k, n in enumerate(NOM) if MOD[k] == Q["mod"] and not any(n.startswith(z) for z in Q.get("sauf", "@").split(","))] if "mod" in Q else [k for k, n in enumerate(NOM) if n.startswith("ETIQUETTE_") or n.startswith("EQ_") or n.startswith("AILE_VIS") or n.startswith("AILE_PLAQUES") or n.startswith("AILE_CLOISON") or n.startswith("AILE_MARCHE") or n.startswith("AILE_PANNEAU") or n.startswith("AILE_JOINT") or n.startswith("AILE_BOUDIN") or n.startswith("AILE_PEAU_RADAR") or n.startswith("AILE_BA")]
print("piece".ljust(28), "rayons", " dos", " exemples (piece touchee de dos ; place ; derriere)"); total = 0
for k in petits:
    H = ilots(k); H = H if len(H) <= 14 else [H[i] for i in np.unique(np.linspace(0, len(H) - 1, 14).round().astype(int))]; n = ndos = 0; ex = collections.Counter(); ou = {}
    for lo, hi in H:
        c = (lo + hi) / 2; r = max(np.linalg.norm(hi - lo) / 2, .05); haut = c[1] > float(np.mean([V[T[I == k]][..., 1].mean()])) - 99
        ys = float(c[1]); 
        import cotes_aile as G
        h, bas = [float(f(np.array([min(max(c[0], 27.0), 240.0)]), np.array([c[2]]))[0]) for f in (G.y_haut, G.y_bas)] if -183 < c[2] < -128 else (c[1] + 1, c[1] - 1); sg = 1 if abs(ys - h) < abs(ys - bas) else -1; avant = c[2] > -136
        D = [(0, sg, .001), (.55, .8 * sg, .2), (-.55, .8 * sg, .2), (.1, .7 * sg, .7), (.1, .7 * sg, -.7), (.8, .35 * sg, .35), (-.8, .35 * sg, -.35)] + ([(0, .1, 1), (.4, -.5 * sg, .8)] if avant else [])
        for d in D:
            d = Vector(d).normalized(); x = Vector((0, 1, 0)).cross(d); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = d.cross(x); S = np.linspace(-r, r, N // (2 if len(H) > 4 else 1))
            for u in S:
                for v in S:
                    P = Vector(c) + x * u + y * v + d * (r + 40); s = 0
                    h_ = b.ray_cast(P, -d)
                    if h_[0] is None: continue
                    j = int(I[h_[2]])
                    if h_[1].dot(d) < 0:
                        q = b.ray_cast(h_[0] - d * .002, -d); ex[NOM[j]] += 1; ndos += 1
                        if NOM[j] not in ou: ou[NOM[j]] = (tuple(round(w, 2) for w in h_[0]), tuple(round(w, 2) for w in d), NOM[int(I[q[2]])] if q[0] is not None else "rien")
                    n += j == k
    total += ndos
    if "propre" in Q: ex = collections.Counter({a: m for a, m in ex.items() if a == NOM[k]}); ndos = sum(ex.values())
    if ndos: print(NOM[k].ljust(28), "%6d %4d" % (n, ndos), " ".join("%s %d %s" % (a, m, ou[a]) for a, m in ex.most_common(3))[:330])
    else: print(NOM[k].ljust(28), "%6d %4d" % (n, 0))
print("TOTAL dos", total)
