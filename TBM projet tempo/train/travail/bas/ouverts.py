# ouverts.py <blend> <objet> : milieu des aretes ouvertes dans T
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); bpy.ops.wm.open_mainfile(filepath=a[0]); import cotes_train as K, bmesh
from geo import VERS_BLENDER, IN
W = np.diag([IN, IN, IN, 1.0]) @ np.array(VERS_BLENDER) @ np.array(K.T2H); Wi = np.linalg.inv(W)
for n in a[1:]:
    o = bpy.data.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    for e in bm.edges:
        if not e.is_manifold: c = (e.verts[0].co + e.verts[1].co) / 2; q = Wi @ np.array([*c, 1]); print("L", n, "faces", len(e.link_faces), "T %.3f %.3f %.3f" % tuple(q[:3]), "long %.4f" % (e.calc_length() / IN))
