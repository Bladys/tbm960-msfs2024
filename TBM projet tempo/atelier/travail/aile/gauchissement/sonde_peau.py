import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente, bpy, numpy as np
from mathutils import Vector
import cotes_aile as G
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); IN = .0254
dg = bpy.context.evaluated_depsgraph_get()
print([o.name for o in bpy.data.objects if o.type == "MESH"])
o = bpy.data.objects["AILE_LOGEMENT"]
for x in (149.5, 153.5, 156, 158, 159.3, 160.5, 165, 171.9, 186.2, 195):
    r = []
    for a in np.arange(-165.0, -170.6, -.5):
        ok, p, n, i = o.ray_cast(o.matrix_world.inverted() @ Vector((x * IN, -a * IN, 20 * IN)), Vector((0, 0, -1)))
        yh = float(G.y_haut(x, a)); r.append("%.1f:%s" % (a, ("%.2f" % (yh - (o.matrix_world @ p).z / IN)) if ok else "--"))
    print("x", x, "AV %.2f AR %.2f" % (G.SPOILER_AV(x), G.SPOILER_AR(x)), " ".join(r))
