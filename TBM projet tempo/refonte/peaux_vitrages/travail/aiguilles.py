import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n in A[1].split(","):
    me = bpy.data.objects[n].data; me.calc_loop_triangles(); V = np.array([v.co for v in me.vertices]) / .0254; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; uv = me.uv_layers[0].data; c = {}
    for t in me.loop_triangles:
        U = np.array([uv[l].uv for l in t.loops])
        if U[0, 0] > 1000: continue
        e = np.roll(U, -1, 0) - U; l = np.linalg.norm(e, axis=1); an = np.degrees([np.arccos(np.clip(-(e[i] @ e[i - 1]) / (l[i] * l[i - 1]), -1, 1)) for i in range(3)])
        if an.min() < float(A[2]): c.setdefault(tuple(np.round(U.mean(0) / 3).astype(int)), []).append((round(float(an.min()), 1), [tuple(np.round(q, 3).tolist()) for q in U]))
    for k, L in sorted(c.items())[:int(A[3])]:
        print(n, k, len(L)); [print("    ", q) for q in L[:3]]
