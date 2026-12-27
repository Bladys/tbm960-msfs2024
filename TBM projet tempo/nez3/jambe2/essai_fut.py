# -*- coding: utf-8 -*-
"""Essai rapide : remplace, dans le train de base, le bas du fut par la surface brute (non reduite) du champ modifie, de Y 14,3 a 18,4. Pour voir la forme avant la construction complete."""
import sys
sys.dont_write_bytecode = True; J = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/jambe2/"; sys.path.insert(0, J + "src")
import bpy, numpy as np, time
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez4/tt/train0.blend")
import cotes_train as K, fonte as fd, pieces_train_corps as C
from fonte import inter, plan
old = bpy.data.objects["CORPS_FUT"]; print("matrice", np.round(np.array(old.matrix_world), 4).tolist(), [m.name for m in old.data.materials][:4])
f0 = C.champ_corps(); f = inter(f0, plan((0, 18.4, 0), (0, 1, 0)))
V, F = fd.maille(f, (-2.8, 14.35, -3.0), (2.8, 18.45, 3.3), .045); print("maille", len(V), len(F), round(time.time() - t0, 1))
M = np.array(fd.VERS_BLENDER) @ K.T2H; V = V @ M[:3, :3].T + M[:3, 3]; V = V * (.0254 if abs(M[0, 0]) > .5 else 1)
W = np.linalg.inv(np.array(old.matrix_world)); V = V @ W[:3, :3].T + W[:3, 3]
me = bpy.data.meshes.new("essai"); me.from_pydata(V.tolist(), [], F.tolist()); m = next((m for m in old.data.materials if "blanc" in m.name.lower() or "peinture" in m.name.lower()), old.data.materials[0]); me.materials.append(m)
for p in me.polygons: p.use_smooth = True
me.update(); print("boite neuve", np.round(V.min(0), 3), np.round(V.max(0), 3)); a = np.array([v.co for v in old.data.vertices]); print("boite ancienne", np.round(a.min(0), 3), np.round(a.max(0), 3))
old.data = me
bpy.ops.wm.save_as_mainfile(filepath=J + "t/essai_fut.blend", copy=True); print("ecrit", round(time.time() - t0, 1))
