"""Coupe a x constant de la levre et du volet : pour chaque piece, matiere et trace."""
import sys; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, bpy, numpy as np, cotes_aile as G
np.set_printoptions(suppress=True, precision=3, linewidth=170)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
for x0 in (40.0, 100.0):
    a0 = float(G.LEVRE(x0)); print("x", x0, "levre", a0, "y_haut", float(G.y_haut(x0, a0)))
    for o in bpy.data.objects:
        if o.type != "MESH" or not (o.name.startswith("AILE_") or o.name.startswith("VOLET")): continue
        me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; V = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles()
        T = np.array([t.vertices[:] for t in me.loop_triangles]); m = np.array([t.material_index for t in me.loop_triangles])
        if not len(T): continue
        s = V[T][:, :, 0] - x0; k = np.nonzero((s.min(1) < 0) & (s.max(1) >= 0))[0]; R = {}
        for i in k:
            q = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if (s[i, a] < 0) != (s[i, b] < 0): w = s[i, a] / (s[i, a] - s[i, b]); q.append(V[T[i, a]] * (1 - w) + V[T[i, b]] * w)
            q = np.array(q)
            if len(q) == 2 and abs(q[:, 2] - a0).min() < 1.0 and q[:, 1].min() > G.y_haut(x0, a0) - .9: R.setdefault(me.materials[m[i]].name if len(me.materials) else "?", []).append(q[:, 1:])
        for n, L in R.items():
            L = np.array(L).reshape(-1, 2); print("  %-26s %-22s y %.3f..%.3f  a-levre %.3f..%.3f" % (o.name, n, L[:, 0].min() - float(G.y_haut(x0, a0)), L[:, 0].max() - float(G.y_haut(x0, a0)), L[:, 1].min() - a0, L[:, 1].max() - a0))
