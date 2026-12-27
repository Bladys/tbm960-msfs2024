import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects["EQ_RADAR_QUEUE"]; v = np.array([(o.matrix_world @ x.co)[:] for x in o.data.vertices]) / .0254; V = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); i = np.argsort(V[:, 2])[:8]; print("BOUT", np.round(V[i], 2).tolist())
