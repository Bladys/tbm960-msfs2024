"""distance la plus courte entre chaque pièce du moteur et les pièces du groupe CAPOT (tôle, mousses, raidisseurs, joint), capot fermé puis pendant l'ouverture ; aussi avec le vérin à gaz et le châssis.
blender -b --python jeu_capot.py -- <ensemble.blend> <CO> [seuil mm]"""
import sys, os
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1])
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SEUIL = float(A[2]) if len(A) > 2 else 5.0; IN = .0254
bpy.ops.wm.open_mainfile(filepath=A[0]); P = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or not len(o.data.polygons): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); P.append(dict(nom=o.name, os=o["os"], mod=o.get("module", ""), co=c, tri=t.reshape(-1, 3)))


def bouge(p, M):
    m = np.asarray(M.get(p["os"], np.eye(4))); return p["co"] @ m[:3, :3].T + m[:3, 3]


def seme(p, c, pas=.35):
    """sommets et points des arêtes longues : une face plate peut frôler entre ses sommets"""
    T = c[p["tri"]]; Q = [c]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        d = np.linalg.norm(T[:, a] - T[:, b], axis=1); n = int(min(12, np.ceil(d.max() / pas))) if len(d) else 0
        for k in range(1, n): Q.append((T[:, a] + (T[:, b] - T[:, a]) * k / n)[d > pas])
    return np.concatenate(Q)


for capot, vibre in [(c, v) for c in (0.0, .5, .85, 1.0) for v in (0.0, .125, .25, .375, .625, .75, .875)]:
    e = {**FA.CLES, "capot": capot, "vibre": vibre, "timon": 1.0 if capot else 0.0}; M = K.etat(**e); L = []
    autres = [p for p in P if p["mod"] != "moteur" and p["os"] in ("CAPOT", "VERIN_CORPS", "VERIN_TIGE")]; arbres = []
    for r in autres: c = bouge(r, M); arbres.append((r["nom"], BVHTree.FromPolygons(c.tolist(), r["tri"].tolist()), c.min(0), c.max(0)))
    for p in P:
        if p["mod"] != "moteur": continue
        q = seme(p, bouge(p, M)); best = (9e9, "", None)
        for nom, b, lo, hi in arbres:
            k = ((q > lo - .6) & (q < hi + .6)).all(1)
            for v in q[k]:
                h = b.find_nearest(Vector(v), min(best[0], .6))
                if h[0] is not None and h[3] < best[0]: best = (h[3], nom, v * 25.4)
        if best[0] * 25.4 < SEUIL + (0 if capot else 4): L.append((best[0] * 25.4, p["nom"], best[1], best[2].round(1).tolist()))
    print("capot %.2f vibre %.3f" % (capot, vibre), "; ".join("%s / %s %.1f mm en %s" % (n, r, d, v) for d, n, r, v in sorted(L)[:2]) or "rien a moins de %.0f mm" % SEUIL, flush=True)
