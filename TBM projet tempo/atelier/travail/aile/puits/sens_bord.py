# -*- coding: utf-8 -*-
"""sens des faces du bord plie de l'ouverture (AILE_BORD_TRAIN, module peau) : la partie verticale doit regarder l'interieur de l'ouverture, la partie plate vers le bas"""
import sys, numpy as np
W_ = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W_ + "commun", W_ + "aile"]
import chemin, file_attente, bpy, cotes_aile as G
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); O = np.array(G.OUVERTURE_TRAIN, float)
def dedans(x, a): b = np.roll(O, -1, 0); c = ((O[:, 1] > a) != (b[:, 1] > a)) & (x < (b[:, 0] - O[:, 0]) * (a - O[:, 1]) / (b[:, 1] - O[:, 1] + 1e-12) + O[:, 0]); return c.sum() % 2 == 1
o = bpy.data.objects["AILE_BORD_TRAIN"]; me = o.data; k = dict(vert_ok=0, vert_envers=0, plat_ok=0, plat_envers=0)
for p in me.polygons:
    c = np.array(o.matrix_world @ p.center) / .0254; n = np.array(o.matrix_world.to_3x3() @ p.normal); h = np.array([c[0], c[2], -c[1]]); m = np.array([n[0], n[2], -n[1]])
    if abs(m[1]) > .7: k["plat_ok" if m[1] < 0 else "plat_envers"] += 1
    else: w = m[[0, 2]] / np.linalg.norm(m[[0, 2]]); q = h[[0, 2]] + .30 * w; k["vert_ok" if dedans(*q) else "vert_envers"] += 1
print("AILE_BORD_TRAIN", k)
