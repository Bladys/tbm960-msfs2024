# cherche les manques d'une tole par rapport a son contour, dans le plan (u, v) des UV
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for nom in a[1].split(","):
    o = bpy.data.objects[nom]; me = o.data; uv = np.empty(2 * len(me.loops), np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
    co = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] / .0254 * [1, 1, -1]
    from collections import Counter
    E = Counter(); info = {}
    for p in me.polygons:
        k = list(p.loop_indices); n = len(k)
        for i in range(n):
            e = tuple(sorted((vi[k[i]], vi[k[(i + 1) % n]]))); E[e] += 1; info[e] = p.index
    b = [e for e, c in E.items() if c == 1]; print(nom, "faces", len(me.polygons), "aretes de bord", len(b), "sommets", len(co))
    L = [(np.linalg.norm(co[i] - co[j]), co[i].round(2).tolist(), co[j].round(2).tolist()) for i, j in b]; L.sort(key=lambda x: -x[0]); print("  plus longues aretes de bord", L[:4])
    # triangles tres effiles
    t = []
    for p in me.polygons:
        P = co[list(p.vertices)]; l = np.linalg.norm(P - np.roll(P, -1, 0), axis=1); h = 2 * p.area / .0254 ** 2 / l.max(); t.append((h, l.max(), P.mean(0).round(2).tolist()))
    t.sort(); print("  faces les plus fines", t[:6])
