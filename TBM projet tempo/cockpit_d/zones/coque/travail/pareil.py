import bpy, sys, numpy as np
R = []
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=f, load_ui=False); D = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        m = o.data; v = np.zeros(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", v); u = np.zeros(len(m.loops) * 2, np.float32)
        if m.uv_layers: m.uv_layers[0].data.foreach_get("uv", u)
        l = np.zeros(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", l); D[o.name] = (v, u, l, [x.name if x else "" for x in m.materials], np.array(o.matrix_world).round(5))
    R.append(D)
A, B = R; print("PAREIL objets", len(A), len(B), sorted(set(A) ^ set(B))[:8]); n = 0
for k in sorted(set(A) & set(B)):
    a, b = A[k], B[k]
    if a[0].shape != b[0].shape: print("PAREIL differe taille", k, a[0].shape, b[0].shape); n += 1; continue
    dv = np.abs(a[0] - b[0]).max(initial=0); du = np.abs(a[1] - b[1]).max(initial=0) if a[1].shape == b[1].shape else 9
    if dv > 1e-6 or du > 1e-6 or not np.array_equal(a[2], b[2]) or a[3] != b[3] or not np.array_equal(a[4], b[4]): print("PAREIL differe", k, dv, du); n += 1
print("PAREIL fin, differents :", n)
