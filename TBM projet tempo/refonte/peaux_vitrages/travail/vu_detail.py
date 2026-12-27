import bpy, sys, json, numpy as np
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; vu = json.load(open(A[1])); bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False)
for n in A[2].split(","):
    o = bpy.data.objects.get(n)
    if o is None or n not in vu: print(n, "absent"); continue
    me = o.data; v = np.array(vu[n]); C = np.array([p.center for p in me.polygons]) / .0254; C = np.stack([C[:, 0], C[:, 2], -C[:, 1]], 1); m = [me.materials[p.material_index].name for p in me.polygons]; T = np.array([len(p.vertices) - 2 for p in me.polygons])
    if len(v) != len(m): print(n, "faces differentes", len(v), len(m)); continue
    for q in sorted(set(m)):
        i = np.array([x == q for x in m]); s = i & (v > 0); print("%-28s %-16s triangles %5d vus %5d" % (n, q, T[i].sum(), T[s].sum()), "| a de %.1f a %.1f, y %.1f a %.1f, |x| %.1f a %.1f" % (C[s, 2].min(), C[s, 2].max(), C[s, 1].min(), C[s, 1].max(), np.abs(C[s, 0]).min(), np.abs(C[s, 0]).max()) if s.any() else "", flush=True)
        if q in ("composite_blanc", "primaire_vert", "alu_brosse") and s.any():
            h, b = np.histogram(C[s, 2], bins=np.arange(-236, -112, 4)); print("      par bras :", " ".join("%d:%d" % (b[k], h[k]) for k in range(len(h)) if h[k]))
