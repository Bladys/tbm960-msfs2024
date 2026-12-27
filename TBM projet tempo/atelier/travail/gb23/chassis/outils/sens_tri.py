# sens des faces d'une piece ouverte : depuis chaque face, on regarde de quel cote la piece est vue ; une face est juste si on la voit de face depuis au moins une direction libre et jamais de dos
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); CO = sys.argv[i + 1]; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, importlib
from geo import objet
from mathutils.bvhtree import BVHTree
from mathutils import Vector
P = importlib.import_module("pieces_gb23_chassis"); noms = sys.argv[i + 2].split(","); L = {d["nom"]: d for d in P.pieces()}; S = []
G = [Vector(v).normalized() for v in np.random.default_rng(3).normal(size=(160, 3))]
O = {}
for n, d in L.items():
    p = d["p"]; O[n] = p if hasattr(p, "data") else objet(p, n, angle=35.0)
V, F, K = [], [], []
for n, o in O.items():
    k = len(V); V += [v.co.copy() for v in o.data.vertices]
    for f in o.data.polygons: F.append([k + j for j in f.vertices]); K.append((n, f.index))
A = BVHTree.FromPolygons(V, F)
for n in noms:
    me = O[n].data; dos = face = cache = 0; pb = []
    me.calc_loop_triangles()
    for f in me.loop_triangles:                                                    # par triangle : le centre d'un polygone creux peut tomber hors de sa face
        q = [me.vertices[k].co for k in f.vertices]; c, N = (q[0] + q[1] + q[2]) / 3, me.polygons[f.polygon_index].normal; av = ar = 0
        if f.area < 1e-9: continue
        for g in G:
            s = g.dot(N)
            if abs(s) < .15: continue
            if A.ray_cast(c + g * 1e-5, g)[0] is None:
                if s > 0: av += 1
                else: ar += 1
        if ar > av: dos += 1; pb.append((f.polygon_index, round(f.area * 1e6, 2), tuple(round(v * 1000) for v in c), tuple(round(v, 2) for v in N), av, ar))
        elif av: face += 1
        else: cache += 1
    print("%-28s faces %d : vues de face %d, cachees %d, vues DE DOS %d" % (n, len(me.loop_triangles), face, cache, dos)); [print("    ", q) for q in pb[:12]]
