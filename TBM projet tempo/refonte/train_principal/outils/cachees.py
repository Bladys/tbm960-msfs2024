# -*- coding: utf-8 -*-
"""cachees.py <TBM960_AILES.blend> <visibles_aile.npz> [debuts=JAMBE_,ROUEP_,PORTE_,PUITS_] : triangles et surface de chaque piece du train, et part jamais vue selon le tri de l'exporteur (cote gauche)."""
import bpy, sys, json, numpy as np
A = [a for a in sys.argv[sys.argv.index("--") + 1:]]; O = dict(a.split("=", 1) for a in A if "=" in a); A = [a for a in A if "=" not in a]; bpy.ops.wm.open_mainfile(filepath=A[0]); z = np.load(A[1]); D = tuple(O.get("debuts", "JAMBE_,ROUEP_,PORTE_,PUITS_").split(","))
L = []; IN = .0254
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(D) or o.name.endswith("_D"): continue
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); p = np.empty(nt, int); me.loop_triangles.foreach_get("polygon_index", p); a = np.empty(nt); me.loop_triangles.foreach_get("area", a); v = z[o.name] if o.name in z.files and len(z[o.name]) == len(me.polygons) else np.ones(len(me.polygons), bool); h = ~v[p]
    L.append((o.name, o.get("os", ""), o.get("atlas", ""), nt, int(h.sum()), a.sum() / IN ** 2, a[h].sum() / IN ** 2, float(o.get("densite", 1)), "" if o.name in z.files else "ABSENT", len(z[o.name]) == len(me.polygons) if o.name in z.files else False))
L.sort(key=lambda r: -r[3]); print("%-28s %-14s pl  tri   caches   aire in2  cachee  densite" % ("piece", "os"))
for r in L: print("%-28s %-14s %s %6d %6d %8.1f %8.1f  %.2f %s %s" % (*r[:9], "" if r[9] else "TOPO"))
g = {}
for r in L: k = r[1]; q = g.setdefault(k, [0, 0]); q[0] += r[3]; q[1] += r[4]
print({k: v for k, v in g.items()}); print("total", sum(r[3] for r in L), "caches", sum(r[4] for r in L))
