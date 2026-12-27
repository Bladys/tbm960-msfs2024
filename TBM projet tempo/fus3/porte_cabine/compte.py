# triangles par objet d'un fichier de module
import sys, bpy
p = sys.argv[sys.argv.index("--") + 1]; pre = sys.argv[sys.argv.index("--") + 2]
bpy.ops.wm.open_mainfile(filepath=p)
R = sorted(((sum(len(q.vertices) - 2 for q in o.data.polygons), o.name) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(pre)), reverse=True); print("TOTAL", sum(r[0] for r in R))
for n, o in R: print("TRI", n, o)
