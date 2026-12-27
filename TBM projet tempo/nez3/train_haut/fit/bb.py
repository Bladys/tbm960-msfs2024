import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type == "MESH" and any(q in o.name for q in A[1].split(",")):
        m = np.array(o.matrix_world); v = np.array([q.co for q in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]; h = np.c_[v[:, 0], v[:, 2], -v[:, 1]] / .0254; print("BB", o.name, o.get("os"), h.min(0).round(2).tolist(), h.max(0).round(2).tolist(), len(o.data.loop_triangles) or len(o.data.polygons))
