import bpy, sys, os, numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index("--") + 1:]; F = os.path.join(A[2]); import importlib.util
def charge(n, p): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
V = charge("cotes_gpu", os.path.join(F, "gpu", "cotes_gpu.py")); N = charge("cotes_gb23", os.path.join(F, "gb23", "cotes_gb23.py")); IN = .0254
R = N.DEPUIS_AVION @ V.VERS_AVION; B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); M = np.eye(4); M[:3, :3] = B @ R[:3, :3] @ B.T; M[:3, 3] = B @ R[:3, 3] * IN      # H (pouces) -> Blender (metres)
bpy.ops.wm.open_mainfile(filepath=A[0]); n = 0
for o in bpy.data.objects:
    if o.type == "MESH": o.matrix_world = Matrix(M.tolist()) @ o.matrix_world; n += 1
bpy.context.view_layer.update(); P = [o for o in bpy.data.objects if "PRISE" in o.name]; print(n, "objets ;", [(o.name, [round(float(v), 2) for v in (np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]).mean(0) @ B) / IN]) for o in P][:4], "prise attendue", np.round(N.PRISE, 2))
bpy.ops.wm.save_as_mainfile(filepath=A[1], copy=True)
