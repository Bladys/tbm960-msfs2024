import sys, numpy as np, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = next(o for o in bpy.data.objects if o.name.startswith(A[1])); u, v = (float(x) for x in A[2].split(",")); R = int(A[3])
print(o.name, "mats", [m.name for m in o.data.materials], "uv", [l.name for l in o.data.uv_layers], "couleurs", [c.name for c in o.data.color_attributes])
for m in o.data.materials:
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            I = n.image; w, h = I.size; print(n.name, n.label, I.name, (w, h), I.filepath[-60:], "liee" if I.packed_file is None else "emballee")
            if w < 64 or not A[4:] or not any(k in I.name for k in A[4].split(",")): continue
            P = np.array(I.pixels[:], np.float32).reshape(h, w, -1); x, y = int(u * w), int(v * h); C = P[y - R:y + R + 1, x - 2 * R:x + 2 * R + 1, :3][::-1]; print((C.mean(2) * 99).round().astype(int))
