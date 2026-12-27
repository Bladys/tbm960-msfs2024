# sommets et arêtes (repère H) de quelques pièces, pour les tracer sur une photo : aretes.py <blend> <sortie.npz> piece,piece...
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); D = {}
for n in A[2].split(","):
    o = bpy.data.objects[n]; v = np.array([(o.matrix_world @ x.co)[:] for x in o.data.vertices]) / .0254; D[n + "_v"] = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); D[n + "_e"] = np.array([e.vertices[:] for e in o.data.edges])
np.savez(A[1], **D); print("ARETES", list(D))
