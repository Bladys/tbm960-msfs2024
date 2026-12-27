import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
for n in A[1:]:
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(n):
            c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; print("BOITE", o.name, len(c), np.round(c.min(0), 3), np.round(c.max(0), 3), "cache", o.hide_render)
            if len(c) < 60: print(np.round(c, 2).tolist())
