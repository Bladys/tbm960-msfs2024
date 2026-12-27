# bl bord_troncons.py <fini.blend> <sortie.npz> : aretes communes des troncons (a -170,5 et -274,1) et du joint bas : ecart entre les deux bords, points manquants, UV du bord
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False); D = {}
for o in bpy.data.objects:
    n = o.name.replace("_MESH", "").split(".")[0]
    if o.type != "MESH" or not n.startswith("PEAU_") or n[5:] not in ("AV_G", "AV_D", "AV_V", "MI_G", "MI_D", "MI_V", "AR_G", "AR_D", "AR_V"): continue
    me = o.data; V = np.array([o.matrix_world @ v.co for v in me.vertices]) / .0254; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; L = np.array([l.vertex_index for l in me.loops]); uv = np.array([d.uv for d in me.uv_layers[0].data]); N = np.array([c.vector for c in me.corner_normals]); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]
    po = np.repeat(np.arange(len(me.polygons)), [len(p.loop_indices) for p in me.polygons]); fn = np.array([p.normal for p in me.polygons]); fn = np.c_[fn[:, 0], fn[:, 2], -fn[:, 1]]; D[n] = (V, L, uv, N, po, fn); print(n, len(V), "a", V[:, 2].min().round(3), V[:, 2].max().round(3))
np.savez(A[1], **{n + "_" + k: x for n, q in D.items() for k, x in zip(("V", "L", "uv", "N", "po", "fn"), q)})
for p, q, a in (("AV_G", "MI_G", -170.5), ("AV_D", "MI_D", -170.5), ("AV_V", "MI_V", -170.5), ("MI_G", "AR_G", -274.1), ("MI_D", "AR_D", -274.1), ("MI_V", "AR_V", -274.1)):
    E = []
    for n in (p, q):
        V, L, uv, N, po, fn = D[n]; r = np.hypot(V[:, 0], V[:, 1] - 6); m = np.abs(V[:, 2] - a) < .12; print(" ", n, "bord : a de", np.unique(V[m, 2].round(4))[:12]); E.append(V[np.abs(V[:, 2] - a) < .002])
    d = np.linalg.norm(E[0][:, None] - E[1][None], axis=2); print(p, q, len(E[0]), len(E[1]), "plus proche max (mm)", (d.min(1).max() * 25.4).round(3) if d.size else None, (d.min(0).max() * 25.4).round(3) if d.size else None)
