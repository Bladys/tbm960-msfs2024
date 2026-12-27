import bpy, sys, os, hashlib, numpy as np
A, B = sys.argv[sys.argv.index("--") + 1:][:2]
def lit(D, m):
    with bpy.data.libraries.load(os.path.join(D, "mod_%s.blend" % m), link=False) as (s, d): noms = list(s.objects); d.objects = list(noms)
    R = {}
    for n, o in zip(noms, d.objects):
        me = o.data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); l = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", l); u = np.empty(len(me.loops) * 2, np.float32)
        if me.uv_layers: me.uv_layers[0].data.foreach_get("uv", u)
        me.calc_loop_triangles(); R[n] = (len(me.loop_triangles), hashlib.md5(np.round(c, 6).tobytes()).hexdigest(), hashlib.md5(l.tobytes()).hexdigest(), hashlib.md5(np.round(u, 4).tobytes()).hexdigest(), o.get("atlas"))
    return R
for m in ("porte_pilote", "porte_cabine", "coffre"):
    a, b = lit(A, m), lit(B, m); print("MODULE", m, len(a), len(b), "memes noms", list(a) == list(b), "triangles", sum(v[0] for v in a.values()), "->", sum(v[0] for v in b.values()))
    for n in a:
        if a[n] != b.get(n): print("   CHANGE %-22s atlas %s : %s, triangles %d -> %d" % (n, a[n][4], "+".join(t for t, i in (("sommets", 1), ("sens ou ordre des faces", 2), ("UV", 3)) if a[n][i] != b[n][i]), a[n][0], b[n][0]))
