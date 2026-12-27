# qualite du depliage : pour chaque face, etirement (valeurs singulieres de la correspondance surface -> UV, en pouces par pouce), miroir ; recouvrement a l'interieur d'un ilot
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); import bpy, bmesh, numpy as np, math
bpy.ops.wm.open_mainfile(filepath=sys.argv[i + 1]); IN = .0254; tot = 0
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.get("module", "") == "chassis"), key=lambda o: o.name):
    me = o.data; u = me.uv_layers.active.data; me.calc_loop_triangles(); S = []; A = []; mi = 0; ech = None
    for t in me.loop_triangles:
        P = [np.array(me.vertices[k].co) / IN for k in t.vertices]; q = [np.array(u[k].uv) for k in t.loops]; e1, e2 = P[1] - P[0], P[2] - P[0]; n = np.cross(e1, e2); a = np.linalg.norm(n) / 2
        if a < 1e-7: continue
        x = e1 / np.linalg.norm(e1); y = np.cross(n / np.linalg.norm(n), x); M = np.array([[e1 @ x, e2 @ x], [e1 @ y, e2 @ y]]); J = np.array([q[1] - q[0], q[2] - q[0]]).T @ np.linalg.inv(M); s = np.linalg.svd(J, compute_uv=False); S.append(s); A.append(a); mi += np.linalg.det(J) < 0
    S, A = np.array(S), np.array(A); m = np.exp(np.average(np.log(np.sqrt(np.maximum(S[:, 0] * S[:, 1], 1e-12))), weights=A)); r = S / m; bad = (r[:, 0] > 1.35) | (r[:, 1] < .70); tot += A.sum()
    print("%-30s aire %7.1f in2  echelle %.3f  etirement 5-95 %%  %.2f..%.2f  pire %.2f..%.2f  aire hors tolerance %4.1f %%  miroir %d/%d" % (o.name, A.sum(), m, np.percentile(r[:, 1], 5), np.percentile(r[:, 0], 95), r[:, 1].min(), r[:, 0].max(), 100 * A[bad].sum() / A.sum(), mi, len(S)))
print("aire totale %.0f in2" % tot)
