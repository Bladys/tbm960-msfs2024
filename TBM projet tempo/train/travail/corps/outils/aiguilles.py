# -*- coding: utf-8 -*-
"""Triangles en aiguille de la fonderie : combien, ou, et ecart entre la normale de chaque coin et celle des voisins."""
import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import cotes_train as K
b = sys.argv[sys.argv.index("--") + 1]; nom = sys.argv[sys.argv.index("--") + 2]; bpy.ops.wm.open_mainfile(filepath=b); o = bpy.data.objects[nom]; me = o.data; I = np.linalg.inv(np.array(K.T2H, float))
C = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", C); C = C.reshape(-1, 3) / .0254; H = np.stack([C[:, 0], C[:, 2], -C[:, 1]], 1); T = H @ I[:3, :3].T + I[:3, 3]
m = len(me.loops); v = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", v); F = v.reshape(-1, 3); N = np.empty(m * 3, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3, 3).astype(float); N = np.stack([N[..., 0], N[..., 2], -N[..., 1]], -1) @ I[:3, :3].T
P = T[F]; E = np.linalg.norm(P - np.roll(P, -1, 1), axis=2); G = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(G, axis=1); h = A / E.max(1); G /= np.maximum(A, 1e-12)[:, None]
print("faces", len(F), " hauteur < .01 :", (h < .01).sum(), " < .02 :", (h < .02).sum(), " rapport > 30 :", ((E.max(1) / np.maximum(h, 1e-9)) > 30).sum())
d = np.degrees(np.arccos(np.clip((N * G[:, None]).sum(2), -1, 1))); print("coins a plus de 30 deg de leur face :", (d > 30).sum(), " dans des aiguilles (<.02) :", (d[h < .02] > 30).sum())
q = np.nonzero((h < .02) & (E.max(1) > .25))[0]
for i in q[np.argsort(h[q])][:40]: print("h %.4f long %.2f  centre %s  face %s  coins %s" % (h[i], E[i].max(), np.round(P[i].mean(0), 2), np.round(G[i], 2), np.round(d[i], 0)))
