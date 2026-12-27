import sys, bpy, math, numpy as np
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; sys.path[:0] = [B + "src", B + "travail/bas"]
f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f)
import cotes_train as K
LOC = np.load(B + "travail/bas/loc_bas.npy") if False else None
import pieces_train_bas as P
M = K.T2H @ P.MB; o = bpy.data.objects["BAS_COMPAS_BAS"]; me = o.data
IN = .0254; W = np.diag([IN, IN, IN, 1.0]) @ np.array(K.VERS_BLENDER if hasattr(K, "VERS_BLENDER") else P.VERS_BLENDER) @ np.array(M, float); I = np.linalg.inv(W)
V = np.array([list(o.matrix_world @ v.co) + [1] for v in me.vertices]) @ I.T; V = V[:, :3]; c = np.array([P.TROU[0], P.TROU[1]]); r = np.hypot(V[:, 0] - c[0], V[:, 1] - c[1])
me.calc_loop_triangles(); cn = np.array([list(n.vector) for n in me.corner_normals]) @ (np.linalg.inv(W[:3, :3] / IN).T)
for i in np.nonzero((r < .30) & (V[:, 2] > 0))[0]:
    a = math.degrees(math.atan2(V[i, 1] - c[1], V[i, 0] - c[0])); ls = [l.index for l in me.loops if l.vertex_index == i]; print("v%5d r %.3f a %6.1f z %.4f" % (i, r[i], a, V[i, 2]), " ".join("(%.2f %.2f %.2f)" % tuple(cn[l]) for l in ls))
