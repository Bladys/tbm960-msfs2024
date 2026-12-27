# passages.py <blend> [paires=A:B,C:D] [boites=NOM,NOM] [course=1] [min=.02] : penetrations par etat, dans T ; course fine de l'amortisseur et du braquage pour les pieces du module bas
import sys, os, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import bpy
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254; MIN = float(Q.get("min", .02)); T2H = np.array(K.T2H); H2T = np.linalg.inv(T2H); P = {}
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t)
    P[o.name] = dict(nom=o.name, os=o["os"], mod=o.get("module", ""), co=c, tri=t.reshape(-1, 3), lo=c.min(0), hi=c.max(0))
for p in P.values(): p["arbre"] = BVHTree.FromPolygons(p["co"].tolist(), p["tri"].tolist())
for n in filter(None, Q.get("boites", "").split(",")):
    for k in P:
        if k.startswith(n): v = P[k]["co"] @ H2T[:3, :3].T + H2T[:3, 3]; print("BOITE", k, P[k]["os"], "X %.3f %.3f  Y %.3f %.3f  Z %.3f %.3f" % (v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].min(), v[:, 2].max()))
def dedans(b, v):
    n = 0; o = Vector(v); d = Vector((.3713, .7319, .5714)).normalized()
    while n < 40:
        h = b["arbre"].ray_cast(o, d)
        if h[0] is None: break
        n += 1; o = h[0] + d * 1e-4
    return n % 2
def pire(p, q, M):
    m = 0.0; ou = None
    for a, b in ((p, q), (q, p)):
        R = np.linalg.inv(M[b["os"]]) @ M[a["os"]]; c = a["co"] @ R[:3, :3].T + R[:3, 3]; k = np.all((c > b["lo"] - .01) & (c < b["hi"] + .01), 1)
        for v in c[k]:
            r = b["arbre"].find_nearest(Vector(v))
            if r[0] is None: continue
            d = (Vector(v) - r[0]).dot(r[1])
            if -d > max(m, MIN) and dedans(b, v): m = -d; ou = (H2T @ M[b["os"]] @ np.r_[v, 1])[:3]; qui = a["nom"]
    return m, ou
S = [("statique", (1, 0, 0, 0))]
if Q.get("course"): S = [("comp %+.2f" % c, (1, c, 0, 0)) for c in (-5, -4.2, -3.4, -2.6, -1.8, -1.2, -.6, 0, .5, 1.0, 1.3, 1.6, 1.9, 2.1, 2.3)] + [("comp %+.1f braq %+d" % (c, b), (1, c, b, 0)) for c in (-5, 0, 2.3) for b in (-28, -14, 14, 28)]
L = [tuple(x.split(":")) for x in Q["paires"].split(",")] if "paires" in Q else [(a, b) for i, a in enumerate(P) for b in list(P)[i + 1:] if P[a]["os"] != P[b]["os"] and "bas" in (P[a]["mod"], P[b]["mod"])]; vus = {}
for nom, e in S:
    M = K.etat(*e)
    for a, b in L:
        m, ou = pire(P[a], P[b], M)
        if m > MIN: vus.setdefault((a, b), []).append((m, nom, ou))
for (a, b), l in sorted(vus.items(), key=lambda kv: -max(x[0] for x in kv[1])): print("PASSE", a, b, " | ".join("%s %.3f T(%.2f %.2f %.2f)" % (n, m, *o) for m, n, o in l))
print("FIN", len(vus))
