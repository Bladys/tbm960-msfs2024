import bpy, sys, math, bmesh, numpy as np
f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f)
for n in ("CORPS_BRAS_GALET", "CORPS_BOULONS_GALET", "CORPS_FUT"):
    me = bpy.data.objects[n].data; bm = bmesh.new(); bm.from_mesh(me); A = np.array([math.degrees(e.calc_face_angle(0)) for e in bm.edges]); S = np.array([not e.smooth for e in bm.edges]); print("DBG", n, len(A), "sharp", S.sum(), "angle>52", (A > 52).sum(), "angle>35", (A > 35).sum(), "lisses", sum(p.use_smooth for p in me.polygons), len(me.polygons), [a.name for a in me.attributes])
