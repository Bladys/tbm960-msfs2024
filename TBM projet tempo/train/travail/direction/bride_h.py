import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np, cotes_train as K
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/corps.blend")
for o in bpy.data.objects:
    if o.type != "MESH": continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; t = c @ np.asarray(K.H2T, float)[:3, :3].T + np.asarray(K.H2T, float)[:3, 3]
    m = (t[:, 1] > 28.5) & (t[:, 0] > .5) & (t[:, 2] > .8)
    if m.any(): print("HAUT", o.name, o.get("os"), "Y max", np.round(t[m, 1].max(), 3), "niveaux", np.unique(np.round(t[m, 1], 2)).tolist()[-8:], "X", np.round((t[m, 0].min(), t[m, 0].max()), 2), "Z", np.round((t[m, 2].min(), t[m, 2].max()), 2))
print("HAUT K.Y_SOMMET", K.Y_SOMMET)
