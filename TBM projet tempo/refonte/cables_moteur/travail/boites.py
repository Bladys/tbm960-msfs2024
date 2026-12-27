# -*- coding: utf-8 -*-
"""Boite de chaque piece dans le repere H (x gauche, y haut, s derriere le cone), en pouces.   bl boites.py <blend> [NOM,NOM]"""
import sys, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); ch = A[1].split(",") if len(A) > 1 else None
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or "groupe" not in o or (ch and o.name not in ch) or not len(o.data.vertices): continue
    P = [(v.co.x / .0254, v.co.z / .0254, v.co.y / .0254 - 3.85) for v in o.data.vertices]
    a, b = [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
    print("%-24s x %6.2f %6.2f  y %6.2f %6.2f  s %6.2f %6.2f" % (o.name, a[0], b[0], a[1], b[1], a[2], b[2]))
