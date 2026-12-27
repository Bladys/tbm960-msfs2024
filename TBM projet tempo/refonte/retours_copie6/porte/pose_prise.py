# -*- coding: utf-8 -*-
"""pose_prise.py (Blender, par bl) <blend de la coque> [blend de sortie] : repose DIV_002 (prises de casque du copilote) sur la paroi neuve. Sans sortie : ecrit sur place. pieces6_porte.retouche_prise_droite ; sans effet la deuxieme fois.
SRC6 : dossier de pieces6_porte.py (refonte/porte6/src d'office)."""
import bpy, sys, os, numpy as np; sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; sys.path[:0] = [os.environ.get("SRC6", T + "porte6/src"), T + "avion/src/fuselage"]; import pieces6_porte as PO
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False); o = bpy.data.objects["DIV_002"]
n0 = [tuple(round(x, 3) for x in l.normal) for l in o.data.loops][:3]; print("dos de la platine / paroi, mm : %.2f" % PO.retouche_prise_droite(o)); b = np.array([o.matrix_world @ v.co for v in o.data.vertices]) / .0254; print("DIV_002 x %s y %s a %s" % tuple(np.round(q, 2) for q in ((b[:, 0].min(), b[:, 0].max()), (b[:, 2].min(), b[:, 2].max()), (-b[:, 1].max(), -b[:, 1].min()))))
g = [l.normal.dot(p.normal) for p in o.data.polygons for l in (o.data.loops[i] for i in p.loop_indices)]; print("normales : %.2f au moins contre leur face, avant %s apres %s" % (min(g), n0, [tuple(round(x, 3) for x in l.normal) for l in o.data.loops][:3]))
if len(A) > 1 and A[1].endswith(".npz"):
    o.data.calc_loop_triangles(); t = o.data.loop_triangles; P = np.array([[o.data.vertices[i].co for i in x.vertices] for x in t]); N = np.array([[tuple(v) for v in x.split_normals] for x in t]); U = np.array([[o.data.uv_layers[0].data[i].uv for i in x.loops] for x in t]); q = lambda X: np.stack([X[..., 0], X[..., 2], -X[..., 1]], -1); np.savez(A[1], P=q(P), N=q(N), U=U)
else: bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=A[-1], compress=True, copy=len(A) > 1); print("ecrit", A[-1])
