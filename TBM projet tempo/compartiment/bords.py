import bpy, sys, bmesh
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
for n in ("CAPOT_AV_SUP", "CAPOT_AV_INF", "PORTE_G", "PORTE_D", "BANDE_CENTRALE", "CAPOT_INF", "VIROLE_AR", "CADRE_PORTES", "JOINT_ROUGE"):
    for s in ("", "_INT"):
        o = bpy.data.objects.get(n + s)
        if not o: continue
        P = [v.co for v in o.data.vertices]; k = 1 / .0254; print("%-18s x %.2f..%.2f  y %.2f..%.2f  s %.2f..%.2f  %d tris" % (n + s, min(p.x for p in P) * k, max(p.x for p in P) * k, min(p.z for p in P) * k, max(p.z for p in P) * k, min(p.y for p in P) * k - 3.85, max(p.y for p in P) * k - 3.85, sum(len(p.vertices) - 2 for p in o.data.polygons)))
