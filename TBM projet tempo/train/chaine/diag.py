import sys, os
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/chaine/src"); sys.dont_write_bytecode = True
import bpy, numpy as np, math
import cotes_train as K, mouvement_train as MV
from exportation import vers_blender, repos
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/chaine/projet/TBM960_TRAIN.blend"); SC = bpy.context.scene


def scene(i):
    if i <= MV.IMAGES:
        return MV.etat_image("G", i)
    if i <= 410:
        return K.etat(1.0, K.ECRASEMENT * (1 - (i - 400) / 10), 0, 0)
    if i <= 520:
        u = (i - 410) / 110; return K.etat(1.0, 0.0, 28 * math.sin(2 * math.pi * u), 0)
    return K.etat(1.0, 0.0, 0, 360 * (i - 520) / 40)


for i in (0, 36, 37, 120, 163, 200, 300, 400, 405, 437, 440, 492, 540):
    SC.frame_set(i); bpy.context.view_layer.update(); E = scene(i); L = []
    for g, (p, a, o, z, x) in MV.NOEUDS.items():
        h = bpy.data.objects["AXE_" + g]; e = max(abs(v) for r in (h.matrix_world - vers_blender(E[g]) @ repos(o, x, z)) for v in r)
        if e > 2e-4: L.append((g, round(e, 4)))
    print(i, L)
