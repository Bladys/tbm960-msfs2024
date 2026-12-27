import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
o = bpy.data.objects["TRAPPE_POUTRE_D"]; m = np.array(o.matrix_world); v = np.array([q.co for q in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]; h = np.c_[v[:, 0], v[:, 2], -v[:, 1]] / .0254
k = (h[:, 2] < -47.1) & (h[:, 2] > -62.6); h = h[k]; h = h[np.lexsort((h[:, 1], h[:, 0], h[:, 2].round(1)))]
for q in h.round(3).tolist(): print("PV", q)
