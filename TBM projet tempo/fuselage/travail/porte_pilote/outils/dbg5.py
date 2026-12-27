import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/" + a[0])
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
from geo import VERS_BLENDER, IN
R = {}
for o in bpy.data.objects:
    if o.type == "MESH" and (o.name in a[1].split(",") or a[1] == "tout"):
        me = o.data; V = np.array([v.co for v in me.vertices]); W = np.array(o.matrix_world); V = V @ W[:3, :3].T + W[:3, 3]; H = V @ np.asarray(VERS_BLENDER)[:3, :3] / IN; me.calc_loop_triangles(); T = np.array([t.vertices[:] for t in me.loop_triangles]); R[o.name + ":v"] = H; R[o.name + ":t"] = T; print(o.name, len(H), len(T))
np.savez("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/outils/" + a[2], **R)
