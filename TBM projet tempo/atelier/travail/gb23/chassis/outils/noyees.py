# part visible de chaque face d'une piece : rayons lances depuis plusieurs points de la face, dans la demi-sphere de sa normale, contre tout le chariot ; une face noyee n'est vue d'aucun point
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); import bpy, numpy as np, math; from mathutils.bvhtree import BVHTree; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[i + 1]); noms = sys.argv[i + 2].split(","); V, F, Q = [], [], []
for o in bpy.data.objects:
    if o.type != "MESH" or o.get("module", "") not in ("chassis", "moteur", "pupitre", "carrosserie", "cable"): continue
    me = o.data; me.calc_loop_triangles(); k = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; F += [tuple(q + k for q in t.vertices) for t in me.loop_triangles]; Q += [(o.name, t.polygon_index) for t in me.loop_triangles]
B = BVHTree.FromPolygons(V, F); g = np.random.default_rng(3).normal(size=(160, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); G = [Vector(q) for q in g]
def libre(o, d, moi):
    # vrai si le rayon sort sans rien toucher d'autre que la face de depart (un quadrilatere vrille se cache lui-meme)
    for _ in range(4):
        h = B.ray_cast(o, d, 3.0)
        if h[0] is None: return True
        if Q[h[2]] != moi: return False
        o = h[0] + d * 1e-5
    return False


for n in noms:
    o = bpy.data.objects[n]; me = o.data; R = []
    for p in me.polygons:
        P = [o.matrix_world @ me.vertices[k].co for k in p.vertices]; c = sum(P, Vector()) / len(P); N = p.normal; vu = 0
        for q in [c] + [c + (z - c) * .8 for z in P]:
            for d in G:
                if d.dot(N) > .02 and libre(q + N * 2e-5, d, (n, p.index)): vu += 1
        R.append((p.index, vu, c, N, p.area))
    print(n, "%d faces, jamais vues : %d (%.2f in2)" % (len(R), sum(r[1] == 0 for r in R), sum(r[4] for r in R if r[1] == 0) / .0254 ** 2))
    if len(sys.argv) > i + 3: print(" ".join("%d:%d" % (r[0], r[1]) for r in R))
