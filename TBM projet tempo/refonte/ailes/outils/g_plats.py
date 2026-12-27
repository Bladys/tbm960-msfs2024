# -*- coding: utf-8 -*-
import bpy, sys
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for nom in ("AILE_EXTRADOS", "AILE_INTRADOS"):
    me = bpy.data.objects[nom].data; me.calc_loop_triangles(); n = len(me.loop_triangles); T, L = np.zeros(3 * n, int), np.zeros(3 * n, int); me.loop_triangles.foreach_get("vertices", T); me.loop_triangles.foreach_get("loops", L); U = np.zeros(2 * len(me.loops)); me.uv_layers["UVMap"].data.foreach_get("uv", U); U = U.reshape(-1, 2)[L.reshape(-1, 3)]; T = T.reshape(-1, 3); g = U[:, :, 0].max(1) < 0; U, T = U[g], T[g]
    a = .5 * np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0])); l = np.linalg.norm(U - np.roll(U, 1, 1), axis=2).max(1); h = 2 * a / l
    for i in np.argsort(h)[:12]: print(nom, "h %.5f" % h[i], T[i].tolist(), np.round(U[i], 4).tolist())
