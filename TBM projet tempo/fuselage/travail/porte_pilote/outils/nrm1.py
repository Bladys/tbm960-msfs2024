import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/" + a[0])
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
from geo import VERS_BLENDER, IN
o = bpy.data.objects[a[1]]; me = o.data; R = np.asarray(VERS_BLENDER)[:3, :3]; V = np.array([v.co for v in me.vertices]) @ R / IN; N = np.array([c.vector for c in me.corner_normals]) @ R; F = np.array([p.vertices[:] for p in me.polygons]); print("polys", F.shape, "loops", len(N)); np.savez("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/outils/nrm.npz", V=V, N=N, F=F)
