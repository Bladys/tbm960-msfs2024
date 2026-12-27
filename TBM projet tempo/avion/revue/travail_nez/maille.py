# lecture des mailles : normales le long du pli sombre du capot inferieur
import numpy as np
def maille(nom, aa, y0=-17.0, y1=-11.0, c=1):
    dg = bpy.context.evaluated_depsgraph_get(); VI = np.array(VB.inverted().to_3x3() if hasattr(VB, "to_3x3") else VB.inverted())
    for o in bpy.data.objects:
        if o.name.split(".")[0] != nom or o.type != "MESH": continue
        e = o.evaluated_get(dg); me = e.to_mesh(); M = np.array(e.matrix_world); n = len(me.vertices); co = np.empty(3 * n); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; co = co @ VI.T / IN
        nl = len(me.loops); vi = np.empty(nl, int); me.loops.foreach_get("vertex_index", vi); no = np.empty(3 * nl); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]); no = no @ VI.T; no /= np.linalg.norm(no, axis=1)[:, None]
        print("MAILLE", nom, "sommets", n, "coins", nl, "faces", len(me.polygons), flush=True)
        for a in aa:
            m = (np.abs(co[vi, 2] - a) < .75) & (co[vi, 0] * c > 5) & (co[vi, 1] > y0) & (co[vi, 1] < y1) & (no[:, 0] * c > 0); I = np.nonzero(m)[0]; I = I[np.argsort(-co[vi[I], 1])]; vu = {}
            for i in I: vu.setdefault((round(co[vi[i], 1], 2), round(co[vi[i], 2], 1)), []).append(round(float(np.degrees(np.arctan2(no[i, 1], no[i, 0] * c))), 1))
            print("  a", a, " ".join("%s@%s:%s" % (k[0], k[1], "/".join(str(z) for z in sorted(set(v)))) for k, v in vu.items())[:2600], flush=True)
        e.to_mesh_clear()
