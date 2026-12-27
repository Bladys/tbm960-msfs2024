# bl qui_est_la.py <blend> : pieces a moins de 8 mm de quelques points signales par controle_bandes
import bpy, sys
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False); IN = .0254
P = {"immat_g": (23.0, 1.7, -251.7), "immat_d": (-17.4, -1.2, -288.6), "ventre_89": (11.4, -24.9, -89.3), "coin_pb": (0, 22.5, -101.7)}; bpy.context.view_layer.update()
for n, (x, y, a) in P.items():
    q = Vector((x, -a, y)) * IN; R = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.data.polygons: continue
        ok, c, no, i = o.closest_point_on_mesh(o.matrix_world.inverted() @ q)
        if ok:
            d = (o.matrix_world @ c - q).length * 1000
            if d < 8: R.append((round(d, 2), o.name))
    print("PRES", n, sorted(R), flush=True)
