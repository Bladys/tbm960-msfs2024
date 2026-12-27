import bpy, sys, numpy as np; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import cotes_aile as G, pieces_aile_peau as P
np.set_printoptions(suppress=True, precision=3, linewidth=150)
c = P.contour_extrados(); X = G.PEAU.point(c); s = (X[:, 0] > 228) & (X[:, 2] < -155); k = np.nonzero(s)[0]
print("contour (i, u, v, x, a, a - AILERON_H)"); print(np.c_[k, c[k], X[k][:, [0, 2]], X[k, 2] - G.AILERON_H(X[k, 0])])
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); me = bpy.data.objects["AILE_EXTRADOS"].data; V = np.array([v.co for v in me.vertices]) / .0254; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
q = (V[:, 0] > 233) & (V[:, 2] < -160); k = np.nonzero(q)[0]; print("sommets du maillage pres du coin (x, a, a - AILERON_H)"); print(np.c_[k, V[k][:, [0, 2]], V[k, 2] - G.AILERON_H(V[k, 0])])
