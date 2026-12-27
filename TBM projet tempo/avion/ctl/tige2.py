import bpy, sys, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); SC = bpy.context.scene
for f in (200, 337, 400):
    SC.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for n in ("BAS_COLLIER", "BAS_PISTON", "BAS_FOURCHE", "BAS_MASTIC_TETE", "AXE_COULISSANT", "BAS_TUBE_TOURNANT"):
        o = bpy.data.objects.get(n)
        if not o or o.type != "MESH": print("absent", n, o and o.type); continue
        e = o.evaluated_get(dg); m = e.to_mesh(); V = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", V); V = V.reshape(-1, 3); M = np.array(e.matrix_world); V = (V @ M[:3, :3].T + M[:3, 3]) / .0254; e.to_mesh_clear()
        out[n] = (V[:, 2].min().round(2), V[:, 2].max().round(2), np.abs(V[:, 0]).max().round(2))
    print("IMAGE", f, out)
