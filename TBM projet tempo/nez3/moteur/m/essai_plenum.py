"""Copie d'essai : remplace le plenum par le profil exterieur annonce pour le lot bati. -- <blend> <sortie.blend> [src=]"""
import sys, math; sys.dont_write_bytecode = True
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; F, S = A[:2]; O = dict(x.split("=", 1) for x in A if "=" in x); IN = .0254
bpy.ops.wm.open_mainfile(filepath=F); o = bpy.data.objects["PLENUM"]; m = o.data.materials[0]
X = [(-34.1, 9.5), (-34.35, 9.1), (-41.55, 12.2), (-53.15, 12.1), (-54.25, 9.1)]; n = 120; V = []; FA = []
I = [(-54.17, 9.1), (-53.09, 12.0), (-41.58, 12.1), (-34.45, 9.05)]; P = X + I
for a, R in P:
    for j in range(n): t = 2 * math.pi * j / n; V.append((R * math.cos(t) * IN, -a * IN, R * math.sin(t) * IN))
k = len(P)
for i in range(k):
    for j in range(n):
        b = (i + 1) % k; FA.append((i * n + j, i * n + (j + 1) % n, b * n + (j + 1) % n, b * n + j))
me = bpy.data.meshes.new("PLENUM_ESSAI"); me.from_pydata(V, [], FA); me.materials.append(m); me.update()
for p in me.polygons: p.use_smooth = False
o.data = me; o.matrix_world.identity()
for q in list(bpy.data.objects):
    if q.name in ("PLENUM_RACCORD",): bpy.data.objects.remove(q)
bpy.ops.wm.save_as_mainfile(filepath=S, copy=True); print("ecrit", S)
