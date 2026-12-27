import bpy, sys, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/porte_pilote.blend")
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
from geo import VERS_BLENDER, IN
o = bpy.data.objects["PP_FERRURES_PORTE"]; me = o.data; V = np.array([v.co for v in me.vertices]); W = np.array(o.matrix_world); V = V @ W[:3, :3].T + W[:3, 3]; H = V @ np.asarray(VERS_BLENDER)[:3, :3] / IN
m = [i for i, s in enumerate(me.materials) if "cadmium" in s.name]; I = sorted({v for p in me.polygons if p.material_index in m for v in p.vertices}); Q = H[I]; 
# groupes de vis
C = []
for q in Q:
    for c in C:
        if np.linalg.norm(np.mean(c, 0) - q) < .45: c.append(q); break
    else: C.append([q])
for c in C: print("VIS", np.mean(c, 0).round(3), len(c))
