# UV identiques entre deux constructions ?  blender -b -P compare_uv.py -- a.blend b.blend
import sys, bpy, hashlib, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; R = []
for f in A[:2]:
    bpy.ops.wm.open_mainfile(filepath=f); D = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data.uv_layers: continue
        u = np.empty(2 * len(o.data.loops), np.float32); o.data.uv_layers[0].data.foreach_get("uv", u); D[o.name] = (len(o.data.polygons), hashlib.md5(np.round(u, 5).tobytes()).hexdigest(), o.get("atlas", "?"))
    R.append(D)
a, b = R; dif = [n for n in sorted(set(a) | set(b)) if a.get(n) != b.get(n)]; print("UVCMP", len(a), len(b), "differents", len(dif))
for n in dif: print("UVCMP ", n, a.get(n, ("absent",))[0], b.get(n, ("absent",))[0], (b.get(n) or a.get(n))[-1])
