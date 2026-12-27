# -*- coding: utf-8 -*-
"""Triangles de chaque piece d'un fichier blend du moteur.   bl compte.py <blend> [sortie.json]"""
import sys, json, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); R = {}
for o in bpy.data.objects:
    if o.type == "MESH" and "groupe" in o: o.data.calc_loop_triangles(); R[o.name] = (o["groupe"], len(o.data.loop_triangles), len(o.data.vertices), o.get("atlas"))
for n, v in sorted(R.items(), key=lambda x: (x[1][0], -x[1][1])): print("%-26s %-10s %-3s %7d tri %7d som" % (n, v[0], v[3], v[1], v[2]))
if len(A) > 1: json.dump(R, open(A[1], "w"))
