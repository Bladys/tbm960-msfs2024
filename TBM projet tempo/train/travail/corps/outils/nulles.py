# -*- coding: utf-8 -*-
import sys, bpy, bmesh
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; b = bmesh.new(); b.from_mesh(o.data); I = np.linalg.inv(K.T2H)
def T(v): p = np.array([v.co.x, v.co.z, -v.co.y]) / .0254; return I[:3, :3] @ p + I[:3, 3]
for f in b.faces:
    if f.calc_area() < 1e-12: P = np.array([T(v) for v in f.verts]); print("NULLE", [v.index for v in f.verts], P.round(4).tolist(), "aretes", [len(e.link_faces) for e in f.edges])
for e in b.edges:
    if len(e.link_faces) > 2: print("MULTI", [v.index for v in e.verts], [T(v).round(4).tolist() for v in e.verts], "aires in2", [round(f.calc_area() / .0254 ** 2, 7) for f in e.link_faces])
