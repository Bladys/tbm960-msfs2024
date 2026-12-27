# -*- coding: utf-8 -*-
"""de combien les pièces du câble entrent dans la tôle des bacs : distance signée aux faces intérieures (mm)"""
import bpy, sys, numpy as np
f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f)
def pts(o):
    q = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); w = np.array(o.matrix_world); q = q @ w[:3, :3].T + w[:3, 3]; return np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1) * 1000
r = np.array
P = {"avant": (r((0, 0, -286.)), r((0, 0, -1.))), "arriere": (r((0, 0, -629.)), r((0, 0, 1.))), "gauche": (r((294., 0, 0)), r((-1., 0, 0))), "droite": (r((-294., 0, 0)), r((1., 0, 0))), "fond": (r((0, 475., 0)), r((0, 1., 0)))}
n = r((-(554 - 473.), 83., 0)); n /= np.linalg.norm(n); c = r((213., 473., 0)); P["pan gauche"] = (c + n * 2.0, n); P["pan droit"] = (c * (-1, 1, 1) + n * (-1, 1, 1) * 2.0, n * (-1, 1, 1))
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("CAB_ROULEAU"): continue
    q = pts(o); d = {k: ((q - a) @ b) for k, (a, b) in P.items()}; h = q[:, 1] < 800
    print("%-24s boite x %.0f %.0f h %.0f %.0f a %.0f %.0f | plus petite distance : %s" % (o.name, *[z for i in (0, 1, 2) for z in (q[:, i].min(), q[:, i].max())], ", ".join("%s %.1f (%d pts dehors)" % (k, v[h].min(), (v[h] < -.05).sum()) for k, v in d.items())))
