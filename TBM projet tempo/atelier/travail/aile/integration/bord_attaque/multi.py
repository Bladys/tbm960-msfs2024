# arêtes partagées par plus de deux faces : où sont-elles (repère H) ? multi.py <blend> <pièce>
import bpy, sys, collections
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; me = o.data; W = o.matrix_world
n = collections.Counter(tuple(sorted(k)) for p in me.polygons for k in p.edge_keys)
for (a, b), k in n.items():
    if k > 2:
        P = [W @ me.vertices[i].co / .0254 for i in (a, b)]; print("MULTI", k, [tuple(round(c, 3) for c in (p.x, p.z, -p.y)) for p in P])
        for q in me.polygons:
            if a in q.vertices and b in q.vertices: print("   face", q.index, "aire", round(q.area / .0254 ** 2, 5), [tuple(round(c, 3) for c in (lambda v: (v.x, v.z, -v.y))(W @ me.vertices[i].co / .0254)) for i in q.vertices])
