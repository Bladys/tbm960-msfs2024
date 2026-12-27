"""croisements REELS (triangles qui se coupent) entre les pieces de peau et celles des voisins, etat par etat ; convient aux toles ouvertes. usage : -- ens.blend jeux [prefixe]"""
import sys, os; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; P = []; pre = A[2] if len(A) > 2 else "AILE_"
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o["os"] in K.CHAINES: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if len(t): P.append(dict(nom=o.name, os=o["os"] if o["os"] in K.GROUPES else FA.RACINE, mod=o.get("module", ""), cote=o.get("cote", ""), co=c, tri=t))
def seg_tri(p, q, tri):
    """points d'intersection des segments p->q avec les triangles tri (n,3,3)"""
    d = q - p; e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-12; f = 1 / np.where(ok, a, 1); s = p - tri[:, 0]; u = f * (s * h).sum(1); w = np.cross(s, e1); v = f * (d * w).sum(1); t = f * (e2 * w).sum(1); ok &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t >= 0) & (t <= 1); return (p + t[:, None] * d)[ok]
E = [("repos", {})] + sum((FA.JEUX[k] for k in A[1].split("+")), []) if A[1] != "repos" else [("repos", {})]; vus = {}
for nom, et in E:
    M = K.etat(**et); cache = {g for g, f in FA.CACHES.items() if f({**K.CLES, **et})}
    for p in P: m = M[p["os"]]; p["W"] = p["co"] @ m[:3, :3].T + m[:3, 3]; p["T"] = None
    for p in P:
        if p["mod"] != "peau" or not p["nom"].startswith(pre): continue
        for q in P:
            if q["mod"] == "peau" or q["os"] in cache or {p["cote"], q["cote"]} == {"g", "d"}: continue
            if nom != "repos" and q["os"] == p["os"]: continue
            if (p["W"].min(0) > q["W"].max(0)).any() or (p["W"].max(0) < q["W"].min(0)).any(): continue
            for r in (p, q):
                if r["T"] is None: r["T"] = BVHTree.FromPolygons(r["W"].tolist(), r["tri"].tolist())
            L = p["T"].overlap(q["T"])
            if not L: continue
            L = np.array(L); a, b = p["W"][p["tri"][L[:, 0]]], q["W"][q["tri"][L[:, 1]]]; X = np.concatenate([seg_tri(a[:, i], a[:, (i + 1) % 3], b) for i in range(3)] + [seg_tri(b[:, i], b[:, (i + 1) % 3], a) for i in range(3)])
            if not len(X): continue
            lo, hi = X.min(0), X.max(0); e = float(np.linalg.norm(hi - lo)); k = (p["nom"], q["nom"])
            if k not in vus or e > vus[k][0]: vus[k] = [e, nom, lo, hi, (vus[k][4] if k in vus else []) + [nom]]
            else: vus[k][4].append(nom)
for (a, b), (e, nom, lo, hi, L) in sorted(vus.items(), key=lambda z: -z[1][0]): print("CROISE %-24s %-28s trace %.2f in  %-12s x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f  (%d etats)" % (a, b, e, nom, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], len(L)))
print("TOTAL", len(vus))
