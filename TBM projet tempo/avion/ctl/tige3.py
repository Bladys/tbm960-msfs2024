import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); SC = bpy.context.scene; R = {}
def pts(n):
    e = bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); V = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", V); V = V.reshape(-1, 3); M = np.array(e.matrix_world); V = (V @ M[:3, :3].T + M[:3, 3]) / .0254; e.to_mesh_clear(); return V
for f in (200, 337, 400): SC.frame_set(f); bpy.context.view_layer.update(); R[f] = {n: pts(n) for n in ("BAS_COLLIER", "BAS_PISTON", "BAS_FOURCHE", "BAS_MASTIC_TETE")}
d = (R[337]["BAS_PISTON"] - R[200]["BAS_PISTON"]).mean(0); course = np.linalg.norm(d); u = d / course; print("AXE de la jambe", u.round(4), "course detendu-pose", round(course, 2), "in ; inclinaison", round(np.degrees(np.arccos(u[2])), 2))
for f in R:
    c = (R[f]["BAS_PISTON"]).mean(0); L = {}
    for n in R[f]:
        V = R[f][n]; s = (V - c) @ u; r = np.linalg.norm((V - c) - s[:, None] * u, axis=1); q = r < 1.45; L[n] = (s[q].min().round(3), s[q].max().round(3))
    print("IMAGE", f, {k: (float(a), float(b)) for k, (a, b) in L.items()}, "TIGE VISIBLE", round((L["BAS_COLLIER"][0] - max(L["BAS_FOURCHE"][1], L["BAS_MASTIC_TETE"][1])) * 25.4, 1), "mm ; sans le mastic", round((L["BAS_COLLIER"][0] - L["BAS_FOURCHE"][1]) * 25.4, 1))
