# -*- coding: utf-8 -*-
"""joue du montant arriere pilote : part des rayons partis de la cabine qui rencontrent d'abord une face vue de dos ; phare de givre : ce qu'on voit derriere la glace ; cuvette de poignee"""
import sys, os
sys.dont_write_bytecode = True
SRC, MODS = sys.argv[sys.argv.index("--") + 1:][:2]; sys.path.insert(0, SRC)
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pieces_fus_porte_pilote as PPm
IN = .0254; VB = np.array([[1, 0, 0], [0, 0, -1.0], [0, 1, 0]])
def lit(mod, noms=None):
    with bpy.data.libraries.load(os.path.join(MODS, "mod_%s.blend" % mod), link=False) as (s, d): d.objects = [n for n in s.objects if noms is None or n in noms]
    R = []
    for o in d.objects:
        me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", F); R.append((o.name, (V.reshape(-1, 3) / IN) @ VB, F.reshape(-1, 3)))
    return R
def arbre(P):
    n = 0; X, Y, I = [], [], []
    for i, (nom, V, F) in enumerate(P): X.append(V); Y.append(F + n); I += [i] * len(F); n += len(V)
    return BVHTree.FromPolygons(np.concatenate(X).tolist(), np.concatenate(Y).tolist(), all_triangles=True), np.array(I)
P = lit("porte_pilote"); G = [p for p in P if p[0] == "PP_HABILLAGE_GRIS"]; b, _ = arbre(G); rng = np.random.default_rng(3); r = {}
for nom, o in (("place droite", (-12, 24, -138)), ("entre les sieges", (0, 18, -128)), ("cabine", (0, 20, -175))):
    n = dos = 0
    for y in np.arange(-10.3, 11.5, .12):
        for a in np.arange(-149.1, -140.8, .12):
            d = Vector((20.6, y, a)) - Vector(o); h = b.ray_cast(Vector(o), d.normalized(), 200)
            if h[0] is None: continue
            n += 1; dos += h[1].dot(d) > 0
    # recul du dos derriere la face vue
    print("JOUE %s : %d rayons, %d vus de dos (%.1f %%)" % (nom, n, dos, 100.0 * dos / max(n, 1)))
# epaisseur derriere la face vue : second impact
E = []
for y in np.arange(-10.0, 11.0, .15):
    for a in np.arange(-149.0, -143.0, .15):
        o = Vector((10.0, y, a)); h = b.ray_cast(o, Vector((1, 0, 0)), 30)
        if h[0] is None: continue
        h2 = b.ray_cast(h[0] + Vector((1e-4, 0, 0)), Vector((1, 0, 0)), 30)
        if h2[0] is not None: E.append(h2[0].x - h[0].x)
E = np.array(E); print("JOUE epaisseur suivant x : min %.3f, 1 %% %.3f, mediane %.3f po, %d points, moins de .05 po : %.1f %%" % (E.min(), np.percentile(E, 1), np.median(E), len(E), 100 * (E < .05).mean()))
V = lit("vitrage"); S = [p for p in P if p[0] not in ("PP_PHARE_VERRE",)]; b, I = arbre(S); M = PPm.M_PH; w, h_ = PPm.PHARE_L; c = {}
for fx in np.linspace(-.46, .46, 90):
    for fy in np.linspace(-.46, .46, 100):
        o = Vector((M @ [fx * w, fy * h_, .5, 1])[:3]); d = Vector(-M[:3, 2]); x = b.ray_cast(o, d, 6); k = "rien" if x[0] is None else S[I[x[2]]][0] + (" DOS" if x[1].dot(d) > 0 else ""); c[k] = c.get(k, 0) + 1
print("PHARE vu de face :", {k: "%.1f %%" % (100.0 * v / 9000) for k, v in sorted(c.items(), key=lambda t: -t[1])})
M = PPm.M_POI; c = {}
for x in np.linspace(-1.0, 6.0, 140):
    for y in np.linspace(-.8, .8, 60):
        for t in ((0, 0, -1), (0, .7, -1), (0, -.7, -1)):
            d = Vector((M[:3, :3] @ np.array(t)).tolist()).normalized(); o = Vector((M @ [x - t[0] * .6, y - t[1] * .6, .6, 1])[:3]); q = b.ray_cast(o, d, 6); k = "rien" if q[0] is None else S[I[q[2]]][0] + (" DOS" if q[1].dot(d) > 0 else ""); c[k] = c.get(k, 0) + 1
print("POIGNEE :", {k: v for k, v in sorted(c.items(), key=lambda t: -t[1])})
