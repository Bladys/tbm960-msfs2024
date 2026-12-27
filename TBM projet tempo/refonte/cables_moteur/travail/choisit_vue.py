"""bl choisit_vue.py <fichier.blend ...> -- : cherche, pour chaque piece visee, les places de camera a 30 cm d'ou on la voit le mieux, portes ouvertes (capots et portes retires).
lignes du fichier de cibles : nom;PIECE,PIECE;centre x,y,s;rayon des points vises;distance"""
import sys, math; sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; F, G, L = A[:3]; IN = .0254; ote = set(open(A[3]).read().strip().split(",")) if len(A) > 3 else set()
H = lambda v: np.array([v[0], v[2], -v[1]]) / IN; V, P, NOM = [], [], []
def charge(f, garde):
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not garde(o.name) or o.name.startswith(("PORTE_", "CAPOT_G", "CAPOT_D", "VITRE")): continue
        me = o.data; n = len(V); M = o.matrix_world; V.extend([H(M @ v.co) for v in me.vertices]); P.extend([tuple(n + i for i in p.vertices) for p in me.polygons]); NOM.extend([o.name] * len(me.polygons))
charge(G, lambda n: n not in ote); m = len(NOM); charge(F, lambda n: True)
T = BVHTree.FromPolygons([tuple(v) for v in V], P); Va = np.array(V); print("triangles", len(P), "contexte", m)
noms = np.array(NOM); C = np.array([Va[list(p)].mean(0) for p in P])
for li in open(L, encoding="utf-8"):
    q = [x.strip() for x in li.split("#")[0].split(";")]
    if len(q) < 5: continue
    c = [float(x) for x in q[2].split(",")]; c = np.array([c[0], c[1], -3.85 - c[2]]); r, d = float(q[3]), float(q[4]); k = np.nonzero(np.isin(noms, q[1].split(",")) & (np.linalg.norm(C - c, axis=1) < r))[0]
    rng = np.random.default_rng(1); k = rng.choice(k, min(160, len(k)), replace=False); R = []
    for i in range(900):
        z = 1 - 2 * (i + .5) / 900; a = i * 2.399963; u = np.array([math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a)])
        if u[1] < -.35: continue
        o = c + u * d; h = T.find_nearest(Vector(o)); libre = h[3] or 9
        if libre < .9: continue
        n = 0
        for j in k:
            w = C[j] - o; l = np.linalg.norm(w); w = w / l
            t = T.ray_cast(Vector(o), Vector(w), l + .01)
            if t[2] is not None and (t[2] == j or l - t[3] < .05): n += 1
        R.append((n / len(k), libre, u.round(2)))
    R.sort(key=lambda x: -x[0]); print(q[0], "points", len(k), [(round(a, 2), round(b, 1), list(map(float, u))) for a, b, u in R[:7]])
