# coupe plane des pieces : bl coupe.py fus1.blend sortie.json "o=x,y,a;n=x,y,a;u=x,y,a;l=largeur" ... (reperes H) ; puis trace.py sortie.json image.png
import sys, json
sys.dont_write_bytecode = True
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; S = []
for t in A[2:]:
    d = dict(q.split("=") for q in t.split(";")); o, n, u = [np.array([float(v) for v in d[k].split(",")]) for k in "onu"]; n /= np.linalg.norm(n); u -= (u @ n) * n; u /= np.linalg.norm(u); v = np.cross(n, u); S.append((o, n, u, v, float(d["l"]), {}))
for ob in bpy.context.scene.objects:
    if ob.type != "MESH": continue
    me = ob.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / IN; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("material_index", mi); M = [m.name if m else "" for m in me.materials]
    for o, n, u, v, l, R in S:
        h = (V - o) @ n; k = np.nonzero((h[T].min(1) < 0) & (h[T].max(1) >= 0))[0]
        for f in k:
            p = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                i, j = T[f][a], T[f][b]
                if (h[i] < 0) != (h[j] < 0): q = V[i] + (V[j] - V[i]) * h[i] / (h[i] - h[j]) - o; p.append((float(q @ u), float(q @ v)))
            if len(p) == 2 and min(abs(p[0][0]), abs(p[1][0])) < l / 2 and min(abs(p[0][1]), abs(p[1][1])) < l / 2: R.setdefault(ob.name + "|" + (M[mi[f]] if len(M) else ""), []).append(p)
json.dump([dict(l=l, R=R) for *_, l, R in S], open(A[1], "w")); print("coupes", [len(s[5]) for s in S])
