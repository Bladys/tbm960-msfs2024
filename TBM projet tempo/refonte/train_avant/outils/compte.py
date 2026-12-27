# -*- coding: utf-8 -*-
"""Triangles par piece et par groupe d'un essai (train1.blend), avec le nombre de faces cachees deja retirees.   bl compte.py <train1.blend> [groupe,...]"""
import sys, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); G = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    o.data.calc_loop_triangles(); G.setdefault("CACHE" if o.name.startswith("CACHE_") else o.get("os", "?"), []).append((len(o.data.loop_triangles), o.name, len(o.data.vertices), o.get("atlas", "")))
for g, L in sorted(G.items(), key=lambda x: -sum(q[0] for q in x[1])):
    if len(A) > 1 and g not in A[1].split(","): continue
    print("%-16s %6d : %s" % (g, sum(q[0] for q in L), "  ".join("%s%s %d" % (n, "[%s]" % a if g == "FIXE" else "", t) for t, n, _, a in sorted(L, reverse=True))))
