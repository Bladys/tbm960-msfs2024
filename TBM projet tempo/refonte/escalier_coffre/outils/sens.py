"""sens.py -- <blend> sf=<dossier> NOM[,NOM] [etat=cabine:1] : normale moyenne (H) des faces de chaque piece, dans l'etat donne, et part des faces dont la normale du fichier contredit le sens des sommets."""
import sys, numpy as np, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:] if "=" in a); N = tuple(next(a for a in A[1:] if "=" not in a).split(",")); sys.path.insert(0, Q["sf"]); import mouvement_fus as K
M = K.etat(**{k: float(v) for k, v in (x.split(":") for x in Q.get("etat", "").split(",") if x)}); h = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith(N): continue
    me = o.data; g = o.get("os", "FUSELAGE"); R = (M[g] if g in M else np.eye(4))[:3, :3]; n = np.array([p.normal[:] for p in me.polygons]); a = np.array([p.area for p in me.polygons]); c = np.array([q.vector[:] for q in me.corner_normals]); s = np.array([p.loop_start for p in me.polygons]); t = np.array([p.loop_total for p in me.polygons]); m = np.array([c[i:i + k].mean(0) for i, k in zip(s, t)])
    w = h((n * a[:, None])) @ R.T; print("%-28s %5d faces, normale moyenne (x haut a) %s, contredites %.1f %% de l'aire, ouvert %s" % (o.name, len(n), np.round(w.sum(0) / a.sum(), 2).tolist(), 100 * a[(n * m).sum(1) < 0].sum() / a.sum(), o.get("ouvert")))
